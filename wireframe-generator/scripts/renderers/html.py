"""Assemble the HTML shell, embedded data, and browser components."""
from html import escape
import json
from pathlib import Path
import re

from screens import prepare_screens

TEMPLATES = Path(__file__).resolve().parents[2] / "templates"
RUNTIME_FILES = ("components/dom.js", "screens/table.js", "screens/form.js", "screens/tree.js",
                 "screens/collection.js", "components/actions.js", "components/context-tabs.js",
                 "blocks.js", "runtime.js", "modal.js")


def read_template(name):
    return (TEMPLATES / name).read_text(encoding="utf-8")


def embed_json(value):
    return json.dumps(value, ensure_ascii=True, allow_nan=False).replace("<", r"\u003c")


def render_html(project, state):
    title = escape(project["title"])
    replacements = {
        "TITLE": title,
        "STYLES": read_template("style.css"),
        "PROJECT": embed_json(project),
        "PREVIEW": embed_json(prepare_screens(project)),
        "STATE": embed_json(state),
        "RUNTIME": "\n".join(map(read_template, RUNTIME_FILES)),
        "HEADER": read_template("components/header.html").replace("@@TITLE@@", title),
        "REVIEW": read_template("components/review.html"),
    }
    shell = read_template("base.html")
    return re.sub(r"@@([A-Z]+)@@", lambda match: replacements[match[1]], shell)
