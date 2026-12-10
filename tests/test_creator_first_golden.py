"""Small regression for the creator-first authoring surface and native example."""

from __future__ import annotations

import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path, PurePosixPath
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]
EPISODE = ROOT / "examples/creator-first/EP001"
EXPECTED = {
    "Kịch bản.md",
    "Thiết kế hình ảnh.md",
    "Phân cảnh.md",
    "Prompt ảnh.md",
    "Prompt video.md",
}
CREATOR_SKILLS = (
    "short-drama",
    "short-drama-write",
    "short-drama-assets",
    "short-drama-image-prompts",
    "short-drama-storyboard",
    "short-drama-video-prompts",
)
ACTIVE_CREATOR_SKILLS = (*CREATOR_SKILLS, "short-drama-review")
CREATOR_DOCUMENTS = ROOT / "skills/short-drama/references/tai-lieu-sang-tac.md"
EXPLICIT_TEXT_TO_VIDEO = "Không (Văn bản thành video)."
# The shipped example's one continuity lock, and the shots it is scoped to.
LOCK_SCOPE = (
    " (Cú máy: SHOT-EP001-002, SHOT-EP001-003, SHOT-EP001-007, SHOT-EP001-010, "
    "SHOT-EP001-012, SHOT-EP001-015, SHOT-EP001-017, SHOT-EP001-018, "
    "SHOT-EP001-019, SHOT-EP001-020, SHOT-EP001-021; "
)
LOCK_DECLARATION = (
    "- Khóa liên tục: LOCK-JIANGCHEN-DRESS«Quân phục xanh lá thông của Giang Thần»"
    + LOCK_SCOPE
    + "Mục prompt ảnh: IMG-JIANGCHEN-SHEET)· Cụm từ cố định: pine-green lapel service jacket"
)
EXPECTED_KNOWHOW = {
    "short-drama": {
        "tiet-lo-thong-tin.md",
        "tai-lieu-sang-tac.md",
        "tra-cuu-kinh-nghiem.md",
        "quay-bo-sung-va-phuong-an-thay.md",
        "hinh-thuc-the-hien.md",
        "vai-tro-anh-tham-chieu.md",
    },
    "short-drama-write": {
        "quy-trinh-ba-hoi-avc.md",
        "the-hien-kich-ban-quay-duoc.md",
        "viet-loi-thoai.md",
        "quy-uoc-doan-quay.md",
        "dinh-dang-kich-ban.md",
        "viet-canh.md",
        "trach-nhiem-va-quy-tac.md",
    },
    "short-drama-assets": {
        "huong-dan-thiet-ke-hinh-anh.md",
        "quy-uoc-lien-tuc.md",
        "trach-nhiem-va-quy-tac.md",
        "chi-dao-giong-noi.md",
    },
    "short-drama-image-prompts": {
        "dinh-dang-the-chuan.md",
        "quy-cach-tai-lieu.md",
        "viet-prompt-anh-thiet-ke.md",
        "trach-nhiem-va-quy-tac.md",
        "bien-the-va-chinh-sua.md",
    },
    "short-drama-storyboard": {
        "blocking-va-trong-khung.md",
        "bo-tri-khong-gian.md",
        "phan-canh-hanh-dong.md",
        "quy-cach-tai-lieu.md",
        "thiet-ke-khung-dau-cuoi.md",
        "vi-du-tu-kich-ban-den-khung-hinh.md",
        "thiet-ke-cu-may.md",
        "trach-nhiem-va-quy-tac.md",
    },
    "short-drama-video-prompts": {
        "cau-truc-prompt-5-khoi.md",
        "may-quay-am-thanh-va-tinh-lien-tuc.md",
        "quy-cach-tai-lieu.md",
        "flow2api.md",
        "chon-mo-hinh-va-cach-ban-giao.md",
        "nhip-dien-xuat-va-hanh-dong.md",
        "trach-nhiem-va-quy-tac.md",
        "viet-prompt-video.md",
    },
    "short-drama-review": {
        "qc-video-theo-kich-ban.md",
        "sua-loi-rap-khuon.md",
        "tham-dinh-anh-va-clip.md",
        "tham-dinh-thiet-ke-va-prompt.md",
        "tham-dinh-phan-tich-nguon.md",
        "tham-dinh-truyen-va-kich-ban.md",
        "tham-dinh-hinh-anh-va-chuyen-dong.md",
        "trach-nhiem-va-quy-tac.md",
    },
}
DURATION_SPEC = importlib.util.spec_from_file_location(
    "creator_first_duration_estimate",
    ROOT / "skills/short-drama-write/scripts/duration_estimate.py",
)
assert DURATION_SPEC and DURATION_SPEC.loader
duration_estimate = importlib.util.module_from_spec(DURATION_SPEC)
DURATION_SPEC.loader.exec_module(duration_estimate)
VALIDATOR_SPEC = importlib.util.spec_from_file_location(
    "creator_markdown_check",
    ROOT / "skills/short-drama/scripts/creator_markdown_check.py",
)
assert VALIDATOR_SPEC and VALIDATOR_SPEC.loader
creator_markdown_check = importlib.util.module_from_spec(VALIDATOR_SPEC)
VALIDATOR_SPEC.loader.exec_module(creator_markdown_check)


def text(name: str) -> str:
    return (EPISODE / name).read_text(encoding="utf-8")


def heading_ids(document: str, prefix: str) -> list[str]:
    return re.findall(rf"^## ({prefix}[A-Z0-9-]+)\b", document, flags=re.MULTILINE)


def headings(document: str, level: int) -> list[str]:
    marker = "#" * level
    return re.findall(rf"^{marker} (.+)$", document, flags=re.MULTILINE)


def frozen_prompt(document: str, shot_id: str) -> str:
    section = document.split(f"## {shot_id}", 1)[1].split("\n## ", 1)[0]
    return section.split("### Prompt khung đầu", 1)[1]


def sections(document: str, prefix: str) -> dict[str, str]:
    matches = list(re.finditer(rf"^## ({prefix}[A-Z0-9-]+)\b", document, re.MULTILINE))
    return {
        match.group(1): document[
            match.start() : matches[index + 1].start()
            if index + 1 < len(matches)
            else None
        ]
        for index, match in enumerate(matches)
    }


def bullet_fields(document: str) -> dict[str, str]:
    return dict(re.findall(r"^- ([^:：\n]+)[:：]\s*(.+)$", document, re.MULTILINE))


def image_prompt_references(value: str) -> list[tuple[str, str, str]]:
    return re.findall(
        r"\b(IMG-[A-Z0-9-]+)[«《\[]([^»》\]]+)[»》\]]\s*[(（]Chi phối[:：]\s*([^)）]+)[)）]",
        value,
    )


def input_image_references(value: str) -> list[tuple[str, str, str, str, str, str, str]]:
    return re.findall(
        r"(REF-[A-Z0-9-]+)（Thứ tự：([1-9]\d*)）· "
        r"([^；]+?\.(?:png|jpe?g|webp))《([^》]+)》"
        r"（Vai trò：([^；）]+)；Chi phối：([^；）]+)；Không được chi phối：([^）]+)）",
        value,
        re.IGNORECASE,
    )


def is_portable_project_relative_path(value: str) -> bool:
    if not value or "\\" in value or re.match(r"^[A-Za-z]:", value):
        return False
    components = value.split("/")
    if any(component in {"", ".", ".."} for component in components):
        return False
    return not PurePosixPath(value).is_absolute()


def reachable_markdown(start: Path, root: Path) -> set[Path]:
    link_pattern = re.compile(r"\[[^\]]+\]\(([^)]+\.md(?:#[^)]+)?)\)")
    seen: set[Path] = set()
    pending = [start.resolve()]
    root = root.resolve()

    while pending:
        current = pending.pop()
        if current in seen or not current.is_file():
            continue
        seen.add(current)
        for raw_target in link_pattern.findall(current.read_text(encoding="utf-8")):
            target = unquote(raw_target.split("#", 1)[0])
            resolved = (current.parent / target).resolve()
            if resolved == root or root in resolved.parents:
                pending.append(resolved)
    return seen


class CreatorFirstGoldenTests(unittest.TestCase):
    def test_episode_exposes_exactly_five_markdown_documents(self) -> None:
        files = {path.name for path in EPISODE.iterdir() if path.is_file()}
        self.assertEqual(files, EXPECTED)
        self.assertFalse(list(EPISODE.rglob("*.json")))
        self.assertFalse(list(EPISODE.rglob("*.jsonl")))

    def test_documents_follow_the_creator_markdown_contract(self) -> None:
        for name in EXPECTED:
            document = text(name)
            with self.subTest(document=name):
                self.assertEqual(len(headings(document, 1)), 1)
                self.assertGreater(len(headings(document, 2)), 0)

        screenplay = text("Kịch bản.md")
        scene_ids = re.findall(
            r"^## (EP001-SC\d+) (?:Nội|Ngoại|Nội/Ngoại) · \S.* · \S.*$",
            screenplay,
            re.MULTILINE,
        )
        self.assertGreaterEqual(len(scene_ids), 2)
        self.assertEqual(len(scene_ids), len(set(scene_ids)))

        visual = text("Thiết kế hình ảnh.md")
        visual_entries = [heading.split(" · ", 1) for heading in headings(visual, 2)]
        self.assertTrue(all(len(entry) == 2 and all(entry) for entry in visual_entries))
        self.assertEqual(
            {entry[0] for entry in visual_entries}, {"Nhân vật", "Bối cảnh", "Đạo cụ"}
        )
        self.assertEqual(
            len(re.findall(r"^- Đặc điểm ngoại hình[:：]\s*\S.+$", visual, re.MULTILINE)),
            len(visual_entries),
        )

    def test_storyboard_and_motion_cover_the_same_unique_shots(self) -> None:
        storyboard = text("Phân cảnh.md")
        video = text("Prompt video.md")
        shot_ids = heading_ids(storyboard, "SHOT-")
        motion_ids = heading_ids(video, "MOTION-")
        motion_shots = re.findall(r"^- Phân cảnh[:：]\s*(SHOT-[A-Z0-9-]+)$", video, re.MULTILINE)

        self.assertGreater(len(shot_ids), 0)
        self.assertEqual(len(shot_ids), len(set(shot_ids)))
        self.assertEqual(len(motion_ids), len(set(motion_ids)))
        self.assertEqual(motion_shots, shot_ids)
        self.assertEqual(headings(storyboard, 3), ["Prompt khung đầu"] * len(shot_ids))
        self.assertEqual(headings(video, 3), ["Prompt có thể sao chép"] * len(shot_ids))

        storyboard_durations = {
            shot_id: int(re.search(r"^- Thời lượng[:：]\s*(\d+)s$", body, re.MULTILINE).group(1))
            for shot_id, body in sections(storyboard, "SHOT-").items()
        }
        motion_durations = {
            re.search(r"^- Phân cảnh[:：]\s*(SHOT-[A-Z0-9-]+)$", body, re.MULTILINE).group(1): int(
                re.search(r"^- Thời lượng[:：]\s*(\d+)s$", body, re.MULTILINE).group(1)
            )
            for body in sections(video, "MOTION-").values()
        }
        self.assertEqual(motion_durations, storyboard_durations)

        screenplay_scenes = set(heading_ids(text("Kịch bản.md"), "EP001-SC"))
        storyboard_scenes = {
            match.group(1)
            for body in sections(storyboard, "SHOT-").values()
            if (match := re.search(r"^- Nguồn[:：]\s*(EP001-SC\d+)$", body, re.MULTILINE))
        }
        self.assertEqual(storyboard_scenes, screenplay_scenes)

    def test_each_storyboard_image_prompt_id_has_a_matching_heading(self) -> None:
        image_headings = dict(
            re.findall(
                r"^## (IMG-[A-Z0-9-]+) · (.+)$",
                text("Prompt ảnh.md"),
                re.MULTILINE,
            )
        )
        for shot_id, body in sections(text("Phân cảnh.md"), "SHOT-").items():
            with self.subTest(shot=shot_id):
                fields = bullet_fields(body)
                references = image_prompt_references(fields["Mục prompt ảnh"])
                referenced = {item[0] for item in references}
                self.assertTrue(referenced)
                self.assertLessEqual(referenced, image_headings.keys())
                for image_id, label, _ in references:
                    self.assertEqual(label, image_headings[image_id])

    def test_storyboard_image_prompt_references_explain_labels_and_scope(self) -> None:
        for shot_id, body in sections(text("Phân cảnh.md"), "SHOT-").items():
            with self.subTest(shot=shot_id):
                fields = bullet_fields(body)
                value = fields["Mục prompt ảnh"]
                references = image_prompt_references(value)
                self.assertEqual(
                    len(references),
                    len(re.findall(r"\bIMG-[A-Z0-9-]+\b", value)),
                )
                for _, label, scope in references:
                    self.assertRegex(label, r"[^\W\d_]")
                    self.assertRegex(scope, r"[^\W\d_]")

    def test_storyboard_reference_contract_supports_independent_state_axes(
        self,
    ) -> None:
        contract = CREATOR_DOCUMENTS.read_text(encoding="utf-8")
        markdown_examples = re.findall(r"```markdown\n(.*?)```", contract, re.DOTALL)
        reference_states = [
            fields
            for example in markdown_examples
            if {
                "Mục prompt ảnh",
                "Ảnh tham chiếu đầu vào",
            }.issubset(fields := creator_markdown_check._fields(example, owner="example", errors=[]))
        ]

        prompt_without_image = [
            state
            for state in reference_states
            if image_prompt_references(state["Mục prompt ảnh"])
            and re.fullmatch(r"Không(?:（[^）]+）)?。?", state["Ảnh tham chiếu đầu vào"])
        ]
        self.assertEqual(len(prompt_without_image), 1)

        fallback_states = [
            state
            for state in reference_states
            if state["Mục prompt ảnh"] == "Không"
            and re.fullmatch(r"Không(?:（[^）]+）)?。?", state["Ảnh tham chiếu đầu vào"])
            and "Thiết kế xuất hiện" in state
        ]
        self.assertEqual(len(fallback_states), 1)
        fallback = fallback_states[0]
        self.assertRegex(fallback["Ảnh tham chiếu đầu vào"], r"^Không(?:（[^）]+）)?$")
        self.assertNotRegex(fallback["Ảnh tham chiếu đầu vào"], r"\bIMG-[A-Z0-9-]+\b")
        self.assertRegex(fallback["Thiết kế xuất hiện"], r"《Thiết kế hình ảnh\.md》")
        self.assertRegex(fallback["Thiết kế xuất hiện"], r"（Chi phối：[^）]+）")

        image_without_prompt = [
            state
            for state in reference_states
            if state["Mục prompt ảnh"] == "Không"
            and input_image_references(state["Ảnh tham chiếu đầu vào"])
        ]
        self.assertEqual(len(image_without_prompt), 1)

        prompt_with_image = [
            state
            for state in reference_states
            if image_prompt_references(state["Mục prompt ảnh"])
            and input_image_references(state["Ảnh tham chiếu đầu vào"])
        ]
        self.assertEqual(len(prompt_with_image), 1)

        for state in (*image_without_prompt, *prompt_with_image):
            input_field = state["Ảnh tham chiếu đầu vào"]
            self.assertNotRegex(input_field, r"\bIMG-[A-Z0-9-]+\b")
            references = input_image_references(input_field)
            slots = [reference[0] for reference in references]
            orders = [int(reference[1]) for reference in references]
            self.assertEqual(len(slots), len(set(slots)))
            self.assertEqual(len(orders), len(set(orders)))
            for _, _, raw_path, label, purpose, scope, excluded_scope in references:
                self.assertTrue(is_portable_project_relative_path(raw_path))
                self.assertRegex(label, r"[^\W\d_]")
                self.assertIn(purpose, creator_markdown_check.REF_PURPOSES)
                self.assertRegex(scope, r"[^\W\d_]")
                self.assertRegex(excluded_scope, r"[^\W\d_]")

        for unsafe_path in (
            "",
            r"..\secret.jpg",
            r"C:\Users\me\portrait.jpg",
            r"\\server\share\portrait.jpg",
            "../secret.jpg",
            "/absolute/portrait.jpg",
            "input//portrait.jpg",
            "input/./portrait.jpg",
            "input/../portrait.jpg",
        ):
            with self.subTest(unsafe_path=unsafe_path):
                self.assertFalse(is_portable_project_relative_path(unsafe_path))

        for shot_id, body in sections(text("Phân cảnh.md"), "SHOT-").items():
            with self.subTest(shot=shot_id):
                fields = bullet_fields(body)
                self.assertEqual(fields["Ảnh tham chiếu đầu vào"], EXPLICIT_TEXT_TO_VIDEO)

    def test_reference_discovery_contract_prevents_silent_text_fallback(self) -> None:
        for skill_name in ("short-drama-storyboard", "short-drama-video-prompts"):
            skill_md = ROOT / "skills" / skill_name / "SKILL.md"
            raw = skill_md.read_text(encoding="utf-8")
            match = re.match(r"^---\n([\s\S]+?)\n---\n([\s\S]+)$", raw)
            self.assertIsNotNone(match, f"{skill_name}/SKILL.md missing YAML frontmatter")
            assert match is not None
            frontmatter, body = match.groups()
            fields = {
                key.strip(): value.strip()
                for line in frontmatter.splitlines()
                if ":" in line
                for key, value in [line.split(":", 1)]
            }
            self.assertEqual(fields.get("name"), skill_name)
            self.assertTrue(fields.get("description"))
            self.assertGreaterEqual(len(re.findall(r"^##\s+\S+", body, re.MULTILINE)), 2)

        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            real_image = project / "Tập phim/EP001/Kết quả sản xuất/role.png"
            real_image.parent.mkdir(parents=True, exist_ok=True)
            real_image.write_bytes(b"\x89PNG\r\n\x1a\n")

            prose_errors: list[str] = []
            creator_markdown_check._references(
                "暂未指定Ảnh tham chiếu，先按文字生成", "SHOT-EP001-001", project, prose_errors
            )
            self.assertTrue(prose_errors, "prose fallback in Ảnh tham chiếu đầu vào must be rejected")

            slash_errors: list[str] = []
            creator_markdown_check._references(
                "REF-1（Thứ tự：1）· Tập phim/EP001/Kết quả sản xuất/role.png《Giang Thần》"
                "（Vai trò：Ngoại hình / Chi phối：五官 / Không được chi phối：Bố cục）",
                "SHOT-EP001-001",
                project,
                slash_errors,
            )
            self.assertTrue(slash_errors, "`/` separator inside REF scope must be rejected")

            missing_file_errors: list[str] = []
            creator_markdown_check._references(
                "REF-1（Thứ tự：1）· Tập phim/EP001/Kết quả sản xuất/missing.png《Giang Thần》"
                "（Vai trò：Ngoại hình；Chi phối：五官；Không được chi phối：Bố cục）",
                "SHOT-EP001-001",
                project,
                missing_file_errors,
            )
            self.assertTrue(missing_file_errors, "REF naming a missing file must be rejected")

            valid_errors: list[str] = []
            kinds = creator_markdown_check._references(
                "PLAN-1（Thứ tự：1）· IMG-JIANGCHEN-SHEET《Giang ThầnVai diễnThiết kế图》"
                "（Vai trò：Ngoại hình；Chi phối：五官与发型；Không được chi phối：Vị trí máy与Bố cục）；Ảnh tham chiếu cần bổ sung：Giang ThầnVai diễn图。",
                "SHOT-EP001-001",
                project,
                valid_errors,
            )
            self.assertEqual(valid_errors, [])
            self.assertEqual(kinds, frozenset({"PLAN"}))

            t2v_errors: list[str] = []
            t2v_kinds = creator_markdown_check._references(
                creator_markdown_check._fields(
                    f"- Ảnh tham chiếu đầu vào: {EXPLICIT_TEXT_TO_VIDEO}", owner="example", errors=[]
                )["Ảnh tham chiếu đầu vào"], "SHOT-EP001-001", project, t2v_errors
            )
            self.assertEqual(t2v_errors, [])
            self.assertEqual(t2v_kinds, frozenset())

    def test_source_quotes_do_not_force_offscreen_tags(
        self,
    ) -> None:
        """`Nguồn` quotes locate screenplay beats without forcing `；Ngoài hình：`."""

        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            episode = project / "Tập phim/EP001"
            shutil.copytree(EPISODE, episode)
            self.assertEqual(
                creator_markdown_check.validate_episode(episode, project),
                [],
                "现有样例不该报错",
            )

            path = episode / "Phân cảnh.md"
            document = path.read_text(encoding="utf-8")
            visual = (episode / "Thiết kế hình ảnh.md").read_text(encoding="utf-8")
            people = re.findall(r"^## Nhân vật · (.+?)\s*$", visual, re.M)
            self.assertTrue(len(people) >= 2, people)

            first = re.search(r"^- Nguồn: (.+)$", document, re.M)
            self.assertIsNotNone(first)
            basis = re.search(r"^- Thiết kế xuất hiện: (.+)$", document, re.M)
            self.assertIsNotNone(basis)
            outsider = next(p for p in people if p not in basis.group(1))
            path.write_text(
                document.replace(
                    first.group(0),
                    f"{first.group(0)}「{outsider}：先把稿子拿过来。」",
                    1,
                ),
                encoding="utf-8",
            )
            self.assertEqual(
                creator_markdown_check.validate_episode(episode, project), []
            )

    def test_loop_shot_allows_same_image_for_start_and_end_frames_only(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            episode = project / "Tập phim/EP001"
            shutil.copytree(EPISODE, episode)
            loop_img = project / "Đầu vào/Ảnh tham chiếu/loop.png"
            loop_img.parent.mkdir(parents=True)
            loop_img.write_bytes(b"png")

            loop_ref = (
                "REF-LOOP-START（Thứ tự：1）· Đầu vào/Ảnh tham chiếu/loop.png《循环锚点Khung đầu》"
                "（Vai trò：Khung hình đầu；Chi phối：Khởi đầuBố cục、Nhân vậtNgoại hình；Không được chi phối：中段Hành động）；"
                "REF-LOOP-END（Thứ tự：2）· Đầu vào/Ảnh tham chiếu/loop.png《循环锚点Khung cuối》"
                "（Vai trò：Khung hình cuối；Chi phối：收尾Bố cục、Nhân vậtNgoại hình；Không được chi phối：中段Hành động）"
            )
            video_path = episode / "Prompt video.md"
            original_video = video_path.read_text(encoding="utf-8")
            m1 = sections(original_video, "MOTION-")["MOTION-EP001-001"]
            patched_m1 = m1.replace(
                "- Cách tạo: Văn bản thành video\n- Ảnh tham chiếu đầu vào: Không (Văn bản thành video).",
                f"- Cách tạo: Ảnh thành video\n- Ảnh tham chiếu đầu vào: {loop_ref}",
            )
            video_path.write_text(original_video.replace(m1, patched_m1, 1), encoding="utf-8")
            self.assertEqual(
                creator_markdown_check.validate_episode(episode, project), []
            )

            loop_plan = (
                "PLAN-LOOP-START（Thứ tự：1）· SHOT-EP001-001《Ly trà bị siết chặtKhung đầu》"
                "（Vai trò：Khung hình đầu；Chi phối：Khởi đầuBố cục；Không được chi phối：中段Hành động）；"
                "PLAN-LOOP-END（Thứ tự：2）· SHOT-EP001-001《Ly trà bị siết chặtKhung cuối》"
                "（Vai trò：Khung hình cuối；Chi phối：收尾Bố cục；Không được chi phối：中段Hành động）"
            )
            video_path.write_text(
                original_video.replace(
                    m1,
                    m1.replace(
                        "- Cách tạo: Văn bản thành video\n- Ảnh tham chiếu đầu vào: Không (Văn bản thành video).",
                        f"- Cách tạo: Ảnh thành video\n- Ảnh tham chiếu đầu vào: {loop_plan}",
                    ),
                    1,
                ),
                encoding="utf-8",
            )
            self.assertEqual(
                creator_markdown_check.validate_episode(episode, project), []
            )

            bad_ref = loop_ref.replace("Vai trò：Khung hình cuối", "Vai trò：Trạng thái tạo hình")
            video_path.write_text(
                original_video.replace(
                    m1,
                    m1.replace(
                        "- Cách tạo: Văn bản thành video\n- Ảnh tham chiếu đầu vào: Không (Văn bản thành video).",
                        f"- Cách tạo: Ảnh thành video\n- Ảnh tham chiếu đầu vào: {bad_ref}",
                    ),
                    1,
                ),
                encoding="utf-8",
            )
            errors = creator_markdown_check.validate_episode(episode, project)
            self.assertTrue(
                any("REF chỉ được khai báo một lần cho mỗi ảnh: Đầu vào/Ảnh tham chiếu/loop.png" in err for err in errors),
                errors,
            )

    def test_a_stray_line_in_a_prompt_block_is_named_rather_than_hinted_at(self) -> None:
        """One non-`>` line voids the whole block, and the block still looks right.

        A separator, an HTML comment or a note between the heading and the
        quote is invisible as a defect: the prompt is sitting there in full, so
        "Cần đúng một mục Prompt có thể sao chép" reads as the checker being wrong and the
        author goes looking anywhere but at that line. Three separate runs lost
        time to exactly this, so the error has to quote the line.
        """

        for intruder in ("---", "<!-- 待确认 -->"):
            with self.subTest(intruder=intruder), tempfile.TemporaryDirectory() as directory:
                project = Path(directory)
                episode = project / "Tập phim/EP001"
                shutil.copytree(EPISODE, episode)
                path = episode / "Prompt ảnh.md"
                document = path.read_text(encoding="utf-8")
                marker = "### Prompt có thể sao chép\n"
                self.assertIn(marker, document)
                path.write_text(
                    document.replace(marker, f"### Prompt có thể sao chép\n\n{intruder}\n", 1),
                    encoding="utf-8",
                )
                errors = creator_markdown_check.validate_episode(episode, project)
                reported = [
                    error
                    for error in errors
                    if "Cần đúng một mục Prompt có thể sao chép" in error
                ]
                self.assertEqual(len(reported), 1, errors)
                self.assertIn(intruder, reported[0])
                self.assertIn("không bắt đầu bằng `>`", reported[0])

    def test_a_bold_field_name_is_the_same_field(self) -> None:
        """`- **Tham chiếu**：…` is ordinary Markdown, not a different field.

        Reading the emphasis as part of the key produced 缺少Tham chiếu字段 while the
        author was looking straight at a Tham chiếu line, which is the least
        actionable form the message could take.
        """

        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            episode = project / "Tập phim/EP001"
            shutil.copytree(EPISODE, episode)
            path = episode / "Prompt ảnh.md"
            document = path.read_text(encoding="utf-8")
            self.assertIn("\n- Tham chiếu: ", document)
            path.write_text(
                document.replace("\n- Tham chiếu: ", "\n- **Tham chiếu**："), encoding="utf-8"
            )
            errors = creator_markdown_check.validate_episode(episode, project)
            self.assertEqual(
                [error for error in errors if "thiếu trường Tham chiếu" in error], [], errors
            )

    def test_a_bare_category_heading_groups_entries_instead_of_failing(self) -> None:
        """`## Nhân vật` is a section divider, not an entry someone wrote wrong.

        A malformed entry always tries to name something. Rejecting the bare
        category word left Thiết kế hình ảnh.md with no way to group its entries at all.
        """

        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            episode = project / "Tập phim/EP001"
            shutil.copytree(EPISODE, episode)
            path = episode / "Thiết kế hình ảnh.md"
            document = path.read_text(encoding="utf-8")
            first = document.index("\n## Nhân vật · ")
            path.write_text(
                document[:first] + "\n## Nhân vật\n" + document[first:], encoding="utf-8"
            )
            errors = creator_markdown_check.validate_episode(episode, project)
            self.assertEqual(
                [error for error in errors if "Tiêu đề phải được viết như thế này" in error], [], errors
            )
            # A heading that does try to name something is still rejected.
            path.write_text(
                document[:first] + "\n## Nhân vật·Giang Thần\n" + document[first:],
                encoding="utf-8",
            )
            errors = creator_markdown_check.validate_episode(episode, project)
            self.assertTrue(
                [error for error in errors if "Tiêu đề phải được viết như thế này" in error], errors
            )

    def test_validator_catches_a_motion_duration_that_drifts_from_its_shot(self) -> None:
        """Thời lượng is what reaches the generator; a stale copy must not pass silently.

        Every other cross-document check compares text. Duration is a number the
        execution end acts on and VID-04/VID-13 arithmetic is built from, so a
        Prompt video that still carries a superseded shot length is a real defect
        even though the document parses and every string still matches.
        """
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            episode = project / "Tập phim/EP001"
            shutil.copytree(EPISODE, episode)
            self.assertEqual(
                creator_markdown_check.validate_episode(episode, project),
                [],
                "fixture must start clean",
            )
            video = episode / "Prompt video.md"
            document = video.read_text(encoding="utf-8")
            original = re.search(r"- Thời lượng: (\S+)", document)
            self.assertIsNotNone(original, "Prompt video must declare a duration")
            video.write_text(
                document.replace(original.group(0), "- Thời lượng: 99 giây", 1),
                encoding="utf-8",
            )

            errors = creator_markdown_check.validate_episode(episode, project)
            self.assertTrue(
                any("thời lượng trong prompt video" in error and "phải bằng phân cảnh" in error for error in errors),
                errors,
            )

    def test_validator_blocks_pending_or_implicit_text_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            episode = project / "Tập phim/EP001"
            shutil.copytree(EPISODE, episode)
            for name in ("Phân cảnh.md", "Prompt video.md"):
                path = episode / name
                document = path.read_text(encoding="utf-8")
                path.write_text(
                    document.replace(
                        f"- Ảnh tham chiếu đầu vào: {EXPLICIT_TEXT_TO_VIDEO}",
                        "- Ảnh tham chiếu đầu vào: Không。",
                        1,
                    ),
                    encoding="utf-8",
                )
            self.assertEqual(
                creator_markdown_check.validate_episode(episode, project), []
            )

        for label, (replacement, expected) in {
            "pending references": (
                "Không（Ảnh tham chiếu cần bổ sung：Giang ThầnNhận diện、办公室地理）。",
                "Còn ảnh tham chiếu cần bổ sung",
            ),
            "implicit fallback": (
                "Không（暂时不挂图）。",
                "không được tự chuyển sang Văn bản thành video",
            ),
        }.items():
            with self.subTest(case=label), tempfile.TemporaryDirectory() as directory:
                project = Path(directory)
                episode = project / "Tập phim/EP001"
                shutil.copytree(EPISODE, episode)
                for name in ("Phân cảnh.md", "Prompt video.md"):
                    path = episode / name
                    document = path.read_text(encoding="utf-8")
                    self.assertIn(f"- Ảnh tham chiếu đầu vào: {EXPLICIT_TEXT_TO_VIDEO}", document)
                    path.write_text(
                        document.replace(
                            f"- Ảnh tham chiếu đầu vào: {EXPLICIT_TEXT_TO_VIDEO}",
                            f"- Ảnh tham chiếu đầu vào: {replacement}",
                            1,
                        ),
                        encoding="utf-8",
                    )

                errors = creator_markdown_check.validate_episode(episode, project)
                self.assertTrue(
                    any(expected in error for error in errors),
                    errors,
                )

    def test_validator_blocks_partially_ready_references_before_final_prompt(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            episode = project / "Tập phim/EP001"
            shutil.copytree(EPISODE, episode)
            reference = project / "Đầu vào/Ảnh tham chiếu/Giang Thần定妆.png"
            reference.parent.mkdir(parents=True)
            reference.write_bytes(b"structural fixture")
            declaration = (
                "REF-JIANGCHEN-LOOK（Thứ tự：1）· Đầu vào/Ảnh tham chiếu/Giang Thần定妆.png"
                "《Giang Thần定妆照》（Vai trò：Ngoại hình；Chi phối：脸型、体态；Không được chi phối：Không gian cảnh地理、Bố cục、Hành động）"
                "；Ảnh tham chiếu cần bổ sung：办公室地理、本镜Khởi đầuBố cục。"
            )
            for name in ("Phân cảnh.md", "Prompt video.md"):
                path = episode / name
                document = path.read_text(encoding="utf-8")
                path.write_text(
                    document.replace(
                        f"- Ảnh tham chiếu đầu vào: {EXPLICIT_TEXT_TO_VIDEO}",
                        f"- Ảnh tham chiếu đầu vào: {declaration}",
                        1,
                    ),
                    encoding="utf-8",
                )
            video = episode / "Prompt video.md"
            video.write_text(
                video.read_text(encoding="utf-8").replace(
                    "- Cách tạo: Văn bản thành video", "- Cách tạo: Ảnh thành video", 1
                ),
                encoding="utf-8",
            )

            errors = creator_markdown_check.validate_episode(episode, project)
            self.assertTrue(
                any("Còn ảnh tham chiếu cần bổ sung. Chưa thể chốt prompt." in error for error in errors),
                errors,
            )
            self.assertFalse(
                any("Ảnh tham chiếu đầu vào phải khai báo đầy đủ REF theo đúng cú pháp" in error for error in errors),
                errors,
            )

    def test_visual_basis_resolves_against_the_visual_setting_document(self) -> None:
        entry = "Nhân vật“Giang Thần” (Chi phối: ngoại hình, tay không có dấu kim hoặc vết bầm)"
        for label, original, replacement, expected in (
            (
                "unknown entry",
                entry,
                "Nhân vật「不存在的人」（Chi phối：Nhận diện）",
                "Thiết kế xuất hiện tham chiếu tới mục không tồn tại trong Thiết kế hình ảnh.md: Nhân vật “不存在的人”",
            ),
            (
                "wrong category",
                entry,
                "Đạo cụ「Giang Thần」（Chi phối：Nhận diện）",
                "Thiết kế xuất hiện tham chiếu tới mục không tồn tại trong Thiết kế hình ảnh.md: Đạo cụ “Giang Thần”",
            ),
            (
                "free prose",
                f"«Thiết kế hình ảnh.md»·{entry}",
                "Giang Thần",
                "Thiết kế xuất hiện cần đúng cú pháp",
            ),
        ):
            with self.subTest(case=label), tempfile.TemporaryDirectory() as directory:
                project = Path(directory)
                episode = project / "Tập phim/EP001"
                shutil.copytree(EPISODE, episode)
                storyboard = episode / "Phân cảnh.md"
                document = storyboard.read_text(encoding="utf-8")
                self.assertIn(original, document)
                storyboard.write_text(
                    document.replace(original, replacement, 1), encoding="utf-8"
                )

                errors = creator_markdown_check.validate_episode(episode, project)
                self.assertTrue(
                    any(expected in error for error in errors), errors
                )

    def test_every_shot_declares_a_visual_basis_and_a_frozen_keyframe(self) -> None:
        storyboard = text("Phân cảnh.md")
        shots = sections(storyboard, "SHOT-")
        self.assertTrue(shots)
        for shot_id, body in shots.items():
            with self.subTest(shot=shot_id):
                basis = bullet_fields(body)["Thiết kế xuất hiện"]
                self.assertRegex(basis, r"^[«《]Thiết kế hình ảnh\.md[»》]·")
                self.assertRegex(
                    basis, r'(?:Nhân vật|Tạo hình|Bối cảnh|Đạo cụ)\s*[“「"][^”」"]+[”」"]\s*[(（]Chi phối[:：]\s*[^)）]+[)）]'
                )
                self.assertIn("### Prompt khung đầu", body)

        # Deleting the keyframe must not become the cheap way to satisfy the
        # coverage check.
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            episode = project / "Tập phim/EP001"
            shutil.copytree(EPISODE, episode)
            path = episode / "Phân cảnh.md"
            document = path.read_text(encoding="utf-8")
            marker = "### Prompt khung đầu\n> 9:16 vertical extreme close-up of a heavy"
            self.assertIn(marker, document)
            path.write_text(
                document.replace(
                    marker, "### Prompt khung đầu\n\n### Ghi chú thêm\n> 9:16 vertical extreme close-up of a heavy", 1
                ),
                encoding="utf-8",
            )
            errors = creator_markdown_check.validate_episode(episode, project)
            # The message now carries why, so match the claim and read the cause.
            reported = [
                error
                for error in errors
                if error.startswith(
                    "SHOT-EP001-001: Cần đúng một mục Prompt khung đầu"
                )
            ]
            self.assertEqual(len(reported), 1, errors)
            self.assertIn("Prompt khung đầu", reported[0])

    def test_a_closing_keyframe_is_optional_but_never_half_written(self) -> None:
        """Most shots end where they began, so absence is not a defect.

        A heading that is present and malformed is, though: it reads as a shot
        that has a closing anchor while nothing downstream can bind one.
        """

        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            episode = project / "Tập phim/EP001"
            shutil.copytree(EPISODE, episode)
            path = episode / "Phân cảnh.md"
            baseline = path.read_text(encoding="utf-8")

            # Absence is silent.
            self.assertNotIn("### Prompt khung cuối", baseline)
            self.assertFalse(
                [
                    error
                    for error in creator_markdown_check.validate_episode(episode, project)
                    if "Prompt khung cuối" in error
                ]
            )

            # An empty one is not.
            marker = "### Prompt khung đầu"
            self.assertIn(marker, baseline)
            path.write_text(
                baseline.replace(
                    marker, "### Prompt khung cuối\n\n" + marker, 1
                ),
                encoding="utf-8",
            )
            reported = [
                error
                for error in creator_markdown_check.validate_episode(episode, project)
                if "Cần đúng một mục Prompt khung cuối" in error
            ]
            self.assertEqual(len(reported), 1, reported)

    def test_screen_name_makes_a_foreign_language_keyframe_checkable(self) -> None:
        """The prompt body is English while Thiết kế hình ảnh.md is Chinese.

        `Hình ảnh代称` is the only declared bridge between them, so an English-prompt
        project must reach a stated conclusion for every character rather than
        letting an omission quietly switch the coverage check off.
        """
        visual = text("Thiết kế hình ảnh.md")
        self.assertIn("- Tên dùng trong prompt: Jiangchen", visual)
        self.assertIn("- Tên dùng trong prompt: Zhoubosen", visual)

        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            episode = project / "Tập phim/EP001"
            shutil.copytree(EPISODE, episode)
            document = episode / "Thiết kế hình ảnh.md"
            document.write_text(
                document.read_text(encoding="utf-8").replace(
                    "- Tên dùng trong prompt: Zhoubosen\n", "", 1
                ),
                encoding="utf-8",
            )
            # Omitting it is a soft warning (AST-13 reviewed_invariant), not a
            # hard script error, reported alongside any structural pass.
            result = creator_markdown_check.validate_episode_with_warnings(
                episode, project
            )
            self.assertEqual(result.errors, [])
            self.assertTrue(any(
                "Chu Bạc Sâm" in warning and "Tên dùng trong prompt" in warning
                for warning in result.warnings
            ), result.warnings)

            # Declaring Không is the honest opt-out for a body that never names the
            # entry, and it silences name matching for that entry only.
            document.write_text(
                document.read_text(encoding="utf-8").replace(
                    "- Đặc điểm ngoại hình: Mặt vuông, hàm nặng, tóc đinh bạc, ba nếp nhăn ngang trán, vai rộng, người đậm; Giọng ôn hòa. Sức ép chỉ bộc lộ qua cái cau mày, khoảng ngừng và động tác nâng ly trà nguội.",
                    "- Đặc điểm ngoại hình: Mặt vuông, hàm nặng, tóc đinh bạc, ba nếp nhăn ngang trán, vai rộng, người đậm；Giọng ôn hòa. Sức ép chỉ bộc lộ qua cái cau mày, khoảng ngừng và động tác nâng ly trà nguội。\n- Tên dùng trong prompt: Không",
                    1,
                ),
                encoding="utf-8",
            )
            storyboard = episode / "Phân cảnh.md"
            storyboard.write_text(
                storyboard.read_text(encoding="utf-8").replace(
                    "; Nhân vật“Chu Bạc Sâm” (Chi phối: ngoại hình, dáng người, tạo hình của tập)", "", 1
                ),
                encoding="utf-8",
            )
            self.assertEqual(
                creator_markdown_check.validate_episode(episode, project), []
            )

    def test_reference_slots_declare_one_purpose_from_the_closed_set(self) -> None:
        cases = {
            "missing purpose": (
                "REF-A（Thứ tự：1）· Đầu vào/a.png《Nhân vậtTham chiếu》（Chi phối：脸型；Không được chi phối：Hành động）",
                "REF thiếu Vai trò: REF-A",
            ),
            "unknown purpose": (
                "REF-A（Thứ tự：1）· Đầu vào/a.png《Nhân vậtTham chiếu》"
                "（Vai trò：全Tham chiếu；Chi phối：脸型；Không được chi phối：Hành động）",
                "REF có Vai trò ngoài danh sách cho phép: REF-A",
            ),
            "two start frames": (
                "REF-A（Thứ tự：1）· Đầu vào/a.png《Khung hình đầu》"
                "（Vai trò：Khung hình đầu；Chi phối：Khởi đầuBố cục；Không được chi phối：Hành động）；"
                "REF-B（Thứ tự：2）· Đầu vào/b.png《另一张Khung hình đầu》"
                "（Vai trò：Khung hình đầu；Chi phối：姿态；Không được chi phối：Hành động）",
                "Mỗi mục chỉ có thể có một ảnh tham chiếu cho Khung hình đầu",
            ),
            "end frame without a start frame": (
                "REF-A（Thứ tự：1）· Đầu vào/a.png《Khung hình cuối》"
                "（Vai trò：Khung hình cuối；Chi phối：Điểm cuốiBố cục；Không được chi phối：新Kết quả）",
                "Khi dùng ảnh Khung hình cuối, hãy khai báo cả ảnh Khung hình đầu",
            ),
        }
        for label, (declaration, expected) in cases.items():
            with self.subTest(case=label), tempfile.TemporaryDirectory() as directory:
                project = Path(directory)
                episode = project / "Tập phim/EP001"
                shutil.copytree(EPISODE, episode)
                for name in ("a.png", "b.png"):
                    reference = project / "Đầu vào" / name
                    reference.parent.mkdir(parents=True, exist_ok=True)
                    reference.write_bytes(b"structural fixture")
                for name in ("Phân cảnh.md", "Prompt video.md"):
                    path = episode / name
                    document = path.read_text(encoding="utf-8")
                    path.write_text(
                        document.replace(
                            f"- Ảnh tham chiếu đầu vào: {EXPLICIT_TEXT_TO_VIDEO}",
                            f"- Ảnh tham chiếu đầu vào: {declaration}",
                            1,
                        ),
                        encoding="utf-8",
                    )
                video = episode / "Prompt video.md"
                video.write_text(
                    video.read_text(encoding="utf-8").replace(
                        "- Cách tạo: Văn bản thành video", "- Cách tạo: Ảnh thành video", 1
                    ),
                    encoding="utf-8",
                )

                errors = creator_markdown_check.validate_episode(episode, project)
                self.assertTrue(
                    any(expected in error for error in errors), errors
                )

    def test_pending_gap_list_reports_its_own_separator(self) -> None:
        """A ；-joined gap list used to be reported as broken REF syntax.

        The obvious repair for that diagnostic is deleting the gap clause, which
        reinstates exactly the silent text-to-video downgrade #92 reported.
        """
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            episode = project / "Tập phim/EP001"
            shutil.copytree(EPISODE, episode)
            reference = project / "Đầu vào/Ảnh tham chiếu/Giang Thần定妆.png"
            reference.parent.mkdir(parents=True)
            reference.write_bytes(b"structural fixture")
            declaration = (
                "REF-JIANGCHEN-LOOK（Thứ tự：1）· Đầu vào/Ảnh tham chiếu/Giang Thần定妆.png"
                "《Giang Thần定妆照》（Vai trò：Ngoại hình；Chi phối：脸型、体态；Không được chi phối：Bố cục、Hành động）"
                "；Ảnh tham chiếu cần bổ sung：办公室地理；本镜Khung hình đầu"
            )
            path = episode / "Phân cảnh.md"
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    f"- Ảnh tham chiếu đầu vào: {EXPLICIT_TEXT_TO_VIDEO}",
                    f"- Ảnh tham chiếu đầu vào: {declaration}",
                    1,
                ),
                encoding="utf-8",
            )

            errors = creator_markdown_check.validate_episode(episode, project)
            self.assertTrue(
                any("Dùng dấu phẩy để tách các ảnh còn thiếu." in error for error in errors), errors
            )

    def test_repeating_the_document_name_before_each_entry_is_accepted(self) -> None:
        """A real skill run wrote it this way; it says the same thing.

        Rejecting a readable, unambiguous variant costs the creator a round trip
        and teaches nothing.
        """
        entries = [
            creator_markdown_check.VisualEntry(category, name, [name])
            for category, name in (("Nhân vật", "小宇"), ("Bối cảnh", "家庭书房"), ("Nhân vật", "妈妈"))
        ]
        prefix = creator_markdown_check.VISUAL_BASIS_PREFIX
        for label, value in {
            "prefix once": f"{prefix}Nhân vật「小宇」（Chi phối：Ngoại hình）；Bối cảnh「家庭书房」（Chi phối：灯位）。",
            "prefix repeated": (
                f"{prefix}Nhân vật「小宇」（Chi phối：Ngoại hình）；{prefix}Bối cảnh「家庭书房」（Chi phối：灯位）。"
            ),
            "repeated plus offscreen": (
                f"{prefix}Nhân vật「小宇」（Chi phối：Ngoại hình）；{prefix}Bối cảnh「家庭书房」（Chi phối：灯位）"
                f"；Ngoài hình：{prefix}Nhân vật「妈妈」。"
            ),
        }.items():
            with self.subTest(case=label):
                errors: list[str] = []
                creator_markdown_check._visual_basis(
                    value, "SHOT-EP001-001", entries, {}, errors
                )
                self.assertEqual(errors, [])

    def test_a_named_subject_that_is_not_in_frame_is_recorded_rather_than_claimed(
        self,
    ) -> None:
        """SHT-22 excludes offscreen subjects, so the field needs a way to say so.

        Without it the only way to silence a name the frame mentions but does not
        show is to declare an absent subject as present — the opposite of the rule.
        """
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            episode = project / "Tập phim/EP001"
            shutil.copytree(EPISODE, episode)
            storyboard = episode / "Phân cảnh.md"
            document = storyboard.read_text(encoding="utf-8")
            document = document.replace(
                "; Nhân vật“Chu Bạc Sâm” (Chi phối: ngoại hình, dáng người, tạo hình của tập)", "", 1
            )
            self.assertIn(
                "; Đạo cụ“Ly trà thủy tinh” (Chi phối: thành ly thủy tinh hai lớp và lá trà lắng đáy).", document
            )
            storyboard.write_text(
                document.replace(
                    "; Đạo cụ“Ly trà thủy tinh” (Chi phối: thành ly thủy tinh hai lớp và lá trà lắng đáy).",
                    "; Đạo cụ“Ly trà thủy tinh” (Chi phối: thành ly thủy tinh hai lớp và lá trà lắng đáy)"
                    "；Ngoài hình：Nhân vật「Chu Bạc Sâm」。",
                    1,
                ),
                encoding="utf-8",
            )
            self.assertEqual(
                creator_markdown_check.validate_episode(episode, project), []
            )

    def test_a_character_used_by_a_shot_is_nameable_in_the_prompt_language(
        self,
    ) -> None:
        """Omitting Hình ảnh代称 must not be a silent opt-out of the coverage check.

        The keyframe body defaults to `en` while `Thiết kế hình ảnh.md` is Chinese, which is
        exactly the shape issue #94 reported.
        """
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            episode = project / "Tập phim/EP001"
            shutil.copytree(EPISODE, episode)
            visual = episode / "Thiết kế hình ảnh.md"
            visual.write_text(
                visual.read_text(encoding="utf-8").replace(
                    "- Tên dùng trong prompt: Zhoubosen\n", "", 1
                ),
                encoding="utf-8",
            )
            result = creator_markdown_check.validate_episode_with_warnings(
                episode, project
            )
            self.assertEqual(result.errors, [])
            self.assertTrue(any(
                "Chu Bạc Sâm" in warning and "Tên dùng trong prompt" in warning
                for warning in result.warnings
            ), result.warnings)

            (project / "short-drama.json").write_text(
                '{"format": {"prompt_language": "vi-VN"}}', encoding="utf-8"
            )
            vi_result = creator_markdown_check.validate_episode_with_warnings(
                episode, project
            )
            self.assertEqual(
                [
                    item
                    for item in (*vi_result.errors, *vi_result.warnings)
                    if "Tên dùng trong prompt" in item
                ],
                [],
            )

    def test_a_broken_visual_basis_reports_only_its_own_syntax(self) -> None:
        """A parse failure must not also report every entry as uncovered."""
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            episode = project / "Tập phim/EP001"
            shutil.copytree(EPISODE, episode)
            storyboard = episode / "Phân cảnh.md"
            document = storyboard.read_text(encoding="utf-8")
            original = (
                "«Thiết kế hình ảnh.md»·Nhân vật“Giang Thần” (Chi phối: ngoại hình, dáng người, tạo hình của tập)"
                "; Nhân vật“Chu Bạc Sâm” (Chi phối: ngoại hình, dáng người, tạo hình của tập)"
            )
            self.assertIn(original, document)
            storyboard.write_text(
                document.replace(original, f"{original}；", 1), encoding="utf-8"
            )
            errors = creator_markdown_check.validate_episode(episode, project)
            self.assertEqual(
                [error for error in errors if "SHOT-EP001-002" in error],
                ["SHOT-EP001-002: Thiết kế xuất hiện cần đúng cú pháp: "
                 "[Thiết kế hình ảnh.md] · <Nhân vật|Tạo hình|Bối cảnh|Đạo cụ> “<Tên>” (Chi phối: <Phạm vi>). Tách các mục bằng dấu chấm phẩy."],
            )

    def test_prose_mentioning_the_field_is_not_a_malformed_declaration(self) -> None:
        errors: list[str] = []
        creator_markdown_check._visual_entries(
            "## Nhân vật · 甲\n\n- Đặc điểm ngoại hình: 长脸。\n\nTập nàymụcMục đíchTên dùng trong prompt都按tiếng Anh正文填写。\n",
            errors,
        )
        self.assertEqual(errors, [])

    def test_a_misspelled_screen_name_line_is_not_silently_dropped(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            episode = project / "Tập phim/EP001"
            shutil.copytree(EPISODE, episode)
            visual = episode / "Thiết kế hình ảnh.md"
            visual.write_text(
                visual.read_text(encoding="utf-8").replace(
                    "- Tên dùng trong prompt: Zhoubosen", " Tên dùng trong prompt: Zhoubosen", 1
                ),
                encoding="utf-8",
            )
            self.assertTrue(
                any(
                    "Tên prompt phải ghi rõ" in error
                    for error in creator_markdown_check.validate_episode(
                        episode, project
                    )
                )
            )

    def test_every_shipped_ref_slot_grammar_declares_a_purpose(self) -> None:
        """No shipped document may teach a REF slot the validator will reject.

        `Vai trò` was added to the grammar in one file and mandated "逐字" in
        another; a string-containment test on the file that was updated proves
        nothing about the file that was not.
        """
        slot = re.compile(
            r"REF-[^（\n]{1,80}（Thứ tự：[^）\n]{1,24}）· [^\n]{1,240}?"
            r"（(?P<scope>[^）\n]{1,240})）"
        )
        offenders = []
        for path in sorted(ROOT.rglob("*.md")):
            if ".git" in path.parts or "excerpt-chain" in path.parts:
                continue
            for match in slot.finditer(path.read_text(encoding="utf-8")):
                scope = match.group("scope")
                if "Chi phối: " in scope and not scope.startswith("Vai trò: "):
                    offenders.append(
                        f"{path.relative_to(ROOT)}: {match.group(0)[:90]}"
                    )
        self.assertEqual(offenders, [])

    def test_visual_basis_grammar_in_the_spec_is_what_the_validator_accepts(
        self,
    ) -> None:
        """Every 视觉依据 line the spec shows must validate as written."""
        entries = [
            creator_markdown_check.VisualEntry(category, name, [name])
            for category, name in (
                ("Nhân vật", "An"),
                ("Tạo hình", "许棠—深灰旧西装"),
                ("Bối cảnh", "Bến phà"),
                ("Bối cảnh", "教室"),
                ("Đạo cụ", "旧书包"),
                ("Nhân vật", "小明"),
            )
        ]
        shown = re.findall(
            r"^- Thiết kế xuất hiện: (.+)$",
            CREATOR_DOCUMENTS.read_text(encoding="utf-8"),
            re.MULTILINE,
        )
        self.assertTrue(shown)
        for value in shown:
            with self.subTest(value=value):
                errors: list[str] = []
                creator_markdown_check._visual_basis(
                    creator_markdown_check._fields(
                        f"- Thiết kế xuất hiện: {value}", owner="SPEC", errors=errors
                    )["Thiết kế xuất hiện"], "SPEC", entries, {}, errors
                )
                self.assertEqual(errors, [])

    def test_documented_shot_and_motion_pair_satisfies_the_pairing_rules(self) -> None:
        # A creator copies this pair as the starting shape; if the checker
        # rejects it, the contract contradicts its own validator.
        contract = CREATOR_DOCUMENTS.read_text(encoding="utf-8")
        examples = re.findall(r"```markdown\n(.*?)```", contract, re.DOTALL)
        shot = next(e for e in examples if e.startswith("## SHOT-EP001-001"))
        motion = next(e for e in examples if e.startswith("## MOTION-EP001-001"))
        shot_input = bullet_fields(shot)["Ảnh tham chiếu đầu vào"]
        motion_fields = bullet_fields(motion)
        self.assertEqual(
            creator_markdown_check._plain(shot_input),
            creator_markdown_check._plain(motion_fields["Ảnh tham chiếu đầu vào"]),
        )
        self.assertFalse(creator_markdown_check._has_pending_references(shot_input))
        if creator_markdown_check._is_explicit_text_to_video(shot_input):
            self.assertEqual(motion_fields["Cách tạo"], "Văn bản thành video")
            self.assertNotIn("SHOT-", motion_fields["Khung hình đầu"])

    def test_creator_markdown_validator_accepts_the_golden_episode(self) -> None:
        self.assertEqual(creator_markdown_check.validate_episode(EPISODE, ROOT), [])

    def test_validator_cli_survives_a_non_utf8_stdout_encoding(self) -> None:
        """回归：CLI 用 print(f"...") 直接写 stdout，而诊断与Tập phim路径都是tiếng Trung。

        stdout 重定向到文件或管道时 Windows 用 ANSI 代码页，默认的 strict Xử lý器
        在打印那一步抛 UnicodeEncodeError：一份完全合格的Tập phim退出码从 0 变成 1，
        不合格的Tập phim则只剩一段 traceback，创作者看不到到底哪里不对。stderr 早已
        Có backslashreplace，所以只有 stdout 会như ví dụ trên。POSIX 上用 PYTHONIOENCODING
        能走到同一个 TextIOWrapper，这条在开发机上就会红。
        """

        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            episode = project / "Tập phim/EP001"
            episode.parent.mkdir(parents=True)
            shutil.copytree(EPISODE, episode)
            result = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "skills/short-drama/scripts/creator_markdown_check.py"),
                    str(episode),
                    "--project-root",
                    str(project),
                ],
                check=False,
                capture_output=True,
                encoding="utf-8",
                env={**os.environ, "PYTHONIOENCODING": "ascii"},
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(result.stdout.startswith("OK: "), result.stdout)

    def test_creator_markdown_validator_accepts_a_real_ref_contract(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            episode = project / "Tập phim/EP001"
            shutil.copytree(EPISODE, episode)
            reference = project / "Đầu vào/Ảnh tham chiếu/Giang Thần定妆.png"
            reference.parent.mkdir(parents=True)
            reference.write_bytes(b"not decoded by the structural validator")
            scene_reference = project / "Tập phim/EP001/Kết quả sản xuất/images/办公室.png"
            scene_reference.parent.mkdir(parents=True)
            scene_reference.write_bytes(b"not decoded by the structural validator")
            unrelated_reference = project / "Tập phim/EP001/Kết quả sản xuất/images/海边.png"
            unrelated_reference.parent.mkdir(parents=True, exist_ok=True)
            unrelated_reference.write_bytes(b"must not be bound merely because it exists")
            declaration = (
                "REF-JIANGCHEN-LOOK（Thứ tự：1）· Đầu vào/Ảnh tham chiếu/Giang Thần定妆.png"
                "《Giang Thần定妆照》（Vai trò：Ngoại hình；Chi phối：脸型、体态；Không được chi phối：Bố cục、Hành động、表情）"
                "；REF-OFFICE-GEOGRAPHY（Thứ tự：2）· Tập phim/EP001/Kết quả sản xuất/images/办公室.png"
                "《办公室Không gian cảnh图》（Vai trò：Bố trí không gian；Chi phối：Không gian地理、光向；Không được chi phối：Nhân vậtNhận diện、Hành động、表情）"
            )
            self.assertNotIn("海边.png", declaration)
            for name in ("Phân cảnh.md", "Prompt video.md"):
                path = episode / name
                document = path.read_text(encoding="utf-8")
                path.write_text(
                    document.replace(
                        "- Ảnh tham chiếu đầu vào: Không (Văn bản thành video).", f"- Ảnh tham chiếu đầu vào: {declaration}", 1
                    ),
                    encoding="utf-8",
                )
            video = episode / "Prompt video.md"
            video.write_text(
                video.read_text(encoding="utf-8").replace(
                    "- Cách tạo: Văn bản thành video", "- Cách tạo: Ảnh thành video", 1
                ),
                encoding="utf-8",
            )
            image_prompts = episode / "Prompt ảnh.md"
            image_prompts.write_text(
                image_prompts.read_text(encoding="utf-8").replace(
                    "- Tham chiếu: Không có tham chiếu ngoài; Ba góc nhìn phải thống nhất khuôn mặt, tỷ lệ chiều cao và chi tiết trang phục.",
                    f"- Tham chiếu: {declaration}",
                    1,
                ),
                encoding="utf-8",
            )
            self.assertEqual(
                creator_markdown_check.validate_episode(episode, project), []
            )

    def test_creator_markdown_validator_rejects_cross_document_contract_breaks(
        self,
    ) -> None:
        mutations = {
            "missing IMG": (
                "Phân cảnh.md",
                "IMG-JIANGCHEN-SHEET«Bảng nhân vật Giang Thần»",
                "IMG-NOT-DEFINED《Bảng nhân vật Giang Thần》",
                "IMG Tiêu đề không tồn tại: IMG-NOT-DEFINED",
            ),
            "missing motion": (
                "Prompt video.md",
                "- Phân cảnh: SHOT-EP001-001",
                "- Phân cảnh: SHOT-EP001-999",
                "SHOT và MOTION không tương ứng một-một",
            ),
            "reference mode mismatch": (
                "Prompt video.md",
                "- Ảnh tham chiếu đầu vào: Không (Văn bản thành video).",
                "- Ảnh tham chiếu đầu vào: REF-X（Thứ tự：1）· Đầu vào/x.png《Ảnh tham chiếu》（Vai trò：Ngoại hình；Chi phối：脸型；Không được chi phối：Hành động）",
                "Cách tạo phải là Ảnh thành video",
            ),
            "missing static anchor": (
                "Prompt video.md",
                "- Hình ảnh mở đầu: A clean young East Asian man's right hand rests palm-down",
                "- Hình ảnh mở đầu: Không\n- 删除字段：A clean young East Asian man's right hand rests palm-down",
                "Prompt Văn bản thành video thiếu Hình ảnh mở đầu",
            ),
            "duplicate reference field": (
                "Prompt video.md",
                "- Ảnh tham chiếu đầu vào: Không (Văn bản thành video).",
                "- Ảnh tham chiếu đầu vào: Không（Văn bản thành video）。\n- Ảnh tham chiếu đầu vào: Không（Văn bản thành video）。",
                "trường bị lặp: Ảnh tham chiếu đầu vào",
            ),
            "hidden REF in no-input marker": (
                "Prompt video.md",
                "- Ảnh tham chiếu đầu vào: Không (Văn bản thành video).",
                "- Ảnh tham chiếu đầu vào: Không（ref-HERO）",
                "đầy đủ REF theo đúng cú pháp",
            ),
            "malformed image prompt item": (
                "Phân cảnh.md",
                "IMG-JIANGCHEN-SHEET«Bảng nhân vật Giang Thần» (Chi phối: ngoại hình, dáng người, quân phục của tập)",
                "IMG-JIANGCHEN-SHEET",
                "cú pháp Mục prompt ảnh chưa đầy đủ",
            ),
            "missing IMG copyable prompt": (
                "Prompt ảnh.md",
                "### Prompt có thể sao chép",
                "### 普通Ghi chú",
                "Cần đúng một mục Prompt có thể sao chép",
            ),
            "unquoted IMG prompt content": (
                "Prompt ảnh.md",
                "### Prompt có thể sao chép",
                "### Prompt có thể sao chép\nTHIS CRITICAL LINE IS NOT QUOTED",
                "Cần đúng một mục Prompt có thể sao chép",
            ),
            "invalid image reference declaration": (
                "Prompt ảnh.md",
                "- Tham chiếu: Không có tham chiếu ngoài; Ba góc nhìn phải thống nhất khuôn mặt, tỷ lệ chiều cao và chi tiết trang phục.",
                "- Tham chiếu: 随便写，不是无，也不是完整 REF",
                "trường Tham chiếu phải ghi Không có tham chiếu ngoài hoặc khai báo đầy đủ REF",
            ),
            "hidden REF after no-reference prefix": (
                "Prompt ảnh.md",
                "- Tham chiếu: Không có tham chiếu ngoài; Ba góc nhìn phải thống nhất khuôn mặt, tỷ lệ chiều cao và chi tiết trang phục.",
                "- Tham chiếu: Không có tham chiếu ngoài；REF-X（Thứ tự：1）· Đầu vào/x.png"
                "《Nhân vậtTham chiếu》（Chi phối：Nhận diện；Không được chi phối：Hành động）",
                "đầy đủ REF theo đúng cú pháp",
            ),
            "a star-bulleted continuity lock is not silently dropped": (
                "Thiết kế hình ảnh.md",
                LOCK_DECLARATION,
                "* Khóa liên tục：把常服Cố định住",
                "Khóa liên tục cần đúng cú pháp",
            ),
            "malformed continuity lock names the offending line": (
                "Thiết kế hình ảnh.md",
                LOCK_DECLARATION,
                "- Khóa liên tục: 把常服的立领Cố định住，别再变了",
                "Khóa liên tục cần đúng cú pháp: - Khóa liên tục: 把常服的立领Cố định住，别再变了",
            ),
            "continuity lock without a surface": (
                "Thiết kế hình ảnh.md",
                ")· Cụm từ cố định: pine-green lapel service jacket",
                ")· Cụm từ cố định: ",
                "Khóa liên tục cần đúng cú pháp",
            ),
            "continuity lock naming an unknown shot": (
                "Thiết kế hình ảnh.md",
                LOCK_SCOPE,
                "（Cú máy：SHOT-EP001-099；",
                "LOCK-JIANGCHEN-DRESS: Khóa liên tục trỏ đến cú máy không tồn tại: SHOT-EP001-099",
            ),
            "continuity lock naming an unknown image entry": (
                "Thiết kế hình ảnh.md",
                "Mục prompt ảnh: IMG-JIANGCHEN-SHEET",
                "Mục prompt ảnh：IMG-NOT-DEFINED",
                "Khóa liên tục trỏ đến mục IMG không tồn tại: IMG-NOT-DEFINED",
            ),
            "duplicate continuity lock id": (
                "Thiết kế hình ảnh.md",
                LOCK_DECLARATION,
                LOCK_DECLARATION + "\n" + LOCK_DECLARATION,
                "LOCK-JIANGCHEN-DRESS: Mã khóa liên tục bị trùng",
            ),
            "continuity lock mixing Toàn tập with named shots": (
                "Thiết kế hình ảnh.md",
                LOCK_SCOPE,
                "（Cú máy：Toàn tập、SHOT-EP001-002；",
                "không thể vừa ghi Toàn tập vừa liệt kê cú máy",
            ),
        }
        for label, (name, old, new, expected) in mutations.items():
            with self.subTest(case=label), tempfile.TemporaryDirectory() as directory:
                project = Path(directory)
                episode = project / "Tập phim/EP001"
                shutil.copytree(EPISODE, episode)
                path = episode / name
                document = path.read_text(encoding="utf-8")
                self.assertIn(old, document)
                path.write_text(document.replace(old, new, 1), encoding="utf-8")
                errors = creator_markdown_check.validate_episode(episode, project)
                self.assertTrue(any(expected in error for error in errors), errors)

    def test_creator_markdown_validator_rejects_missing_and_reordered_ref_files(
        self,
    ) -> None:
        bad_declarations = {
            "missing file": (
                "REF-A（Thứ tự：1）· Đầu vào/不存在.png《Nhân vậtTham chiếu》（Vai trò：Ngoại hình；Chi phối：脸型；Không được chi phối：Hành động）",
                "REF tệp không tồn tại: Đầu vào/不存在.png",
            ),
            "duplicate order": (
                "REF-A（Thứ tự：1）· Đầu vào/a.png《Nhân vậtTham chiếu》（Vai trò：Ngoại hình；Chi phối：脸型；Không được chi phối：Hành động）；"
                "REF-B（Thứ tự：1）· Đầu vào/b.png《Không gian cảnhTham chiếu》（Vai trò：Bố trí không gian；Chi phối：Không gian地理；Không được chi phối：Nhân vậtNhận diện）",
                "phải được đánh số liên tiếp từ 1, không trùng số",
            ),
            "missing separator": (
                "REF-A（Thứ tự：1）· Đầu vào/a.png《Nhân vậtTham chiếu》（Vai trò：Ngoại hình；Chi phối：脸型；Không được chi phối：Hành động）"
                "REF-B（Thứ tự：2）· Đầu vào/b.png《Không gian cảnhTham chiếu》（Vai trò：Bố trí không gian；Chi phối：Không gian地理；Không được chi phối：Nhân vậtNhận diện）",
                "đầy đủ REF theo đúng cú pháp",
            ),
            "duplicate path": (
                "REF-A（Thứ tự：1）· Đầu vào/a.png《Nhân vậtTham chiếu》（Vai trò：Ngoại hình；Chi phối：脸型；Không được chi phối：Hành động）；"
                "REF-B（Thứ tự：2）· Đầu vào/a.png《同一张图的第二个Nhận diện槽位》（Vai trò：Ngoại hình；Chi phối：体态；Không được chi phối：Bố cục）",
                "REF chỉ được khai báo một lần cho mỗi ảnh: Đầu vào/a.png",
            ),
            # Production binds each file once, so a second Vai trò on the same file
            # is a declaration no job can match.
            "same path with a second purpose": (
                "REF-A（Thứ tự：1）· Đầu vào/a.png《本镜Khởi đầuHình ảnh》（Vai trò：Khung hình đầu；Chi phối：Khởi đầuBố cục；Không được chi phối：终态）；"
                "REF-B（Thứ tự：2）· Đầu vào/a.png《同一张图的Tạo hình槽位》（Vai trò：Trạng thái tạo hình；Chi phối：Tạo hình trong tập；Không được chi phối：Bố cục）",
                "REF chỉ được khai báo một lần cho mỗi ảnh: Đầu vào/a.png",
            ),
            "conflicting scope": (
                "REF-A（Thứ tự：1）· Đầu vào/a.png《Nhân vậtTham chiếu》（Vai trò：Ngoại hình；Chi phối：Nhận diện；Không được chi phối：Nhận diện）",
                "Phạm vi được phép chi phối chồng lấn phạm vi loại trừ",
            ),
        }
        for label, (declaration, expected) in bad_declarations.items():
            with self.subTest(case=label), tempfile.TemporaryDirectory() as directory:
                errors = self._errors_with_reference_declaration(Path(directory), declaration)
                self.assertTrue(any(expected in error for error in errors), errors)

    def test_one_picture_doing_two_jobs_passes_as_one_slot(self) -> None:
        """The repair the duplicate-path error asks for is itself accepted."""
        declaration = (
            "REF-A（Thứ tự：1）· Đầu vào/a.png《本镜Khởi đầuHình ảnh》"
            "（Vai trò：Khung hình đầu；Chi phối：Khởi đầuBố cục、Tạo hình trong tập；Không được chi phối：终态）"
        )
        with tempfile.TemporaryDirectory() as directory:
            errors = self._errors_with_reference_declaration(Path(directory), declaration)
        self.assertEqual(errors, [])

    @staticmethod
    def _errors_with_reference_declaration(project: Path, declaration: str) -> list[str]:
        episode = project / "Tập phim/EP001"
        shutil.copytree(EPISODE, episode)
        (project / "Đầu vào").mkdir()
        (project / "Đầu vào/a.png").write_bytes(b"a")
        (project / "Đầu vào/b.png").write_bytes(b"b")
        for name in ("Phân cảnh.md", "Prompt video.md"):
            path = episode / name
            document = path.read_text(encoding="utf-8")
            path.write_text(
                document.replace(
                    "- Ảnh tham chiếu đầu vào: Không (Văn bản thành video).", f"- Ảnh tham chiếu đầu vào: {declaration}", 1
                ),
                encoding="utf-8",
            )
        video = episode / "Prompt video.md"
        video.write_text(
            video.read_text(encoding="utf-8").replace(
                "- Cách tạo: Văn bản thành video", "- Cách tạo: Ảnh thành video", 1
            ),
            encoding="utf-8",
        )
        return creator_markdown_check.validate_episode(episode, project)

    def test_a_lock_written_with_any_list_marker_still_validates(self) -> None:
        """A lock must never become a no-op because of how its bullet is typed."""
        declaration = LOCK_DECLARATION
        for label, written in {
            "indented": "  " + declaration,
            "full-width space": declaration.replace("- Khóa liên tục", "-\u3000Khóa liên tục", 1),
            "star marker": declaration.replace("- ", "* ", 1),
            "plus marker": declaration.replace("- ", "+ ", 1),
        }.items():
            with self.subTest(marker=label), tempfile.TemporaryDirectory() as directory:
                project = Path(directory)
                episode = project / "Tập phim/EP001"
                shutil.copytree(EPISODE, episode)
                visual = episode / "Thiết kế hình ảnh.md"
                document = visual.read_text(encoding="utf-8")
                self.assertIn(declaration, document)
                visual.write_text(
                    document.replace(declaration, written, 1), encoding="utf-8"
                )
                # Written this way it must still pass on the correct episode...
                self.assertEqual(
                    creator_markdown_check.validate_episode(episode, project), []
                )
                # ...and still catch an unknown shot ID referenced by the lock.
                visual.write_text(
                    document.replace(
                        declaration,
                        written.replace(LOCK_SCOPE, "（Cú máy：SHOT-EP001-099；", 1),
                        1,
                    ),
                    encoding="utf-8",
                )
                self.assertTrue(
                    any(
                        "LOCK-JIANGCHEN-DRESS: Khóa liên tục trỏ đến cú máy không tồn tại: SHOT-EP001-099" in err
                        for err in creator_markdown_check.validate_episode(episode, project)
                    )
                )

    def test_a_locked_surface_survives_a_hard_wrapped_prompt(self) -> None:
        """The copyable prompt renders as one paragraph; its source line breaks
        are not part of the text the creator wrote."""
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            episode = project / "Tập phim/EP001"
            shutil.copytree(EPISODE, episode)
            images = episode / "Prompt ảnh.md"
            document = images.read_text(encoding="utf-8")
            self.assertIn("pine-green lapel service jacket buttoned", document)
            images.write_text(
                document.replace(
                    "pine-green lapel service jacket buttoned",
                    "pine-green lapel\n> service jacket buttoned",
                    1,
                ),
                encoding="utf-8",
            )
            self.assertEqual(
                creator_markdown_check.validate_episode(episode, project), []
            )

    def test_continuity_locks_are_optional(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            episode = project / "Tập phim/EP001"
            shutil.copytree(EPISODE, episode)
            visual = episode / "Thiết kế hình ảnh.md"
            visual.write_text(
                "\n".join(
                    line
                    for line in visual.read_text(encoding="utf-8").splitlines()
                    if "Khóa liên tục" not in line
                )
                + "\n",
                encoding="utf-8",
            )
            self.assertEqual(
                creator_markdown_check.validate_episode(episode, project), []
            )

    def test_frozen_keyframes_are_copyable_markdown_blocks(self) -> None:
        storyboard = text("Phân cảnh.md")
        for shot_id in heading_ids(storyboard, "SHOT-"):
            with self.subTest(shot=shot_id):
                self.assertRegex(frozen_prompt(storyboard, shot_id), r"^\s*>\s*\S")

    def test_screenplay_is_accepted_by_the_duration_estimator(self) -> None:
        blocks, summary = duration_estimate.parse_script_blocks(
            (EPISODE / "Kịch bản.md").read_bytes(),
            speakers={"Giang Thần", "Chu Bạc Sâm", "Cấp trên", "Người của đơn vị khác"},
        )
        self.assertEqual(summary["review_status"], "clean")
        self.assertEqual(summary["source_issue_count"], 0)
        self.assertGreater(len(blocks), 0)

    def test_image_prompts_are_copyable_and_bounded(self) -> None:
        prompts = text("Prompt ảnh.md")
        ids = heading_ids(prompts, "IMG-")
        self.assertGreater(len(ids), 0)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(headings(prompts, 3), ["Prompt có thể sao chép"] * len(ids))
        for image_id, body in sections(prompts, "IMG-").items():
            with self.subTest(prompt=image_id):
                prompt_headings = headings(body, 3)
                self.assertEqual(prompt_headings, ["Prompt có thể sao chép"])
                self.assertRegex(body.split("### ", 1)[1], r"\n>\s*\S")

    def test_every_creator_knowledge_reference_is_reachable(self) -> None:
        for skill_name in ACTIVE_CREATOR_SKILLS:
            skill_root = ROOT / "skills" / skill_name
            references = {
                path.resolve() for path in (skill_root / "references").rglob("*.md")
            }
            reachable = reachable_markdown(skill_root / "SKILL.md", skill_root)
            with self.subTest(skill=skill_name):
                self.assertEqual(
                    references - reachable,
                    set(),
                    "knowledge kept on disk but unreachable from the skill",
                )

    def test_creator_knowledge_inventory_is_preserved(self) -> None:
        for skill_name, expected in EXPECTED_KNOWHOW.items():
            references = ROOT / "skills" / skill_name / "references"
            actual = {path.name for path in references.glob("*.md")}
            with self.subTest(skill=skill_name):
                self.assertEqual(actual, expected)

    def test_creator_rule_catalogs_keep_blocking_invariants_only(self) -> None:
        expected = {
            "short-drama-develop": {
                "STY-03", "STY-05", "STY-07", "STY-09", "STY-18", "STY-23", "STY-29",
            },
            "short-drama-write": {"SCR-03", "SCR-05", "SCR-25"},
            "short-drama-assets": {
                "AST-01", "AST-02", "AST-03", "AST-05", "AST-07",
                "AST-08", "AST-09", "AST-10", "AST-13", "AST-14",
                "CON-01", "CON-02", "CON-07",
            },
            "short-drama-image-prompts": {
                "IMG-01", "IMG-03", "IMG-04", "IMG-05", "IMG-07",
                "IMG-08", "IMG-09", "IMG-10", "IMG-11", "IMG-13",
            },
            "short-drama-storyboard": {
                "SHT-01", "SHT-02", "SHT-05", "SHT-06", "SHT-08", "SHT-09",
                "SHT-10", "SHT-12", "SHT-13", "SHT-14", "SHT-15", "SHT-16",
                "SHT-17", "SHT-19", "SHT-20", "SHT-21", "SHT-22", "SHT-23",
                "SHT-24", "SHT-25", "SHT-26",
                "CON-01", "CON-02", "CON-07",
            },
            "short-drama-video-prompts": {
                "VID-01", "VID-03", "VID-04", "VID-05", "VID-06", "VID-11",
                "VID-12", "VID-13", "VID-15", "VID-17", "VID-19", "VID-20",
                "VID-22", "VID-24", "VID-25", "VID-27", "VID-29",
                "CON-01", "CON-02", "CON-07",
            },
            "short-drama-review": {"REV-01", "REV-02", "REV-03", "REV-07", "REV-09"},
        }
        row_re = re.compile(
            r"^\|\s*`?([A-Z]{3}-\d{2})`?\s*\|\s*`?([a-z_]+)`?\s*\|", re.MULTILINE
        )
        for skill_name, rule_ids in expected.items():
            contract = (
                ROOT / "skills" / skill_name / "references/trach-nhiem-va-quy-tac.md"
            ).read_text(encoding="utf-8")
            rows = row_re.findall(contract)
            actual = {rule_id for rule_id, _ in rows}
            tiers = {tier for _, tier in rows}
            with self.subTest(skill=skill_name):
                self.assertEqual(actual, rule_ids)
                self.assertLessEqual(
                    tiers, {"structural_invariant", "reviewed_invariant"}
                )


if __name__ == "__main__":
    unittest.main()
