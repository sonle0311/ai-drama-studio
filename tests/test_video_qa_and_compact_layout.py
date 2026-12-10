import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SUITE = Path(__file__).resolve().parents[1]
PROJECT_TOOL = SUITE / "skills/short-drama/scripts/project_tool.py"
VIDEO_QA_TOOL = SUITE / "skills/short-drama-review/scripts/video_qa_tool.py"
FFMPEG = shutil.which("ffmpeg")
FFPROBE = shutil.which("ffprobe")


def _run_py(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"}
    return subprocess.run(
        [sys.executable, "-B", str(script), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
        env=env,
    )


def _make_synthetic_clip(
    out_path: Path,
    *,
    width: int = 320,
    height: int = 180,
    duration: float = 5.0,
    with_audio: bool = True,
) -> None:
    assert FFMPEG is not None
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        FFMPEG,
        "-y",
        "-v",
        "error",
        "-f",
        "lavfi",
        "-i",
        f"testsrc2=size={width}x{height}:rate=24:duration={duration}",
    ]
    if with_audio:
        cmd.extend(
            [
                "-f",
                "lavfi",
                "-i",
                f"sine=frequency=440:duration={duration}",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-shortest",
                str(out_path),
            ]
        )
    else:
        cmd.extend(
            [
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-an",
                str(out_path),
            ]
        )
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg synthetic clip failed: {proc.stderr}")


class CompactLayoutAndVideoQATests(unittest.TestCase):
    def test_compact_init_and_scaffold_media_dirs_create_lean_layout(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "kenh-tinh-gon"
            init_res = _run_py(
                PROJECT_TOOL,
                "init",
                str(project),
                "--title",
                "Hồ Sơ Đêm",
                "--aspect-ratio",
                "16:9",
                "--compact",
            )
            self.assertEqual(init_res.returncode, 0, init_res.stderr)
            # Only the 4 core creator directories + .short-drama are created
            for expected in ("Quyết định sáng tác", "Phát triển dự án", "Tập phim", "Thẩm định", ".short-drama"):
                self.assertTrue((project / expected).is_dir(), f"Missing core dir: {expected}")
            for omitted in ("Đầu vào", "Hồ sơ thiết kế", "Bàn giao"):
                self.assertFalse((project / omitted).exists(), f"Unexpected extra dir in compact mode: {omitted}")

            lock_res = _run_py(
                PROJECT_TOOL,
                "lock-channel",
                str(project),
                "--genre",
                "Trinh thám tâm lý",
            )
            self.assertEqual(lock_res.returncode, 0, lock_res.stderr)
            bible_text = (project / "Quyết định sáng tác/HO-SO-KENH.md").read_text(encoding="utf-8")
            self.assertIn("Sơ đồ thư mục tinh gọn", bible_text)
            self.assertIn("QA-video-<EP>.md", bible_text)

            scaf_res = _run_py(
                PROJECT_TOOL,
                "scaffold-episode",
                str(project),
                "EP001",
                "--media-dirs",
            )
            self.assertEqual(scaf_res.returncode, 0, scaf_res.stderr)
            scaf_payload = json.loads(scaf_res.stdout)
            self.assertEqual(len(scaf_payload["created_media_dirs"]), 5)
            ep_media = project / "Tập phim/EP001/Kết quả sản xuất"
            for sub in ("Ảnh/the", "Ảnh/khung-hinh", "Video", "Âm thanh", "Phim hoàn chỉnh"):
                self.assertTrue((ep_media / sub).is_dir(), f"Missing media subdir: {sub}")

    @unittest.skipUnless(FFMPEG and FFPROBE, "ffmpeg/ffprobe required for video QA tests")
    def test_video_qa_extract_audit_and_verify_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "kenh-qa"
            self.assertEqual(
                _run_py(
                    PROJECT_TOOL, "init", str(project), "--title", "Mật Lệnh", "--aspect-ratio", "16:9", "--compact"
                ).returncode,
                0,
            )
            self.assertEqual(
                _run_py(PROJECT_TOOL, "lock-channel", str(project), "--genre", "Trinh thám").returncode,
                0,
            )
            self.assertEqual(
                _run_py(PROJECT_TOOL, "scaffold-episode", str(project), "EP001", "--media-dirs").returncode,
                0,
            )

            ep_dir = project / "Tập phim/EP001"
            (ep_dir / "Kịch bản.md").write_text(
                "\n".join(
                    [
                        "# EP001 · Căn phòng kín",
                        "",
                        "Nhân vật: Minh, Lan",
                        "",
                        "<!-- HỒI 1 -->",
                        "",
                        "## EP001-SC001 Nội · Phòng hồ sơ · Đêm mưa",
                        "",
                        "MINH (29), kính gọng mảnh, áo khoác gió xanh đậm, đặt tập hồ sơ lên bàn.",
                        "  Bên trong: cố giữ bình tĩnh nhưng sợ Lan nhận ra trang cuối bị xé.",
                        "  Bên ngoài: ngón tay ấn chặt mép bìa nhựa, mắt liếc nhanh sang cửa.",
                        "",
                        "Minh: Cô kiểm lại dấu niêm phong trước khi ký.",
                        "",
                    ]
                ),
                encoding="utf-8",
            )
            (ep_dir / "Phân cảnh.md").write_text(
                "\n".join(
                    [
                        "# EP001 Phân cảnh",
                        "",
                        "## SHOT-EP001-001 · Đặt hồ sơ lên bàn",
                        "- Nguồn: EP001-SC001",
                        "- Thời lượng: 4s",
                        "- Trong khung: Minh, tập hồ sơ, mặt bàn",
                        "- Âm thanh: Tiếng giấy sột soạt, thoại Minh",
                        "",
                        "## SHOT-EP001-002 · Phản ứng của Lan",
                        "- Nguồn: EP001-SC001",
                        "- Thời lượng: 4s",
                        "- Trong khung: Lan, khung cửa sổ mưa",
                        "- Âm thanh: Thoại Lan phản biện",
                        "",
                        "## SHOT-EP001-003 · Bóng người ngoài hành lang",
                        "- Nguồn: EP001-SC001",
                        "- Thời lượng: 3s",
                        "- Trong khung: Tay nắm cửa hành lang",
                        "- Âm thanh: CẠCH tiếng khóa",
                        "",
                    ]
                ),
                encoding="utf-8",
            )

            video_dir = ep_dir / "Kết quả sản xuất/Video"
            # Shot 1: valid 16:9 5.0s clip with audio (plenty of trim buffer)
            shot1 = video_dir / "SHOT-EP001-001.mp4"
            _make_synthetic_clip(shot1, width=320, height=180, duration=5.0, with_audio=True)
            # Shot 2: wrong aspect ratio (9:16), too short (2.0s < 4.0s), missing audio
            shot2 = video_dir / "SHOT-EP001-002.mp4"
            _make_synthetic_clip(shot2, width=180, height=320, duration=2.0, with_audio=False)
            # Shot 3: intentionally missing

            # 1) Standalone extract-frames check
            ext_out = Path(tmp) / "extracted"
            ext_res = _run_py(
                VIDEO_QA_TOOL,
                "extract-frames",
                str(shot1),
                "--out-dir",
                str(ext_out),
                "--tile-width",
                "240",
            )
            self.assertEqual(ext_res.returncode, 0, ext_res.stderr)
            ext_data = json.loads(ext_res.stdout)
            self.assertEqual(ext_data["count"], 1)
            self.assertTrue(Path(ext_data["clips"][0]["contact_sheet"]).is_file())
            self.assertEqual(ext_data["clips"][0]["aspect_ratio"], "16:9")

            # 2) Episode audit + contact sheets + QA report generation
            audit_res = _run_py(
                VIDEO_QA_TOOL,
                "audit",
                str(project),
                "--episode",
                "EP001",
                "--extract-frames",
                "--write-report",
                "--tile-width",
                "240",
            )
            # Returns 1 because shot 2 has aspect mismatch blocker and shot 3 is missing
            self.assertEqual(audit_res.returncode, 1)
            audit_data = json.loads(audit_res.stdout)
            self.assertFalse(audit_data["technical_pass"])
            self.assertEqual(audit_data["shot_count"], 3)
            self.assertEqual(audit_data["matched_clips"], 2)

            codes_by_shot = {
                s["shot_id"]: {f["code"] for f in s["findings"]} for s in audit_data["shots"]
            }
            self.assertEqual(codes_by_shot["SHOT-EP001-001"], set())
            self.assertIn("ASPECT_RATIO_MISMATCH", codes_by_shot["SHOT-EP001-002"])
            self.assertIn("DURATION_DRIFT", codes_by_shot["SHOT-EP001-002"])
            self.assertIn("AUDIO_MISSING", codes_by_shot["SHOT-EP001-002"])
            self.assertIn("MISSING_CLIP", codes_by_shot["SHOT-EP001-003"])

            report_path = project / "Thẩm định/QA-video-EP001.md"
            self.assertTrue(report_path.is_file())
            self.assertTrue((project / "Thẩm định/frames/EP001/SHOT-EP001-001.contact.jpg").is_file())
            report_text = report_path.read_text(encoding="utf-8")
            self.assertIn("Bên trong:", report_text)
            self.assertIn("V1 Hành động kịch bản", report_text)
            self.assertIn("V7 Đệm cắt dựng mượt", report_text)

            # 3) verify-gate fails while shots are PENDING
            gate_pending = _run_py(VIDEO_QA_TOOL, "verify-gate", str(report_path))
            self.assertEqual(gate_pending.returncode, 1)
            gate_pending_data = json.loads(gate_pending.stdout)
            self.assertFalse(gate_pending_data["gate_passed"])
            self.assertEqual(gate_pending_data["counts"]["PENDING"], 3)

            # 4) Fix shot 2 & shot 3 clips, re-run audit (technical_pass becomes True)
            _make_synthetic_clip(shot2, width=320, height=180, duration=5.0, with_audio=True)
            _make_synthetic_clip(
                video_dir / "SHOT-EP001-003.mp4", width=320, height=180, duration=4.0, with_audio=True
            )
            audit_fixed = _run_py(
                VIDEO_QA_TOOL,
                "audit",
                str(project),
                "--episode",
                "EP001",
                "--extract-frames",
                "--write-report",
                "--tile-width",
                "240",
            )
            self.assertEqual(audit_fixed.returncode, 0, audit_fixed.stderr)
            self.assertTrue(json.loads(audit_fixed.stdout)["technical_pass"])

            # Mark Shot 1 PASS, Shot 2 TRIM_PASS, Shot 3 REGEN_PROMPT -> gate still blocked
            updated = report_path.read_text(encoding="utf-8")
            updated = updated.replace("- Kết luận: PENDING", "- Kết luận: PASS", 1)
            updated = updated.replace("- Kết luận: PENDING", "- Kết luận: TRIM_PASS", 1)
            updated = updated.replace("- Kết luận: PENDING", "- Kết luận: REGEN_PROMPT", 1)
            report_path.write_text(updated, encoding="utf-8")

            gate_regen = _run_py(VIDEO_QA_TOOL, "verify-gate", str(report_path))
            self.assertEqual(gate_regen.returncode, 1)
            self.assertEqual(json.loads(gate_regen.stdout)["counts"]["REGEN_PROMPT"], 1)

            # Re-running audit preserves PASS / TRIM_PASS verdicts on clean shots
            self.assertEqual(
                _run_py(VIDEO_QA_TOOL, "audit", str(project), "--episode", "EP001", "--write-report").returncode,
                0,
            )
            preserved = report_path.read_text(encoding="utf-8")
            self.assertIn("- Kết luận: PASS", preserved)
            self.assertIn("- Kết luận: TRIM_PASS", preserved)

            # Finalize Shot 3 to WAIVED -> verify-gate PASSES!
            final_text = preserved.replace("- Kết luận: REGEN_PROMPT", "- Kết luận: WAIVED", 1)
            report_path.write_text(final_text, encoding="utf-8")
            gate_ok = _run_py(VIDEO_QA_TOOL, "verify-gate", str(report_path))
            self.assertEqual(gate_ok.returncode, 0, gate_ok.stderr)
            ok_data = json.loads(gate_ok.stdout)
            self.assertTrue(ok_data["gate_passed"])
            self.assertTrue(ok_data["ready_for_edit"])
            self.assertEqual(ok_data["counts"]["PASS"], 1)
            self.assertEqual(ok_data["counts"]["TRIM_PASS"], 1)
            self.assertEqual(ok_data["counts"]["WAIVED"], 1)


if __name__ == "__main__":
    unittest.main()
