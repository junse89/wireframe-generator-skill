import csv
from io import StringIO


def read(path, add, notes):
    content = path.read_text(encoding="utf-8-sig")
    suffix = path.suffix.lower()
    if suffix in {".csv", ".tsv"}:
        delimiter = "\t" if suffix == ".tsv" else ","
        for index, row in enumerate(csv.reader(StringIO(content, newline=""), delimiter=delimiter), 1):
            add(f"행 {index}", " | ".join(row), "table")
    else:
        add("본문", content)
