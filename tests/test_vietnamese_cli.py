import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SUITE = Path(__file__).resolve().parents[1]


class VietnameseCommandLineTests(unittest.TestCase):
    def run_cli(self, script, *args):
        return subprocess.run(
            [sys.executable, "-B", str(SUITE / "skills" / script), *map(str, args)],
            capture_output=True, encoding="utf-8", timeout=20,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        )

    def test_new_project_checks_title_numeric_arguments_and_safe_destination(self):
        core = "short-drama/scripts/project_tool.py"
        with tempfile.TemporaryDirectory() as d:
            project = Path(d) / "Dự án mới"
            missing = self.run_cli(core, "init", project)
            self.assertEqual(missing.returncode, 2)
            self.assertIn("thiếu tham số bắt buộc: --title", missing.stderr)
            self.assertFalse(project.exists())
            bad_number = self.run_cli(core, "init", project, "--title", "Thử", "--episode-count", "x")
            self.assertEqual(bad_number.returncode, 2)
            self.assertIn("cần số nguyên", bad_number.stderr)
            self.assertFalse(project.exists())
            created = self.run_cli(core, "init", project, "--title", "Khung cửa", "--episode-count", "1")
            self.assertEqual(created.returncode, 0, created.stderr)
            self.assertEqual(json.loads(created.stdout)["project"]["title"], "Khung cửa")
            duplicate = self.run_cli(core, "init", project, "--title", "Tên khác")
            self.assertEqual(duplicate.returncode, 2)
            self.assertIn("Dự án đã tồn tại", duplicate.stderr)
            self.assertEqual(json.loads((project / "short-drama.json").read_text(encoding="utf-8"))["title"], "Khung cửa")

    def test_missing_script_and_workspace_return_localized_paths_without_creating_files(self):
        with tempfile.TemporaryDirectory() as d:
            missing = Path(d) / "Chưa có"
            writer = self.run_cli("short-drama-write/scripts/duration_estimate.py", missing)
            self.assertNotEqual(writer.returncode, 0)
            self.assertIn("Không tìm thấy kịch bản", writer.stderr)
            self.assertIn("Chưa có", writer.stderr)
            ui = self.run_cli("short-drama/scripts/dashboard_server.py", "--workspace", missing)
            self.assertEqual(ui.returncode, 2)
            self.assertIn("Không tìm thấy thư mục làm việc", ui.stderr)
            self.assertFalse(missing.exists())
