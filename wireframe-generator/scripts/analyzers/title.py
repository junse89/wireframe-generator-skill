from pathlib import Path
import re

from .evidence import find_evidence


def candidates(sources):
    titles = find_evidence(sources, lambda line, section: section.get("kind") == "heading"
                          or bool(re.match(r"^#{1,3}\s+\S", line)), limit=12)
    return titles or [{"file": source["file"], "location": "파일명", "text": Path(source["file"]).stem}
                      for source in sources]
