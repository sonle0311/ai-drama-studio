import json
import math
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path


SUITE = Path(__file__).resolve().parents[1]
VOICE_LOCK_SCRIPT = SUITE / "skills/short-drama-edit/scripts/voice_lock_tool.py"
DURATION_SCRIPT = SUITE / "skills/short-drama-write/scripts/duration_estimate.py"
VIDEO_QA_SCRIPT = SUITE / "skills/short-drama-review/scripts/video_qa_tool.py"


def _write_tone_wav(path: Path, duration_s: float = 1.2, sample_rate: int = 24000) -> None:
    frames = int(duration_s * sample_rate)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        data = bytearray()
        for i in range(frames):
            val = int(12000 * math.sin(2.0 * math.pi * 440.0 * i / sample_rate))
            data.extend(struct.pack("<h", val))
        wav.writeframes(bytes(data))


class VoiceLockToolTests(unittest.TestCase):
    def run_cli(self, script: Path, *args: object) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-B", str(script), *map(str, args)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
        )

    def test_check_env_reports_missing_seed_vc_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing_dir = Path(tmp) / "no-seed-vc"
            proc = self.run_cli(VOICE_LOCK_SCRIPT, "check-env", "--seed-vc-dir", missing_dir)
            self.assertEqual(proc.returncode, 1)
            payload = json.loads(proc.stdout)
            self.assertFalse(payload["ready"])
            self.assertTrue(any("seed-vc" in item for item in payload["missing"]))

    def test_extract_master_and_lock_dry_run(self) -> None:
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            self.skipTest("ffmpeg/ffprobe unavailable")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src_wav = root / "shot_003.wav"
            master_wav = root / "khai_master.wav"
            out_wav = root / "shot_006_locked.wav"
            _write_tone_wav(src_wav, duration_s=1.5)

            ext = self.run_cli(
                VOICE_LOCK_SCRIPT,
                "extract-master",
                "--clip",
                src_wav,
                "--start",
                "0.2",
                "--end",
                "1.1",
                "--character",
                "Khải",
                "--output",
                master_wav,
            )
            self.assertEqual(ext.returncode, 0, ext.stderr)
            ext_data = json.loads(ext.stdout)
            self.assertTrue(master_wav.is_file())
            self.assertEqual(ext_data["character"], "Khải")
            self.assertAlmostEqual(ext_data["duration_seconds"], 0.9, delta=0.05)

            dry = self.run_cli(
                VOICE_LOCK_SCRIPT,
                "lock",
                "--source",
                src_wav,
                "--master",
                master_wav,
                "--output",
                out_wav,
                "--start",
                "0.1",
                "--end",
                "1.2",
                "--onset-gate",
                "0.35",
                "--dry-run",
            )
            self.assertEqual(dry.returncode, 0, dry.stderr)
            plan = json.loads(dry.stdout)
            self.assertTrue(plan["dry_run"])
            self.assertTrue(plan["lip_sync_preserved"])
            self.assertEqual(plan["onset_gate_seconds"], 0.35)
            self.assertFalse(out_wav.exists())

    def test_lock_rejects_missing_master_and_invalid_steps(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src_wav = root / "src.wav"
            _write_tone_wav(src_wav, duration_s=0.5)
            missing_master = root / "missing.wav"
            out_wav = root / "out.wav"

            bad_master = self.run_cli(
                VOICE_LOCK_SCRIPT,
                "lock",
                "--source",
                src_wav,
                "--master",
                missing_master,
                "--output",
                out_wav,
                "--dry-run",
            )
            self.assertEqual(bad_master.returncode, 2)
            self.assertIn("Master Voice", bad_master.stderr)

            bad_steps = self.run_cli(
                VOICE_LOCK_SCRIPT,
                "lock",
                "--source",
                src_wav,
                "--master",
                src_wav,
                "--output",
                out_wav,
                "--diffusion-steps",
                "200",
                "--dry-run",
            )
            self.assertEqual(bad_steps.returncode, 2)

    def test_duration_estimate_preserves_cast_header_in_three_act_split(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "Kịch bản.md"
            script.write_text(
                "# EP001 · Thử nghiệm\n\n"
                "Nhân vật: Minh, Khải\n\n"
                "<!-- HỒI 1 -->\n"
                "## EP001-SC001 Nội · Lớp học · Trưa\n\n"
                "Khải: Tiền quỹ đâu mất rồi?\n\n"
                "<!-- HỒI 2 -->\n"
                "## EP001-SC002 Nội · Lớp học · Chiều\n\n"
                "Minh: Cậu kiểm tra kỹ lại ngăn bàn đi, đừng vội đổ lỗi cho người khác như thế.\n\n"
                "Khải: Tớ đã tìm khắp cả lớp rồi mà không thấy đâu hết.\n\n"
                "<!-- HỒI 3 -->\n"
                "## EP001-SC003 Nội · Sân ga · Tối\n\n"
                "Minh: Mọi chuyện đã rõ ràng rồi.\n",
                encoding="utf-8",
            )
            proc = self.run_cli(DURATION_SCRIPT, script, "--three-act-qc")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            report = json.loads(proc.stdout)
            self.assertGreater(report["three_act_qc"]["acts"]["hoi_2"]["seconds"], 0)
            self.assertEqual(report["three_act_qc"]["gates"]["S2_act2_longest"], "PASS")

    def test_video_qa_extracts_em_dash_inline_acting_cues(self) -> None:
        sys.path.insert(0, str(VIDEO_QA_SCRIPT.parent))
        import video_qa_tool  # type: ignore

        with tempfile.TemporaryDirectory() as tmp:
            sp = Path(tmp) / "Kịch bản.md"
            sp.write_text(
                "## EP001-SC001 Nội · Lớp học · Trưa\n\n"
                "Khải đẩy kính. (Bên trong — tin chắc mình nắm thóp; "
                "Bên ngoài — ngón trỏ đẩy kính, hàm siết chặt.)\n",
                encoding="utf-8",
            )
            scenes = video_qa_tool._parse_scenes(sp)
            cues = scenes["EP001-SC001"]["acting_cues"]
            self.assertIn("Bên trong —", cues)
            self.assertIn("Bên ngoài —", cues)


if __name__ == "__main__":
    unittest.main()
