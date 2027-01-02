from docx import Document
from docx.oxml.ns import qn
from openpyxl import Workbook

from apps.api.ai.chunking.clause_extractor import extract_clauses
from apps.api.ai.loaders.docx_loader import load_docx_text
from apps.api.ai.loaders.excel_loader import load_excel_text
from apps.api.utils.docx_redline import TextEdit, apply_edits


def numbered_contract() -> Document:
    doc = Document()
    for title, body in (("Payment", "Fees are due monthly."), ("Termination", "On notice.")):
        doc.add_paragraph(title, style="List Number")
        doc.add_paragraph(body)
    table = doc.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Fee"
    table.rows[0].cells[1].text = "INR 5,00,000"
    doc.add_paragraph("Liability", style="List Number")
    return doc


def test_docx_list_numbers_and_tables_are_read_in_order(tmp_path):
    numbered_contract().save(tmp_path / "a.docx")

    text = load_docx_text(str(tmp_path / "a.docx"))

    assert text.splitlines() == [
        "1. Payment",
        "Fees are due monthly.",
        "2. Termination",
        "On notice.",
        "Fee | INR 5,00,000",
        "3. Liability",
    ]
    assert [c.clause_id for c in extract_clauses(text)] == ["C1", "C2", "C3"]


def test_docx_without_numbering_definitions_still_loads(tmp_path):
    doc = Document()
    paragraph = doc.add_paragraph("Plain text")
    numbering = paragraph._p.get_or_add_pPr().get_or_add_numPr()
    numbering.get_or_add_numId().set(qn("w:val"), "999")  # a list that doesn't exist
    doc.save(tmp_path / "a.docx")

    assert load_docx_text(str(tmp_path / "a.docx")) == "Plain text"


def test_redline_finds_clauses_and_quotes_in_a_numbered_contract(tmp_path):
    doc = numbered_contract()
    doc.save(tmp_path / "a.docx")
    clauses = [(c.clause_id, c.text) for c in extract_clauses(load_docx_text(str(tmp_path / "a.docx")))]
    edits = [
        TextEdit("2. Termination", "2. Ending the contract", "", "C2"),
        TextEdit("INR 5,00,000", "INR 4,00,000", "", "C2"),
    ]

    result = apply_edits(doc, edits, clauses)

    assert result.unplaced == []
    assert [e.replacement for e in result.applied] == ["Ending the contract", "INR 4,00,000"]


def test_excel_keeps_zeros_and_reads_formula_values(tmp_path):
    wb = Workbook()
    wb.active.append(["Penalty", 0, False, "=100*5"])
    wb.save(tmp_path / "a.xlsx")

    # openpyxl never calculates, so there is no saved value and the formula is kept
    assert load_excel_text(str(tmp_path / "a.xlsx")) == "Penalty 0 False =100*5"


def test_clauses_laid_out_in_a_table_with_a_number_column(tmp_path):
    doc = Document()
    table = doc.add_table(rows=2, cols=2)
    for row, title in zip(table.rows, ("Payment", "Termination")):
        row.cells[0].paragraphs[0].style = "List Number"
        row.cells[1].text = title
        row.cells[1].add_paragraph("Notice is 30 days.")
    doc.save(tmp_path / "a.docx")
    text = load_docx_text(str(tmp_path / "a.docx"))
    clauses = [(c.clause_id, c.text) for c in extract_clauses(text)]

    result = apply_edits(doc, [TextEdit("30 days", "60 days", "", "C2")], clauses)

    assert [cid for cid, _ in clauses] == ["C1", "C2"]
    assert text.startswith("1. Payment")
    assert result.unplaced == []
