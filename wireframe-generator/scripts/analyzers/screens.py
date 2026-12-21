import re

from .evidence import find_evidence


def candidates(sources):
    pattern = re.compile(r"화면|팝업|모달|목록|테이블|이력|등록|조회|검색|대시보드|조직도|screen|dialog", re.IGNORECASE)
    return find_evidence(sources, lambda line, section: section.get("kind") == "table"
                         or pattern.search(line))
