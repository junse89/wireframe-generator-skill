"""Validate embedded specifications, saved state and JavaScript syntax."""
import shutil
import subprocess

from spec import require
from storage import parse_html


def check_html(html, require_node=False):
    project, state, runtime = parse_html(html)
    node = shutil.which("node")
    if not node:
        require(not require_node, "검증", "Node.js가 필요합니다.")
        return project, state, False
    result = subprocess.run([node, "--check", "-"], input=runtime, encoding="utf-8", capture_output=True)
    require(result.returncode == 0, "JavaScript", result.stderr.strip())
    return project, state, True
