from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from analyzers import analyze
from screens import prepare_screens
from spec import SpecError, validate_spec
from storage import parse_html, render_html


def example():
    return json.loads((ROOT / "examples/requests.spec.json").read_text(encoding="utf-8"))


class SampleTests(unittest.TestCase):
    def test_sample_rows_are_repeatable_and_separate_from_source(self):
        project = example()
        before = deepcopy(project)
        validate_spec(project)
        rows = prepare_screens(project)["requests:request-list"]["sampleRows"]
        self.assertEqual(len(rows), 8)
        self.assertEqual(rows[0], {"code": "DEMO-001", "subject": "회의실 예약",
                                   "owner": "김가람", "date": "2025-03-03", "status": "접수",
                                   "body": "담당자 확인 요청"})
        self.assertEqual(prepare_screens(project)["requests:request-list"]["sampleRows"], rows)
        self.assertEqual(project, before)
        self.assertEqual(parse_html(render_html(project, {}))[0], before)

    def test_keep_given_rows_and_explicit_empty_state(self):
        for options in ({"sampleData": False}, {"sampleCount": 0}, {"rows": [{"subject": "지정 예시"}]}):
            with self.subTest(options=options):
                project = example()
                project["screens"][0]["blocks"][1].update(options)
                self.assertNotIn("sampleRows", prepare_screens(project)["requests:request-list"])

    def test_validate_filters_and_target_roles(self):
        project = example()
        project["screens"][0]["blocks"][1]["filterColumns"] = ["missing"]
        with self.assertRaisesRegex(SpecError, "필터"):
            validate_spec(project)
        project = example()
        project["screens"][0]["modals"][0]["roles"] = ["admin"]
        with self.assertRaisesRegex(SpecError, "역할 범위"):
            validate_spec(project)
        project = example()
        form = project["screens"][0]["modals"][0]["blocks"][0]
        form["submitTo"]["mapping"]["missing"] = "subject"
        with self.assertRaisesRegex(SpecError, "연결할 열"):
            validate_spec(project)

    def test_evidence_keeps_distinct_source_locations(self):
        source = {"file": "개편.md", "notes": [], "sections": [
            {"location": "본문", "text": "# 개편 계획\n관리자 메뉴는 승인 화면입니다.\n명단은 유지보수 범위입니다."}
        ]}
        report = analyze([source])
        self.assertEqual(report["titles"][0]["text"], "# 개편 계획")
        self.assertEqual(report["roles"][0]["file"], source["file"])
        self.assertEqual(report["menus"][0]["location"], "본문")
        self.assertIn("유지보수", report["scope"][0]["text"])
