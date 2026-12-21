import re

from .evidence import find_evidence


def candidates(sources):
    pattern = re.compile(r"메뉴|내비게이션|탭\b|사이드바|navigation|menu", re.IGNORECASE)
    return find_evidence(sources, lambda line, _: pattern.search(line))
