from openpyxl import load_workbook


def load_excel_text(file_path: str) -> str:
    wb = load_workbook(file_path)
    text = []

    for sheet in wb:
        for row in sheet.iter_rows(values_only=True):
            row_text = " ".join([str(cell) for cell in row if cell])
            text.append(row_text)

    return "\n".join(text)
