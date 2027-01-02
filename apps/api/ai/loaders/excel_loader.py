from openpyxl import load_workbook


def load_excel_text(file_path: str) -> str:
    """One line per row. Formulas give their saved value. A file that was never calculated
    (written by a script) has no saved values at all, so its formulas are kept."""
    values = load_workbook(file_path, data_only=True)
    formulas = load_workbook(file_path)
    sheets = [
        list(zip(v.iter_rows(values_only=True), f.iter_rows(values_only=True)))
        for v, f in zip(values.worksheets, formulas.worksheets)
    ]
    calculated = any(
        v is not None and isinstance(f, str) and f.startswith("=")
        for rows in sheets
        for value_row, formula_row in rows
        for v, f in zip(value_row, formula_row)
    )

    text = []
    for rows in sheets:
        for value_row, formula_row in rows:
            cells = value_row if calculated else (
                f if v is None else v for v, f in zip(value_row, formula_row)
            )
            text.append(" ".join(str(c) for c in cells if c is not None and c != ""))

    return "\n".join(text)
