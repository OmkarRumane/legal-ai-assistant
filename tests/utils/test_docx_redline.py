import io

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from lxml import etree

from apps.api.utils.docx_redline import (
    NewSection,
    TextEdit,
    append_sections,
    apply_edits,
    build_document_from_sections,
)


def reopen(doc):
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return Document(buffer)


def revision_text(doc, tag: str) -> list[str]:
    text_tag = "w:delText" if tag == "w:del" else "w:t"
    texts = [
        "".join(t.text for t in el.iter(qn(text_tag))) for el in doc.element.body.iter(qn(tag))
    ]
    return [t for t in texts if t]  # paragraph-mark insertions carry no text


SECTIONS = [
    ("Preamble", 'This Agreement is made between Acme ("Client")\nand Beta ("Vendor").'),
    (
        "3. Liability",
        "3. Liability\nThe Vendor’s liability is unlimited for any loss.\nEach party acts in good faith.",
    ),
    ("4. Term", "4. Term\nThis Agreement renews automatically every year."),
]


def test_document_built_from_pdf_text_joins_wrapped_lines():
    doc = build_document_from_sections(SECTIONS)
    texts = [p.text for p in doc.paragraphs]
    assert texts[0] == 'This Agreement is made between Acme ("Client") and Beta ("Vendor").'
    assert texts[1] == "3. Liability" and doc.paragraphs[1].runs[0].bold
    assert "3. Liability" not in texts[2]  # heading line not repeated in the body


def test_edits_become_tracked_changes_with_comments():
    doc = build_document_from_sections(SECTIONS)
    result = apply_edits(
        doc,
        [
            TextEdit(
                "The Vendor's liability is unlimited for any loss.",
                "Liability is capped at 12 months' fees.",
                "Playbook: cap",
            ),
            TextEdit(
                "renews automatically every year",
                "may be renewed by written agreement",
                "Playbook: renewal",
            ),
            TextEdit("text that is not there", "x", "c"),
        ],
    )
    assert len(result.applied) == 2
    assert [(e.original, why) for e, why in result.unplaced] == [
        ("text that is not there", "text not found in the clause")
    ]

    saved = reopen(doc)
    assert revision_text(saved, "w:del") == [
        "The Vendor’s liability is unlimited for any loss.",
        "renews automatically every year",
    ]
    assert revision_text(saved, "w:ins") == [
        "Liability is capped at 12 months' fees.",
        "may be renewed by written agreement",
    ]
    # untouched text is kept around the change
    assert saved.paragraphs[2].text.endswith("Each party acts in good faith.")
    assert [c.text for c in saved.comments] == ["Playbook: cap", "Playbook: renewal"]
    assert all(c.author == "AI Legal Assistant" for c in saved.comments)
    # every revision has a unique id
    ids = [
        el.get(qn("w:id")) for tag in ("w:ins", "w:del") for el in saved.element.body.iter(qn(tag))
    ]
    assert len(ids) == len(set(ids))


def test_pure_deletion_and_overlapping_edits():
    doc = build_document_from_sections(SECTIONS)
    result = apply_edits(
        doc,
        [
            TextEdit("automatically", "", "delete it"),
            TextEdit("renews automatically", "renews", "overlaps the first"),
        ],
    )
    assert [e.comment for e in result.applied] == ["delete it"]
    assert [(e.comment, why) for e, why in result.unplaced] == [
        ("overlaps the first", "overlaps another change")
    ]
    saved = reopen(doc)
    assert revision_text(saved, "w:del") == ["automatically"]
    assert revision_text(saved, "w:ins") == []


def test_existing_docx_keeps_paragraph_style_and_run_formatting_and_tables():
    doc = Document()
    heading = doc.add_paragraph("Payment", style="Heading 1")
    body = doc.add_paragraph()
    run = body.add_run("Invoices are payable within 90 days.")
    run.font.name = "Arial"
    table = doc.add_table(rows=1, cols=1)
    table.cell(0, 0).text = "Fee: 10% late interest per month."

    result = apply_edits(
        doc,
        [
            TextEdit("90 days", "45 days", "Playbook: payment"),
            TextEdit("10% late interest per month", "12% interest per year", "Risk"),
        ],
    )

    assert len(result.applied) == 2
    saved = reopen(doc)
    assert saved.paragraphs[0].style.name == "Heading 1" and heading.text == "Payment"
    inserted = next(saved.element.body.iter(qn("w:ins")))
    assert inserted.find(qn("w:r")).find(qn("w:rPr")) is not None  # formatting copied
    assert revision_text(saved, "w:ins") == ["45 days", "12% interest per year"]


def test_new_sections_are_inserted_at_the_end_with_comments():
    doc = build_document_from_sections(SECTIONS)
    append_sections(
        doc,
        [
            NewSection(
                "Force Majeure",
                "Neither party is liable...\n\nPayment is not excused.",
                "Missing (High)",
            )
        ],
        "Proposed additional clauses",
    )
    saved = reopen(doc)
    assert revision_text(saved, "w:ins")[-4:] == [
        "Proposed additional clauses",
        "Force Majeure",
        "Neither party is liable...",
        "Payment is not excused.",
    ]
    assert [c.text for c in saved.comments] == ["Missing (High)"]


def test_no_sections_adds_nothing():
    doc = build_document_from_sections(SECTIONS)
    before = len(doc.paragraphs)
    append_sections(doc, [], "Proposed additional clauses")
    assert len(doc.paragraphs) == before


def test_edit_is_placed_in_its_own_clause_not_an_earlier_one():
    sections = [
        ("1. Payment", "1. Payment\nInvoices are due within 30 days."),
        ("2. Termination", "2. Termination\nEither party may terminate on 30 days notice."),
    ]
    clauses = [("C1", sections[0][1]), ("C2", sections[1][1])]
    doc = build_document_from_sections(sections)

    result = apply_edits(doc, [TextEdit("30 days", "60 days", "c", clause_id="C2")], clauses)

    assert len(result.applied) == 1
    saved = reopen(doc)
    assert saved.paragraphs[1].text == "Invoices are due within 30 days."  # untouched
    assert revision_text(saved, "w:del") == ["30 days"]
    assert saved.paragraphs[3].text.startswith("Either party may terminate on ")


def test_text_repeated_within_the_clause_is_not_guessed():
    clauses = [("C1", "1. Fees\nFees are 10% of value. Late fees are 10% of value.")]
    doc = build_document_from_sections([("1. Fees", clauses[0][1])])
    result = apply_edits(doc, [TextEdit("10% of value", "5%", "c", clause_id="C1")], clauses)
    assert result.applied == []
    assert result.unplaced[0][1] == "text appears more than once in the clause"


def test_paragraph_with_fields_links_or_tracked_changes_is_never_rebuilt():
    doc = Document()
    paragraph = doc.add_paragraph("The Vendor's liability is unlimited.")
    paragraph._p.append(OxmlElement("w:bookmarkStart"))  # anything that isn't a plain run
    footnote_run = OxmlElement("w:r")
    footnote_run.append(OxmlElement("w:footnoteReference"))
    paragraph._p.append(footnote_run)
    before = etree.tostring(paragraph._p)

    result = apply_edits(doc, [TextEdit("liability is unlimited", "liability is capped", "c")])

    assert result.applied == []
    assert "existing tracked changes" in result.unplaced[0][1]
    assert etree.tostring(paragraph._p) == before


def test_mixed_run_formatting_is_preserved():
    doc = Document()
    paragraph = doc.add_paragraph()
    paragraph.add_run("Payment is due ")
    paragraph.add_run("within 90 days").bold = True
    paragraph.add_run(" of invoice.")

    apply_edits(doc, [TextEdit("90 days", "45 days", "c")])

    p = reopen(doc).paragraphs[0]._p
    plain = [
        (r.find(qn("w:t")).text, r.find(qn("w:rPr")) is not None)
        for r in p.findall(qn("w:r"))
        if r.find(qn("w:t")) is not None  # skip the comment-reference run
    ]
    assert plain == [("Payment is due ", False), ("within ", True), (" of invoice.", False)]
    deleted = p.find(qn("w:del")).find(qn("w:r"))
    inserted = p.find(qn("w:ins")).find(qn("w:r"))
    assert deleted.find(qn("w:rPr")) is not None and inserted.find(qn("w:rPr")) is not None


def test_revision_ids_are_unique_and_above_existing_ids():
    doc = build_document_from_sections(SECTIONS)
    existing = OxmlElement("w:bookmarkStart")
    existing.set(qn("w:id"), "500")
    doc.paragraphs[0]._p.append(existing)
    apply_edits(doc, [TextEdit("renews automatically", "may renew", "c")])
    append_sections(doc, [NewSection("Notices", "In writing.", "c")], "Proposed")

    ids = [
        int(el.get(qn("w:id")))
        for tag in ("w:ins", "w:del")
        for el in doc.element.body.iter(qn(tag))
    ]
    assert len(ids) == len(set(ids))
    assert min(ids) > 500


def test_comments_sit_outside_tracked_changes():
    doc = build_document_from_sections(SECTIONS)
    apply_edits(doc, [TextEdit("automatically", "", "pure deletion")])
    body = doc.element.body
    for tag in ("w:commentRangeStart", "w:commentRangeEnd", "w:commentReference"):
        element = next(body.iter(qn(tag)))
        ancestors = {a.tag for a in element.iterancestors()}
        assert qn("w:del") not in ancestors and qn("w:ins") not in ancestors


def test_invalid_xml_characters_are_removed():
    doc = build_document_from_sections([("1. A", "1. A\nPage one\x0cends here.")])
    apply_edits(doc, [TextEdit("ends here", "ends\x00 now", "note\x0b")])
    saved = reopen(doc)  # would raise if invalid characters were written
    assert revision_text(saved, "w:ins") == ["ends now"]
