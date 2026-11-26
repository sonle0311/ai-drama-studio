from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType


ROOT = Path(__file__).resolve().parents[1]
CHECK_SCRIPT = ROOT / "skills/short-drama/scripts/creator_markdown_check.py"
VIEWS_SCRIPT = ROOT / "skills/short-drama/scripts/creator_views.py"


def _load_module(name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


check = _load_module("test_core_creator_markdown_check", CHECK_SCRIPT)
views = _load_module("test_core_creator_views", VIEWS_SCRIPT)


def _minimal_episode_texts(
    *,
    motion_duration: str = "6s",
    motion_prompt: str,
    shot_duration: str | None = None,
    shot_framing: str = "Cận cảnh，平视",
) -> dict[str, str]:
    board_duration = shot_duration or motion_duration
    return {
        "Kịch bản.md": (
            "# EP001 · 测试集\n\n"
            "## EP001-SC001 Nội · 茶室 · 白天\n\n"
            "林岚推门进来。\n\n"
            "林岚：先坐下说。\n"
        ),
        "Thiết kế hình ảnh.md": (
            "# EP001 Thiết kế hình ảnh\n\n"
            "- Hình thức sản xuất：Quay người thật\n\n"
            "## Nhân vật · 林岚\n"
            "- Đặc điểm ngoại hình：黑长发、米色风衣。\n"
            "- Chất giọng nhân vật：清亮平稳女声。\n"
            "- Tên dùng trong prompt：林岚, Lin Lan\n\n"
            "## Bối cảnh · 茶室\n"
            "- Không gian特征：木桌与落地窗。\n"
        ),
        "Prompt ảnh.md": (
            "# EP001 Prompt ảnh\n\n"
            "## IMG-LINLAN-SHEET · 林岚Vai diễn板\n"
            "- Vai trò：Vai diễnThiết kế\n"
            "- Tham chiếu：Không có tham chiếu ngoài\n\n"
            "### Prompt có thể sao chép\n"
            "> 林岚站在茶室木桌旁，米色风衣，自然光。\n"
        ),
        "Phân cảnh.md": (
            "# EP001 Phân cảnh\n\n"
            "## SHOT-EP001-001 · 茶室开场\n"
            "- Nguồn：EP001-SC001\n"
            f"- Thời lượng：{board_duration}\n"
            "- Mục đích：交代谈话开场。\n"
            f"- Cỡ cảnh/Vị trí máy：{shot_framing}\n"
            "- Chuyển động máy：Cố định。\n"
            "- Điểm đầu：林岚推门进屋。\n"
            "- Hành động：林岚落座开口。\n"
            "- Điểm cuối：林岚直视对面。\n"
            "- Mục prompt ảnh：IMG-LINLAN-SHEET《林岚Vai diễn板》（Chi phối：Ngoại hình与风衣）\n"
            "- Ảnh tham chiếu đầu vào：Không（Văn bản thành video）\n"
            "- Thiết kế xuất hiện：《Thiết kế hình ảnh.md》·Nhân vật「林岚」（Chi phối：Ngoại hình）；Bối cảnh「茶室」（Chi phối：木桌与窗光）\n"
            "- Âm thanh：林岚现场Đối thoại。\n\n"
            "### Prompt khung đầu\n"
            "> 茶室木桌旁，林岚穿米色风衣平视前方，自然窗光。\n"
        ),
        "Prompt video.md": (
            "# EP001 Prompt video\n\n"
            "## MOTION-EP001-001 · 茶室开场\n"
            "- Phân cảnh：SHOT-EP001-001\n"
            f"- Thời lượng：{motion_duration}\n"
            "- Cách tạo：Văn bản thành video\n"
            "- Ảnh tham chiếu đầu vào：Không（Văn bản thành video）\n"
            "- Hình ảnh mở đầu：茶室木桌旁，林岚穿米色风衣平视前方，自然窗光。\n"
            "- Khung hình đầu：林岚站在木桌旁。\n"
            "- Diễn biến hành động：林岚落座开口说话。\n"
            "- Điểm cuối：林岚直视对面。\n\n"
            "### Prompt có thể sao chép\n"
            f"> {motion_prompt}\n"
        ),
    }


def _write_project(
    root: Path,
    texts: dict[str, str],
    manifest: dict[str, object] | None,
) -> Path:
    episode = root / "Tập phim/EP001"
    episode.mkdir(parents=True, exist_ok=True)
    for name, body in texts.items():
        (episode / name).write_text(body, encoding="utf-8")
    if manifest is not None:
        (root / "short-drama.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    return episode


class SpeechRateSoftGateTests(unittest.TestCase):
    """F-10: soft-gate single-shot speech-rate warning against declared pacing."""

    def test_normal_and_slightly_brisk_shots_emit_zero_warnings(self) -> None:
        # 4.2 chars/sec * 6s = 25.2 chars; 28 chars => 6.67s => 1.11x (<= 1.35x).
        prompt = (
            "Cố địnhCận cảnh，林岚落座抬眼，{林岚用tiếng Trung说：“先坐下把桌上的合同看清，"
            "我们今天只谈这一件事，别绕弯子了。”}，KhôngPhụ đề叠加。"
        )
        manifest = {
            "format": {
                "prompt_language": "zh-CN",
                "pacing": {"spoken_characters_per_second": 4.2},
            }
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            episode = _write_project(
                root,
                _minimal_episode_texts(motion_duration="6s", motion_prompt=prompt),
                manifest,
            )
            result = check.validate_episode_with_warnings(episode, root)
            self.assertEqual(result.errors, [])
            self.assertEqual(result.warnings, [])

    def test_overloaded_chinese_shot_warns_softly_and_exits_zero(self) -> None:
        # 64 Chinese chars in 6s at 4.2 chars/sec => ~15.2s (2.54x) -> soft WARNING.
        prompt = (
            "Cố địnhCận cảnh，林岚语气急促，{林岚用tiếng Trung说：“这份合同里所有条款我都逐页核对过了，"
            "你们上个月临时改掉的违约金比例、Bàn giao节点和回款Thứ tự全都和当初会议纪要完全对不上，"
            "今天必须当场改回原版！”}，KhôngPhụ đề叠加。"
        )
        manifest = {
            "format": {
                "prompt_language": "zh-CN",
                "pacing": {"spoken_characters_per_second": 4.2},
            }
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            episode = _write_project(
                root,
                _minimal_episode_texts(motion_duration="6s", motion_prompt=prompt),
                manifest,
            )
            result = check.validate_episode_with_warnings(episode, root)
            self.assertEqual(result.errors, [])
            self.assertEqual(len(result.warnings), 1)
            self.assertIn("MOTION-EP001-001", result.warnings[0])
            self.assertIn("VID-05", result.warnings[0])

            cli = subprocess.run(
                [sys.executable, str(CHECK_SCRIPT), str(episode), "--project-root", str(root)],
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(cli.returncode, 0, cli.stdout + cli.stderr)
            self.assertIn("WARNING:", cli.stdout)
            self.assertIn("MOTION-EP001-001", cli.stdout)
            self.assertIn("OK:", cli.stdout)
            self.assertNotIn("ERROR:", cli.stdout)

    def test_supports_d_tags_wan_and_english_word_rate(self) -> None:
        cases = (
            (
                "minimax_h3_d_tag",
                "5s",
                "[Shot 1] Lin Lan leans forward and says: "
                "<d>[Chinese] 这件事从头到尾都是你们在推脱责任，今天不把账本摊开说清楚谁都别想离开这间茶室。</d>",
                {"spoken_characters_per_second": 4.0},
                "en",
            ),
            (
                "wan_chinese_cue",
                "5s",
                "Cận cảnhCố định，林岚盯着桌面冷声说道：“你把前三个季度的出入库清单Tất cả藏起来，"
                "现在还敢当着大伙的面说账目没问题，真当大家都不识数吗？”",
                {"spoken_characters_per_second": 4.0},
                "zh-CN",
            ),
            (
                "english_words_overloaded",
                "4s",
                'Close shot, Lin Lan speaks rapidly: "We already checked every single invoice from last quarter '
                'and none of these numbers match the signed ledger you handed over yesterday morning."',
                {"spoken_words_per_second": 3.0},
                "en",
            ),
        )
        for label, duration, prompt, pacing, prompt_lang in cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                episode = _write_project(
                    root,
                    _minimal_episode_texts(motion_duration=duration, motion_prompt=prompt),
                    {"format": {"prompt_language": prompt_lang, "pacing": pacing}},
                )
                result = check.validate_episode_with_warnings(episode, root)
                self.assertEqual(result.errors, [])
                self.assertTrue(
                    any("MOTION-EP001-001" in warning for warning in result.warnings),
                    result.warnings,
                )

    def test_undeclared_or_invalid_pacing_emits_no_speech_warning(self) -> None:
        overloaded_prompt = (
            "{林岚用tiếng Trung说：“这份合同里所有条款我都逐页核对过了，"
            "你们上个月临时改掉的违约金比例、Bàn giao节点和回款Thứ tự全都和当初会议纪要完全对不上！”}"
        )
        manifests: list[dict[str, object] | None] = [
            None,
            {"format": {"prompt_language": "zh-CN", "pacing": {}}},
            {
                "format": {
                    "prompt_language": "zh-CN",
                    "pacing": {
                        "spoken_characters_per_second": None,
                        "spoken_words_per_second": None,
                    },
                }
            },
            {
                "format": {
                    "prompt_language": "zh-CN",
                    "pacing": {
                        "spoken_characters_per_second": 0,
                        "spoken_words_per_second": True,
                    },
                }
            },
        ]
        for idx, manifest in enumerate(manifests):
            with self.subTest(manifest_index=idx), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                episode = _write_project(
                    root,
                    _minimal_episode_texts(motion_duration="4s", motion_prompt=overloaded_prompt),
                    manifest,
                )
                result = check.validate_episode_with_warnings(episode, root)
                self.assertEqual(result.errors, [])
                speech_warnings = [w for w in result.warnings if "实读Đối thoại" in w]
                self.assertEqual(speech_warnings, [])

    def test_on_screen_text_quotes_are_not_counted_as_spoken_dialogue(self) -> None:
        # Long quoted text on a screen/sign must NOT trigger a speech-rate warning.
        prompt = (
            'Close-up on the wall sign, where the board clearly reads: '
            '“本店所有原料均于每日清晨五点前冷链送达并由值班店长逐项核验签字留档，逾期一律拒收。” '
            'No speech, only room tone.'
        )
        manifest = {
            "format": {
                "prompt_language": "en",
                "pacing": {"spoken_characters_per_second": 4.0},
            }
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            episode = _write_project(
                root,
                _minimal_episode_texts(motion_duration="3s", motion_prompt=prompt),
                manifest,
            )
            result = check.validate_episode_with_warnings(episode, root)
            self.assertEqual(result.errors, [])
            self.assertEqual(result.warnings, [])

    def test_chinese_dao_speech_cues_detected_without_written_false_positives(self) -> None:
        spoken_cues = (
            "Cận cảnhCố định，林岚冷笑道：“你把前三个季度的出入库清单Tất cả藏起来，"
            "现在还敢当着大伙的面说账目没问题，真当大家都不识数吗？”",
            "Cận cảnhCố định，林岚笑道：“你把前三个季度的出入库清单Tất cả藏起来，"
            "现在还敢当着大伙的面说账目没问题，真当大家都不识数吗？”",
            "Cận cảnhCố định，林岚沉声道：“你把前三个季度的出入库清单Tất cả藏起来，"
            "现在还敢当着大伙的面说账目没问题，真当大家都不识数吗？”",
            "Cận cảnhCố định，林岚补充道：“你把前三个季度的出入库清单Tất cả藏起来，"
            "现在还敢当着大伙的面说账目没问题，真当大家都不识数吗？”",
        )
        manifest = {
            "format": {
                "prompt_language": "zh-CN",
                "pacing": {"spoken_characters_per_second": 4.0},
            }
        }
        for prompt in spoken_cues:
            with self.subTest(prompt=prompt[:14]), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                episode = _write_project(
                    root,
                    _minimal_episode_texts(motion_duration="5s", motion_prompt=prompt),
                    manifest,
                )
                result = check.validate_episode_with_warnings(episode, root)
                self.assertEqual(result.errors, [])
                self.assertTrue(
                    any("MOTION-EP001-001" in warning for warning in result.warnings),
                    result.warnings,
                )

        # Written/sign "写道：" must NOT be counted as spoken dialogue.
        written_prompt = (
            "Cận cảnhCận đặc tả，黑板上清晰写道：“本店所有原料均于每日清晨五点前冷链送达并由值班店长逐项核验签字留档，逾期一律拒收。”"
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            episode = _write_project(
                root,
                _minimal_episode_texts(motion_duration="3s", motion_prompt=written_prompt),
                manifest,
            )
            result = check.validate_episode_with_warnings(episode, root)
            self.assertEqual(result.errors, [])
            self.assertEqual(result.warnings, [])


class CompoundShotScaleTests(unittest.TestCase):
    """F-09: compound and transition shot-scale matching in creator_views.py."""

    def test_compound_and_transition_scales_count_close_accurately(self) -> None:
        close_cases = (
            ("Cận cảnh，平视", "Cận cảnh"),
            ("手与茶杯Đặc tả", "Đặc tả"),
            ("面部Cận đặc tả", "Cận đặc tả"),
            ("Trung cảnh缓推至Cận cảnh", "Trung cảnh"),
            ("Trung cảnh推至Cận đặc tả", "Trung cảnh"),
            ("双人Trung cận缓推至主角孤冷Cận cảnh，平视侧角度", "Trung cận"),
            ("Toàn cảnh推进至手部Chi tiết", "Toàn cảnh"),
            ("低Vị trí máyCận cảnh起幅上摇至Trung toàn", "Cận cảnh"),
            ("桌面俯拍Chi tiết，活页纸居中", "Chi tiết"),
            ("medium shot pushing into close-up", "Trung cảnh"),
            ("medium close-up push to extreme close-up", "Trung cận"),
            ("close-up of hands on desk", "Cận đặc tả"),
            ("close shot, eye level", "Cận cảnh"),
            ("detail shot of the ledger", "Chi tiết"),
        )
        for framing, expected_primary in close_cases:
            with self.subTest(framing=framing):
                self.assertEqual(views.shot_scale(framing), expected_primary)
                self.assertTrue(views.is_close_framing(framing))

    def test_plain_wide_medium_and_standalone_medium_close_do_not_false_match(self) -> None:
        non_close_cases = (
            ("Trung cảnh，平视", "Trung cảnh"),
            ("Toàn cảnh，庭院纵深", "Toàn cảnh"),
            ("Trung toàn，玄关斜后侧", "Toàn cảnh"),
            ("Viễn cảnh，城市天际线", "Viễn cảnh"),
            ("过肩Trung cận，桌面高度", "Trung cận"),
            ("Trung cảnh缓推至扶手按键与冷脸Trung cận", "Trung cảnh"),
            ("Trung cảnh，Hình ảnh环境Chi tiết丰富", "Trung cảnh"),
            ("medium shot, static", "Trung cảnh"),
            ("medium close-up, eye level", "Trung cận"),
            ("wide shot of the hallway", "Toàn cảnh"),
            ("full shot, eye level", "Toàn cảnh"),
            ("long shot at dusk", "Viễn cảnh"),
            ("越过右肩看屏幕", ""),
        )
        for framing, expected_primary in non_close_cases:
            with self.subTest(framing=framing):
                self.assertEqual(views.shot_scale(framing), expected_primary)
                self.assertFalse(views.is_close_framing(framing))

    def test_storyboard_metrics_include_transition_close_shots(self) -> None:
        storyboard = (
            "# EP001 Phân cảnh\n\n"
            "## SHOT-EP001-001 · 过渡Cận cảnh\n"
            "- Nguồn：EP001-SC001\n"
            "- Thời lượng：5s\n"
            "- Cỡ cảnh/Vị trí máy：双人Trung cận缓推至主角Cận cảnh\n"
            "- Chuyển động máy：缓推\n"
            "- Ảnh tham chiếu đầu vào：Không（Văn bản thành video）\n"
            "- Thiết kế xuất hiện：Không\n\n"
            "### Prompt khung đầu\n"
            "> Trung cận起幅。\n\n"
            "## SHOT-EP001-002 · Trung cảnh推Cận đặc tả\n"
            "- Nguồn：EP001-SC001\n"
            "- Thời lượng：4s\n"
            "- Cỡ cảnh/Vị trí máy：Trung cảnh推至面部Cận đặc tả\n"
            "- Chuyển động máy：缓推\n"
            "- Ảnh tham chiếu đầu vào：Không（Văn bản thành video）\n"
            "- Thiết kế xuất hiện：Không\n\n"
            "### Prompt khung đầu\n"
            "> Trung cảnh起幅。\n\n"
            "## SHOT-EP001-003 · 纯Trung cảnh\n"
            "- Nguồn：EP001-SC001\n"
            "- Thời lượng：4s\n"
            "- Cỡ cảnh/Vị trí máy：双人Trung cảnh，平视\n"
            "- Chuyển động máy：Cố định\n"
            "- Ảnh tham chiếu đầu vào：Không（Văn bản thành video）\n"
            "- Thiết kế xuất hiện：Không\n\n"
            "### Prompt khung đầu\n"
            "> 双人Trung cảnh。\n\n"
            "## SHOT-EP001-004 · 纯Toàn cảnh\n"
            "- Nguồn：EP001-SC001\n"
            "- Thời lượng：4s\n"
            "- Cỡ cảnh/Vị trí máy：Toàn cảnh，门廊斜侧\n"
            "- Chuyển động máy：Cố định\n"
            "- Ảnh tham chiếu đầu vào：Không（Văn bản thành video）\n"
            "- Thiết kế xuất hiện：Không\n\n"
            "### Prompt khung đầu\n"
            "> Toàn cảnh。\n"
        )
        parsed = views.parse_storyboard(storyboard)
        stats = views.metrics(None, parsed)
        self.assertEqual(stats["shots"], 4)
        self.assertEqual(stats["closeCount"], 2)
        self.assertEqual(stats["close"], 0.5)
        self.assertEqual(stats["unsized"], 0)
        self.assertEqual(
            [shot["close"] for shot in parsed["shots"]],
            [True, True, False, False],
        )


if __name__ == "__main__":
    unittest.main()
