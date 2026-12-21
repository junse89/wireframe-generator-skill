"""Build an evidence index for the calling model to review against the inputs."""
from . import menu, roles, scope, screens, title


def analyze(sources):
    return {
        "titles": title.candidates(sources),
        "menus": menu.candidates(sources),
        "roles": roles.candidates(sources),
        "screens": screens.candidates(sources),
        "scope": scope.candidates(sources),
        "visuals": [{"file": source["file"], **item}
                    for source in sources for item in source.get("visuals", [])],
        "extractionNotes": {source["file"]: source["notes"] for source in sources if source["notes"]},
    }
