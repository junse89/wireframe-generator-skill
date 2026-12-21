from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from extractors import extract
from spec import SpecError, apply_options, validate_spec
from storage import parse_html, render_html, revise_state


def example():
    return json.loads((ROOT / "examples/equipment.spec.json").read_text(encoding="utf-8"))


class WorkflowTests(unittest.TestCase):
    def test_multiple_inputs_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "sources.json"
            command = [
                sys.executable, str(ROOT / "scripts/main.py"), "extract",
                str(ROOT / "examples/equipment-requirements.md"),
                str(ROOT / "examples/equipment-decisions.txt"), "--output", str(output)
            ]
            subprocess.run(command, check=True, capture_output=True)
            sources = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(len(sources), 2)
            self.assertTrue(all(source["sections"] for source in sources))
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)

    def test_missing_file_reports_failure(self):
        self.assertIn("읽기 실패", extract(Path("missing.txt"))["notes"][0])

    def test_rejects_unknown_description_target_and_invalid_role(self):
        project = example()
        project["screens"][0]["description"][0]["target"] = "missing"
        with self.assertRaises(SpecError):
            validate_spec(project)
        with self.assertRaises(SpecError):
            apply_options(example(), "auto", "none")

    def test_role_free_project_and_literal_script_end(self):
        project = {"version": 1, "id": "reports", "title": "지출 </script> & <내역>", "screens": [
            {"id": "home", "title": "지출", "blocks": [{"id": "total", "type": "text", "text": "연간 지출"}]}
        ]}
        state = {"comments": {"home:default::main": "\n검토 </script> & 🙂"}}
        self.assertEqual(parse_html(render_html(project, state))[:2], (project, state))
        self.assertEqual(apply_options(project, "top-tabs", "none")["layout"], "top-tabs")

    def test_additional_role_labels_and_saved_comments(self):
        project = example()
        project["roles"].append("vendor")
        project["roleLabels"] = {"vendor": "업체 화면"}
        project["screens"].append({"id": "vendors", "title": "업체 목록", "roles": ["vendor"], "blocks": []})
        state = {"roleFilter": "vendor", "comments": {"vendors:vendor::main": "업체 검토"}}

        self.assertEqual(apply_options(project, "auto", "vendor"), project)
        self.assertEqual(apply_options(project, "auto", "all"), project)
        self.assertEqual(parse_html(render_html(project, state))[:2], (project, state))
        self.assertEqual(revise_state(project, state)["comments"], state["comments"])

        del project["roleLabels"]["vendor"]
        with self.assertRaisesRegex(SpecError, "project.roleLabels"):
            validate_spec(project)

    def test_revision_preserves_compatible_state(self):
        project = example()
        changed = deepcopy(project)
        changed["title"] = "장비 대여 개편"
        changed["screens"].pop()
        old = {
            "comments": {"inventory:user::main": "한글 검토", "history:admin::main": "이전 이력"},
            "tables": {"inventory:stock": [{"name": "마이크", "obsolete": "이전 값"}]},
            "forms": {"inventory:request-form": {"purpose": "교육", "item": "삭제한 옵션"}}
        }
        state = revise_state(changed, old)
        self.assertEqual(state["comments"], {"inventory:user::main": "한글 검토"})
        self.assertEqual(state["tables"], {"inventory:stock": [{"name": "마이크"}]})
        self.assertEqual(state["forms"], {"inventory:request-form": {"purpose": "교육"}})


if __name__ == "__main__":
    unittest.main()
