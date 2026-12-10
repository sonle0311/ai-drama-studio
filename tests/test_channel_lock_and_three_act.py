import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SUITE = Path(__file__).resolve().parents[1]
PROJECT_TOOL = SUITE / "skills/short-drama/scripts/project_tool.py"
DURATION_TOOL = SUITE / "skills/short-drama-write/scripts/duration_estimate.py"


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


def _build_three_act_script(
    *,
    act1_repeats: int = 8,
    act2_repeats: int = 18,
    act3_repeats: int = 10,
    vo_ratio_heavy: bool = False,
    include_markers: bool = True,
) -> str:
    lines = [
        "# EP001 · Mật lệnh nửa đêm",
        "",
        "Nhân vật: Minh, Lan",
        "",
    ]

    def add_scene(scene_num: int, repeats: int) -> None:
        lines.append(f"## EP001-SC{scene_num:03d} Nội · Phòng trực tòa soạn · Đêm mưa")
        lines.append("")
        lines.append(
            "Ánh đèn bàn hắt lên tập hồ sơ niêm phong, Minh đặt chiếc băng ghi âm xuống giữa bàn đối diện Lan."
        )
        lines.append("")
        for idx in range(repeats):
            if vo_ratio_heavy:
                lines.append(
                    f"[VO] Minh: Đây là lời giải thích dài dòng thứ {idx + 1} kể lại toàn bộ quá khứ mà nhân vật đáng lẽ phải diễn trực tiếp trên hình."
                )
            else:
                speaker = "Minh" if idx % 2 == 0 else "Lan"
                lines.append(
                    f"{speaker}: Cô biết rõ con dấu trên biên bản này bị làm giả từ đêm thứ tư nhưng vẫn cố tình giấu bản gốc trong két sắt tầng hai đúng không."
                )
            lines.append("")
            lines.append(
                "Cửa phòng khẽ rung, bóng một người đứng lặng ngoài hành lang mờ sương rồi rút tay khỏi tay nắm cửa."
            )
            lines.append("")

    if include_markers:
        lines.append("<!-- HỒI 1 -->")
        lines.append("")
    add_scene(1, act1_repeats)

    if include_markers:
        lines.append("<!-- HỒI 2 -->")
        lines.append("")
    add_scene(2, act2_repeats)

    if include_markers:
        lines.append("<!-- HỒI 3 -->")
        lines.append("")
    add_scene(3, act3_repeats)
    lines.append("<!-- [GỢI Ý CHỈNH] Thay chiếc băng ghi âm bằng vật kỷ niệm riêng của kênh -->")
    lines.append("<!-- [GỢI Ý CHỈNH] Giữ nhịp im lặng hai giây trước câu chốt cuối tập -->")
    lines.append("")
    return "\n".join(lines)


class ChannelLockAndThreeActTests(unittest.TestCase):
    def test_first_run_onboarding_requires_channel_lock_and_enforces_rules(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "kenh-moi"
            init_res = _run_py(PROJECT_TOOL, "init", str(project), "--title", "Kênh Thử Nghiệm")
            self.assertEqual(init_res.returncode, 0, init_res.stderr)

            status_before = json.loads(_run_py(PROJECT_TOOL, "status", str(project)).stdout)
            self.assertFalse(status_before["channel_profile"]["locked"])
            self.assertTrue(status_before["channel_profile"]["onboarding_required"])

            # Empty genre must be rejected
            empty_genre = _run_py(PROJECT_TOOL, "lock-channel", str(project), "--genre", "   ")
            self.assertNotEqual(empty_genre.returncode, 0)

            # Out-of-band duration must be rejected (< 600s or > 1800s)
            too_short = _run_py(
                PROJECT_TOOL, "lock-channel", str(project), "--genre", "Trinh thám", "--min-seconds", "300"
            )
            self.assertNotEqual(too_short.returncode, 0)
            too_long = _run_py(
                PROJECT_TOOL, "lock-channel", str(project), "--genre", "Trinh thám", "--max-seconds", "2400"
            )
            self.assertNotEqual(too_long.returncode, 0)

            # Valid channel lock
            locked = _run_py(
                PROJECT_TOOL,
                "lock-channel",
                str(project),
                "--genre",
                "Trinh thám tâm lý đô thị",
                "--channel-name",
                "Hồ Sơ Đêm",
                "--visual-style",
                "Hoạt hình 3D điện ảnh neo-noir",
                "--dialogue-mode",
                "direct_film",
                "--min-seconds",
                "600",
                "--max-seconds",
                "1800",
            )
            self.assertEqual(locked.returncode, 0, locked.stderr)
            payload = json.loads(locked.stdout)
            profile = payload["channel_profile"]
            self.assertTrue(profile["locked"])
            self.assertEqual(profile["genre"], "Trinh thám tâm lý đô thị")
            self.assertEqual(profile["channel_name"], "Hồ Sơ Đêm")
            self.assertEqual(profile["dialogue_mode"], "direct_film")
            self.assertAlmostEqual(profile["vo_share_max"], 0.15)
            self.assertTrue(profile["media_policy"]["video_zero_credit_only"])
            self.assertEqual(profile["media_policy"]["video_model"], "veo-3.1-lite-lower-priority")
            self.assertTrue((project / "Quyết định sáng tác/HO-SO-KENH.md").is_file())

            status_after = json.loads(_run_py(PROJECT_TOOL, "status", str(project)).stdout)
            self.assertTrue(status_after["channel_profile"]["locked"])
            self.assertFalse(status_after["channel_profile"]["onboarding_required"])
            self.assertEqual(status_after["format"]["aspect_ratio"], "16:9")

            # Silent re-lock without --force-unlock must fail
            relock = _run_py(PROJECT_TOOL, "lock-channel", str(project), "--genre", "Cổ trang")
            self.assertNotEqual(relock.returncode, 0)

            # Re-lock with --force-unlock succeeds
            forced = _run_py(
                PROJECT_TOOL, "lock-channel", str(project), "--genre", "Kinh dị dân gian", "--force-unlock"
            )
            self.assertEqual(forced.returncode, 0, forced.stderr)
            self.assertEqual(json.loads(forced.stdout)["channel_profile"]["genre"], "Kinh dị dân gian")

            # configure --target-seconds enforces 600–1800s band on locked channel
            bad_short = _run_py(PROJECT_TOOL, "configure", str(project), "--target-seconds", "300")
            self.assertNotEqual(bad_short.returncode, 0)
            bad_long = _run_py(PROJECT_TOOL, "configure", str(project), "--target-seconds", "2400")
            self.assertNotEqual(bad_long.returncode, 0)

            ok_12m = _run_py(PROJECT_TOOL, "configure", str(project), "--target-seconds", "720")
            self.assertEqual(ok_12m.returncode, 0, ok_12m.stderr)
            ok_25m = _run_py(PROJECT_TOOL, "configure", str(project), "--target-seconds", "1500")
            self.assertEqual(ok_25m.returncode, 0, ok_25m.stderr)

    def test_three_act_qc_validates_acts_duration_band_and_direct_dialogue(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "kenh-phim"
            self.assertEqual(
                _run_py(PROJECT_TOOL, "init", str(project), "--title", "Mật Lệnh").returncode, 0
            )
            self.assertEqual(
                _run_py(
                    PROJECT_TOOL,
                    "lock-channel",
                    str(project),
                    "--genre",
                    "Trinh thám tâm lý",
                    "--dialogue-mode",
                    "direct_film",
                ).returncode,
                0,
            )
            self.assertEqual(
                _run_py(PROJECT_TOOL, "configure", str(project), "--target-seconds", "720").returncode,
                0,
            )

            # 1) Passing ~12-minute 3-act direct-dialogue screenplay
            script_ok = project / "ep1_ok.md"
            script_ok.write_text(
                _build_three_act_script(act1_repeats=11, act2_repeats=24, act3_repeats=12),
                encoding="utf-8",
            )
            run_ok = _run_py(
                DURATION_TOOL,
                "--script",
                str(script_ok),
                "--project",
                str(project / "short-drama.json"),
                "--three-act-qc",
            )
            self.assertEqual(run_ok.returncode, 0, run_ok.stderr)
            report = json.loads(run_ok.stdout)
            qc = report["three_act_qc"]
            self.assertTrue(qc["has_three_act_markers"])
            self.assertTrue(qc["channel_locked"])
            self.assertEqual(qc["gates"]["S2_act2_longest"], "PASS")
            self.assertEqual(qc["gates"]["C1_channel_duration_band"], "PASS")
            self.assertEqual(qc["gates"]["C3_dialogue_mode"], "PASS")
            self.assertEqual(qc["speech_profile"]["vo_words"], 0)
            self.assertEqual(qc["speech_profile"]["direct_dialogue_share_pct"], 100.0)
            self.assertEqual(qc["personalization_hints_count"], 2)

            # 2) Heavy VO fails C3_dialogue_mode under direct_film
            script_vo = project / "ep1_vo.md"
            script_vo.write_text(
                _build_three_act_script(
                    act1_repeats=11, act2_repeats=24, act3_repeats=12, vo_ratio_heavy=True
                ),
                encoding="utf-8",
            )
            run_vo = _run_py(
                DURATION_TOOL,
                "--script",
                str(script_vo),
                "--project",
                str(project / "short-drama.json"),
                "--three-act-qc",
            )
            self.assertEqual(run_vo.returncode, 0, run_vo.stderr)
            qc_vo = json.loads(run_vo.stdout)["three_act_qc"]
            self.assertTrue(qc_vo["gates"]["C3_dialogue_mode"].startswith("FAIL"))
            self.assertGreater(qc_vo["speech_profile"]["vo_words"], 0)

            # 3) Act 1 longer than Act 2 fails S2, and too-short script fails C1_channel_duration_band
            script_bad = project / "ep1_bad.md"
            script_bad.write_text(
                _build_three_act_script(act1_repeats=6, act2_repeats=2, act3_repeats=2),
                encoding="utf-8",
            )
            run_bad = _run_py(
                DURATION_TOOL,
                "--script",
                str(script_bad),
                "--project",
                str(project / "short-drama.json"),
                "--three-act-qc",
            )
            self.assertEqual(run_bad.returncode, 0, run_bad.stderr)
            qc_bad = json.loads(run_bad.stdout)["three_act_qc"]
            self.assertEqual(qc_bad["gates"]["S2_act2_longest"], "FAIL")
            self.assertTrue(qc_bad["gates"]["C1_channel_duration_band"].startswith("FAIL"))


if __name__ == "__main__":
    unittest.main()
