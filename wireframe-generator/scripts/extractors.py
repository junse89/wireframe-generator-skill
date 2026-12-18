"""Extract independently addressable text from the supplied documents."""

import csv
from io import StringIO
from pathlib import Path


def extract(path: Path) -> dict:
    suffix = path.suffix.lower()
    result = {"file": path.name, "sections": [], "notes": []}
    sections = result["sections"]
    notes = result["notes"]

    def add(location, text):
        if text and text.strip():
            sections.append({"location": location, "text": text.strip()})

    try:
        if suffix in {".md", ".txt", ".csv", ".tsv"}:
            content = path.read_text(encoding="utf-8-sig")
            if suffix in {".csv", ".tsv"}:
                lines = csv.reader(StringIO(content, newline=""), delimiter="\t" if suffix == ".tsv" else ",")
                for index, row in enumerate(lines, 1):
                    add(f"행 {index}", " | ".join(row))
            else:
                add("본문", content)
        elif suffix == ".docx":
            from docx import Document
            from docx.table import Table

            for index, block in enumerate(Document(path).iter_inner_content(), 1):
                if isinstance(block, Table):
                    add(f"블록 {index} (표)", "\n".join(" | ".join(cell.text for cell in row.cells) for row in block.rows))
                else:
                    add(f"블록 {index} ({block.style.name})", block.text)
        elif suffix == ".pdf":
            from pypdf import PdfReader

            for index, page in enumerate(PdfReader(path).pages, 1):
                content = page.extract_text()
                add(f"페이지 {index}", content)
                if not content or not content.strip():
                    notes.append(f"페이지 {index}에서 텍스트를 읽지 못했습니다. 이미지를 확인하세요.")
        elif suffix == ".xlsx":
            from openpyxl import load_workbook

            workbook = load_workbook(path, read_only=True, data_only=True)
            try:
                for sheet in workbook:
                    rows = (" | ".join("" if cell is None else str(cell) for cell in row)
                            for row in sheet.iter_rows(values_only=True) if any(cell is not None for cell in row))
                    add(f"시트 {sheet.title}", "\n".join(rows))
            finally:
                workbook.close()
        elif suffix == ".pptx":
            from pptx import Presentation

            for index, slide in enumerate(Presentation(path).slides, 1):
                for shape in slide.shapes:
                    if shape.has_text_frame:
                        add(f"슬라이드 {index}", shape.text)
                    if shape.has_table:
                        add(f"슬라이드 {index} (표)", "\n".join(" | ".join(cell.text for cell in row.cells) for row in shape.table.rows))
        else:
            notes.append("자동 텍스트 추출 대상이 아닙니다. 첨부 자료를 직접 확인하세요.")
    except ImportError as error:
        notes.append(f"추출 라이브러리가 필요합니다. requirements.txt를 확인하세요 ({error.name}).")
    except Exception as error:
        notes.append(f"읽기 실패 ({type(error).__name__}) {error}")

    if suffix in {".docx", ".pdf", ".xlsx", ".pptx"}:
        notes.append("도형·이미지·차트 등 시각 자료는 원본에서 함께 확인하세요.")
    if not sections and not notes:
        notes.append("문서에 추출할 텍스트가 없습니다.")
    return result
