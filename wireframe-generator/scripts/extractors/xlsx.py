def read(path, add, notes):
    from openpyxl import load_workbook

    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        for sheet in workbook:
            rows = (" | ".join("" if cell is None else str(cell) for cell in row)
                    for row in sheet.iter_rows(values_only=True) if any(cell is not None for cell in row))
            add(f"시트 {sheet.title}", "\n".join(rows), "table")
    finally:
        workbook.close()
