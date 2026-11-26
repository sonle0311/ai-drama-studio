"""Partial checks, in-frame lock scope and delivery groups in creator_markdown_check.

Each case starts from the shipped creator-first episode, which passes the full
check, and changes one thing.
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EPISODE = ROOT / "examples/creator-first/EP001"
SPEC = importlib.util.spec_from_file_location(
    "partial_creator_markdown_check",
    ROOT / "skills/short-drama/scripts/creator_markdown_check.py",
)
assert SPEC and SPEC.loader
check = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check)

SURFACE = "pine-green lapel service jacket"


class EpisodeCase(unittest.TestCase):
    def setUp(self) -> None:
        self._directory = tempfile.TemporaryDirectory()
        self.project = Path(self._directory.name)
        self.episode = self.project / "Tập phim/EP001"
        shutil.copytree(EPISODE, self.episode)

    def tearDown(self) -> None:
        self._directory.cleanup()

    def edit(self, name: str, old: str, new: str, count: int = 1) -> None:
        path = self.episode / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, count), encoding="utf-8")

    def drop(self, *names: str) -> None:
        for name in names:
            (self.episode / name).unlink()

    def errors(self, partial: bool = False) -> list[str]:
        return check.validate_episode(self.episode, self.project, partial=partial)

    def shot_keyframe(self, shot_id: str) -> str:
        board = (self.episode / "Phân cảnh.md").read_text(encoding="utf-8")
        return check._copyable_prompt(check._sections(board, "SHOT")[shot_id], heading="Prompt khung đầu")


class PartialCheckTests(EpisodeCase):
    def test_default_still_requires_all_five_documents(self) -> None:
        self.drop("Prompt video.md")
        self.assertEqual(self.errors(), ["Thiếu tài liệu sáng tác: Prompt video.md"])

    def test_storyboard_defects_surface_before_video_prompts_exist(self) -> None:
        # Storyboard cross-document structural checks run before video prompts exist.
        self.drop("Prompt video.md")
        self.assertEqual(self.errors(partial=True), [])
        self.edit("Phân cảnh.md", "·Nhân vật“Giang Thần” (Chi phối: ngoại hình, dáng người, tạo hình của tập)", "·Nhân vật「不存在Vai diễn」（Chi phối：Ngoại hình）")
        errors = self.errors(partial=True)
        self.assertTrue(any("SHOT-EP001-002" in error and "不存在Vai diễn" in error for error in errors), errors)
        self.assertFalse(any("MOTION" in error for error in errors), errors)

    def test_asset_stage_checks_image_prompts_against_locks(self) -> None:
        self.drop("Phân cảnh.md", "Prompt video.md")
        self.assertEqual(self.errors(partial=True), [])
        visual = (self.episode / "Thiết kế hình ảnh.md").read_text(encoding="utf-8")
        locked = re.search(r"Khóa liên tục: LOCK-JIANGCHEN-DRESS[^\n]*Mục prompt ảnh: (IMG-[A-Z0-9-]+)", visual)
        assert locked
        self.edit("Thiết kế hình ảnh.md", locked.group(1), "IMG-MISSING-REF")
        errors = self.errors(partial=True)
        self.assertIn("LOCK-JIANGCHEN-DRESS: Khóa liên tục trỏ đến mục IMG không tồn tại: IMG-MISSING-REF", errors)

    def test_missing_upstream_is_skipped_rather_than_reported(self) -> None:
        # Without Kịch bản.md the shots' scene ids and quotes cannot be resolved;
        # that is not the same as being wrong.
        self.drop("Kịch bản.md", "Prompt video.md")
        self.assertEqual(self.errors(partial=True), [])

    def test_motion_rules_still_run_without_a_storyboard(self) -> None:
        self.drop("Phân cảnh.md")
        self.edit("Prompt video.md", "- Ảnh tham chiếu đầu vào: Không (Văn bản thành video).", "- Ảnh tham chiếu đầu vào: REF-BROKEN", 1)
        errors = self.errors(partial=True)
        self.assertTrue(any(error.startswith("MOTION-EP001-001:") for error in errors), errors)

    def test_bound_voice_is_not_rejected_for_a_missing_upstream(self) -> None:
        from tests import test_voice_reference_binding as voice

        episode = voice.bound_episode(self.project)
        self.assertEqual(check.validate_episode(episode, self.project), [])
        for name in ("Kịch bản.md", "Thiết kế hình ảnh.md"):
            with self.subTest(missing=name):
                shutil.rmtree(episode)
                episode = voice.bound_episode(self.project)
                (episode / name).unlink()
                errors = check.validate_episode(episode, self.project, partial=True)
                self.assertFalse(any("Âm thanh tham chiếu" in error or "Giọng tham chiếu" in error for error in errors), errors)

    def test_text_only_validation_does_not_guess_the_prompt_language(self) -> None:
        texts = {name: (self.episode / name).read_text(encoding="utf-8") for name in check.REQUIRED_DOCUMENTS}
        texts["Thiết kế hình ảnh.md"] = re.sub(r"^- Tên dùng trong prompt: [^\n]*\n", "", texts["Thiết kế hình ảnh.md"], flags=re.MULTILINE)
        self.assertFalse(any("Tên dùng trong prompt" in error for error in check.validate_documents(texts, None)))

    def test_a_partial_check_before_any_document_has_nothing_to_fail(self) -> None:
        for name in check.REQUIRED_DOCUMENTS:
            (self.episode / name).unlink()
        self.assertEqual(self.errors(partial=True), [])
        self.assertEqual(self.errors(), [f"Thiếu tài liệu sáng tác: {', '.join(check.REQUIRED_DOCUMENTS)}"])


class InFrameLockTests(EpisodeCase):
    def use_in_frame_scope(self) -> None:
        visual = (self.episode / "Thiết kế hình ảnh.md").read_text(encoding="utf-8")
        visual = re.sub(r"\(Cú máy: SHOT-EP001-002[^;]*; ", "(Cú máy: Trong hình; ", visual, count=1)
        (self.episode / "Thiết kế hình ảnh.md").write_text(visual, encoding="utf-8")

    def test_lock_checks_validate_references_without_prose_substring_scanning(self) -> None:
        # Paraphrased lock wording in free prompt prose is left to semantic review,
        # while explicit nonexistent SHOT-/IMG- targets remain deterministic errors.
        self.use_in_frame_scope()
        self.edit("Phân cảnh.md", SURFACE, "tailored dark-green service coat", count=-1)
        self.edit("Prompt video.md", SURFACE, "tailored dark-green service coat", count=-1)
        self.assertEqual(self.errors(), [])

        visual = (self.episode / "Thiết kế hình ảnh.md").read_text(encoding="utf-8")
        bad_shot = visual.replace("(Cú máy: Trong hình; ", "(Cú máy: SHOT-EP001-999; ", 1)
        (self.episode / "Thiết kế hình ảnh.md").write_text(bad_shot, encoding="utf-8")
        self.assertIn(
            "LOCK-JIANGCHEN-DRESS: Khóa liên tục trỏ đến cú máy không tồn tại: SHOT-EP001-999",
            self.errors(),
        )

    def test_a_misspelled_scope_is_caught_at_the_asset_stage(self) -> None:
        self.drop("Phân cảnh.md", "Prompt video.md")
        visual = (self.episode / "Thiết kế hình ảnh.md").read_text(encoding="utf-8")
        visual = re.sub(r"\(Cú máy: SHOT-EP001-002[^;]*; ", "(Cú máy: sai phạm vi; ", visual, count=1)
        (self.episode / "Thiết kế hình ảnh.md").write_text(visual, encoding="utf-8")
        self.assertTrue(any("sai phạm vi" in error for error in self.errors(partial=True)))

    def test_in_frame_lock_outside_an_entry_is_rejected(self) -> None:
        visual = (self.episode / "Thiết kế hình ảnh.md").read_text(encoding="utf-8")
        line = re.search(r"^- Khóa liên tục: LOCK-JIANGCHEN-DRESS[^\n]*$", visual, re.MULTILINE)
        assert line
        moved = visual.replace(line.group(0) + "\n", "")
        heading = re.search(r"^## ", moved, re.MULTILINE)
        assert heading
        scoped = re.sub(r"\(Cú máy: SHOT-EP001-002[^;]*; ", "(Cú máy: Trong hình; ", line.group(0))
        moved = moved[: heading.start()] + scoped + "\n\n" + moved[heading.start() :]
        (self.episode / "Thiết kế hình ảnh.md").write_text(moved, encoding="utf-8")
        self.assertTrue(any("Trong hình" in error and "nằm dưới một mục" in error for error in self.errors()))


GROUP = """
## GROUP-EP001-01 · 茶杯到双人
- Thành viên: MOTION-EP001-001、MOTION-EP001-002
- Thời lượng: {seconds}
- Lý do: 同场连续，同一办公室地理。

### Prompt có thể sao chép
> {body}
"""


class LockOwnerTests(EpisodeCase):
    def test_an_in_frame_lock_under_a_note_section_belongs_to_no_entry(self) -> None:
        visual = (self.episode / "Thiết kế hình ảnh.md").read_text(encoding="utf-8")
        line = re.search(r"^- Khóa liên tục: LOCK-JIANGCHEN-DRESS[^\n]*$", visual, re.MULTILINE)
        assert line
        scoped = re.sub(r"\(Cú máy: SHOT-EP001-002[^;]*; ", "(Cú máy: Trong hình; ", line.group(0))
        moved = visual.replace(line.group(0) + "\n", "") + "\n## Tập nàyGhi chú thêm\n\n" + scoped + "\n"
        (self.episode / "Thiết kế hình ảnh.md").write_text(moved, encoding="utf-8")
        self.assertTrue(any("Trong hình" in error and "nằm dưới một mục" in error for error in self.errors()))


class DeliveryGroupTests(EpisodeCase):
    def body_of(self, motion_id: str) -> str:
        video = (self.episode / "Prompt video.md").read_text(encoding="utf-8")
        prompt = check._copyable_prompt(check._sections(video, "MOTION")[motion_id])
        assert prompt
        return prompt

    def add_group(self, seconds: str = "7s", body: str = "", members: str = "") -> None:
        text = GROUP.format(
            seconds=seconds,
            body=body or f"Cú máy1：{self.body_of('MOTION-EP001-001')} Cú máy2：{self.body_of('MOTION-EP001-002')}",
        )
        if members:
            text = text.replace("MOTION-EP001-001、MOTION-EP001-002", members)
        path = self.episode / "Prompt video.md"
        path.write_text(path.read_text(encoding="utf-8") + text, encoding="utf-8")

    def test_a_well_formed_group_passes(self) -> None:
        self.add_group()
        self.assertEqual(self.errors(), [])

    def test_group_length_is_the_sum_of_its_members(self) -> None:
        self.add_group(seconds="8s")
        self.assertTrue(any("khác tổng thời lượng các cú máy trong nhóm 7 giây" in error for error in self.errors()))

    def test_members_must_be_adjacent_and_in_one_group(self) -> None:
        self.add_group(members="MOTION-EP001-001、MOTION-EP001-003")
        self.assertTrue(any("liên tiếp theo thứ tự trong phân cảnh" in error for error in self.errors()))

    def test_a_scene_named_inside_a_source_quote_is_not_carried(self) -> None:
        """A quote may mention another scene; only the leading ids are carried.

        A real run's shot quoted a continuity note naming an earlier scene, and
        its group was rejected as crossing scenes it never filmed.
        """

        self.edit(
            "Phân cảnh.md",
            "- Nguồn: EP001-SC001\n",
            "- Nguồn: EP001-SC001「[Tính liên tục] 与 EP001-SC002 同一张桌」\n",
        )
        self.add_group()
        self.assertEqual([e for e in self.errors() if "không thể gộp nhiều cảnh" in e], [])

    def test_a_repeated_member_is_reported_not_collapsed(self) -> None:
        self.add_group(members="MOTION-EP001-001、MOTION-EP001-001、MOTION-EP001-002")
        self.assertIn("GROUP-EP001-01: thành viên bị trùng; Mỗi khung hình trong nhóm “Hợp tác“ chỉ xuất hiện một lần", self.errors())

    def test_an_unreadable_member_duration_is_reported(self) -> None:
        self.edit("Prompt video.md", "- Thời lượng: 3s", "- Thời lượng: 未知")
        self.add_group(seconds="999s")
        self.assertTrue(any("không đọc được thời lượng" in error and error.startswith("GROUP") for error in self.errors()))

    def test_a_repeated_group_id_cannot_hide_a_second_body(self) -> None:
        self.add_group()
        self.add_group(seconds="99s", body="他说：“这câu thoạiKịch bản里Không tìm thấyXuất hiện过”")
        self.assertIn("Prompt video.md: GROUP Tiêu đề ID bị trùng", self.errors())

    def test_a_trailing_section_is_not_read_as_the_last_motion(self) -> None:
        path = self.episode / "Prompt video.md"
        path.write_text(
            path.read_text(encoding="utf-8") + "\n## Tập này报告\n- Thời lượng: 62s\n", encoding="utf-8"
        )
        self.assertEqual(self.errors(), [])


class RelaxedGateContractTests(EpisodeCase):
    def test_chinese_prompts_without_manifest_do_not_force_english_screen_names(self) -> None:
        files = {
            "Kịch bản.md": (
                "# EP001 茶杯\n\n"
                "## EP001-SC001 Nội · 办公室 · Ngày\n\n"
                "Giang Thần把玻璃茶杯放到办公桌上。\n\n"
                "Giang Thần：先把名单收好。\n"
            ),
            "Thiết kế hình ảnh.md": (
                "# EP001 Thiết kế hình ảnh\n\n"
                "## Nhân vật · Giang Thần\n"
                "- Đặc điểm ngoại hình: 二十五岁青年，短发，松枝绿常服外套。\n\n"
                "## Bối cảnh · 办公室\n"
                "- Đặc điểm ngoại hình: 百叶窗透光的简洁办公室，木质办公桌。\n"
            ),
            "Prompt ảnh.md": (
                "# EP001 Prompt ảnh\n\n"
                "## IMG-JC-SHEET · Giang ThầnHồ sơ nhân vật图\n"
                "- Vai trò: Nhân vật基准\n"
                "- Tham chiếu: Không có tham chiếu ngoài。\n\n"
                "### Prompt có thể sao chép\n"
                "> 9:16 竖幅Nhân vật三视图，Giang Thần身穿松枝绿常服外套，神情克制。\n"
            ),
            "Phân cảnh.md": (
                "# EP001 Phân cảnh\n\n"
                "## SHOT-EP001-001 · 放下茶杯\n"
                "- Nguồn: EP001-SC001\n"
                "- Thời lượng: 3s\n"
                "- Cỡ cảnh/Vị trí máy: Cận cảnh，桌面平视\n"
                "- Mục prompt ảnh: IMG-JC-SHEET《Giang ThầnHồ sơ nhân vật图》（Chi phối：Nhân vậtNgoại hình、Trang phục）\n"
                "- Ảnh tham chiếu đầu vào: Không (Văn bản thành video).\n"
                "- Thiết kế xuất hiện: 《Thiết kế hình ảnh.md》·Nhân vật「Giang Thần」（Chi phối：Ngoại hình、Trang phục）；Bối cảnh「办公室」（Chi phối：桌面陈设）\n\n"
                "### Prompt khung đầu\n"
                "> 9:16 竖幅Cận cảnh，办公室木桌前，Giang Thần右手扶着玻璃茶杯，百叶窗侧光清晰。\n"
            ),
            "Prompt video.md": (
                "# EP001 Prompt video\n\n"
                "## MOTION-EP001-001 · 放下茶杯\n"
                "- Phân cảnh: SHOT-EP001-001\n"
                "- Thời lượng: 3s\n"
                "- Cách tạo: Văn bản thành video\n"
                "- Ảnh tham chiếu đầu vào: Không (Văn bản thành video).\n"
                "- Hình ảnh mở đầu: 办公室木桌前，Giang Thần右手扶着玻璃茶杯。\n\n"
                "### Prompt có thể sao chép\n"
                "> 9:16 竖幅Cận cảnh，办公室里Giang Thần把玻璃茶杯稳稳放在木桌上，低声说：“先把名单收好。”\n"
            ),
        }
        for name, content in files.items():
            (self.episode / name).write_text(content, encoding="utf-8")
        self.assertTrue(check._copyable_prompt(files["Prompt ảnh.md"]))
        self.assertTrue(check._copyable_prompt(files["Phân cảnh.md"], heading="Prompt khung đầu"))
        self.assertTrue(check._copyable_prompt(files["Prompt video.md"]))
        self.assertEqual(self.errors(), [])

        english_video = files["Prompt video.md"].replace(
            "> 9:16 竖幅Cận cảnh，办公室里Giang Thần把玻璃茶杯稳稳放在木桌上，低声说：“先把名单收好。”\n",
            "> 9:16 vertical close-up in the office as a young man sets the glass cup onto the wooden desk.\n",
        )
        (self.episode / "Prompt video.md").write_text(english_video, encoding="utf-8")
        result = check.validate_episode_with_warnings(self.episode, self.project)
        self.assertEqual(result.errors, [])
        self.assertTrue(
            any("Giang Thần" in warn and "Tên dùng trong prompt" in warn for warn in result.warnings),
            result.warnings,
        )

    def test_mixed_en_keyframes_and_zh_video_prompts_warn_for_screen_names(self) -> None:
        manifest = {
            "format": {"prompt_language": "en"},
            "creator_authority": {
                "production_profile": {
                    "status": "accepted",
                    "choices": {"video_prompt_language": "zh-CN"},
                }
            },
        }
        (self.project / "short-drama.json").write_text(
            json.dumps(manifest, ensure_ascii=False), encoding="utf-8"
        )
        visual = (self.episode / "Thiết kế hình ảnh.md").read_text(encoding="utf-8")
        visual_no_names = re.sub(r"^- Tên dùng trong prompt: [^\n]*\n", "", visual, flags=re.MULTILINE)
        (self.episode / "Thiết kế hình ảnh.md").write_text(visual_no_names, encoding="utf-8")
        result = check.validate_episode_with_warnings(self.episode, self.project)
        self.assertEqual(result.errors, [])
        self.assertTrue(any("Tên dùng trong prompt" in warn for warn in result.warnings), result.warnings)

    def test_multiword_speakers_and_duplicate_motion_fields_without_nlp_false_positives(
        self,
    ) -> None:
        # Multi-word speaker with ASCII performance cue in Kịch bản.md is parsed cleanly.
        screenplay_path = self.episode / "Kịch bản.md"
        screenplay_path.write_text(
            screenplay_path.read_text(encoding="utf-8")
            + "\nDr. Lin (whispering)：先把名单收好。\n",
            encoding="utf-8",
        )
        speakers = check._screenplay_dialogue(screenplay_path.read_text(encoding="utf-8"))
        self.assertIn("Dr. Lin", speakers)
        visual_path = self.episode / "Thiết kế hình ảnh.md"
        visual_path.write_text(
            visual_path.read_text(encoding="utf-8")
            + "\n## Nhân vật · Dr. Lin\n- Tên dùng trong prompt: Dr. Lin\n- Đặc điểm ngoại hình: 戴细框眼镜的顾问。\n",
            encoding="utf-8",
        )
        # Quoted prose and signage in copyable body do not trigger brittle NLP heuristics.
        self.edit(
            "Prompt video.md",
            "The camera does not move.",
            '墙上挂着“严谨求实团结奋进”的标语牌，他低声说：“即兴补充的một câu环境人声。” The camera does not move.',
            count=1,
        )
        self.assertEqual(self.errors(), [])

        # Duplicate field on MOTION is reported once, and missing Ảnh tham chiếu đầu vào does not cascade into REF syntax error.
        video_text = (self.episode / "Prompt video.md").read_text(encoding="utf-8")
        video_text = video_text.replace(
            "- Thời lượng: 3s\n- Cách tạo: Văn bản thành video\n- Ảnh tham chiếu đầu vào: Không (Văn bản thành video).",
            "- Thời lượng: 3s\n- Thời lượng: 3s\n- Cách tạo: Văn bản thành video",
            1,
        )
        (self.episode / "Prompt video.md").write_text(video_text, encoding="utf-8")
        dup_errors = self.errors()
        self.assertEqual(dup_errors.count("MOTION-EP001-001: trường bị lặp: Thời lượng"), 1)
        self.assertIn("MOTION-EP001-001: thiếu trường Ảnh tham chiếu đầu vào", dup_errors)
        self.assertFalse(any("đầy đủ REF theo đúng cú pháp" in err for err in dup_errors), dup_errors)

    def test_foreign_entry_titles_and_optional_shot_image_field_pass(self) -> None:
        self.edit("Phân cảnh.md", "## SHOT-EP001-001 · Ly trà bị siết chặt", "## SHOT-EP001-001 · Tight Grip Mug")
        self.edit("Prompt video.md", "## MOTION-EP001-001 · Ly trà bị siết chặt", "## MOTION-EP001-001 · Tight Grip Mug")
        board = (self.episode / "Phân cảnh.md").read_text(encoding="utf-8")
        board = re.sub(r"^- Mục prompt ảnh: [^\n]*\n", "", board, count=1, flags=re.MULTILINE)
        (self.episode / "Phân cảnh.md").write_text(board, encoding="utf-8")
        self.assertEqual(self.errors(), [])

    def test_zero_dialogue_character_is_exempt_from_role_voice_when_voice_direction_is_used(self) -> None:
        visual_path = self.episode / "Thiết kế hình ảnh.md"
        visual = visual_path.read_text(encoding="utf-8")
        visual = visual.replace(
            "## Nhân vật · Giang Thần\n",
            "## Nhân vật · Giang Thần\n\n- Chất giọng nhân vật: 青年男中音，克制沉稳。\n",
        )
        visual = visual.replace(
            "## Nhân vật · Chu Bạc Sâm\n",
            "## Nhân vật · Chu Bạc Sâm\n\n- Chất giọng nhân vật: 中年浑厚男低音，干脆利落。\n",
        )
        visual += (
            "\n## Nhân vật · 门岗哨兵\n"
            "- Tên dùng trong prompt: Không\n"
            "- Ngoại hình: 年轻战士，沉默站岗。\n"
        )
        visual_path.write_text(visual, encoding="utf-8")
        self.assertEqual(self.errors(), [])

        missing_speaker = visual.replace("- Chất giọng nhân vật: 中年浑厚男低音，干脆利落。\n", "")
        visual_path.write_text(missing_speaker, encoding="utf-8")
        errors = self.errors()
        self.assertTrue(any("Chu Bạc Sâm" in err and "Chất giọng nhân vật" in err for err in errors), errors)

    def test_source_quote_naming_offscreen_character_does_not_require_offscreen_tag(self) -> None:
        self.edit(
            "Phân cảnh.md",
            "- Nguồn: EP001-SC001\n",
            "- Nguồn: EP001-SC001「Giang Thần听着Chu Bạc Sâm在门外说话」\n",
        )
        self.assertEqual(self.errors(), [])

    def test_bare_none_input_ref_reusable_plan_slot_and_non_substring_opening_frame_pass(self) -> None:
        self.edit("Phân cảnh.md", "- Ảnh tham chiếu đầu vào: Không (Văn bản thành video).", "- Ảnh tham chiếu đầu vào: Không", count=1)
        self.edit("Prompt video.md", "- Ảnh tham chiếu đầu vào: Không (Văn bản thành video).", "- Ảnh tham chiếu đầu vào: Không", count=1)
        self.edit(
            "Prompt video.md",
            "- Hình ảnh mở đầu: A heavy middle-aged hand",
            "- Hình ảnh mở đầu: Extreme close-up of a pine-green service-jacket cuff and hand gripping a glass tea tumbler on the desk.",
            count=1,
        )
        plan_line = (
            "- Ảnh tham chiếu đầu vào: PLAN-ABA-01（Thứ tự：1）· SHOT-EP001-001《Ly trà bị siết chặt》"
            "（Vai trò：Khung hình đầu；Chi phối：Bố cục、Ánh sáng；Không được chi phối：Nhân vậtHành động）"
        )
        board = (self.episode / "Phân cảnh.md").read_text(encoding="utf-8")
        s3 = check._sections(board, "SHOT")["SHOT-EP001-003"]
        board = board.replace(
            s3,
            s3.replace("- Ảnh tham chiếu đầu vào: Không (Văn bản thành video).", plan_line),
        )
        (self.episode / "Phân cảnh.md").write_text(board, encoding="utf-8")
        self.assertEqual(self.errors(), [])

    def test_audio_reference_allows_flexible_control_subset(self) -> None:
        from tests import test_voice_reference_binding as voice

        flexible_line = voice.AUDIO_LINE.replace(
            "Chi phối：Âm sắc、音区；Không được chi phối：Lời thoại、语气、Cảm xúc",
            "Chi phối：Âm sắc、语气、语速；Không được chi phối：Hình ảnhBố cục",
        )
        episode = voice.bound_episode(self.project, audio_line=flexible_line)
        self.assertEqual(check.validate_episode(episode, self.project), [])

    def test_image_reference_rejects_plan_and_pending_tokens_while_allowing_benign_notes(self) -> None:
        base_img = (self.episode / "Prompt ảnh.md").read_text(encoding="utf-8")
        # Baseline example already has benign `Không có tham chiếu ngoài；三视图…` notes.
        self.assertEqual(self.errors(), [])

        for bad_ref in (
            "- Tham chiếu: PLAN-ABA-01（Thứ tự：1）· SHOT-EP001-001《Ly trà bị siết chặt》（Vai trò：Ngoại hình；Chi phối：Ngoại hình；Không được chi phối：Hành động）",
            "- Tham chiếu: Không（Ảnh tham chiếu cần bổ sung：定妆照）",
            "- Tham chiếu: Không có tham chiếu ngoài；Ảnh tham chiếu cần bổ sung：Vai diễn定妆照",
            "- Tham chiếu: Không có tham chiếu ngoài;Ảnh tham chiếu cần bổ sung: Vai diễn定妆照",
            "- Tham chiếu: ref-low-01（Thứ tự：1）· Đầu vào/Tham chiếu/定妆.png《定妆》（Vai trò：Ngoại hình；Chi phối：Ngoại hình；Không được chi phối：Hành động）",
        ):
            with self.subTest(bad_ref=bad_ref):
                mutated = base_img.replace(
                    "- Tham chiếu: Không có tham chiếu ngoài; Ba góc nhìn phải thống nhất khuôn mặt, tỷ lệ chiều cao và chi tiết trang phục.",
                    bad_ref,
                    1,
                )
                (self.episode / "Prompt ảnh.md").write_text(mutated, encoding="utf-8")
                errs = self.errors()
                self.assertTrue(errs, f"expected errors for {bad_ref}")
        (self.episode / "Prompt ảnh.md").write_text(base_img, encoding="utf-8")

    def test_delivery_group_enforces_pending_ref_gate_and_validates_audio_references(self) -> None:
        from tests import test_voice_reference_binding as voice

        opus_rel = "Đầu vào/Âm thanh/Giang ThầnÂm sắc.opus"
        episode = voice.bound_episode(self.project, voice_path=opus_rel)
        opus_voice = self.project / opus_rel
        opus_voice.write_bytes(b"OggS")
        self.assertEqual(check.validate_episode(episode, self.project), [])

        videos_path = episode / "Prompt video.md"
        base_videos = videos_path.read_text(encoding="utf-8")
        group_with_pending = (
            base_videos
            + "\n## GROUP-EP001-01 · 双镜测试\n"
            + "- Thành viên: MOTION-EP001-011、MOTION-EP001-012\n"
            + "- Thời lượng: 5s\n"
            + "- Ảnh tham chiếu đầu vào: Không（Ảnh tham chiếu cần bổ sung：走廊Quay người thật图）\n"
            + f"- Âm thanh tham chiếu: REF-VOICE-G1（Thứ tự：1）· {opus_rel}《Giang Thần声线》"
            "（Vai trò：Âm sắc；Vai diễn：Giang Thần；Chi phối：Âm sắc；Không được chi phối：Lời thoại）\n\n"
            + "### Prompt có thể sao chép\n"
            + '> @Âm thanh1 Jiangchen in a pine-green lapel service jacket presses his index finger onto the closed laptop and says, “Tuần sau, đoàn ta đứng đầu bảng。”\n'
        )
        videos_path.write_text(group_with_pending, encoding="utf-8")
        partial_errors = check.validate_episode(episode, self.project, partial=True)
        self.assertEqual(partial_errors, [])
        full_errors = check.validate_episode(episode, self.project, partial=False)
        self.assertTrue(
            any("GROUP-EP001-01" in err and "Còn ảnh tham chiếu cần bổ sung" in err for err in full_errors),
            full_errors,
        )

        group_resolved = group_with_pending.replace(
            "- Ảnh tham chiếu đầu vào: Không（Ảnh tham chiếu cần bổ sung：走廊Quay người thật图）\n",
            "- Ảnh tham chiếu đầu vào: PLAN-G1-01（Thứ tự：1）· SHOT-EP001-011《Trà lạnh》（Vai trò：Khung hình đầu；Chi phối：Bố cục；Không được chi phối：Hành động）\n",
        )
        videos_path.write_text(group_resolved, encoding="utf-8")
        self.assertEqual(check.validate_episode(episode, self.project, partial=False), [])

        group_bad_audio = group_resolved.replace(opus_rel, "Đầu vào/Âm thanh/不存在.opus")
        videos_path.write_text(group_bad_audio, encoding="utf-8")
        audio_errors = check.validate_episode(episode, self.project, partial=False)
        self.assertTrue(
            any("GROUP-EP001-01" in err and "不存在.opus" in err for err in audio_errors),
            audio_errors,
        )

    def test_html_comments_emphasized_keys_per_scene_blocking_and_screenplay_grammar(self) -> None:
        # Per-scene blocking between SHOT sections + HTML comment outside fences + trailing ## Ghi chú thêm
        board_path = self.episode / "Phân cảnh.md"
        board = board_path.read_text(encoding="utf-8")
        board = "<!--\n## SHOT-EP001-999 · 废弃Cú máy\n- Nguồn: EP999-SC999\n-->\n" + board
        board = board.replace(
            "## SHOT-EP001-002",
            "## Bố trí cảnh · EP001-SC001 · 茶水间补充\n- 站位：门内对峙\n- Trục: 南北向\n- 视线：互视\n\n## SHOT-EP001-002",
            1,
        )
        board_path.write_text(board, encoding="utf-8")

        visual_path = self.episode / "Thiết kế hình ảnh.md"
        visual = visual_path.read_text(encoding="utf-8")
        visual = visual.replace("- Tên dùng trong prompt: ", "- **Tên dùng trong prompt**：", 1)
        visual = visual.replace("- Khóa liên tục: ", "- **Khóa liên tục**：", 1)
        visual += "\n## Ghi chú thêm\n这里写审片备忘，不应并入上一条Thiết kế。\n"
        visual_path.write_text(visual, encoding="utf-8")

        script_path = self.episode / "Kịch bản.md"
        base_script = script_path.read_text(encoding="utf-8")
        # `Nội/Ngoại` scene space is valid
        script_path.write_text(
            base_script.replace("EP001-SC001 Nội ·", "EP001-SC001 Nội/Ngoại ·", 1),
            encoding="utf-8",
        )
        self.assertEqual(self.errors(), [])

        # Malformed `## EP001-SC...` heading is caught with `Nội/Ngoại` in diagnostic
        script_path.write_text(
            base_script + "\n## EP001-SC099 走廊夜戏\n\nGiang Thần：谁？\n",
            encoding="utf-8",
        )
        bad_heading_errors = self.errors()
        self.assertTrue(
            any("EP001-SC099" in err and "Nội/Ngoại" in err for err in bad_heading_errors),
            bad_heading_errors,
        )
        script_path.write_text(base_script, encoding="utf-8")

        # Strict `### Prompt có thể sao chép` heading rejects `### Prompt chung có thể sao chép`
        videos_path = self.episode / "Prompt video.md"
        base_videos = videos_path.read_text(encoding="utf-8")
        videos_path.write_text(
            base_videos.replace("### Prompt có thể sao chép", "### Prompt chung có thể sao chép", 1),
            encoding="utf-8",
        )
        heading_errors = self.errors()
        self.assertTrue(
            any("Prompt có thể sao chép" in err for err in heading_errors),
            heading_errors,
        )

        # ASCII-colon foreign dialogue is recognized in `_screenplay_dialogue`
        speakers = check._screenplay_dialogue(
            "<!-- 场记注释 -->\n## EP001-SC001 Ngoại · Pier · Đêm\n\nElena: Stay back.\n\n12:30 灯亮。\n"
        )
        self.assertEqual(speakers, {"Elena"})

    def test_crlf_and_utf8_bom_normalize_across_all_episode_documents_and_helpers(self) -> None:
        videos_path = self.episode / "Prompt video.md"
        videos_path.write_text(
            videos_path.read_text(encoding="utf-8")
            + "\n## GROUP-EP001-01 · 双镜测试\n"
            + "- Thành viên: MOTION-EP001-011、MOTION-EP001-012\n"
            + "- Thời lượng: 5s\n"
            + "- Ảnh tham chiếu đầu vào: PLAN-G1-01（Thứ tự：1）· SHOT-EP001-011《Trà lạnh》（Vai trò：Khung hình đầu；Chi phối：Bố cục；Không được chi phối：Hành động）\n\n"
            + "### Prompt có thể sao chép\n"
            + '> Jiangchen in a pine-green lapel service jacket presses his index finger onto the closed laptop and says, “Tuần sau, đoàn ta đứng đầu bảng。”\n',
            encoding="utf-8",
        )
        for name in ("Kịch bản.md", "Thiết kế hình ảnh.md", "Phân cảnh.md", "Prompt ảnh.md", "Prompt video.md"):
            path = self.episode / name
            crlf_bom = "\ufeff" + path.read_text(encoding="utf-8").replace("\n", "\r\n")
            path.write_bytes(crlf_bom.encode("utf-8"))
        self.assertEqual(self.errors(), [])

        raw_visual = (self.episode / "Thiết kế hình ảnh.md").read_bytes().decode("utf-8")
        helper_errs: list[str] = []
        entries = check._visual_entries(raw_visual, helper_errs)
        locks = check._continuity_locks(raw_visual, helper_errs)
        self.assertEqual(helper_errs, [])
        self.assertTrue(any(entry.name == "Giang Thần" for entry in entries))
        self.assertTrue(any(lock.lock_id == "LOCK-JIANGCHEN-DRESS" for lock in locks))

    def test_inside_resolves_relative_and_symlinked_project_roots(self) -> None:
        from tests import test_voice_reference_binding as voice

        episode = voice.bound_episode(self.project)
        with tempfile.TemporaryDirectory() as link_parent:
            symlink_root = Path(link_parent) / "linked_project"
            try:
                symlink_root.symlink_to(self.project, target_is_directory=True)
            except (OSError, NotImplementedError) as exc:
                self.skipTest(f"symlinks unavailable: {exc}")
            self.assertEqual(
                check.validate_episode(symlink_root / "Tập phim/EP001", symlink_root),
                [],
            )

        previous_cwd = Path.cwd()
        try:
            os.chdir(self.project)
            self.assertEqual(
                check.validate_episode(Path("Tập phim/EP001"), Path(".")),
                [],
            )
        finally:
            os.chdir(previous_cwd)

        with tempfile.TemporaryDirectory() as outside_dir:
            outside_file = Path(outside_dir) / "outside.png"
            outside_file.write_bytes(b"PNG")
            escaped_link = self.project / "Đầu vào/Ảnh tham chiếu/越界软链.png"
            try:
                escaped_link.symlink_to(outside_file)
            except (OSError, NotImplementedError) as exc:
                self.skipTest(f"symlinks unavailable: {exc}")
            board_path = episode / "Phân cảnh.md"
            board_path.write_text(
                board_path.read_text(encoding="utf-8").replace(
                    voice.PICTURE_PATH, "Đầu vào/Ảnh tham chiếu/越界软链.png", 1
                ),
                encoding="utf-8",
            )
            escape_errors = check.validate_episode(episode, self.project)
            self.assertTrue(
                any("đường dẫn vượt ra ngoài thư mục gốc dự án" in err for err in escape_errors), escape_errors
            )

    def test_cast_lines_in_screenplay_do_not_swallow_dialogue_or_create_fake_speaker(self) -> None:
        raw = (
            "# EP001\n\n"
            "Nhân vật：许棠、顾沉\n\n"
            "## EP001-SC001 Nội · 走廊 · Đêm\n"
            "- **Nhân vật：**许棠、顾沉\n"
            "许棠：站住。\n"
        )
        speakers = check._screenplay_dialogue(raw)
        self.assertEqual(speakers, {"许棠"})

        script_path = self.episode / "Kịch bản.md"
        base = script_path.read_text(encoding="utf-8")
        injected = "Nhân vật：Giang Thần、Chu Bạc Sâm\n\n" + base.replace(
            "## EP001-SC001 Nội · Phòng phó trưởng đoàn · Ngày\n",
            "## EP001-SC001 Nội · Phòng phó trưởng đoàn · Ngày\n- **Nhân vật：**Giang Thần、Chu Bạc Sâm\n",
            1,
        )
        script_path.write_text(injected, encoding="utf-8")
        self.assertEqual(self.errors(), [])

    def test_scene_heading_spacing_unclosed_comments_inline_code_and_emphasized_fields(self) -> None:
        script_path = self.episode / "Kịch bản.md"
        base_script = script_path.read_text(encoding="utf-8")

        # Missing separator between SC001 and Nội is rejected.
        script_path.write_text(
            base_script.replace("EP001-SC001 Nội ·", "EP001-SC001Nội ·", 1),
            encoding="utf-8",
        )
        self.assertTrue(any("Tiêu đề cảnh phải được viết" in err for err in self.errors()))

        # Malformed H2 in Kịch bản.md without SC<digits> is rejected instead of slipping through.
        script_path.write_text(base_script + "\n## 幕间过渡\n\n走廊灯暗。\n", encoding="utf-8")
        self.assertTrue(any("幕间过渡" in err and "Tiêu đề cảnh phải được viết" in err for err in self.errors()))
        script_path.write_text(base_script, encoding="utf-8")

        # Inline backtick code span containing `<!--` does not strip subsequent sections,
        # while an unclosed `<!--` outside fences/copyable blocks reports a clear error.
        visual_path = self.episode / "Thiết kế hình ảnh.md"
        base_visual = visual_path.read_text(encoding="utf-8")
        visual_with_code = (
            base_visual.replace(
                "- Tên dùng trong prompt: Jiangchen",
                "- ***Tên dùng trong prompt***：\u3000Jiangchen",
                1,
            ).replace(
                "- Tên dùng trong prompt: Zhoubosen",
                "- **Tên dùng trong prompt：**Zhoubosen",
                1,
            )
            + "\n## Ghi chú thêm\n- Ghi chú: 保留行内 `` `<!-- 字面量` `` Ký hiệu。\n- 12:00 走廊换灯。\n"
        )
        visual_path.write_text(visual_with_code, encoding="utf-8")
        self.assertEqual(self.errors(), [])

        field_errs: list[str] = []
        parsed_fields = check._fields(
            "- **甲**与**乙**：并列项\n- 12:00 准点打卡\n- ***标识***：OK\n",
            owner="TEST",
            errors=field_errs,
        )
        self.assertEqual(field_errs, [])
        self.assertEqual(parsed_fields.get("**甲**与**乙**"), "并列项")
        self.assertEqual(parsed_fields.get("标识"), "OK")
        self.assertNotIn("12", parsed_fields)

        visual_path.write_text(visual_with_code + "\n<!-- 未闭合注释\n", encoding="utf-8")
        unclosed_errors = self.errors()
        self.assertTrue(
            any("Thiết kế hình ảnh.md" in err and "Chú thích HTML chưa đóng" in err for err in unclosed_errors),
            unclosed_errors,
        )

    def test_soft_gate_cli_prints_warnings_and_exits_zero_without_hard_errors(self) -> None:
        visual_path = self.episode / "Thiết kế hình ảnh.md"
        visual_path.write_text(
            re.sub(r"^- Tên dùng trong prompt: [^\n]*\n", "", visual_path.read_text(encoding="utf-8"), flags=re.MULTILINE),
            encoding="utf-8",
        )
        result = check.validate_episode_with_warnings(self.episode, self.project)
        self.assertEqual(result.errors, [])
        self.assertTrue(result.warnings)
        texts = {name: (self.episode / name).read_text(encoding="utf-8") for name in check.REQUIRED_DOCUMENTS}
        self.assertEqual(check.collect_warnings(texts, self.project), result.warnings)

        cli = subprocess.run(
            [
                sys.executable,
                str(ROOT / "skills/short-drama/scripts/creator_markdown_check.py"),
                str(self.episode),
                "--project-root",
                str(self.project),
            ],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(cli.returncode, 0, cli.stdout + cli.stderr)
        self.assertIn("WARNING:", cli.stdout)
        self.assertIn("OK:", cli.stdout)

    def test_image_reference_accepts_parenthetical_none_and_tail_frame_catches_extra_spaces(self) -> None:
        base_img = (self.episode / "Prompt ảnh.md").read_text(encoding="utf-8")
        for ok_ref in (
            "- Tham chiếu: Không（Văn bản thành ảnh）",
            "- Tham chiếu: Không（Văn bản thành ảnh）。",
            "- Tham chiếu: Không có tham chiếu ngoài（首次建卡）",
            "- Tham chiếu: Không có tham chiếu ngoài（首次建卡）；三视图保持同一脸型。",
            "- Tham chiếu: Không(pure t2i)",
        ):
            with self.subTest(ok_ref=ok_ref):
                mutated = base_img.replace(
                    "- Tham chiếu: Không có tham chiếu ngoài; Ba góc nhìn phải thống nhất khuôn mặt, tỷ lệ chiều cao và chi tiết trang phục.",
                    ok_ref,
                    1,
                )
                (self.episode / "Prompt ảnh.md").write_text(mutated, encoding="utf-8")
                self.assertEqual(self.errors(), [])
        (self.episode / "Prompt ảnh.md").write_text(base_img, encoding="utf-8")

        base_board = (self.episode / "Phân cảnh.md").read_text(encoding="utf-8")
        for heading in ("###  Prompt khung cuối", "###\u3000Prompt khung cuối", "###\tPrompt khung cuối"):
            with self.subTest(heading=repr(heading)):
                mutated_board = base_board.replace(
                    "## SHOT-EP001-002",
                    f"{heading}\n\n## SHOT-EP001-002",
                    1,
                )
                (self.episode / "Phân cảnh.md").write_text(mutated_board, encoding="utf-8")
                errs = self.errors()
                self.assertTrue(
                    any("SHOT-EP001-001" in err and "Prompt khung cuối" in err for err in errs),
                    errs,
                )

    def test_music_sections_validate_cleanly_and_dead_helpers_are_removed(self) -> None:
        for removed in ("_HTML_COMMENT_RE", "_han_key", "_LEADING_LANG_TAG_RE", "_dialogue_key", "SpokenLine", "VisualBasis"):
            self.assertFalse(hasattr(check, removed), removed)

        videos_path = self.episode / "Prompt video.md"
        base_video = videos_path.read_text(encoding="utf-8")
        music_section = (
            "\n## MUSIC-EP001-01 · 办公室悬念铺底\n"
            "- Vai trò: 对峙铺底\n"
            "- Khoảng: SHOT-EP001-001 至 SHOT-EP001-005\n"
            "- Thời lượng: 15s\n\n"
            "### Prompt có thể sao chép\n"
            "> Minimalist tense cello pulse, dry room resonance, no vocals.\n"
        )
        videos_path.write_text(base_video + music_section, encoding="utf-8")
        self.assertEqual(self.errors(), [])

        videos_path.write_text(base_video + music_section + music_section, encoding="utf-8")
        self.assertIn("Prompt video.md: MUSIC Tiêu đề ID bị trùng", self.errors())

        videos_path.write_text(
            base_video + "\n## MUSIC-EP001-02 · 空Prompt\n- Vai trò: 过场\n\n### Prompt có thể sao chép\n\n",
            encoding="utf-8",
        )
        errs = self.errors()
        self.assertTrue(any("MUSIC-EP001-02" in err and "Prompt có thể sao chép" in err for err in errs), errs)


if __name__ == "__main__":
    unittest.main()
