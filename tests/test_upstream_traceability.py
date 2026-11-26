"""Each stage has to stay traceable to the artifact the creator accepted.

Two reports from the same creator, two days apart, are one complaint: a
downstream document does not carry a resolvable reference to the upstream one.
Issue #101 asks for the video prompt to name the pictures a shot sends without
the suite first producing them; issue #100 asks the storyboard to cut the
accepted screenplay rather than re-write it. Both are checked here.
"""

from __future__ import annotations

import importlib.util
import shutil
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EPISODE = ROOT / "examples/creator-first/EP001"
EXPLICIT_TEXT_TO_VIDEO = "Không (Văn bản thành video)."


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


creator_markdown_check = load_module(
    "traceability_creator_check",
    ROOT / "skills/short-drama/scripts/creator_markdown_check.py",
)
production_tool = load_module(
    "traceability_production",
    ROOT / "skills/short-drama-produce/scripts/production_tool.py",
)

# The shot this plan belongs to opens on Zhou Bosen's hand gripping a glass tumbler, so its
# start frame is the shot's own keyframe and its identity anchor is his character board.
CREATOR_SUPPLIED_PLAN = (
    "PLAN-SHOT-START（Thứ tự：1）· SHOT-EP001-001《本镜Khung đầu》"
    "（Vai trò：Khung hình đầu；Chi phối：Khởi đầuBố cục、手部Vị trí；Không được chi phối：后续Hành động、终态）；"
    "PLAN-ZHOUBOSEN（Thứ tự：2）· IMG-ZHOUBOSEN-SHEET《Bảng nhân vật Chu Bạc Sâm》"
    "（Vai trò：Ngoại hình；Chi phối：手型、Tập này常服；Không được chi phối：Bố cục、Hành động）"
)


class EpisodeFixture(unittest.TestCase):
    """A scratch copy of the shipped episode that individual tests mutate."""

    def episode(self, directory: str) -> tuple[Path, Path]:
        project = Path(directory)
        episode = project / "Tập phim/EP001"
        shutil.copytree(EPISODE, episode)
        return project, episode

    def edit(self, path: Path, old: str, new: str, count: int = 1) -> None:
        document = path.read_text(encoding="utf-8")
        self.assertIn(old, document)
        path.write_text(document.replace(old, new, count), encoding="utf-8")

    def bind(self, episode: Path, declaration: str) -> None:
        """Put one declaration on the first shot and its motion, as the contract requires."""
        for name in ("Phân cảnh.md", "Prompt video.md"):
            self.edit(
                episode / name,
                f"- Ảnh tham chiếu đầu vào: {EXPLICIT_TEXT_TO_VIDEO}",
                f"- Ảnh tham chiếu đầu vào: {declaration}",
            )
        self.edit(episode / "Prompt video.md", "- Cách tạo: Văn bản thành video", "- Cách tạo: Ảnh thành video")


class CreatorSuppliedReferenceTests(EpisodeFixture):
    """Issue #101: pictures made outside the project still have to be nameable."""

    def test_a_plan_reaches_a_final_image_to_video_prompt_with_no_files(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            self.bind(episode, CREATOR_SUPPLIED_PLAN)

            self.assertEqual(creator_markdown_check.validate_episode(episode, project), [])
            self.assertEqual(
                list((project / "Tập phim/EP001/Kết quả sản xuất").glob("**/*.png")),
                [],
                "the plan must not require a single produced file",
            )

    def test_a_plan_is_image_conditioned_rather_than_text_to_video(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            self.bind(episode, CREATOR_SUPPLIED_PLAN)
            self.edit(episode / "Prompt video.md", "- Cách tạo: Ảnh thành video", "- Cách tạo: Văn bản thành video")

            errors = creator_markdown_check.validate_episode(episode, project)
            self.assertTrue(any("Cách tạo phải là Ảnh thành video" in error for error in errors), errors)
            self.assertFalse(
                any("tự chuyển sang Văn bản thành video" in error for error in errors),
                "a declared plan is a choice, not an unanswered gap",
            )

    def test_a_plan_still_blocks_while_a_real_gap_remains(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            self.bind(episode, CREATOR_SUPPLIED_PLAN + "；Ảnh tham chiếu cần bổ sung：夜间走廊地理")

            errors = creator_markdown_check.validate_episode(episode, project)
            self.assertTrue(
                any("Còn ảnh tham chiếu cần bổ sung" in error for error in errors), errors
            )

    def test_a_gap_list_may_name_an_entry_in_brackets(self) -> None:
        """A live run wrote 「Giang ThầnNhân vật图（IMG-...）」 and got a REF-syntax error.

        Its obvious repair is deleting the gap clause, which restores the silent
        text-to-video downgrade the contract exists to prevent.
        """
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            gap = "Không（Ảnh tham chiếu cần bổ sung：Giang ThầnNhân vật图（IMG-JIANGCHEN-SHEET）、本镜Khung hình đầu）"
            for name in ("Phân cảnh.md", "Prompt video.md"):
                self.edit(
                    episode / name,
                    f"- Ảnh tham chiếu đầu vào: {EXPLICIT_TEXT_TO_VIDEO}",
                    f"- Ảnh tham chiếu đầu vào: {gap}",
                )

            errors = creator_markdown_check.validate_episode(episode, project)
            self.assertTrue(
                any("Còn ảnh tham chiếu cần bổ sung" in error for error in errors), errors
            )
            self.assertFalse(
                any("đầy đủ REF theo đúng cú pháp" in error for error in errors),
                "the gap list is prose, not a malformed slot",
            )

    def test_a_plan_slot_must_locate_an_entry_that_exists(self) -> None:
        cases = {
            "missing image board": (
                CREATOR_SUPPLIED_PLAN.replace("IMG-ZHOUBOSEN-SHEET", "IMG-NOT-THERE"),
                "PLAN trỏ đến mục IMG không tồn tại",
            ),
            "missing shot": (
                CREATOR_SUPPLIED_PLAN.replace("SHOT-EP001-001《", "SHOT-EP001-404《"),
                "PLAN trỏ đến mục SHOT không tồn tại",
            ),
            "label drifted from the board": (
                CREATOR_SUPPLIED_PLAN.replace("《Bảng nhân vật Chu Bạc Sâm》", "《另一个名字》"),
                "Tên trong PLAN không khớp với tiêu đề IMG",
            ),
            "file path instead of an entry": (
                "PLAN-X（Thứ tự：1）· Đầu vào/Ảnh tham chiếu/Giang Thần.png《Giang Thần定妆照》"
                "（Vai trò：Ngoại hình；Chi phối：脸型；Không được chi phối：Bố cục）",
                "đầy đủ PLAN theo đúng cú pháp",
            ),
            "purpose outside the closed set": (
                CREATOR_SUPPLIED_PLAN.replace("（Vai trò：Ngoại hình；", "（Vai trò：全Tham chiếu；"),
                "PLAN có Vai trò ngoài danh sách cho phép",
            ),
            # Production binds each picture once, so naming the same entry in a
            # second slot is a declaration no job can match.
            "same entry in two slots": (
                CREATOR_SUPPLIED_PLAN.replace(
                    "IMG-ZHOUBOSEN-SHEET《Bảng nhân vật Chu Bạc Sâm》", "SHOT-EP001-001《本镜Khung đầu》"
                ),
                "PLAN chỉ được khai báo một lần cho mỗi ảnh: SHOT-EP001-001",
            ),
            "attach order not contiguous": (
                CREATOR_SUPPLIED_PLAN.replace("（Thứ tự：2）", "（Thứ tự：4）"),
                "PLAN phải được đánh số liên tiếp từ 1, không trùng số",
            ),
        }
        for label, (declaration, expected) in cases.items():
            with self.subTest(case=label), tempfile.TemporaryDirectory() as directory:
                project, episode = self.episode(directory)
                self.bind(episode, declaration)

                errors = creator_markdown_check.validate_episode(episode, project)
                self.assertTrue(any(expected in error for error in errors), errors)

    def test_a_plan_and_a_real_file_can_share_one_declaration(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            reference = project / "Đầu vào/Ảnh tham chiếu/Giang Thần定妆.png"
            reference.parent.mkdir(parents=True)
            reference.write_bytes(b"structural fixture")
            mixed = (
                "REF-JIANGCHEN-LOOK（Thứ tự：1）· Đầu vào/Ảnh tham chiếu/Giang Thần定妆.png《Giang Thần定妆照》"
                "（Vai trò：Ngoại hình；Chi phối：脸型、体态；Không được chi phối：Bố cục、Hành động）；"
                "PLAN-SHOT-START（Thứ tự：2）· SHOT-EP001-001《本镜Khung đầu》"
                "（Vai trò：Khung hình đầu；Chi phối：Khởi đầuBố cục；Không được chi phối：后续Hành động）"
            )
            self.bind(episode, mixed)

            self.assertEqual(creator_markdown_check.validate_episode(episode, project), [])

    def test_a_start_frame_plan_can_reuse_an_earlier_existing_shot(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            self.bind(
                episode,
                CREATOR_SUPPLIED_PLAN.replace("SHOT-EP001-001《", "SHOT-EP001-003《"),
            )

            self.assertEqual(
                creator_markdown_check.validate_episode(episode, project), []
            )

    def test_a_real_file_named_like_a_slot_is_still_a_real_file(self) -> None:
        """`ref-` and `plan-` occur in ordinary filenames; only a slot head is a slot."""
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            reference = project / "Đầu vào/Ảnh tham chiếu/ref-plan-Giang Thần.png"
            reference.parent.mkdir(parents=True)
            reference.write_bytes(b"structural fixture")
            self.bind(
                episode,
                "REF-JIANGCHEN（Thứ tự：1）· Đầu vào/Ảnh tham chiếu/ref-plan-Giang Thần.png《Giang Thần定妆照》"
                "（Vai trò：Ngoại hình；Chi phối：脸型、体态；Không được chi phối：Bố cục、Hành động）",
            )

            self.assertEqual(creator_markdown_check.validate_episode(episode, project), [])
            self.assertEqual(
                production_tool._markdown_reference_bindings(
                    "## SHOT-EP001-001 · 年轻的手\n"
                    "- Ảnh tham chiếu đầu vào: REF-JIANGCHEN（Thứ tự：1）· Đầu vào/Ảnh tham chiếu/ref-plan-Giang Thần.png"
                    "《Giang Thần定妆照》（Vai trò：Ngoại hình；Chi phối：脸型；Không được chi phối：Bố cục）\n",
                    field_name="Ảnh tham chiếu đầu vào",
                )[0]["path"],
                "Đầu vào/Ảnh tham chiếu/ref-plan-Giang Thần.png",
            )

    def test_a_plan_does_not_close_the_road_to_rendering_the_start_frame(self) -> None:
        """Phân cảnh.md renders a shot's own keyframe; that job never sends these pictures."""
        section = (
            "## SHOT-EP001-001 · 年轻的手\n"
            f"- Ảnh tham chiếu đầu vào: {CREATOR_SUPPLIED_PLAN}\n"
        )
        self.assertEqual(
            production_tool._markdown_reference_bindings(
                section, field_name="Ảnh tham chiếu đầu vào", creator_supplied_ok=True
            ),
            [],
        )

    def test_a_plan_cannot_be_sent_to_production(self) -> None:
        """The suite holds no file for these pictures, so a job would be a lie."""
        section = (
            "## SHOT-EP001-001 · 年轻的手\n"
            f"- Ảnh tham chiếu đầu vào: {CREATOR_SUPPLIED_PLAN}\n"
        )
        with self.assertRaises(ValueError) as raised:
            production_tool._markdown_reference_bindings(
                section, field_name="Ảnh tham chiếu đầu vào"
            )
        self.assertIn("PLAN", str(raised.exception))


class StoryboardFollowsTheScreenplayTests(EpisodeFixture):
    """Issue #100: the storyboard cuts the accepted screenplay, it does not revise it."""

    def test_a_shot_source_must_name_a_real_scene(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            self.edit(episode / "Phân cảnh.md", "- Nguồn: EP001-SC001", "- Nguồn: EP001-SC099")

            errors = creator_markdown_check.validate_episode(episode, project)
            self.assertTrue(
                any("cảnh nguồn không tồn tại trong «Kịch bản.md»trong: EP001-SC099" in error for error in errors),
                errors,
            )

    def test_a_shot_without_a_source_is_an_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            self.edit(episode / "Phân cảnh.md", "- Nguồn: EP001-SC001\n", "")

            errors = creator_markdown_check.validate_episode(episode, project)
            self.assertTrue(any("thiếu trường Nguồn" in error for error in errors), errors)

    def test_a_source_quote_may_contain_its_own_commas(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            self.edit(
                episode / "Phân cảnh.md",
                "- Nguồn: EP001-SC001",
                "- Nguồn: EP001-SC001（“一只粗手死死攥着Ly trà thủy tinh，杯里的Trà lạnh在抖。”）",
            )

            self.assertEqual(creator_markdown_check.validate_episode(episode, project), [])

    def test_an_omission_reason_may_contain_a_colon(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            screenplay = episode / "Kịch bản.md"
            screenplay.write_text(
                screenplay.read_text(encoding="utf-8")
                + "\n## EP001-SC090 Nội · 走廊 · Đêm\n\nGiang Thần停步。\n",
                encoding="utf-8",
            )
            self.edit(
                episode / "Phân cảnh.md",
                "# EP001 Phân cảnh\n",
                "# EP001 Phân cảnh\n\n- Cảnh không quay:EP001-SC090（Lý do：与 SC002 重复:同一个Hành động）\n",
            )

            self.assertEqual(creator_markdown_check.validate_episode(episode, project), [])

    def test_a_season_scoped_scene_id_still_resolves(self) -> None:
        """`EP001-SC001` is the documented shape; a scoped id is still one id."""
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            for name in ("Kịch bản.md", "Phân cảnh.md"):
                path = episode / name
                path.write_text(
                    path.read_text(encoding="utf-8").replace("EP001-SC", "S01-EP001-SC"),
                    encoding="utf-8",
                )

            self.assertEqual(creator_markdown_check.validate_episode(episode, project), [])

    def test_a_scene_nobody_films_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            screenplay = episode / "Kịch bản.md"
            screenplay.write_text(
                screenplay.read_text(encoding="utf-8")
                + "\n## EP001-SC090 Nội · 走廊 · Đêm\n\nGiang Thần在门口停了一下。\n",
                encoding="utf-8",
            )

            errors = creator_markdown_check.validate_episode(episode, project)
            self.assertTrue(
                any("Không gian cảnh EP001-SC090 chưa có cú máy tương ứng" in error for error in errors), errors
            )

    def test_a_deliberate_omission_is_recorded_and_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            screenplay = episode / "Kịch bản.md"
            screenplay.write_text(
                screenplay.read_text(encoding="utf-8")
                + "\n## EP001-SC090 Nội · 走廊 · Đêm\n\nGiang Thần在门口停了一下。\n",
                encoding="utf-8",
            )
            self.edit(
                episode / "Phân cảnh.md",
                "# EP001 Phân cảnh\n",
                "# EP001 Phân cảnh\n\n- Cảnh không quay: EP001-SC090（Lý do：纯过场，Cảm xúc由Cú máy trước的Điểm cuối承担）\n",
            )

            self.assertEqual(creator_markdown_check.validate_episode(episode, project), [])

    def test_an_omission_without_a_reason_does_not_pass(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            self.edit(
                episode / "Phân cảnh.md",
                "# EP001 Phân cảnh\n",
                "# EP001 Phân cảnh\n\n- Cảnh không quay: EP001-SC001\n",
            )

            errors = creator_markdown_check.validate_episode(episode, project)
            self.assertTrue(
                any("Số lần quay phim chưa thực hiện phải được ghi là" in error for error in errors), errors
            )

    def test_a_source_may_carry_a_short_quote_after_the_scene_id(self) -> None:
        """《Cú máy手艺》 asks for the id plus a short quote, so the field must take both."""
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            self.edit(
                episode / "Phân cảnh.md",
                "- Nguồn: EP001-SC001",
                "- Nguồn: EP001-SC001（“Bộ đội tên lửa à? Bốn tài khoản cộng lại chắc được bốn người theo dõi nhỉ。”）",
            )

            self.assertEqual(creator_markdown_check.validate_episode(episode, project), [])

    def test_an_omission_line_inside_a_shot_does_not_pass_unnoticed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            screenplay = episode / "Kịch bản.md"
            screenplay.write_text(
                screenplay.read_text(encoding="utf-8")
                + "\n## EP001-SC090 Nội · 走廊 · Đêm\n\nGiang Thần在门口停了一下。\n",
                encoding="utf-8",
            )
            self.edit(
                episode / "Phân cảnh.md",
                "- Nguồn: EP001-SC001",
                "- Cảnh không quay: EP001-SC090（Lý do：纯过场）\n- Nguồn: EP001-SC001",
            )

            errors = creator_markdown_check.validate_episode(episode, project)
            self.assertTrue(
                any("Ghi Cảnh không quay trước mục SHOT đầu tiên" in error for error in errors), errors
            )

    def test_a_scene_cannot_be_both_filmed_and_omitted(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            self.edit(
                episode / "Phân cảnh.md",
                "# EP001 Phân cảnh\n",
                "# EP001 Phân cảnh\n\n- Cảnh không quay: EP001-SC001（Lý do：改由Lời dẫn交代）\n",
            )

            errors = creator_markdown_check.validate_episode(episode, project)
            self.assertTrue(
                any("Ghi cả liên kết với khung hình và ghi là chưa thực hiện" in error for error in errors), errors
            )


class CopyableDialogueTests(EpisodeFixture):
    """Quoted screenplay lines and short in-frame labels pass cleanly."""

    ORIGINAL = "No extra hands, no camera shake, no text."

    def test_a_line_quoted_from_the_screenplay_passes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            self.edit(
                episode / "Prompt video.md",
                self.ORIGINAL,
                'He says in Chinese, "Tuần sau, đoàn ta đứng đầu bảng。" No extra hands, no text.',
            )

            self.assertEqual(creator_markdown_check.validate_episode(episode, project), [])

    def test_punctuation_choices_do_not_decide_identity(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            self.edit(
                episode / "Prompt video.md",
                self.ORIGINAL,
                'He says in Chinese, "Tuần sau đứng đầu bảng是我们团" No extra hands, no text.',
            )

            self.assertEqual(creator_markdown_check.validate_episode(episode, project), [])

    def test_on_screen_text_the_storyboard_designed_is_accepted(self) -> None:
        """Phân cảnh.md is an accepted upstream document, so its own text counts."""
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            self.edit(
                episode / "Phân cảnh.md",
                "- Âm thanh: Tiếng nền văn phòng; Một câu của Giang Thần VO.",
                "- Âm thanh: Tiếng nền văn phòng；Một câu của Giang Thần VO。屏幕显示「本月新增粉丝零」。",
            )
            self.edit(
                episode / "Prompt video.md",
                self.ORIGINAL,
                'The screen reads "本月新增粉丝零". No extra hands, no text.',
            )

            self.assertEqual(creator_markdown_check.validate_episode(episode, project), [])

    def test_a_short_in_frame_label_is_not_treated_as_dialogue(self) -> None:
        """Signage of two or three characters is the false-positive case, so it stays out."""
        with tempfile.TemporaryDirectory() as directory:
            project, episode = self.episode(directory)
            self.edit(
                episode / "Prompt video.md",
                self.ORIGINAL,
                'A banner reads "出口". No extra hands, no text.',
            )

            self.assertEqual(creator_markdown_check.validate_episode(episode, project), [])


if __name__ == "__main__":
    unittest.main()
