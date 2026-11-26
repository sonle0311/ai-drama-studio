"""A MOTION binds its speaking character's accepted voice as reference audio."""

from __future__ import annotations

import importlib.util
import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path

SUITE = Path(__file__).resolve().parents[1]
EXAMPLE = SUITE / "examples/creator-first/EP001"


def load_module(name: str, relative: str):
    spec = importlib.util.spec_from_file_location(name, SUITE / relative)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


checker = load_module("voice_checker", "skills/short-drama/scripts/creator_markdown_check.py")
project_tool = load_module("voice_project_tool", "skills/short-drama/scripts/project_tool.py")
production_tool = load_module(
    "voice_production_tool", "skills/short-drama-produce/scripts/production_tool.py"
)


VOICE_PATH = "Đầu vào/Âm thanh/Giang ThầnÂm sắc.wav"
PICTURE_PATH = "Đầu vào/Ảnh tham chiếu/Giang Thần定妆.png"
VOICE_RECORD = (
    f"- Giọng tham chiếu: {VOICE_PATH}（Vai trò：Âm sắc；Chi phối：Âm sắc、音区；"
    "Không được chi phối：Cảm xúc、录音Không gian；状态：creator_described）"
)
PICTURE_SLOT = (
    f"REF-JIANGCHEN-LOOK（Thứ tự：1）· {PICTURE_PATH}《Giang Thần定妆照》"
    "（Vai trò：Ngoại hình；Chi phối：脸型、体态；Không được chi phối：Bố cục、Hành động）"
)
AUDIO_LINE = (
    f"- Âm thanh tham chiếu: REF-VOICE-JIANGCHEN（Thứ tự：1）· {VOICE_PATH}《Giang ThầnMẫu giọng》"
    "（Vai trò：Âm sắc；Vai diễn：Giang Thần；Chi phối：Âm sắc、音区；Không được chi phối：Lời thoại、语气、Cảm xúc）"
)
TEXT_TO_VIDEO = "- Ảnh tham chiếu đầu vào: Không (Văn bản thành video)."
# MOTION-EP001-012 delivers Giang Thần's 「Tuần sau, đoàn ta đứng đầu bảng。」; Chu Bạc Sâm is silent in it.
MOTION = "MOTION-EP001-012"
SHOT = "SHOT-EP001-012"


def _edit_section(path: Path, entry: str, old: str, new: str) -> None:
    document = path.read_text(encoding="utf-8")
    match = re.search(rf"^## {entry}\b.*?(?=^## |\Z)", document, re.MULTILINE | re.DOTALL)
    assert match is not None and old in match.group(0), (entry, old)
    section = match.group(0).replace(old, new, 1)
    path.write_text(
        document[: match.start()] + section + document[match.end() :], encoding="utf-8"
    )


def bound_episode(
    root: Path, *, audio_line: str = AUDIO_LINE, voice_path: str = VOICE_PATH
) -> Path:
    """The shipped episode with one picture and Giang Thần's voice bound on one MOTION."""
    audio_line = audio_line.replace(VOICE_PATH, voice_path)
    episode = root / "Tập phim/EP001"
    if episode.exists():
        shutil.rmtree(episode)
    shutil.copytree(EXAMPLE, episode)
    for relative, content in ((voice_path, b"RIFF voice"), (PICTURE_PATH, b"picture")):
        (root / relative).parent.mkdir(parents=True, exist_ok=True)
        (root / relative).write_bytes(content)
    _edit_section(
        episode / "Thiết kế hình ảnh.md",
        "Nhân vật · Giang Thần",
        "- Tên dùng trong prompt: Jiangchen\n",
        f"- Tên dùng trong prompt: Jiangchen\n{VOICE_RECORD.replace(VOICE_PATH, voice_path)}\n",
    )
    _edit_section(episode / "Phân cảnh.md", SHOT, TEXT_TO_VIDEO, f"- Ảnh tham chiếu đầu vào: {PICTURE_SLOT}")
    video = episode / "Prompt video.md"
    _edit_section(video, MOTION, "- Cách tạo: Văn bản thành video", "- Cách tạo: Ảnh thành video")
    _edit_section(video, MOTION, TEXT_TO_VIDEO, f"- Ảnh tham chiếu đầu vào: {PICTURE_SLOT}\n{audio_line}")
    return episode


class CheckerTests(unittest.TestCase):
    def test_a_speaking_characters_recorded_voice_is_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertEqual(checker.validate_episode(bound_episode(root), root), [])

    def test_voice_scope_and_unique_record_are_required(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            flexible_audio = AUDIO_LINE.replace(
                "Chi phối：Âm sắc、音区；Không được chi phối：Lời thoại、语气、Cảm xúc",
                "Chi phối：Âm sắc、语气；Không được chi phối：Lời thoại、环境音",
            )
            self.assertEqual(
                checker.validate_episode(
                    bound_episode(root, audio_line=flexible_audio), root
                ),
                [],
            )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            conflicting_audio = AUDIO_LINE.replace(
                "Chi phối：Âm sắc、音区；Không được chi phối：Lời thoại、语气、Cảm xúc",
                "Chi phối：Âm sắc、语气；Không được chi phối：语气、Lời thoại",
            )
            episode = bound_episode(root, audio_line=conflicting_audio)
            errors = checker.validate_episode(episode, root)
            self.assertTrue(any("Phạm vi được phép chi phối chồng lấn" in error for error in errors), errors)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            episode = bound_episode(root)
            visual = episode / "Thiết kế hình ảnh.md"
            visual.write_text(visual.read_text(encoding="utf-8").replace(
                VOICE_RECORD, VOICE_RECORD + "\n- Giọng tham chiếu: Đầu vào/Âm thanh/另一个.wav"), encoding="utf-8")
            errors = checker.validate_episode(episode, root)
            self.assertTrue(any("có nhiều mục Giọng tham chiếu" in error for error in errors), errors)

    def test_a_recorded_path_with_a_space_is_still_the_characters_voice(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            episode = bound_episode(root, voice_path="Đầu vào/Âm thanh/voice sample.wav")
            self.assertEqual(checker.validate_episode(episode, root), [])

    def test_a_voice_binding_that_breaks_the_contract_is_named(self) -> None:
        cases = {
            "character is not a Nhân vật entry": (
                AUDIO_LINE.replace("Vai diễn：Giang Thần", "Vai diễn：路人甲"),
                "Không tìm thấy nhân vật",
            ),
            "file is not in the project": (
                AUDIO_LINE.replace(VOICE_PATH, "Đầu vào/Âm thanh/不存在.wav"),
                "tệp không tồn tại",
            ),
            "purpose is not Âm sắc": (
                AUDIO_LINE.replace("Vai trò：Âm sắc", "Vai trò：Ngoại hình"),
                "cần vai trò Âm sắc",
            ),
            "audio numbering continues the pictures": (
                AUDIO_LINE.replace("Thứ tự：1", "Thứ tự：2"),
                "Đánh số tham chiếu âm thanh liên tiếp từ 1",
            ),
        }
        for name, (line, expected) in cases.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                errors = checker.validate_episode(bound_episode(root, audio_line=line), root)
                self.assertTrue(any(expected in error for error in errors), errors)

    def test_dialogue_is_read_the_way_the_screenplay_index_reads_it(self) -> None:
        # Giang Thần's line as written in Kịch bản.md, and whether _screenplay_dialogue
        # emits it as his dialogue block.
        line = "Giang Thần: Tuần sau, đoàn ta đứng đầu bảng."
        cases = {
            "wrapped onto a second line": ("Giang Thần：Tuần sau đứng đầu bảng，\n是我们团。", True),
            "tagged VO, wrapped": ("[VO] Giang Thần：Tuần sau đứng đầu bảng，\n是我们团。", True),
            "tagged OS with a cue": ("[OS] Giang Thần（隔着门喊）：Tuần sau, đoàn ta đứng đầu bảng。", True),
            "right after a multiline comment": (f"<!-- Ghi chú thêm\n还没定 -->\n{line}", True),
            "inside a comment, between blank lines": (f"<!--\n\n{line}\n\n-->", False),
            "after a comment that never closes": (f"<!-- Ghi chú thêm\n\n{line}", False),
            "missing the separator before a tag": (f"{line}\n[SFX] 茶杯轻响", False),
            "missing the separator before ASCII dialogue": (f"{line}\nNote: 旁注", False),
        }
        for name, (written, speaks) in cases.items():
            with self.subTest(name):
                screenplay = f"# EP001\n\n## EP001-SC001 Nội · 办公室 · Đêm\n\n{written}\n"
                speakers = checker._screenplay_dialogue(screenplay)
                self.assertEqual("Giang Thần" in speakers, speaks, speakers)

    def test_the_binding_must_match_the_characters_recorded_voice(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            episode = bound_episode(root)
            other = "Đầu vào/Âm thanh/另一条.wav"
            (root / other).write_bytes(b"RIFF other")
            visual = episode / "Thiết kế hình ảnh.md"
            visual.write_text(
                visual.read_text(encoding="utf-8").replace(VOICE_PATH, other),
                encoding="utf-8",
            )
            errors = checker.validate_episode(episode, root)
            self.assertTrue(any("không khớp với giọng đã đăng ký" in error for error in errors), errors)

            visual.write_text(
                visual.read_text(encoding="utf-8").replace(
                    VOICE_RECORD.replace(VOICE_PATH, other) + "\n", ""
                ),
                encoding="utf-8",
            )
            errors = checker.validate_episode(episode, root)
            self.assertTrue(any("Chưa khai báo Giọng tham chiếu" in error for error in errors), errors)

    def test_audio_in_the_picture_field_points_at_the_audio_line(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            episode = bound_episode(root, audio_line="- Âm thanh tham chiếu: Không")
            audio_slot = AUDIO_LINE.removeprefix("- Âm thanh tham chiếu: ").replace("Thứ tự：1", "Thứ tự：2")
            for name, entry in (("Phân cảnh.md", SHOT), ("Prompt video.md", MOTION)):
                _edit_section(episode / name, entry, PICTURE_SLOT, f"{PICTURE_SLOT}；{audio_slot}")
            errors = checker.validate_episode(episode, root)
            self.assertTrue(any("Trường Ảnh tham chiếu đầu vào chỉ nhận ảnh" in error for error in errors), errors)


class ProductionTests(unittest.TestCase):
    def project(self, directory: str, *, audio_line: str = AUDIO_LINE) -> Path:
        root = Path(directory) / "project"
        project_tool.initialize_project(
            root,
            title="Âm sắc绑定",
            language="zh-CN",
            aspect_ratio="9:16",
            suite_root=SUITE / "skills/short-drama",
        )
        bound_episode(root, audio_line=audio_line)
        return root

    def job(self, root: Path, *, include_audio: bool = True) -> Path:
        section = re.search(
            rf"^## {MOTION}\b.*?(?=^## |\Z)",
            (root / "Tập phim/EP001/Prompt video.md").read_text(encoding="utf-8"),
            re.MULTILINE | re.DOTALL,
        )
        assert section is not None
        prompt = "\n".join(
            line[1:].lstrip() for line in section.group(0).splitlines() if line.startswith(">")
        )
        bindings = [
            {
                "slot_id": "REF-JIANGCHEN-LOOK",
                "order": 1,
                "path": PICTURE_PATH,
                "label": "Giang Thần定妆照",
                "role": "reference_image",
                "may_control": ["脸型", "体态"],
                "must_not_control": ["Bố cục", "Hành động"],
            }
        ]
        if include_audio:
            bindings.append(
                {
                    "slot_id": "REF-VOICE-JIANGCHEN",
                    "order": 2,
                    "path": VOICE_PATH,
                    "label": "Giang ThầnMẫu giọng",
                    "role": "reference_audio",
                    "character": "Giang Thần",
                    "may_control": ["Âm sắc", "音区"],
                    "must_not_control": ["Lời thoại", "语气", "Cảm xúc"],
                }
            )
        path = root / "voice-job.json"
        path.write_text(
            json.dumps(
                {
                    "schema_version": "1.0",
                    "job_id": "EP001-MOTION012",
                    "modality": "video",
                    "adapter": "flow2api",
                    "prompt": prompt,
                    "source": "Tập phim/EP001/Prompt video.md",
                    "source_entry": MOTION,
                    "reference_bindings": bindings,
                    "outputs": ["Tập phim/EP001/Kết quả sản xuất/video/SHOT-EP001-012.mp4"],
                    "parameters": {"prompt_language": "zh-CN"},
                    "overwrite": False,
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        return path

    def test_flow_rejects_standalone_voice_attachment_before_confirmation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.project(directory)
            with self.assertRaisesRegex(ValueError, "Flow2API"):
                production_tool.prepare_job(root, self.job(root))

    def test_character_binding_survives_a_misleading_label(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.project(directory, audio_line=AUDIO_LINE.replace("Giang ThầnMẫu giọng", "Chu Bạc SâmMẫu giọng"))
            path = self.job(root)
            job = json.loads(path.read_text(encoding="utf-8"))
            job["reference_bindings"][1]["label"] = "Chu Bạc SâmMẫu giọng"
            path.write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
            _, bindings = production_tool._extract_markdown_source_defaults(
                root, source=job["source"], source_entry=job["source_entry"]
            )
            self.assertEqual(bindings[1]["character"], job["reference_bindings"][1]["character"])
            for wrong in (None, "Chu Bạc Sâm"):
                with self.subTest(character=wrong):
                    if wrong is None:
                        job["reference_bindings"][1].pop("character", None)
                    else:
                        job["reference_bindings"][1]["character"] = wrong
                    path.write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "do not match the selected source entry"):
                        production_tool.prepare_job(root, path)

    def test_a_declared_voice_cannot_be_dropped_from_the_job(self) -> None:
        # `- **Âm thanh tham chiếu**：` and `- **Âm thanh tham chiếu：** ` are the same field to a human,
        # so production must read both, or it would accept a job that drops the voice.
        bold = AUDIO_LINE.replace("- Âm thanh tham chiếu: ", "- **Âm thanh tham chiếu**：", 1)
        bold_colon_inside = AUDIO_LINE.replace("- Âm thanh tham chiếu: ", "- **Âm thanh tham chiếu：** ", 1)
        for name, line in (
            ("plain", AUDIO_LINE),
            ("bold field name", bold),
            ("bold colon inside", bold_colon_inside),
        ):
            with self.subTest(name), tempfile.TemporaryDirectory() as directory:
                root = self.project(directory, audio_line=line)
                self.assertEqual(
                    checker.validate_episode(root / "Tập phim/EP001", root), []
                )
                with self.assertRaisesRegex(
                    ValueError, "do not match the selected source entry"
                ):
                    production_tool.prepare_job(root, self.job(root, include_audio=False))
                with self.assertRaisesRegex(ValueError, "Flow2API"):
                    production_tool.prepare_job(root, self.job(root))


if __name__ == "__main__":
    unittest.main()
