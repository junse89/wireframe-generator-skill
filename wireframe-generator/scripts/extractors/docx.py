def read(path, add, notes):
    from docx import Document
    from docx.table import Table

    for index, block in enumerate(Document(path).iter_inner_content(), 1):
        if isinstance(block, Table):
            add(f"블록 {index} (표)", "\n".join(" | ".join(cell.text for cell in row.cells) for row in block.rows), "table")
        else:
            style = block.style.name
            kind = "heading" if style.startswith(("Heading", "Title")) else "text"
            add(f"블록 {index} ({style})", block.text, kind)
