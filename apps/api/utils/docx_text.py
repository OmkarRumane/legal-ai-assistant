"""Reading a .docx the way Word shows it: tables in document order, and list numbers.

Word stores auto-numbering as a reference to a list definition, not as text, so the "7." in
front of a clause has to be worked out from numbering.xml.
"""

from typing import Iterator, Union

from docx.document import Document as DocumentType
from docx.oxml.ns import qn
from docx.table import Table, _Cell
from docx.text.paragraph import Paragraph

_ROMAN = (
    (1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"),
    (50, "l"), (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i"),
)  # fmt: skip


def iter_blocks(
    parent: Union[DocumentType, _Cell],
) -> Iterator[Union[Paragraph, Table]]:
    """Paragraphs and tables in the order they appear."""
    element = parent.element.body if isinstance(parent, DocumentType) else parent._tc
    for child in element.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, parent)
        elif child.tag == qn("w:tbl"):
            yield Table(child, parent)


def row_cells(table: Table) -> Iterator[list[_Cell]]:
    """The cells of each row; a merged cell is returned once."""
    seen: list = []
    for row in table.rows:
        cells = []
        for cell in row.cells:
            if cell._tc not in seen:
                seen.append(cell._tc)
                cells.append(cell)
        yield cells


def iter_all_paragraphs(parent: Union[DocumentType, _Cell]) -> Iterator[Paragraph]:
    """Every paragraph, including those in (nested) tables, in document order."""
    for block in iter_blocks(parent):
        if isinstance(block, Paragraph):
            yield block
        else:
            for cells in row_cells(block):
                for cell in cells:
                    yield from iter_all_paragraphs(cell)


def _val(element, path: str, default=None):
    for tag in path.split("/"):
        element = None if element is None else element.find(qn(tag))
    return default if element is None else element.get(qn("w:val"), default)


def _format(number: int, style: str) -> str:
    if style in ("lowerLetter", "upperLetter"):
        letter = chr(ord("a") + (number - 1) % 26) * ((number - 1) // 26 + 1)
        return letter.upper() if style == "upperLetter" else letter
    if style in ("lowerRoman", "upperRoman"):
        roman = ""
        for value, digits in _ROMAN:
            count, number = divmod(number, value)
            roman += digits * count
        return roman.upper() if style == "upperRoman" else roman
    return f"{number:02d}" if style == "decimalZero" else str(number)


def _numbering_of(paragraph: Paragraph) -> tuple[str, int] | None:
    """(numId, level) from the paragraph itself, else from its style or the style's parents."""
    num_id = level = None
    sources = [paragraph._p.pPr]
    style = paragraph.style
    while style is not None:
        sources.append(style.element.pPr)
        style = style.base_style
    for properties in sources:
        num_id = num_id if num_id is not None else _val(properties, "w:numPr/w:numId")
        level = level if level is not None else _val(properties, "w:numPr/w:ilvl")
    if num_id is None or num_id == "0":  # "0" switches numbering off
        return None
    return num_id, int(level or 0)


def _definitions(doc: DocumentType) -> dict[str, tuple[str, dict, dict]]:
    """numId -> (abstract list id, {level: lvl element}, {level: restart value})."""
    try:
        root = doc.part.numbering_part.element
    except (KeyError, NotImplementedError):  # the file has no lists
        return {}
    abstract = {
        a.get(qn("w:abstractNumId")): {
            int(lvl.get(qn("w:ilvl"))): lvl for lvl in a.findall(qn("w:lvl"))
        }
        for a in root.findall(qn("w:abstractNum"))
    }
    # a list built on a list style has no levels itself: they are on the style's definition
    defining = {
        _val(a, "w:styleLink"): a.get(qn("w:abstractNumId"))
        for a in root.findall(qn("w:abstractNum"))
        if a.find(qn("w:styleLink")) is not None
    }
    for a in root.findall(qn("w:abstractNum")):
        if (link := _val(a, "w:numStyleLink")) in defining:
            abstract[a.get(qn("w:abstractNumId"))] = abstract[defining[link]]
    definitions = {}
    for num in root.findall(qn("w:num")):
        abstract_id = _val(num, "w:abstractNumId")
        levels = dict(abstract.get(abstract_id, {}))
        restarts = {}
        for override in num.findall(qn("w:lvlOverride")):
            index = int(override.get(qn("w:ilvl")))
            if (start := _val(override, "w:startOverride")) is not None:
                restarts[index] = int(start)
            if (lvl := override.find(qn("w:lvl"))) is not None:
                levels[index] = lvl
        definitions[num.get(qn("w:numId"))] = (abstract_id, levels, restarts)
    return definitions


def list_labels(doc: DocumentType) -> dict:
    """Paragraph element -> the number Word shows in front of it ("7.", "7.1", "(a)").
    Bullets and unnumbered paragraphs are left out."""
    definitions = _definitions(doc)
    counters: dict[
        str, dict[int, int]
    ] = {}  # lists sharing a definition count together
    restarted: set[tuple[str, int]] = set()
    labels: dict = {}

    for paragraph in iter_all_paragraphs(doc):
        found = _numbering_of(paragraph)
        if not found or found[0] not in definitions:
            continue
        num_id, level = found
        abstract_id, levels, restarts = definitions[num_id]
        if level not in levels:
            continue

        def start(index: int) -> int:
            return int(_val(levels.get(index), "w:start", 1))

        current = counters.setdefault(abstract_id, {})
        if level in restarts and (num_id, level) not in restarted:
            restarted.add((num_id, level))
            current[level] = restarts[level]
        else:
            current[level] = current[level] + 1 if level in current else start(level)
        for deeper in [i for i in current if i > level]:
            del current[deeper]

        if _val(levels[level], "w:numFmt", "decimal") in ("bullet", "none"):
            continue
        label = _val(levels[level], "w:lvlText", "")
        legal = (
            levels[level].find(qn("w:isLgl")) is not None
        )  # show every level as 1, 2, 3
        for index in range(level + 1):
            style = (
                "decimal" if legal else _val(levels.get(index), "w:numFmt", "decimal")
            )
            number = current.get(index, start(index))
            label = label.replace(f"%{index + 1}", _format(number, style))
        if label.isdigit():
            label += "."  # "7 Termination" would not be recognised as a clause heading
        if label:
            labels[paragraph._p] = label
    return labels
