"""Dispatch document formats and retain source locations and extraction notes."""
from . import docx, pdf, pptx, text, xlsx

READERS = {".docx": docx.read, ".pdf": pdf.read, ".pptx": pptx.read, ".xlsx": xlsx.read,
           **dict.fromkeys((".txt", ".md", ".csv", ".tsv"), text.read)}


def extract(path, *, visual_dir=None):
    result = {"file": path.name, "sections": [], "notes": []}

    def add(location, content, kind="text"):
        if content and content.strip():
            result["sections"].append({"location": location, "text": content.strip(), "kind": kind})

    suffix = path.suffix.lower()
    try:
        if suffix == ".pptx":
            visuals = []
            pptx.read(path, add, result["notes"], visuals=visuals, visual_dir=visual_dir)
            if visuals:
                result["visuals"] = visuals
        elif suffix in READERS:
            READERS[suffix](path, add, result["notes"])
        else:
            result["notes"].append("자동 텍스트 추출 대상이 아닙니다. 첨부 자료를 직접 확인하세요.")
    except ImportError as error:
        result["notes"].append(f"추출 라이브러리가 필요합니다. requirements.txt를 확인하세요 ({error.name}).")
    except Exception as error:
        result["notes"].append(f"읽기 실패 ({type(error).__name__}) {error}")
    if suffix in {".docx", ".pdf", ".xlsx", ".pptx"}:
        result["notes"].append("도형·이미지·차트 등 시각 자료는 원본에서 함께 확인하세요.")
    if not result["sections"] and not result["notes"]:
        result["notes"].append("문서에 추출할 텍스트가 없습니다.")
    return result
