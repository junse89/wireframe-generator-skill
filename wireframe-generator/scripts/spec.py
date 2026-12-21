"""Validate the screen contract and resolve generation options."""

import re
from copy import deepcopy
from screens.samples import KINDS


class SpecError(ValueError):
    pass


def require(condition, location, message):
    if not condition:
        raise SpecError(f"{location}: {message}")


def array(value, location):
    require(isinstance(value, list), location, "배열이 필요합니다.")
    return value


def obj(value, location):
    require(isinstance(value, dict), location, "객체가 필요합니다.")
    return value


def string(value, location, *, empty=False):
    require(isinstance(value, str) and (empty or value.strip()), location, "문자열이 필요합니다.")
    return value


def identifier(value, location):
    require(isinstance(value, str) and re.fullmatch(r"[a-z][a-z0-9-]{0,63}", value)
            and value not in {"constructor", "prototype"}, location, "올바른 영문 ID가 필요합니다.")
    return value


def index(items, location):
    result = {}
    for i, item in enumerate(array(items, location)):
        name = f"{location}[{i}]"
        key = identifier(obj(item, name).get("id"), name)
        require(key not in result, name, f"중복 ID {key}")
        result[key] = item
    return result


def permitted(item, allowed, location, key="roles"):
    roles = array(item.get(key, []), location)
    require(all(isinstance(role, str) and role in allowed for role in roles)
            and len(set(roles)) == len(roles), location, f"{key}에 알 수 없거나 중복된 역할이 있습니다.")
    return set(roles) or set(allowed)


def text_items(items, location, tree=False):
    for item in array(items, location):
        obj(item, location)
        string(item.get("label"), location)
        string(item.get("value", ""), location, empty=True)
        if tree:
            text_items(item.get("children", []), location, tree=True)


def validate_block(block, roles, screens, modals, location):
    kind = string(block.get("type"), location)
    string(block.get("title", ""), location, empty=True)
    if kind == "text":
        string(block.get("text"), location, empty=True)
    elif kind == "context-tabs":
        tabs = index(block.get("tabs"), location)
        require(tabs, location, "표시할 탭이 하나 이상 필요합니다.")
        for tab in tabs.values():
            string(tab.get("label"), location)
        require(identifier(block.get("current"), location) in tabs, location, "현재 탭 ID를 찾을 수 없습니다.")
    elif kind in {"list", "timeline", "metrics", "detail", "tree"}:
        text_items(block.get("items"), location, tree=kind == "tree")
    elif kind == "table":
        columns = index(block.get("columns"), location)
        require(columns, location, "열이 하나 이상 필요합니다.")
        for column in columns.values():
            string(column.get("label"), location)
            require(isinstance(column.get("kind", "text"), str) and column.get("kind", "text") in KINDS,
                    location, "지원하지 않는 열 유형입니다.")
            require(column.get("align", "left") in ("left", "center", "right"), location, "열 정렬이 올바르지 않습니다.")
            if "choices" in column:
                choices = array(column["choices"], location)
                require(choices, location, "열 선택지가 비어 있습니다.")
                for choice in choices:
                    string(choice, location)
        for row in array(block.get("rows", []), location):
            require(set(obj(row, location)).issubset(columns), location, "표에 정의되지 않은 열이 있습니다.")
            for value in row.values():
                string(value, location, empty=True)
        for key in ("searchable", "editable", "sampleData", "sortable"):
            require(isinstance(block.get(key, False), bool), location, f"{key}는 불리언이어야 합니다.")
        for key, maximum in (("sampleCount", 30), ("pageSize", 100)):
            value = block.get(key, 0)
            require(type(value) is int and 0 <= value <= maximum, location, f"{key}는 0~{maximum}의 정수여야 합니다.")
        for key in array(block.get("filterColumns", []), location):
            require(identifier(key, location) in columns, location, "필터 기준 열을 찾을 수 없습니다.")
        permitted(block, roles, location, "editableRoles")
    elif kind == "form":
        string(block.get("submitLabel", "확인"), location)
        if "submitTo" in block:
            target = obj(block["submitTo"], location)
            identifier(target.get("target"), location)
            mapping = obj(target.get("mapping"), location)
            require(mapping, location, "저장할 필드 연결이 필요합니다.")
            for column, field in mapping.items():
                identifier(column, location)
                identifier(field, location)
        for field in index(block.get("fields"), location).values():
            string(field.get("label"), location)
            field_type = field.get("type", "text")
            require(field_type in ("text", "textarea", "date", "number", "select", "checkbox"),
                    location, "지원하지 않는 필드 유형입니다.")
            require(isinstance(field.get("required", False), bool), location, "required는 불리언이어야 합니다.")
            if field_type == "checkbox":
                require(isinstance(field.get("value", False), bool), location, "checkbox 값은 불리언이어야 합니다.")
                continue
            value = string(field.get("value", ""), location, empty=True)
            if field_type == "select":
                options = array(field.get("options"), location)
                require(options, location, "선택지가 하나 이상 필요합니다.")
                for option in options:
                    string(option, location)
                require(not value or value in options, location, "초깃값이 선택지에 없습니다.")
    elif kind == "actions":
        for action in array(block.get("actions"), location):
            obj(action, location)
            string(action.get("label"), location)
            permitted(action, roles, location)
            require(action.get("variant", "default") in ("default", "primary", "danger"),
                    location, "지원하지 않는 버튼 스타일입니다.")
            action_type = action.get("kind")
            if action_type in ("navigate", "modal"):
                target = identifier(action.get("target"), location)
                require(target in (screens if action_type == "navigate" else modals),
                        location, f"대상 {target}을 찾을 수 없습니다.")
            elif action_type == "notice":
                string(action.get("message"), location)
            elif action_type == "close":
                require(modals, location, "닫을 팝업이 없습니다.")
            elif action_type != "preview":
                raise SpecError(f"{location}: 지원하지 않는 동작입니다.")
    else:
        raise SpecError(f"{location}: 지원하지 않는 블록 유형 {kind}")


def validate_spec(project):
    obj(project, "project")
    require(type(project.get("version")) is int and project["version"] == 1, "project.version", "지원 버전은 1입니다.")
    identifier(project.get("id"), "project.id")
    string(project.get("title"), "project.title")
    string(project.get("titleSource", ""), "project.titleSource", empty=True)
    for note in array(project.get("notes", []), "project.notes"):
        string(note, "project.notes")
    require(project.get("layout", "sidebar") in ("sidebar", "top-tabs"), "project.layout", "지원하지 않는 메뉴 배치입니다.")
    declared = array(project.get("roles", []), "project.roles")
    for role in declared:
        identifier(role, "project.roles")
        require(role not in {"auto", "none", "both", "all", "default"}, "project.roles", f"예약된 역할 ID {role}")
    roles = set(declared)
    require(len(roles) == len(declared), "project.roles", "중복된 역할 ID가 있습니다.")
    labels = obj(project.get("roleLabels", {}), "project.roleLabels")
    for role, label in labels.items():
        require(role in roles, "project.roleLabels", f"정의되지 않은 역할 {role}")
        string(label, f"project.roleLabels.{role}")
    require(roles - {"user", "admin"} <= labels.keys(), "project.roleLabels", "추가 역할에는 화면 이름이 필요합니다.")
    screens = index(project.get("screens"), "screens")
    require(screens, "screens", "화면이 하나 이상 필요합니다.")
    role_coverage = set()
    for screen_id, screen in screens.items():
        screen_roles = permitted(screen, roles, screen_id)
        role_coverage.update(screen_roles)
        string(screen.get("group", ""), screen_id, empty=True)
        modals = index(screen.get("modals", []), screen_id)
        block_ids = set()
        for view in [screen, *modals.values()]:
            location = f"{screen_id}/{view['id']}" if view is not screen else screen_id
            view_roles = permitted(view, screen_roles, location)
            string(view.get("title"), location)
            blocks = index(view.get("blocks"), location)
            require(not block_ids.intersection(blocks), location, "화면 안의 블록 ID가 중복됩니다.")
            block_ids.update(blocks)
            for block_id, block in blocks.items():
                block_roles = permitted(block, view_roles, location)
                validate_block(block, block_roles, screens, modals, f"{location}/{block_id}")
                if block["type"] == "form" and "submitTo" in block:
                    submit = block["submitTo"]
                    target = index(screen["blocks"], screen_id).get(submit["target"], {})
                    require(target.get("type") == "table", location, "같은 화면의 테이블을 등록 대상으로 지정하세요.")
                    target_roles = permitted(target, screen_roles, location)
                    require(block_roles.issubset(target_roles), location, "폼과 등록 대상의 역할 범위를 일치시키세요.")
                    fields = {field["id"] for field in block["fields"]}
                    columns = {column["id"] for column in target["columns"]}
                    require(set(submit["mapping"]).issubset(columns) and set(submit["mapping"].values()).issubset(fields),
                            location, "등록에 연결할 열이나 입력 필드를 찾을 수 없습니다.")
                if block["type"] == "actions":
                    for action in block["actions"]:
                        if action["kind"] == "close":
                            require(view is not screen, location, "닫기 동작은 팝업에서만 사용할 수 있습니다.")
                        if action["kind"] not in ("navigate", "modal"):
                            continue
                        target = (screens if action["kind"] == "navigate" else modals)[action["target"]]
                        allowed_roles = roles if action["kind"] == "navigate" else screen_roles
                        target_roles = permitted(target, allowed_roles, location)
                        action_roles = permitted(action, block_roles, location)
                        require(not action_roles or action_roles.issubset(target_roles),
                                location, f"버튼과 대상 {action['target']}의 역할 범위를 일치시키세요.")
            for row in array(view.get("description", []), location):
                string(obj(row, location).get("text"), location)
                permitted(row, view_roles, location)
                if "target" in row:
                    require(identifier(row["target"], location) in blocks, location, "Description 대상 블록을 찾을 수 없습니다.")
    require(role_coverage == roles, "screens", "각 역할에 접근 가능한 화면이 하나 이상 필요합니다.")
    return project


def apply_options(project, layout, role):
    project = deepcopy(validate_spec(project))
    if layout != "auto":
        project["layout"] = layout
    if role in ("auto", "all"):
        return project
    declared = project.get("roles", [])
    if role == "both":
        require(set(declared) == {"user", "admin"}, "--role both", "화면 정의에 두 역할을 먼저 정의하세요.")
        return project
    if role == "none":
        require(not declared, "--role none", "역할 제한이 있는 화면 정의는 직접 검토한 뒤 정리하세요.")
        return project
    require(role in declared, f"--role {role}", "화면 정의에 해당 역할을 먼저 정의하세요.")
    # Keep all roles in the source contract so revision can restore other variants.
    # The output preview selects one role without exposing a role switch.
    return project
