import importlib.util
import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path
from typing import Any

SUITE = Path(__file__).resolve().parents[1]
SCRIPT = SUITE / "skills/short-drama/scripts/project_tool.py"
SPEC = importlib.util.spec_from_file_location("short_drama_project_tool", SCRIPT)
assert SPEC and SPEC.loader
project_tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(project_tool)

CORE = SUITE / "skills/short-drama"


class LanguageTagTests(unittest.TestCase):
    def test_well_formed_tags_are_accepted_and_trimmed(self) -> None:
        for value, expected in (
            ("zh-CN", "zh-CN"),
            (" en ", "en"),
            ("ko", "ko"),
            ("zh-Hant-TW", "zh-Hant-TW"),
        ):
            with self.subTest(value=value):
                self.assertEqual(
                    project_tool.normalize_language_tag(value, field="language"),
                    expected,
                )

    def test_malformed_tag_is_refused_at_init_not_at_use(self) -> None:
        # Nothing downstream re-checks this value, so a bad tag would otherwise
        # propagate into every artifact that claims to follow it.
        for value in ("", "   ", "zh_CN", "tiếng Trung", "e", "en--US"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    project_tool.normalize_language_tag(value, field="language")


class ProjectLanguageTests(unittest.TestCase):
    def initialize(self, **kwargs: str) -> tuple[Path, dict[str, Any]]:
        directory = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, directory, ignore_errors=True)
        root = Path(directory) / "project"
        options: dict[str, str] = {
            "title": "测试项目",
            "language": "zh-CN",
            "aspect_ratio": "9:16",
        }
        options.update(kwargs)
        result = project_tool.initialize_project(root, suite_root=CORE, **options)
        return root, result["project"]

    def test_vietnamese_is_the_default_for_new_project_prompts(self) -> None:
        _, project = self.initialize()
        self.assertEqual(project["language"], "zh-CN")
        self.assertEqual(project["format"]["prompt_language"], "vi-VN")

    def test_prompt_language_can_follow_the_project_language_on_request(self) -> None:
        _, project = self.initialize(prompt_language="zh-CN")
        self.assertEqual(project["format"]["prompt_language"], "zh-CN")
        self.assertEqual(project["language"], "zh-CN")

    def test_video_prompt_language_follows_the_target_model_profile(self) -> None:
        root, project = self.initialize(prompt_language="en")
        project["creator_authority"]["production_profile"] = {
            "status": "accepted",
            "choices": {"video_prompt_language": "zh-CN"},
        }
        project_tool.atomic_json(root / project_tool.PROJECT_FILE, project)
        status = project_tool.project_status(root)
        self.assertEqual(status["prompt_language"], "en")
        self.assertEqual(status["video_prompt_language"], "zh-CN")

    def test_status_exposes_prompt_facing_video_model_choices(self) -> None:
        root, project = self.initialize(prompt_language="en")
        choices = {
            "target_video_model": "minimax-h3",
            "video_prompt_dialect": "minimax-h3",
            "video_prompt_language": "en",
            "native_duration_seconds": {"min": 4, "max": 15},
            "supported_generation_modes": ["text", "reference"],
            "audio_generation": "same_pass",
        }
        project["creator_authority"]["production_profile"] = {
            "status": "accepted",
            "choices": choices,
        }
        project_tool.atomic_json(root / project_tool.PROJECT_FILE, project)
        self.assertEqual(
            project_tool.project_status(root)["video_model_profile"], choices
        )

        project["creator_authority"]["production_profile"]["status"] = "unset"
        project_tool.atomic_json(root / project_tool.PROJECT_FILE, project)
        self.assertEqual(
            project_tool.project_status(root)["video_model_profile"], {}
        )

    def test_video_prompt_language_falls_back_to_general_prompt_language(self) -> None:
        root, _ = self.initialize(prompt_language="ko")
        self.assertEqual(project_tool.project_status(root)["video_prompt_language"], "ko")

    def test_creator_language_change_does_not_move_prompt_language(self) -> None:
        # The two fields address different audiences. Writing a project in
        # Korean must not silently change what generators are asked to render.
        _, project = self.initialize(language="ko")
        self.assertEqual(project["language"], "ko")
        self.assertEqual(project["format"]["prompt_language"], "vi-VN")

    def test_malformed_language_refuses_initialization(self) -> None:
        for kwargs in ({"language": "zh_CN"}, {"prompt_language": ""}):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    self.initialize(**kwargs)

    def test_status_reports_both_languages_so_skills_stop_guessing(self) -> None:
        root, _ = self.initialize(language="ja", prompt_language="en")
        status = project_tool.project_status(root)
        self.assertEqual(status["language"], "ja")
        self.assertEqual(status["prompt_language"], "en")

    def test_status_falls_back_for_projects_created_before_the_field(self) -> None:
        root, _ = self.initialize()
        project_path = root / project_tool.PROJECT_FILE
        project = json.loads(project_path.read_text(encoding="utf-8"))
        del project["format"]["prompt_language"]
        project_path.write_text(
            json.dumps(project, ensure_ascii=False), encoding="utf-8"
        )

        status = project_tool.project_status(root)
        self.assertEqual(
            status["prompt_language"], "en"
        )

class TemplateTests(unittest.TestCase):
    def test_template_ships_the_documented_default(self) -> None:
        template = json.loads(
            (CORE / "assets/project-template/short-drama.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(template["schema_version"], "1.0.0")
        self.assertEqual(template["language"], "vi-VN")
        self.assertEqual(template["format"]["prompt_language"], "vi-VN")


# The stages that hand a prompt body to a generator. Each must say which of its
# outputs follows which field, because these are exactly the artifacts where the
# creator-facing language and the generator-facing language disagree.
PROMPT_AUTHORING_SKILLS = (
    "short-drama-image-prompts",
    "short-drama-video-prompts",
    "short-drama-storyboard",
)
# A language named as a literal default in skill prose. The contract says the
# project field decides, so a skill that spells one of these out has re-created
# the guess the field exists to remove.
HARDCODED_LANGUAGE_RE = re.compile(
    r"(默认使用创作者的?语言|tiếng Trung项目使用tiếng Trung|tiếng TrungmụcMục đích[^\n]{0,40}使用tiếng Trung)"
)


class SkillWiringTests(unittest.TestCase):
    """The contract is only landed if the stages that render text read it.

    Declaring the fields in the core contract while every prompt-authoring
    stage keeps its own hardcoded default is the failure this guards: the
    default would then apply to nothing, and `status` would report a value no
    one consumes.
    """

    def skill_text(self, skill: str) -> str:
        return (SUITE / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")

    def test_prompt_authoring_skills_bind_prompt_bodies_to_prompt_language(
        self,
    ) -> None:
        for skill in PROMPT_AUTHORING_SKILLS:
            with self.subTest(skill=skill):
                self.assertIn("#/format/prompt_language", self.skill_text(skill))

    def test_no_skill_hardcodes_a_creator_facing_language(self) -> None:
        for path in sorted((SUITE / "skills").glob("*/SKILL.md")):
            with self.subTest(skill=path.parent.name):
                found = HARDCODED_LANGUAGE_RE.findall(path.read_text(encoding="utf-8"))
                self.assertEqual(found, [], f"{path.parent.name} hardcodes a language")


# The copyable prompt body, named as a concrete language. A template is what a
# model actually copies, so a language spelled out here overrides the contract
# no matter what SKILL.md says about `#/format/prompt_language`.
HARDCODED_PROMPT_BODY_RE = re.compile(
    r"(自然tiếng Trung正文|tiếng Trung正文|翻译成自然tiếng Trung|自然tiếng Trung[，。]|natural Chinese|in Chinese)"
)


class ShippedPromptTemplateTests(unittest.TestCase):
    """The template decides the language, because the template is what gets copied.

    `SkillWiringTests` above reads `SKILL.md` and nothing else. Meanwhile the
    image-prompt template said `<自然tiếng Trung正文…>` unconditionally, so a project
    declaring `prompt_language: en` produced seven accepted Chinese artifacts and
    every test stayed green -- none of them had opened `assets/`.
    """

    def shipped_markdown(self, skill: str) -> list[Path]:
        root = SUITE / "skills" / skill
        return sorted(
            path
            for directory in ("assets", "references")
            for path in (root / directory).rglob("*.md")
        )

    def test_no_shipped_template_fixes_the_prompt_body_language(self) -> None:
        for skill in PROMPT_AUTHORING_SKILLS:
            for path in self.shipped_markdown(skill):
                with self.subTest(path=str(path.relative_to(SUITE))):
                    found = HARDCODED_PROMPT_BODY_RE.findall(
                        path.read_text(encoding="utf-8")
                    )
                    self.assertEqual(
                        found,
                        [],
                        f"{path.relative_to(SUITE)} fixes the prompt-body language; "
                        "it must defer to #/format/prompt_language",
                    )


CHECKER_SCRIPT = SUITE / "skills/short-drama/scripts/creator_markdown_check.py"
CHECKER_SPEC = importlib.util.spec_from_file_location(
    "short_drama_creator_markdown_check", CHECKER_SCRIPT
)
assert CHECKER_SPEC and CHECKER_SPEC.loader
checker = importlib.util.module_from_spec(CHECKER_SPEC)
CHECKER_SPEC.loader.exec_module(checker)


class CheckerLanguageAndDialogueTests(unittest.TestCase):
    def _write_episode(
        self,
        root: Path,
        *,
        prompt_language: str,
        character_name: str,
        prompt_text: str,
        declare_in_basis: bool = True,
    ) -> Path:
        project_tool.initialize_project(
            root,
            suite_root=CORE,
            title="Language Check",
            language="en",
            prompt_language=prompt_language,
            aspect_ratio="9:16",
        )
        ep = root / "Tập phim/EP001"
        ep.mkdir(parents=True)
        (ep / "Kịch bản.md").write_text(
            "# EP001 · Night Watch\n\n"
            "## EP001-SC001 Ngoại · Pier · Đêm\n\n"
            f"{character_name}： Stay right there.\n",
            encoding="utf-8",
        )
        (ep / "Thiết kế hình ảnh.md").write_text(
            "# EP001 Thiết kế hình ảnh\n"
            "- Hình thức sản xuất：真人写实。\n"
            "- Bối cảnh thời đại：Hiện tại。\n\n"
            f"## Nhân vật · {character_name}\n"
            "- Đặc điểm ngoại hình：dark wool coat, calm gaze。\n\n"
            "## Bối cảnh · Pier\n"
            "- Đặc điểm ngoại hình：wet wooden pier under fog lamps。\n",
            encoding="utf-8",
        )
        basis = (
            f"《Thiết kế hình ảnh.md》·Nhân vật「{character_name}」（Chi phối：Ngoại hình、Trang phục）；Bối cảnh「Pier」（Chi phối：Không gian）"
            if declare_in_basis
            else "《Thiết kế hình ảnh.md》·Bối cảnh「Pier」（Chi phối：Không gian）"
        )
        (ep / "Phân cảnh.md").write_text(
            "# EP001 Phân cảnh\n\n"
            "## SHOT-EP001-001 · Stand Still\n"
            "- Nguồn：EP001-SC001\n"
            "- Thời lượng：3 giây\n"
            "- Mục đích：立住Nhân vật对峙\n"
            "- Cỡ cảnh/Vị trí máy：Cận cảnh · 平视\n"
            "- Chuyển động máy：Cố định\n"
            "- Điểm đầu：Nhân vật站在码头灯下\n"
            "- Hành động：目光Khóa前方\n"
            "- Điểm cuối：嘴角绷紧\n"
            f"- Âm thanh：{character_name}：「Stay right there.」\n"
            "- Chữ trên hình：Không\n"
            f"- Thiết kế xuất hiện：{basis}\n"
            "- Mục prompt ảnh：Không\n"
            "- Ảnh tham chiếu đầu vào：Không（纯Văn bản thành video）\n\n"
            "### Prompt khung đầu\n"
            f"> {prompt_text}\n",
            encoding="utf-8",
        )
        return ep

    def test_english_character_heading_passes_without_designator_in_english_prompts(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "en_project"
            ep = self._write_episode(
                root,
                prompt_language="en",
                character_name="Elena Vance",
                prompt_text="9:16 vertical still, Elena Vance stands on the wet wooden Pier in a dark wool coat.",
            )
            self.assertEqual(
                checker.validate_episode(ep, root, partial=True), []
            )

    def test_cross_language_character_headings_emit_soft_warning_without_blocking(self) -> None:
        cases = (
            (
                "zh_name_in_en_prompt",
                "en",
                "陈予安",
                "9:16 vertical still, a figure stands on the wet wooden pier.",
            ),
            (
                "en_name_in_zh_prompt",
                "zh-CN",
                "Elena Vance",
                "9:16 Khung dọcẢnh tĩnh，码头雾灯下穿深色呢大衣的女子驻足凝视。",
            ),
        )
        for label, prompt_lang, name, prompt_text in cases:
            with self.subTest(case=label):
                with tempfile.TemporaryDirectory() as directory:
                    root = Path(directory) / label
                    ep = self._write_episode(
                        root,
                        prompt_language=prompt_lang,
                        character_name=name,
                        prompt_text=prompt_text,
                    )
                    result = checker.validate_episode_with_warnings(
                        ep, root, partial=True
                    )
                    self.assertEqual(result.errors, [])
                    self.assertTrue(
                        any(
                            name in warn and "Tên dùng trong prompt" in warn
                            for warn in result.warnings
                        ),
                        result.warnings,
                    )

    def test_fullwidth_colon_allows_optional_horizontal_whitespace_in_dialogue(
        self,
    ) -> None:
        screenplay = (
            "# EP001 · Test\n\n"
            "## EP001-SC001 Nội · 走廊 · Đêm\n\n"
            "Elena Vance： 站在那别动。\n\n"
            "陈予安（压低Âm thanh）：\t别回头。\n\n"
            "[VO] Elena Vance (whisper)： 我们来晚了。\n"
        )
        speakers = checker._screenplay_dialogue(screenplay)
        self.assertEqual(speakers, {"Elena Vance", "陈予安"})
        english = checker.SCREENPLAY_DIALOGUE_RE.fullmatch(
            "Elena Vance： Stay right there."
        )
        self.assertIsNotNone(english)
        assert english is not None
        self.assertEqual(
            (english.group("speaker"), english.group("text")),
            ("Elena Vance", "Stay right there."),
        )


if __name__ == "__main__":
    unittest.main()
