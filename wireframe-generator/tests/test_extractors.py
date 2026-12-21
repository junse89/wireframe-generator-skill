from importlib.util import find_spec
import base64
from io import BytesIO
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from extractors import extract


class ExtractorTests(unittest.TestCase):
    @unittest.skipUnless(find_spec("docx"), "python-docx 미설치")
    def test_docx_preserves_paragraph_and_table_order(self):
        from docx import Document

        with TemporaryDirectory() as directory:
            path = Path(directory) / "plan.docx"
            doc = Document()
            doc.add_heading("장비 대여", 1)
            doc.add_table(rows=1, cols=1).cell(0, 0).text = "촬영 장비"
            doc.add_paragraph("관리자 전용")
            doc.save(path)
            self.assertEqual([s["text"] for s in extract(path)["sections"]],
                             ["장비 대여", "촬영 장비", "관리자 전용"])

    @unittest.skipUnless(find_spec("openpyxl"), "openpyxl 미설치")
    def test_xlsx_reads_sheet_name_and_row_values(self):
        from openpyxl import Workbook

        with TemporaryDirectory() as directory:
            path = Path(directory) / "screens.xlsx"
            book = Workbook()
            book.active.title = "화면 목록"
            book.active.append(["메뉴", "권한"])
            book.save(path)
            book.close()
            self.assertEqual(extract(path)["sections"], [{"location": "시트 화면 목록", "text": "메뉴 | 권한", "kind": "table"}])

    @unittest.skipUnless(find_spec("pptx"), "python-pptx 미설치")
    def test_pptx_reads_text_and_tables(self):
        from pptx import Presentation
        from pptx.util import Inches

        with TemporaryDirectory() as directory:
            path = Path(directory) / "mockup.pptx"
            deck = Presentation()
            slide = deck.slides.add_slide(deck.slide_layouts[5])
            slide.shapes.title.text = "화면 설계"
            table = slide.shapes.add_table(1, 1, Inches(1), Inches(2), Inches(3), Inches(1)).table
            table.cell(0, 0).text = "등록 폼"
            deck.save(path)
            self.assertEqual([s["text"] for s in extract(path)["sections"]], ["화면 설계", "등록 폼"])

    @unittest.skipUnless(find_spec("pptx"), "python-pptx 미설치")
    def test_pptx_indexes_embedded_pictures_and_optionally_exports_them(self):
        from pptx import Presentation
        from pptx.util import Inches

        png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aGXsAAAAASUVORK5CYII=")
        with TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "references.pptx"
            deck = Presentation()
            slide = deck.slides.add_slide(deck.slide_layouts[5])
            group = slide.shapes.add_group_shape()
            group.shapes.add_picture(BytesIO(png), Inches(1), Inches(1))
            deck.save(path)
            visual, = extract(path)["visuals"]
            self.assertEqual((visual["location"], visual["width"], visual["height"]), ("슬라이드 1", 1, 1))
            self.assertNotIn("path", visual)
            saved, = extract(path, visual_dir=root / "visuals")["visuals"]
            self.assertEqual(Path(saved["path"]).read_bytes(), png)

    @unittest.skipUnless(find_spec("pypdf"), "pypdf 미설치")
    def test_pdf_marks_a_page_without_text(self):
        from pypdf import PdfWriter

        with TemporaryDirectory() as directory:
            path = Path(directory) / "scan.pdf"
            pdf = PdfWriter()
            pdf.add_blank_page(width=300, height=300)
            with path.open("wb") as file:
                pdf.write(file)
            result = extract(path)
            self.assertEqual(result["sections"], [])
            self.assertIn("페이지 1", result["notes"][0])
