import re

from .evidence import find_evidence


def candidates(sources):
    pattern = re.compile(r"제외|유지보수|미정|대상 아님|추후|확정|정식 범위|보류|out of scope|deferred", re.IGNORECASE)
    return find_evidence(sources, lambda line, _: pattern.search(line))
