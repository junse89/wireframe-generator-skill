"""Read and write standalone wireframes using dedicated state elements."""

from html.parser import HTMLParser
import json
from pathlib import Path
import re

from spec import permitted, require, validate_spec

TEMPLATES = Path(__file__).resolve().parents[1] / "templates"
PROJECT_ID = "wireframe-project"
STATE_ID = "wireframe-state"
RUNTIME_ID = "wireframe-runtime"


class WireframeParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.duplicates = set()
        self.scripts = {}
        self.current_script = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        element_id = attrs.get("id")
        if element_id:
            if element_id in self.ids:
                self.duplicates.add(element_id)
            self.ids.add(element_id)
        if tag == "script":
            self.current_script = element_id or ""
            self.scripts[self.current_script] = ""

    def handle_data(self, data):
        if self.current_script is not None:
            self.scripts[self.current_script] += data

    def handle_endtag(self, tag):
        if tag == "script":
            self.current_script = None


def parse_html(html):
    parser = WireframeParser()
    parser.feed(html)
    parser.close()
    require(not parser.duplicates, "HTML", f"중복 ID {', '.join(sorted(parser.duplicates))}")
    require({PROJECT_ID, STATE_ID, RUNTIME_ID}.issubset(parser.scripts), "HTML",
            "이 스킬에서 생성한 HTML의 화면 정의·상태·실행 코드를 찾을 수 없습니다.")
    project = validate_spec(json.loads(parser.scripts[PROJECT_ID]))
    state = json.loads(parser.scripts[STATE_ID])
    require(isinstance(state, dict), "state", "저장 상태는 객체여야 합니다.")
    require(state.get("roleFilter") is None or state["roleFilter"] in project.get("roles", []),
            "state", "알 수 없는 역할 제한입니다.")
    for key in ("menuOpen", "reviewOpen"):
        require(isinstance(state.get(key, True), bool), "state", f"{key} 상태가 올바르지 않습니다.")
    for name in ("comments", "forms", "tables"):
        require(isinstance(state.get(name, {}), dict), "state", f"{name}은 객체여야 합니다.")
    for value in state.get("comments", {}).values():
        require(isinstance(value, str), "state.comments", "Comment는 문자열이어야 합니다.")
    for values in state.get("forms", {}).values():
        require(isinstance(values, dict) and all(isinstance(value, (str, bool)) for value in values.values()),
                "state.forms", "폼의 저장 값이 올바르지 않습니다.")
    for rows in state.get("tables", {}).values():
        require(isinstance(rows, list) and all(isinstance(row, dict) and
                all(isinstance(value, str) for value in row.values()) for row in rows),
                "state.tables", "표의 저장 값이 올바르지 않습니다.")
    return project, state, parser.scripts[RUNTIME_ID]


def embed_json(value):
    return json.dumps(value, ensure_ascii=True, allow_nan=False).replace("<", r"\u003c")


def render_html(project, state):
    from html import escape

    replacements = {
        "TITLE": escape(project["title"]),
        "STYLES": (TEMPLATES / "style.css").read_text(encoding="utf-8"),
        "PROJECT": embed_json(project),
        "STATE": embed_json(state),
        "RUNTIME": "\n".join((TEMPLATES / name).read_text(encoding="utf-8")
                             for name in ("blocks.js", "runtime.js")),
    }
    shell = (TEMPLATES / "base.html").read_text(encoding="utf-8")
    return re.sub(r"@@([A-Z]+)@@", lambda match: replacements[match[1]], shell)


def revise_state(project, previous):
    roles = set(project.get("roles", []))
    state = {key: previous[key] for key in ("roleFilter", "role", "screen", "menuOpen", "reviewOpen") if key in previous}
    if state.get("roleFilter") not in roles:
        state.pop("roleFilter", None)
    state.update(comments={}, forms={}, tables={})
    for screen in project["screens"]:
        screen_roles = permitted(screen, roles, screen["id"])
        for modal in [None, *screen.get("modals", [])]:
            view = modal or screen
            view_roles = permitted(view, screen_roles, view["id"])
            for role in view_roles or {"default"}:
                key = ":".join((screen["id"], role, modal["id"] if modal else "", "modal" if modal else "main"))
                if key in previous.get("comments", {}):
                    state["comments"][key] = previous["comments"][key]
            for block in view["blocks"]:
                key = f"{screen['id']}:{block['id']}"
                if block["type"] == "table" and key in previous.get("tables", {}):
                    columns = {column["id"] for column in block["columns"]}
                    state["tables"][key] = [{k: v for k, v in row.items() if k in columns}
                                            for row in previous["tables"][key]]
                if block["type"] == "form" and key in previous.get("forms", {}):
                    values = previous["forms"][key]
                    kept = {}
                    for field in block["fields"]:
                        value = values.get(field["id"])
                        kind = field.get("type", "text")
                        if kind == "checkbox" and isinstance(value, bool):
                            kept[field["id"]] = value
                        elif kind != "checkbox" and isinstance(value, str):
                            if kind != "select" or value == "" or value in field["options"]:
                                kept[field["id"]] = value
                    state["forms"][key] = kept
    return state
