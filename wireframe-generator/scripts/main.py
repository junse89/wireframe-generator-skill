"""Command-line workflow for the wireframe generator skill."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

from extractors import extract
from spec import apply_options, require
from storage import parse_html, render_html, revise_state


def write(path, content, force=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w" if force else "x", encoding="utf-8", newline="\n") as file:
        file.write(content)
    print(path.resolve())


def json_output(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def read(path):
    return path.read_text(encoding="utf-8-sig")


def check_html(html, require_node=False):
    project, state, runtime = parse_html(html)
    node = shutil.which("node")
    if not node:
        require(not require_node, "검증", "Node.js가 필요합니다.")
        return project, state, False
    result = subprocess.run([node, "--check", "-"], input=runtime, encoding="utf-8", capture_output=True)
    require(result.returncode == 0, "JavaScript", result.stderr.strip())
    return project, state, True


def parser():
    cli = argparse.ArgumentParser(description="기획 자료를 바탕으로 검토용 HTML을 생성·수정합니다.")
    modes = cli.add_subparsers(dest="mode", required=True)
    extract_cmd = modes.add_parser("extract", help="여러 문서의 텍스트와 출처를 추출")
    extract_cmd.add_argument("inputs", type=Path, nargs="+")
    inspect_cmd = modes.add_parser("inspect", help="HTML에서 화면 정의 JSON을 추출")
    inspect_cmd.add_argument("html", type=Path)
    generate_cmd = modes.add_parser("generate", help="화면 정의로 새 HTML 생성")
    revise_cmd = modes.add_parser("revise", help="수정한 화면 정의를 기존 검토본에 적용")
    revise_cmd.add_argument("html", type=Path)
    for command in (generate_cmd, revise_cmd):
        command.add_argument("spec", type=Path)
        command.add_argument("--layout", choices=("auto", "sidebar", "top-tabs"), default="auto")
        command.add_argument("--role", choices=("auto", "none", "user", "admin", "both"), default="auto")
        command.add_argument("--require-node", action="store_true", help="Node.js 문법 검사 필수")
    validate_cmd = modes.add_parser("validate", help="HTML의 화면 정의·저장 상태와 JavaScript 문법 검사")
    validate_cmd.add_argument("html", type=Path)
    validate_cmd.add_argument("--require-node", action="store_true")
    for command in (extract_cmd, inspect_cmd, generate_cmd, revise_cmd):
        command.add_argument("--output", type=Path, required=True)
        command.add_argument("--force", action="store_true", help="지정한 출력 파일 덮어쓰기")
    return cli


def main():
    args = parser().parse_args()
    try:
        if hasattr(args, "output"):
            inputs = getattr(args, "inputs", []) + [getattr(args, key) for key in ("html", "spec") if hasattr(args, key)]
            require(all(path.resolve() != args.output.resolve() for path in inputs), "출력", "입력 파일과 다른 경로를 지정하세요.")
        if args.mode == "extract":
            write(args.output, json_output([extract(path) for path in args.inputs]), args.force)
            return 0
        if args.mode == "inspect":
            project, _, _ = parse_html(read(args.html))
            write(args.output, json_output(project), args.force)
            return 0
        if args.mode == "validate":
            project, _, checked = check_html(read(args.html), args.require_node)
            scope = "화면 정의·저장 상태·JavaScript 문법" if checked else "화면 정의·저장 상태 (Node.js 검사 생략)"
            print(f"검증 통과 [{scope}] {project['title']}")
            return 0

        project = apply_options(json.loads(read(args.spec)), args.layout, args.role)
        state = {}
        if args.mode == "revise":
            original, previous, _ = parse_html(read(args.html))
            require(original["id"] == project["id"], "수정", "기존 HTML과 프로젝트 ID가 다릅니다.")
            state = revise_state(project, previous)
        if args.role in ("user", "admin"):
            state["roleFilter"] = args.role
            state["role"] = args.role
        if args.role in ("both", "none"):
            state.pop("roleFilter", None)
        html = render_html(project, state)
        check_html(html, args.require_node)
        write(args.output, html, args.force)
        return 0
    except (ValueError, OSError, RecursionError) as error:
        print(f"오류: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
