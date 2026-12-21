import re

from .evidence import find_evidence


def candidates(sources):
    pattern = re.compile(r"관리자|인사팀|담당자|사용자|임직원|권한|승인자|admin|permission|role", re.IGNORECASE)
    return find_evidence(sources, lambda line, _: pattern.search(line))
