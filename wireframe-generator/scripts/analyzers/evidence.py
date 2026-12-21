"""Locate review candidates while preserving their source and exact wording."""


def find_evidence(sources, predicate, limit=24):
    matches = []
    seen = set()
    for source in sources:
        for section in source["sections"]:
            for line in section["text"].splitlines():
                line = line.strip()
                if not line or not predicate(line, section):
                    continue
                key = (source["file"], section["location"], line)
                if key in seen:
                    continue
                seen.add(key)
                matches.append({"file": key[0], "location": key[1], "text": line})
                if len(matches) == limit:
                    return matches
    return matches
