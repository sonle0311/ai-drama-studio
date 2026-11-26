"""Đi xuyên từ tập mẫu tiếng Việt tới phim có tiếng và gói bàn giao."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.media_require import has_ffmpeg

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "skills/short-drama/scripts"
EDIT = ROOT / "skills/short-drama-edit/scripts"
SAMPLE = ROOT / "examples/chuyen-pha-cuoi"


@unittest.skipUnless(has_ffmpeg(), "Cần FFmpeg và FFprobe để chạy bài dựng phim.")
class VietnameseDeliveryTests(unittest.TestCase):
    def run_cli(self, *args):
        res = subprocess.run(
            [str(arg) for arg in args], capture_output=True, text=True,
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), timeout=90,
        )
        self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
        return res.stdout

    def test_import_render_and_verified_export(self):
        with tempfile.TemporaryDirectory() as scratch:
            area = Path(scratch)
            project = area / "Phim thử"
            self.run_cli(sys.executable, CORE / "project_tool.py", "init", project,
                         "--title", "Chuyến phà cuối", "--language", "vi-VN")
            episode = project / "Tập phim" / "EP001"
            shutil.copytree(SAMPLE / "Tập phim/EP001", episode, dirs_exist_ok=True)
            self.run_cli(sys.executable, CORE / "creator_markdown_check.py", episode,
                         "--project-root", project)
            self.run_cli(sys.executable, EDIT / "edit_tool.py", "check", episode,
                         "--project-root", project, "--plan-only")
            clip = episode / "Kết quả sản xuất/Video/tam-ve.mp4"
            clip.parent.mkdir(parents=True)
            self.run_cli("ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=navy:s=180x320:r=24:d=6",
                         "-f", "lavfi", "-i", "sine=frequency=220:duration=6", "-shortest",
                         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", clip)
            edit_file = episode / "Danh sách dựng.md"
            for kind, label, hz in (("giong-doc", "Lời đọc", 660), ("nhac", "Nhạc nền", 440)):
                audio = area / (label + ".wav")
                self.run_cli("ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                             f"sine=frequency={hz}:duration=1", audio)
                result = self.run_cli(sys.executable, EDIT / "import_audio.py", project, "EP001", kind, audio)
                line = result.strip().splitlines()[-1]
                with edit_file.open("a", encoding="utf-8") as handle:
                    handle.write(line + "\n")
            for cmd in ("check", "render", "verify"):
                switches = ["--no-subtitles"] if cmd == "render" else []
                self.run_cli(sys.executable, EDIT / "edit_tool.py", cmd, episode, "--project-root", project, *switches)
            output = next((episode / "Kết quả sản xuất/Phim hoàn chỉnh").glob("*.mp4"))
            streams = json.loads(self.run_cli("ffprobe", "-v", "error", "-show_entries",
                                              "stream=codec_type", "-of", "json", output))["streams"]
            self.assertEqual({s["codec_type"] for s in streams}, {"video", "audio"})
            export = area / "Bàn giao"
            self.run_cli(sys.executable, CORE / "project_tool.py", "export", project, "--out", export, "--manifest")
            self.run_cli(sys.executable, CORE / "project_tool.py", "verify", export)
            self.assertTrue(any(export.rglob("Lời đọc.wav")))
            self.assertTrue(any(export.rglob("Nhạc nền.wav")))
            self.assertTrue(any(export.rglob(output.name)))
