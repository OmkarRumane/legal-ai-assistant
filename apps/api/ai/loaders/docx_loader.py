from docx import Document
from docx.text.paragraph import Paragraph

from apps.api.utils.docx_text import iter_blocks, list_labels, row_cells


def load_docx_text(file_path: str) -> str:
    """Body text in document order: list numbers written out, one line per table row."""
    doc = Document(file_path)
    labels = list_labels(doc)

    numbers = set(labels.values())

    def line(paragraph: Paragraph, in_table: bool) -> str:
        label = labels.get(paragraph._p)
        if not label:
            return paragraph.text
        if paragraph.text.strip():
            return f"{label} {paragraph.text}"
        return label if in_table else paragraph.text  # a number column in a table

    def row(texts: list[str]) -> str:
        out, previous = "", ""
        for text in filter(None, texts):
            if out:
                out += " " if previous in numbers else " | "
            out, previous = out + text, text
        return out

    def lines(parent, in_table: bool = False) -> list[str]:
        out = []
        for block in iter_blocks(parent):
            if isinstance(block, Paragraph):
                out.append(line(block, in_table))
                continue
            for cells in row_cells(block):
                out.append(
                    row([" ".join(t for t in lines(c, True) if t.strip()) for c in cells])
                )
        return out

    return "\n".join(lines(doc))
