"""Normalize table presentation and prepare fictional default rows."""
from .samples import kind_of, table_rows

CENTERED = {"amount", "count", "date", "extension", "phone"}


def prepare_table(block):
    columns = {}
    for column in block["columns"]:
        kind = kind_of(column)
        columns[column["id"]] = {"kind": kind, "align": column.get("align", "center" if kind in CENTERED else "left")}
    options = {"columns": columns}
    if not block.get("rows") and block.get("sampleData", True) and block.get("sampleCount", 6):
        options["sampleRows"] = table_rows(block)
    return options
