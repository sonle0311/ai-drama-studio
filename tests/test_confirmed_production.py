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
from unittest import mock

from tests.fixtures.production_harness import inject


SUITE = Path(__file__).resolve().parents[1]
CORE_SCRIPT = SUITE / "skills/short-drama/scripts/project_tool.py"
PRODUCTION_SCRIPT = SUITE / "skills/short-drama-produce/scripts/production_tool.py"
FIXTURE_ADAPTER = SUITE / "tests/fixtures/fixture_adapter.py"
CREATOR_VALIDATOR = SUITE / "skills/short-drama/scripts/creator_markdown_check.py"
CREATOR_EXAMPLE = SUITE / "examples/creator-first/EP001"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


project_tool = load_module("production_core", CORE_SCRIPT)
production_tool = load_module("confirmed_production", PRODUCTION_SCRIPT)
creator_markdown_check = load_module("creator_markdown_check", CREATOR_VALIDATOR)


# These protocol tests inject a local subprocess double; real Flow2API CLI paths
# and gateway contracts are exercised by test_provider_adapters.
inject(production_tool)
TRANSPORT_HARNESS = SUITE / "tests/fixtures/production_harness.py"


class ConfirmedProductionTests(unittest.TestCase):
    def make_project(self, directory: str) -> Path:
        root = Path(directory) / "project"
        project_tool.initialize_project(
            root,
            title="投产测试",
            language="zh-CN",
            aspect_ratio="9:16",
            suite_root=SUITE / "skills/short-drama",
        )
        source = root / "Tập phim/EP001/制作规格.md"
        source.parent.mkdir(parents=True)
        source.write_text("当前PromptNguồn\n", encoding="utf-8")
        reference = root / "Đầu vào/reference.png"
        reference.write_bytes(b"reference")
        return root

    def write_job(
        self,
        root: Path,
        *,
        modality: str = "image",
        job_id: str = "EP001-SHOT001",
        prompt: str = "一名Vai diễn站在Đêm mưa门口",
        output: str | None = None,
        overwrite: bool = False,
        parameters: dict | None = None,
    ) -> Path:
        extensions = {"image": "png", "video": "mp4"}
        output = output or (
            f"Tập phim/EP001/Kết quả sản xuất/{modality}/{job_id}.{extensions[modality]}"
        )
        path = root / "job.json"
        path.write_text(
            json.dumps(
                {
                    "schema_version": "1.0",
                    "job_id": job_id,
                    "modality": modality,
                    "adapter": "fixture",
                    "prompt": prompt,
                    "source": "Tập phim/EP001/制作规格.md",
                    "references": ["Đầu vào/reference.png"],
                    "outputs": [output],
                    "parameters": parameters or {"count": 1},
                    "overwrite": overwrite,
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        return path

    def write_creator_video_job(
        self,
        root: Path,
        *,
        prompt: str = "The same woman turns toward the door.",
        reference_path: str = "Đầu vào/reference.png",
        may_control: list[str] | None = None,
        must_not_control: list[str] | None = None,
    ) -> Path:
        source = root / "Tập phim/EP001/Prompt video.md"
        source.write_text(
            "# EP001 Prompt video\n\n"
            "## MOTION-EP001-001 · 回头\n\n"
            "- Phân cảnh: SHOT-EP001-001\n"
            "- Ảnh tham chiếu đầu vào: REF-HERO（Thứ tự：1）· "
            "Đầu vào/reference.png《女主定妆照》"
            "（Chi phối：Nhận diện、Tạo hình；Không được chi phối：Bố cục、Hành động）\n\n"
            "### Prompt có thể sao chép\n"
            "> The same woman turns toward the door.\n",
            encoding="utf-8",
        )
        path = root / "creator-video-job.json"
        path.write_text(
            json.dumps(
                {
                    "schema_version": "1.0",
                    "job_id": "EP001-MOTION001",
                    "modality": "video",
                    "adapter": "fixture",
                    "prompt": prompt,
                    "source": "Tập phim/EP001/Prompt video.md",
                    "source_entry": "MOTION-EP001-001",
                    "reference_bindings": [
                        {
                            "slot_id": "REF-HERO",
                            "order": 1,
                            "path": reference_path,
                            "label": "女主定妆照",
                            "role": "identity_and_look",
                            "may_control": (
                                ["Nhận diện", "Tạo hình"]
                                if may_control is None
                                else may_control
                            ),
                            "must_not_control": (
                                ["Bố cục", "Hành động"]
                                if must_not_control is None
                                else must_not_control
                            ),
                        }
                    ],
                    "outputs": ["Tập phim/EP001/Kết quả sản xuất/video/SHOT-EP001-001.mp4"],
                    "parameters": {},
                    "overwrite": False,
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        return path

    def write_creator_image_job(
        self,
        root: Path,
        *,
        reference_declaration: str = "Không có tham chiếu ngoài；保持Nhân vật年龄与Tạo hình一致。",
        include_binding: bool = False,
    ) -> Path:
        prompt = "A young East Asian woman stands beside a rain-dark door."
        source = root / "Tập phim/EP001/Prompt ảnh.md"
        source.write_text(
            "# EP001 Prompt ảnh\n\n"
            "## IMG-EP001-HERO · 女主Vai diễn板\n\n"
            f"- Tham chiếu: {reference_declaration}\n\n"
            "### Prompt có thể sao chép\n"
            f"> {prompt}\n",
            encoding="utf-8",
        )
        document: dict[str, object] = {
            "schema_version": "1.0",
            "job_id": "EP001-IMG-HERO",
            "modality": "image",
            "adapter": "fixture",
            "prompt": prompt,
            "source": "Tập phim/EP001/Prompt ảnh.md",
            "source_entry": "IMG-EP001-HERO",
            "outputs": ["Tập phim/EP001/Kết quả sản xuất/image/IMG-EP001-HERO.png"],
            "parameters": {},
            "overwrite": False,
        }
        if include_binding:
            document["reference_bindings"] = [
                {
                    "slot_id": "REF-HERO",
                    "order": 1,
                    "path": "Đầu vào/reference.png",
                    "label": "女主定妆照",
                    "role": "identity_and_look",
                    "may_control": ["Nhận diện", "Tạo hình"],
                    "must_not_control": ["Bố cục", "Hành động"],
                }
            ]
        path = root / "creator-image-job.json"
        path.write_text(
            json.dumps(document, ensure_ascii=False), encoding="utf-8"
        )
        return path

    def adapter_config(
        self, directory: str, *, fail: bool = False, submit_then_fail: bool = False
    ) -> Path:
        command = [sys.executable, str(FIXTURE_ADAPTER)]
        if fail:
            command.append("--fail")
        if submit_then_fail:
            command.append("--submit-then-fail")
        path = Path(directory) / "adapters.json"
        path.write_text(
            json.dumps(
                {
                    "adapters": {
                        "fixture": {
                            "command": command,
                            "timeout_seconds": 30,
                        }
                    }
                }
            ),
            encoding="utf-8",
        )
        return path

    def prepare_and_confirm(self, root: Path, job: Path) -> dict:
        preview = production_tool.prepare_job(root, job)
        production_tool.confirm_job(
            root,
            job_id=preview["job_id"],
            confirmation=preview["confirmation"],
        )
        return preview

    def test_prepare_only_returns_a_complete_preview_and_creates_no_media(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_job(root)
            preview = production_tool.prepare_job(root, job)

            self.assertEqual(preview["state"], "needs_confirmation")
            self.assertEqual(preview["count"], 1)
            self.assertEqual(preview["prompt"], "一名Vai diễn站在Đêm mưa门口")
            self.assertEqual(preview["adapter"], "fixture")
            self.assertTrue(preview["confirmation"].startswith("CONFIRM EP001-SHOT001 "))
            self.assertFalse((root / preview["outputs"][0]).exists())
            self.assertEqual(
                production_tool.job_status(root, job_id="EP001-SHOT001")["state"],
                "needs_confirmation",
            )

    def test_creator_source_entry_binds_prompt_and_reference_semantics(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            preview = production_tool.prepare_job(
                root, self.write_creator_video_job(root)
            )

            self.assertEqual(preview["source_entry"], "MOTION-EP001-001")
            self.assertEqual(preview["references"], ["Đầu vào/reference.png"])
            self.assertEqual(
                preview["reference_bindings"],
                [
                    {
                        "slot_id": "REF-HERO",
                        "order": 1,
                        "path": "Đầu vào/reference.png",
                        "label": "女主定妆照",
                        "role": "identity_and_look",
                        "may_control": ["Nhận diện", "Tạo hình"],
                        "must_not_control": ["Bố cục", "Hành động"],
                    }
                ],
            )

    def test_creator_image_source_entry_supports_no_ref_and_real_ref(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            preview = production_tool.prepare_job(
                root, self.write_creator_image_job(root)
            )
            self.assertEqual(preview["source_entry"], "IMG-EP001-HERO")
            self.assertEqual(preview["references"], [])

        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            declaration = (
                "REF-HERO（Thứ tự：1）· Đầu vào/reference.png《女主定妆照》"
                "（Chi phối：Nhận diện、Tạo hình；Không được chi phối：Bố cục、Hành động）"
            )
            preview = production_tool.prepare_job(
                root,
                self.write_creator_image_job(
                    root,
                    reference_declaration=declaration,
                    include_binding=True,
                ),
            )
            self.assertEqual(preview["references"], ["Đầu vào/reference.png"])

    def test_source_entry_rejects_unbound_refs_wrong_kind_and_ambiguous_markdown(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_creator_image_job(root)
            document = json.loads(job.read_text(encoding="utf-8"))
            document.pop("source_entry")
            document["prompt"] = "NOT canonical"
            job.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "requires source_entry"):
                production_tool.prepare_job(root, job)

        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_creator_image_job(root)
            document = json.loads(job.read_text(encoding="utf-8"))
            document["references"] = ["Đầu vào/reference.png"]
            job.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "must match reference_bindings"):
                production_tool.prepare_job(root, job)

        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_creator_image_job(root)
            document = json.loads(job.read_text(encoding="utf-8"))
            document["source_entry"] = "MOTION-EP001-001"
            job.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "does not match the job modality"):
                production_tool.prepare_job(root, job)

        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_creator_image_job(root)
            document = json.loads(job.read_text(encoding="utf-8"))
            canonical = root / "Tập phim/EP001/Prompt ảnh.md"
            arbitrary = root / "Tập phim/EP001/任意.md"
            arbitrary.write_text(canonical.read_text(encoding="utf-8"), encoding="utf-8")
            document["source"] = "Tập phim/EP001/任意.md"
            job.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "canonical creator Markdown path"):
                production_tool.prepare_job(root, job)

        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_creator_image_job(root)
            source = root / "Tập phim/EP001/Prompt ảnh.md"
            source.write_text(
                source.read_text(encoding="utf-8")
                + "\n## IMG-EP001-HERO · 重复条目\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "duplicated"):
                production_tool.prepare_job(root, job)

        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_creator_image_job(root)
            source = root / "Tập phim/EP001/Prompt ảnh.md"
            source.write_text(
                source.read_text(encoding="utf-8")
                + "\n### Prompt có thể sao chép\n> duplicate\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "duplicate copyable prompts"):
                production_tool.prepare_job(root, job)

        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_creator_image_job(root)
            source = root / "Tập phim/EP001/Prompt ảnh.md"
            source.write_text(
                source.read_text(encoding="utf-8").replace(
                    "> A young East Asian woman stands beside a rain-dark door.",
                    "> A young East Asian woman stands beside a rain-dark door.\n"
                    "THIS CRITICAL LINE IS NOT QUOTED",
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "unquoted content"):
                production_tool.prepare_job(root, job)


    def test_source_entry_requires_ref_separators_and_non_conflicting_scopes(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_creator_video_job(root)
            source = root / "Tập phim/EP001/Prompt video.md"
            source.write_text(
                source.read_text(encoding="utf-8").replace(
                    "- Ảnh tham chiếu đầu vào: REF-HERO（Thứ tự：1）· "
                    "Đầu vào/reference.png《女主定妆照》"
                    "（Chi phối：Nhận diện、Tạo hình；Không được chi phối：Bố cục、Hành động）",
                    "- Ảnh tham chiếu đầu vào: Không（ref-HERO）",
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "declaration is invalid"):
                production_tool.prepare_job(root, job)

        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            declaration = (
                "Không có tham chiếu ngoài；ref-HERO（Thứ tự：1）· Đầu vào/reference.png"
                "《女主定妆照》（Chi phối：Nhận diện；Không được chi phối：Hành động）"
            )
            job = self.write_creator_image_job(
                root, reference_declaration=declaration, include_binding=True
            )
            with self.assertRaisesRegex(ValueError, "declaration is invalid"):
                production_tool.prepare_job(root, job)

        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            declaration = (
                "REF-HERO（Thứ tự：1）· Đầu vào/reference.png《女主定妆照》"
                "（Chi phối：Nhận diện；Không được chi phối：Hành động）"
                "REF-LOOK（Thứ tự：2）· Đầu vào/second.png《Trang phụcTham chiếu》"
                "（Chi phối：Tạo hình；Không được chi phối：Bố cục）"
            )
            (root / "Đầu vào/second.png").write_bytes(b"second")
            job = self.write_creator_image_job(
                root, reference_declaration=declaration, include_binding=True
            )
            document = json.loads(job.read_text(encoding="utf-8"))
            document["reference_bindings"].append(
                {
                    "slot_id": "REF-LOOK",
                    "order": 2,
                    "path": "Đầu vào/second.png",
                    "label": "Trang phụcTham chiếu",
                    "role": "look",
                    "may_control": ["Tạo hình"],
                    "must_not_control": ["Bố cục"],
                }
            )
            job.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "declaration is invalid"):
                production_tool.prepare_job(root, job)

        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_creator_video_job(
                root, may_control=["Nhận diện"], must_not_control=["Nhận diện"]
            )
            with self.assertRaisesRegex(ValueError, "must not overlap"):
                production_tool.prepare_job(root, job)

    def test_pre_contract_stored_jobs_remain_readable(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            preview = production_tool.prepare_job(root, self.write_job(root))
            path = production_tool._job_path(root, preview["job_id"])
            document = json.loads(path.read_text(encoding="utf-8"))
            document.pop("source_entry")
            document.pop("reference_bindings")
            execution = {
                key: document[key]
                for key in production_tool.LEGACY_STORED_EXECUTION_KEYS
            }
            document["fingerprint"] = production_tool.sha256_bytes(
                production_tool._canonical(execution)
            )
            path.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")

            restored = production_tool._read_job(root, preview["job_id"])

            self.assertIsNone(restored["source_entry"])
            self.assertEqual(restored["reference_bindings"], [])

    def test_creator_source_entry_rejects_prompt_or_reference_drift(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            with self.assertRaisesRegex(ValueError, "prompt does not match"):
                production_tool.prepare_job(
                    root,
                    self.write_creator_video_job(root, prompt="A different prompt."),
                )

        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            wrong = root / "Đầu vào/wrong.png"
            wrong.write_bytes(b"wrong")
            with self.assertRaisesRegex(ValueError, "bindings do not match"):
                production_tool.prepare_job(
                    root,
                    self.write_creator_video_job(root, reference_path="Đầu vào/wrong.png"),
                )

        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            with self.assertRaisesRegex(ValueError, "bindings do not match"):
                production_tool.prepare_job(
                    root,
                    self.write_creator_video_job(root, must_not_control=["背景"]),
                )

    def test_reference_bindings_require_bounded_may_and_must_not_scopes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_creator_video_job(root, must_not_control=[])
            with self.assertRaisesRegex(ValueError, "must_not_control"):
                production_tool.prepare_job(root, job)

    def test_run_requires_the_exact_explicit_confirmation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_job(root)
            config = self.adapter_config(directory)
            preview = production_tool.prepare_job(root, job)

            with self.assertRaises(production_tool.ConfirmationRequiredError):
                production_tool.run_job(
                    root, job_id="EP001-SHOT001", adapter_config=config
                )
            with self.assertRaises(production_tool.ConfirmationRequiredError):
                production_tool.confirm_job(
                    root,
                    job_id="EP001-SHOT001",
                    confirmation="yes, generate it",
                )

            production_tool.confirm_job(
                root,
                job_id="EP001-SHOT001",
                confirmation=preview["confirmation"],
            )
            self.assertEqual(
                production_tool.job_status(root, job_id="EP001-SHOT001")["state"],
                "confirmed",
            )

    def test_changed_job_invalidates_a_previous_confirmation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_job(root, prompt="版本一")
            preview = self.prepare_and_confirm(root, job)
            self.write_job(root, prompt="版本二")
            changed = production_tool.prepare_job(root, job)

            self.assertNotEqual(preview["confirmation"], changed["confirmation"])
            with self.assertRaises(production_tool.ConfirmationRequiredError):
                production_tool.run_job(
                    root,
                    job_id="EP001-SHOT001",
                    adapter_config=self.adapter_config(directory),
                )

    def test_stored_job_tampering_cannot_reuse_an_old_confirmation(self) -> None:
        mutations = {
            "prompt": lambda document: document.update(prompt="未确认的新Prompt"),
            "output": lambda document: document.update(
                outputs=["production/unconfirmed.png"]
            ),
            "parameters": lambda document: document.update(parameters={"count": 9}),
        }
        for label, mutate in mutations.items():
            with self.subTest(field=label), tempfile.TemporaryDirectory() as directory:
                root = self.make_project(directory)
                job = self.write_job(root)
                preview = self.prepare_and_confirm(root, job)
                stored_path = production_tool._job_path(root, preview["job_id"])
                document = json.loads(stored_path.read_text(encoding="utf-8"))
                original_fingerprint = document["fingerprint"]
                mutate(document)
                self.assertEqual(document["fingerprint"], original_fingerprint)
                stored_path.write_text(
                    json.dumps(document, ensure_ascii=False), encoding="utf-8"
                )

                with self.assertRaisesRegex(ValueError, "fingerprint"):
                    production_tool.run_job(
                        root,
                        job_id=preview["job_id"],
                        adapter_config=self.adapter_config(directory),
                    )
                receipt = json.loads(
                    production_tool._confirmation_path(
                        root, preview["job_id"]
                    ).read_text(encoding="utf-8")
                )
                self.assertIsNone(receipt["consumed_at"])
                audit = production_tool.audit_project(root)
                self.assertEqual(audit["status"], "attention")
                self.assertEqual(
                    audit["problems"],
                    [
                        {
                            "code": "invalid_job_record",
                            "record": stored_path.name,
                            "action": "repair_production_metadata",
                        }
                    ],
                )

    def test_metadata_parent_symlinks_cannot_escape_the_project(self) -> None:
        def link_directory(link: Path, target: Path) -> None:
            try:
                link.symlink_to(target, target_is_directory=True)
            except (OSError, NotImplementedError) as exc:
                self.skipTest(f"directory symlinks unavailable: {exc}")

        with self.subTest(directory="jobs"), tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            outside = Path(directory) / "outside-jobs"
            outside.mkdir()
            jobs = root / ".short-drama/production/jobs"
            jobs.parent.mkdir(parents=True)
            link_directory(jobs, outside)

            with self.assertRaisesRegex(ValueError, "metadata directory"):
                production_tool.prepare_job(root, self.write_job(root))
            self.assertEqual(list(outside.iterdir()), [])

        with self.subTest(directory="confirmations"), tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_job(root)
            preview = production_tool.prepare_job(root, job)
            outside = Path(directory) / "outside-confirmations"
            outside.mkdir()
            confirmations = root / ".short-drama/production/confirmations"
            link_directory(confirmations, outside)

            with self.assertRaisesRegex(ValueError, "metadata directory"):
                production_tool.confirm_job(
                    root,
                    job_id=preview["job_id"],
                    confirmation=preview["confirmation"],
                )
            self.assertEqual(list(outside.iterdir()), [])

        with self.subTest(directory="runs"), tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_job(root)
            preview = self.prepare_and_confirm(root, job)
            outside = Path(directory) / "outside-runs"
            outside.mkdir()
            runs = root / ".short-drama/production/runs"
            link_directory(runs, outside)

            with self.assertRaisesRegex(ValueError, "metadata directory"):
                production_tool.run_job(
                    root,
                    job_id=preview["job_id"],
                    adapter_config=self.adapter_config(directory),
                )
            receipt = json.loads(
                production_tool._confirmation_path(root, preview["job_id"]).read_text(
                    encoding="utf-8"
                )
            )
            self.assertIsNone(receipt["consumed_at"])
            self.assertEqual(list(outside.iterdir()), [])

    def test_changed_input_requires_prepare_and_confirmation_again(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_job(root)
            self.prepare_and_confirm(root, job)
            (root / "Tập phim/EP001/制作规格.md").write_text(
                "PromptNguồn已改\n", encoding="utf-8"
            )

            self.assertEqual(
                production_tool.job_status(root, job_id="EP001-SHOT001")["state"],
                "needs_reconfirmation",
            )
            with self.assertRaises(production_tool.ConfirmationRequiredError):
                production_tool.run_job(
                    root,
                    job_id="EP001-SHOT001",
                    adapter_config=self.adapter_config(directory),
                )

    def test_fixture_executes_every_supported_media_job(self) -> None:
        signatures = {
            "image": b"\x89PNG",
            "video": b"\x00\x00\x00\x18ftypisom",
        }
        for modality, signature in signatures.items():
            with self.subTest(modality=modality), tempfile.TemporaryDirectory() as directory:
                root = self.make_project(directory)
                job_id = f"EP001-{modality}"
                job = self.write_job(root, modality=modality, job_id=job_id)
                preview = self.prepare_and_confirm(root, job)
                result = production_tool.run_job(
                    root,
                    job_id=job_id,
                    adapter_config=self.adapter_config(directory),
                )

                target = root / preview["outputs"][0]
                self.assertTrue(target.read_bytes().startswith(signature))
                self.assertEqual(result["state"], "succeeded")
                self.assertEqual(result["outputs"][0]["path"], preview["outputs"][0])
                self.assertGreater(result["outputs"][0]["bytes"], 0)
                status = production_tool.job_status(root, job_id=job_id)
                self.assertEqual(status["state"], "succeeded")
                self.assertNotIn("command", json.dumps(status))

    def test_a_shot_keyframe_is_a_producible_image_source(self) -> None:
        """Without this, `Vai trò：Khung hình đầu` points at a file no stage can render.

        The frozen keyframe lives only in `Phân cảnh.md`, which was not a production
        source, so issue #92's "which storyboard image do I send" had no answer
        that the suite itself could produce.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            storyboard = root / "Tập phim/EP001/Phân cảnh.md"
            storyboard.write_text(
                "# EP001 Phân cảnh\n\n## SHOT-EP001-001 · 门外停步\n"
                "- Ảnh tham chiếu đầu vào: Không (Văn bản thành video).\n\n"
                "### Prompt khung đầu\n> A hand resting on a glass desktop.\n",
                encoding="utf-8",
            )
            job = root / "keyframe-job.json"

            def write(**overrides: object) -> Path:
                document = {
                    "schema_version": "1.0",
                    "job_id": "EP001-SHOT001-KEYFRAME",
                    "modality": "image",
                    "adapter": "fixture",
                    "prompt": "A hand resting on a glass desktop.",
                    "source": "Tập phim/EP001/Phân cảnh.md",
                    "source_entry": "SHOT-EP001-001",
                    "outputs": ["Tập phim/EP001/Kết quả sản xuất/images/SHOT-EP001-001.png"],
                    "parameters": {"width": 1080, "height": 1920},
                    "overwrite": False,
                }
                document.update(overrides)
                job.write_text(
                    json.dumps(document, ensure_ascii=False), encoding="utf-8"
                )
                return job

            preview = production_tool.prepare_job(root, write())
            self.assertEqual(preview["source_entry"], "SHOT-EP001-001")
            self.assertEqual(
                preview["outputs"], ["Tập phim/EP001/Kết quả sản xuất/images/SHOT-EP001-001.png"]
            )

            with self.assertRaisesRegex(ValueError, "does not match the job modality"):
                production_tool.prepare_job(
                    root, write(source_entry="MOTION-EP001-001")
                )
            with self.assertRaisesRegex(ValueError, "does not match the selected"):
                production_tool.prepare_job(root, write(prompt="A different frame."))

    def test_creator_episode_runs_through_validation_confirmation_and_adapter(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            episode = root / "Tập phim/EP001"
            shutil.rmtree(episode)
            shutil.copytree(CREATOR_EXAMPLE, episode)
            reference = root / "Đầu vào/女主定妆.png"
            reference.write_bytes(b"structural reference")
            declaration = (
                "REF-HERO（Thứ tự：1）· Đầu vào/女主定妆.png《女主定妆照》"
                "（Vai trò：Ngoại hình；Chi phối：脸型、体态；Không được chi phối：Bố cục、Hành động）"
            )
            for name in ("Phân cảnh.md", "Prompt video.md"):
                path = episode / name
                path.write_text(
                    path.read_text(encoding="utf-8").replace(
                        "- Ảnh tham chiếu đầu vào: Không (Văn bản thành video).",
                        f"- Ảnh tham chiếu đầu vào: {declaration}",
                        1,
                    ),
                    encoding="utf-8",
                )
            video_path = episode / "Prompt video.md"
            video_path.write_text(
                video_path.read_text(encoding="utf-8").replace(
                    "- Cách tạo: Văn bản thành video", "- Cách tạo: Ảnh thành video", 1
                ),
                encoding="utf-8",
            )
            self.assertEqual(
                creator_markdown_check.validate_episode(episode, root), []
            )

            document = video_path.read_text(encoding="utf-8")
            section_match = re.search(
                r"^## MOTION-EP001-001\b(?P<body>.*?)(?=^## |\Z)",
                document,
                re.MULTILINE | re.DOTALL,
            )
            self.assertIsNotNone(section_match)
            assert section_match is not None
            prompt = "\n".join(
                line[1:].lstrip()
                for line in section_match.group("body").splitlines()
                if line.startswith(">")
            ).strip()
            self.assertTrue(prompt)
            job = root / "creator-e2e-job.json"
            job.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "job_id": "EP001-MOTION001-E2E",
                        "modality": "video",
                        "adapter": "fixture",
                        "prompt": prompt,
                        "source": "Tập phim/EP001/Prompt video.md",
                        "source_entry": "MOTION-EP001-001",
                        "reference_bindings": [
                            {
                                "slot_id": "REF-HERO",
                                "order": 1,
                                "path": "Đầu vào/女主定妆.png",
                                "label": "女主定妆照",
                                "role": "identity_and_look",
                                "may_control": ["脸型", "体态"],
                                "must_not_control": ["Bố cục", "Hành động"],
                            }
                        ],
                        "outputs": [
                            "Tập phim/EP001/Kết quả sản xuất/video/SHOT-EP001-001.mp4"
                        ],
                        "parameters": {},
                        "overwrite": False,
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )

            preview = self.prepare_and_confirm(root, job)
            result = production_tool.run_job(
                root,
                job_id=preview["job_id"],
                adapter_config=self.adapter_config(directory),
            )

            output = root / preview["outputs"][0]
            self.assertEqual(result["state"], "succeeded")
            self.assertTrue(
                output.read_bytes().startswith(b"\x00\x00\x00\x18ftypisom")
            )

    def test_failed_started_adapter_consumes_confirmation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_job(root)
            self.prepare_and_confirm(root, job)
            config = self.adapter_config(directory, fail=True)

            with self.assertRaisesRegex(production_tool.AdapterError, "code 7"):
                production_tool.run_job(
                    root, job_id="EP001-SHOT001", adapter_config=config
                )
            self.assertEqual(
                production_tool.job_status(root, job_id="EP001-SHOT001")["state"],
                "failed",
            )
            error = production_tool.job_status(
                root, job_id="EP001-SHOT001"
            )["latest_run"]["error"]
            self.assertEqual(error["code"], "adapter_exit_7")
            self.assertNotIn("message", error)
            with self.assertRaises(production_tool.ConfirmationRequiredError):
                production_tool.run_job(
                    root, job_id="EP001-SHOT001", adapter_config=config
                )

    def test_an_interrupted_attempt_is_collected_rather_than_paid_for_twice(self) -> None:
        """A video task is billed at submission, not at collection.

        If the adapter dies after submitting — killed, disconnected, the machine
        sleeps — the provider's task is alive and already charged. Without a
        durable handle the only way forward is to submit again, so an
        interruption costs the creator a second charge for the same shot.
        """

        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_job(root)
            self.prepare_and_confirm(root, job)
            interrupted = self.adapter_config(directory, submit_then_fail=True)

            with self.assertRaises(production_tool.AdapterError):
                production_tool.run_job(
                    root, job_id="EP001-SHOT001", adapter_config=interrupted
                )

            # The failed record keeps the handle instead of dropping it.
            failed = production_tool.job_status(root, job_id="EP001-SHOT001")
            self.assertEqual(failed["state"], "failed")
            self.assertEqual(failed["latest_run"]["provider_job_id"], "fixture-task-1")

            # audit names it and says what to do about it.
            report = production_tool.audit_project(root)
            orphans = [
                finding
                for finding in report["problems"]
                if finding["code"] == "orphaned_provider_job"
            ]
            self.assertEqual(len(orphans), 1, report["problems"])
            self.assertEqual(orphans[0]["provider_job_id"], "fixture-task-1")
            self.assertEqual(orphans[0]["action"], "collect_before_retry")

            # Collecting needs no new confirmation, because it spends nothing.
            collected = production_tool.collect_job(
                root,
                job_id="EP001-SHOT001",
                adapter_config=self.adapter_config(directory),
            )
            self.assertTrue(collected["collected"])
            self.assertEqual(collected["provider_job_id"], "fixture-task-1")
            self.assertEqual(
                production_tool.job_status(root, job_id="EP001-SHOT001")["state"],
                "succeeded",
            )
            self.assertEqual(
                [output["path"] for output in collected["outputs"]],
                ["Tập phim/EP001/Kết quả sản xuất/image/EP001-SHOT001.png"],
            )
            self.assertTrue(
                (root / "Tập phim/EP001/Kết quả sản xuất/image/EP001-SHOT001.png").is_file()
            )
            # And the orphan is gone from audit once it has been collected.
            after = production_tool.audit_project(root)
            self.assertEqual(
                [f for f in after["problems"] if f["code"] == "orphaned_provider_job"],
                [],
            )

    def test_collect_does_not_overwrite_an_attempt_that_finished_on_its_own(self) -> None:
        """A live attempt and a dead one both sit at `running`.

        `audit` cannot tell them apart, so it reports a healthy in-flight
        attempt as an orphan too. Following that advice must not let two writers
        race onto the same output bytes and the same run record — collecting
        re-reads the record before writing and backs off if the attempt
        completed while the adapter was being called.
        """

        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_job(root)
            self.prepare_and_confirm(root, job)
            interrupted = self.adapter_config(directory, submit_then_fail=True)
            with self.assertRaises(production_tool.AdapterError):
                production_tool.run_job(
                    root, job_id="EP001-SHOT001", adapter_config=interrupted
                )

            # The original attempt finishes *while the collect adapter is being
            # called* — the window `collect_job` leaves open on purpose, because
            # the adapter must not hold the project lock for minutes.
            original = production_tool._run_adapter

            def finish_then_answer(
                command, timeout, payload, adapter_root, *, consumes_confirmation=True
            ):
                history = production_tool._read_run_history(root, "EP001-SHOT001")
                finished = dict(history[-1])
                finished["status"] = "succeeded"
                finished["outputs"] = []
                production_tool._write_run(root, "EP001-SHOT001", finished)
                return original(
                    command,
                    timeout,
                    payload,
                    adapter_root,
                    consumes_confirmation=consumes_confirmation,
                )

            production_tool._run_adapter = finish_then_answer
            self.addCleanup(setattr, production_tool, "_run_adapter", original)

            with self.assertRaisesRegex(RuntimeError, "đã hoàn thành trong khi lấy kết quả"):
                production_tool.collect_job(
                    root,
                    job_id="EP001-SHOT001",
                    adapter_config=self.adapter_config(directory),
                )
            after = production_tool._read_run_history(root, "EP001-SHOT001")[-1]
            self.assertEqual(after["status"], "succeeded")
            self.assertNotIn("collected", after)

    def test_collect_refuses_when_no_attempt_carries_a_provider_job(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_job(root)
            self.prepare_and_confirm(root, job)
            config = self.adapter_config(directory, fail=True)
            with self.assertRaises(production_tool.AdapterError):
                production_tool.run_job(
                    root, job_id="EP001-SHOT001", adapter_config=config
                )
            with self.assertRaisesRegex(RuntimeError, "nothing to collect"):
                production_tool.collect_job(
                    root,
                    job_id="EP001-SHOT001",
                    adapter_config=self.adapter_config(directory),
                )

    def test_structured_provider_failure_is_preserved_without_response_body(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_job(root)
            self.prepare_and_confirm(root, job)
            failure = Path(directory) / "safe_failure.py"
            failure.write_text(
                "import json, sys\n"
                "json.dump({'error': {'provider': 'fixture', "
                "'category': 'rate_limit', 'code': 'rate_limit_exceeded', "
                "'http_status': 429, 'request_id': 'req_safe_123', "
                "'retryable': True}}, sys.stdout)\n"
                "print('provider secret body', file=sys.stderr)\n"
                "raise SystemExit(1)\n",
                encoding="utf-8",
            )
            config = Path(directory) / "structured-adapters.json"
            config.write_text(
                json.dumps(
                    {
                        "adapters": {
                            "fixture": {
                                "command": [sys.executable, str(failure)],
                                "timeout_seconds": 30,
                            }
                        }
                    }
                ),
                encoding="utf-8",
            )

            with self.assertRaises(production_tool.AdapterError):
                production_tool.run_job(
                    root, job_id="EP001-SHOT001", adapter_config=config
                )
            latest = production_tool.job_status(
                root, job_id="EP001-SHOT001"
            )["latest_run"]
            self.assertEqual(
                latest["error"],
                {
                    "provider": "fixture",
                    "category": "rate_limit",
                    "code": "rate_limit_exceeded",
                    "http_status": 429,
                    "request_id": "req_safe_123",
                    "retryable": True,
                },
            )
            self.assertNotIn("secret", json.dumps(latest))

    def test_audit_reconciles_retries_and_current_output_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_job(root)
            preview = self.prepare_and_confirm(root, job)

            with self.assertRaises(production_tool.AdapterError):
                production_tool.run_job(
                    root,
                    job_id=preview["job_id"],
                    adapter_config=self.adapter_config(directory, fail=True),
                )

            production_tool.confirm_job(
                root,
                job_id=preview["job_id"],
                confirmation=preview["confirmation"],
            )
            production_tool.run_job(
                root,
                job_id=preview["job_id"],
                adapter_config=self.adapter_config(directory),
            )

            audit = production_tool.audit_project(root)
            self.assertEqual(audit["status"], "pass")
            self.assertEqual(audit["quality_verdict"], "not_assessed")
            self.assertEqual(audit["jobs"]["total"], 1)
            self.assertEqual(audit["attempts"]["total"], 2)
            self.assertEqual(audit["attempts"]["failed"], 1)
            self.assertEqual(audit["attempts"]["succeeded"], 1)
            self.assertEqual(audit["attempts"]["repeated_content"], 1)
            self.assertEqual(audit["jobs"]["recovered"], 1)
            self.assertEqual(audit["outputs"]["verified"], 1)
            self.assertEqual(audit["problems"], [])

            (root / preview["outputs"][0]).write_bytes(b"changed after production")
            changed = production_tool.audit_project(root)
            self.assertEqual(changed["status"], "attention")
            self.assertEqual(changed["outputs"]["modified"], 1)
            self.assertEqual(
                [problem["code"] for problem in changed["problems"]],
                ["output_digest_mismatch"],
            )

    def test_audit_routes_terminal_retryable_failure_without_claiming_quality(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_job(root)
            preview = self.prepare_and_confirm(root, job)
            failure = Path(directory) / "retryable_failure.py"
            failure.write_text(
                "import json, sys\n"
                "json.dump({'error': {'provider': 'fixture', "
                "'category': 'rate_limit', 'code': 'rate_limit_exceeded', "
                "'http_status': 429, 'retryable': True}}, sys.stdout)\n"
                "raise SystemExit(1)\n",
                encoding="utf-8",
            )
            config = Path(directory) / "retryable-config.json"
            config.write_text(
                json.dumps(
                    {
                        "adapters": {
                            "fixture": {
                                "command": [sys.executable, str(failure)],
                                "timeout_seconds": 30,
                            }
                        }
                    }
                ),
                encoding="utf-8",
            )

            with self.assertRaises(production_tool.AdapterError):
                production_tool.run_job(
                    root, job_id=preview["job_id"], adapter_config=config
                )

            audit = production_tool.audit_project(root)
            self.assertEqual(audit["status"], "attention")
            self.assertEqual(audit["quality_verdict"], "not_assessed")
            self.assertEqual(audit["jobs"]["terminal_failed"], 1)
            self.assertEqual(audit["jobs"]["retryable_terminal_failed"], 1)
            self.assertEqual(
                audit["problems"],
                [
                    {
                        "code": "terminal_retryable_failure",
                        "job_id": preview["job_id"],
                        "run_id": audit["problems"][0]["run_id"],
                        "action": "inspect_then_reconfirm_retry",
                    }
                ],
            )

    def test_running_attempt_blocks_reconfirmation_and_stays_visible_to_audit(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_job(root)
            preview = self.prepare_and_confirm(root, job)
            stored = production_tool._read_job(root, preview["job_id"])
            run_id = "run-still-active"
            production_tool._write_run(
                root,
                preview["job_id"],
                {
                    "schema_version": "1.0",
                    "run_id": run_id,
                    "job_id": preview["job_id"],
                    "fingerprint": stored["fingerprint"],
                    "status": "running",
                    "started_at": "2026-08-16T08:00:00Z",
                    "finished_at": None,
                    "outputs": [],
                },
            )

            with self.assertRaisesRegex(RuntimeError, "already running"):
                production_tool.prepare_job(root, job)
            with self.assertRaisesRegex(RuntimeError, "already running"):
                production_tool.confirm_job(
                    root,
                    job_id=preview["job_id"],
                    confirmation=preview["confirmation"],
                )
            with self.assertRaisesRegex(RuntimeError, "already running"):
                production_tool.run_job(
                    root,
                    job_id=preview["job_id"],
                    adapter_config=self.adapter_config(directory),
                )

            audit = production_tool.audit_project(root)
            self.assertEqual(audit["status"], "attention")
            self.assertEqual(audit["jobs"]["running"], 1)
            self.assertEqual(audit["attempts"]["running"], 1)
            self.assertEqual(audit["jobs"]["terminal_failed"], 0)
            self.assertEqual(
                audit["problems"],
                [
                    {
                        "code": "running_attempt",
                        "job_id": preview["job_id"],
                        "run_id": run_id,
                        "action": "wait_or_investigate_running_attempt",
                    }
                ],
            )

    def test_audit_orders_terminal_state_and_recovery_by_completion(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            preview = production_tool.prepare_job(root, self.write_job(root))
            stored = production_tool._read_job(root, preview["job_id"])
            target = root / preview["outputs"][0]
            target.parent.mkdir(parents=True)
            content = b"completed success"
            target.write_bytes(content)
            production_tool._write_run(
                root,
                preview["job_id"],
                {
                    "schema_version": "1.0",
                    "run_id": "run-slow-failure",
                    "job_id": preview["job_id"],
                    "fingerprint": stored["fingerprint"],
                    "status": "failed",
                    "started_at": "2026-08-16T08:00:00Z",
                    "finished_at": "2026-08-16T08:03:00Z",
                    "outputs": [],
                },
            )
            production_tool._write_run(
                root,
                preview["job_id"],
                {
                    "schema_version": "1.0",
                    "run_id": "run-fast-success",
                    "job_id": preview["job_id"],
                    "fingerprint": stored["fingerprint"],
                    "status": "succeeded",
                    "started_at": "2026-08-16T08:01:00Z",
                    "finished_at": "2026-08-16T08:02:00Z",
                    "outputs": [
                        {
                            "path": preview["outputs"][0],
                            "media_type": "image/png",
                            "bytes": len(content),
                            "sha256": production_tool.sha256_bytes(content),
                        }
                    ],
                },
            )

            audit = production_tool.audit_project(root)
            self.assertEqual(audit["status"], "attention")
            self.assertEqual(audit["jobs"]["recovered"], 0)
            self.assertEqual(audit["jobs"]["terminal_failed"], 1)
            self.assertEqual(audit["outputs"]["verified"], 1)
            self.assertEqual(audit["problems"][0]["code"], "terminal_failure")
            self.assertEqual(
                production_tool.job_status(root, job_id=preview["job_id"])["state"],
                "failed",
            )

    def test_audit_uses_latest_completed_successful_output_claim(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            preview = production_tool.prepare_job(root, self.write_job(root))
            stored = production_tool._read_job(root, preview["job_id"])
            target = root / preview["outputs"][0]
            target.parent.mkdir(parents=True)
            early_content = b"completed first"
            late_content = b"completed last"
            target.write_bytes(late_content)
            for run_id, started_at, finished_at, content in (
                (
                    "run-started-first",
                    "2026-08-16T08:00:00Z",
                    "2026-08-16T08:04:00Z",
                    late_content,
                ),
                (
                    "run-started-second",
                    "2026-08-16T08:01:00Z",
                    "2026-08-16T08:03:00Z",
                    early_content,
                ),
            ):
                production_tool._write_run(
                    root,
                    preview["job_id"],
                    {
                        "schema_version": "1.0",
                        "run_id": run_id,
                        "job_id": preview["job_id"],
                        "fingerprint": stored["fingerprint"],
                        "status": "succeeded",
                        "started_at": started_at,
                        "finished_at": finished_at,
                        "outputs": [
                            {
                                "path": preview["outputs"][0],
                                "media_type": "image/png",
                                "bytes": len(content),
                                "sha256": production_tool.sha256_bytes(content),
                            }
                        ],
                    },
                )

            audit = production_tool.audit_project(root)
            self.assertEqual(audit["status"], "pass")
            self.assertEqual(audit["outputs"]["verified"], 1)
            self.assertEqual(audit["outputs"]["modified"], 0)
            self.assertEqual(audit["problems"], [])

    def test_audit_rejects_a_success_claim_for_an_unconfirmed_output(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            preview = production_tool.prepare_job(root, self.write_job(root))
            stored = production_tool._read_job(root, preview["job_id"])
            unauthorized = "production/unconfirmed.png"
            content = b"not a confirmed target"
            target = root / unauthorized
            target.parent.mkdir(parents=True)
            target.write_bytes(content)
            production_tool._write_run(
                root,
                preview["job_id"],
                {
                    "schema_version": "1.0",
                    "run_id": "run-invalid-output-claim",
                    "job_id": preview["job_id"],
                    "fingerprint": stored["fingerprint"],
                    "status": "succeeded",
                    "started_at": "2026-08-16T08:00:00Z",
                    "finished_at": "2026-08-16T08:01:00Z",
                    "outputs": [
                        {
                            "path": unauthorized,
                            "media_type": "image/png",
                            "bytes": len(content),
                            "sha256": production_tool.sha256_bytes(content),
                        }
                    ],
                },
            )

            audit = production_tool.audit_project(root)
            self.assertEqual(audit["status"], "attention")
            self.assertEqual(audit["outputs"]["claimed_current"], 0)
            self.assertEqual(
                audit["problems"],
                [
                    {
                        "code": "invalid_succeeded_output_record",
                        "job_id": preview["job_id"],
                        "run_id": "run-invalid-output-claim",
                        "action": "repair_production_metadata",
                    }
                ],
            )

    def test_adapter_reads_a_private_confirmed_input_snapshot(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_job(root)
            self.prepare_and_confirm(root, job)
            config = self.adapter_config(directory)
            original = (root / "Đầu vào/reference.png").read_bytes()
            staged_output_root: Path | None = None

            def inspect_snapshot(command, timeout, payload, cwd):
                nonlocal staged_output_root
                snapshot_root = Path(payload["project_root"])
                staged_output_root = Path(payload["output_root"])
                self.assertNotEqual(snapshot_root, root)
                self.assertEqual(
                    (snapshot_root / "Đầu vào/reference.png").read_bytes(), original
                )
                live = root / "Đầu vào/reference.png"
                live.write_bytes(b"changed after confirmation consumption")
                self.assertEqual(
                    (snapshot_root / "Đầu vào/reference.png").read_bytes(), original
                )
                adapter_output = staged_output_root / "adapter-output.png"
                adapter_output.write_bytes(b"fixture output")
                return {
                    "outputs": [
                        {
                            "target": payload["outputs"][0],
                            "source": str(adapter_output),
                        }
                    ]
                }

            with mock.patch.object(
                production_tool, "_run_adapter", side_effect=inspect_snapshot
            ):
                result = production_tool.run_job(
                    root,
                    job_id="EP001-SHOT001",
                    adapter_config=config,
                )
            self.assertEqual(result["state"], "succeeded")
            self.assertIsNotNone(staged_output_root)
            self.assertFalse(staged_output_root.exists())

    def test_output_created_during_provider_run_is_not_overwritten(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_job(root)
            preview = self.prepare_and_confirm(root, job)
            target = root / preview["outputs"][0]

            def stage_then_race(command, timeout, payload, cwd):
                source = Path(payload["output_root"]) / "adapter-output.png"
                source.write_bytes(b"generated bytes")
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(b"creator bytes during long provider run")
                return {
                    "outputs": [
                        {"target": payload["outputs"][0], "source": str(source)}
                    ]
                }

            with mock.patch.object(
                production_tool, "_run_adapter", side_effect=stage_then_race
            ), self.assertRaisesRegex(FileExistsError, "appeared"):
                production_tool.run_job(
                    root,
                    job_id="EP001-SHOT001",
                    adapter_config=self.adapter_config(directory),
                )
            self.assertEqual(
                target.read_bytes(), b"creator bytes during long provider run"
            )
            self.assertEqual(
                production_tool.job_status(root, job_id="EP001-SHOT001")["state"],
                "failed",
            )

    def test_existing_output_requires_explicit_overwrite_without_consuming(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_job(root)
            preview = self.prepare_and_confirm(root, job)
            target = root / preview["outputs"][0]
            target.parent.mkdir(parents=True)
            target.write_bytes(b"existing")

            with self.assertRaisesRegex(FileExistsError, "overwrite is false"):
                production_tool.run_job(
                    root,
                    job_id="EP001-SHOT001",
                    adapter_config=self.adapter_config(directory),
                )
            self.assertEqual(
                production_tool.job_status(root, job_id="EP001-SHOT001")["state"],
                "confirmed",
            )

    def test_job_rejects_secrets_wrong_extensions_and_unsafe_outputs(self) -> None:
        cases = (
            ({"api_key": "not-allowed"}, None, "credentials"),
            ({}, "Tập phim/EP001/Kết quả sản xuất/image/result.mp4", "extension"),
            ({}, "Tập phim/EP001/result.png", "production"),
            ({}, "Đầu vào/production/stolen.png", "production"),
            ({}, "Bàn giao/production/result.png", "production"),
            ({}, "../result.png", "unsafe"),
        )
        for parameters, output, message in cases:
            with self.subTest(message=message), tempfile.TemporaryDirectory() as directory:
                root = self.make_project(directory)
                job = self.write_job(root, parameters=parameters, output=output)
                with self.assertRaisesRegex(ValueError, message):
                    production_tool.prepare_job(root, job)

    def test_cli_runs_prepare_confirm_execute_and_status(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_job(root)
            config = self.adapter_config(directory)

            prepared = subprocess.run(
                [sys.executable, str(TRANSPORT_HARNESS), "prepare", str(root), "--job", str(job)],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(prepared.returncode, 0, prepared.stderr)
            preview = json.loads(prepared.stdout)
            confirmed = subprocess.run(
                [
                    sys.executable,
                    str(TRANSPORT_HARNESS),
                    "confirm",
                    str(root),
                    "--job-id",
                    preview["job_id"],
                    "--confirmation",
                    preview["confirmation"],
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(confirmed.returncode, 0, confirmed.stderr)
            executed = subprocess.run(
                [
                    sys.executable,
                    str(TRANSPORT_HARNESS),
                    "run",
                    str(root),
                    "--job-id",
                    preview["job_id"],
                    "--adapter-config",
                    str(config),
                ],
                check=False,
                capture_output=True,
                text=True,
                env={**os.environ, "PYTHONIOENCODING": "cp1252"},
            )
            self.assertEqual(executed.returncode, 0, executed.stderr)
            self.assertEqual(json.loads(executed.stdout)["state"], "succeeded")
            status = subprocess.run(
                [
                    sys.executable,
                    str(TRANSPORT_HARNESS),
                    "status",
                    str(root),
                    "--job-id",
                    preview["job_id"],
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(status.returncode, 0, status.stderr)
            self.assertEqual(json.loads(status.stdout)["state"], "succeeded")

    def test_entry_level_digest_isolates_unrelated_sections_in_shared_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            video_md = root / "Tập phim/EP001/Prompt video.md"
            video_md.write_text(
                "# EP001 Prompt video\n\n"
                "## MOTION-EP001-001 · 开门\n\n"
                "- Phân cảnh: SHOT-EP001-001\n"
                "- Ảnh tham chiếu đầu vào: Không\n\n"
                "### Prompt có thể sao chép\n"
                "> First shot prompt.\n\n"
                "## MOTION-EP001-002 · 回头\n\n"
                "- Phân cảnh: SHOT-EP001-002\n"
                "- Ảnh tham chiếu đầu vào: Không\n\n"
                "### Prompt có thể sao chép\n"
                "> Second shot prompt.\n\n"
                "## MOTION-EP001-030 · Viễn cảnh\n\n"
                "- Phân cảnh: SHOT-EP001-030\n"
                "- Ảnh tham chiếu đầu vào: Không\n\n"
                "### Prompt có thể sao chép\n"
                "> Thirtieth shot original prompt.\n",
                encoding="utf-8",
            )
            config = self.adapter_config(directory)
            jobs = []
            for idx in (1, 2):
                job_file = root / f"motion-{idx}.json"
                job_file.write_text(
                    json.dumps(
                        {
                            "schema_version": "1.0",
                            "job_id": f"EP001-MOTION00{idx}",
                            "modality": "video",
                            "adapter": "fixture",
                            "source": "Tập phim/EP001/Prompt video.md",
                            "source_entry": f"MOTION-EP001-00{idx}",
                            "outputs": [
                                f"Tập phim/EP001/Kết quả sản xuất/video/SHOT-EP001-00{idx}.mp4"
                            ],
                            "parameters": {},
                            "overwrite": False,
                        },
                        ensure_ascii=False,
                    ),
                    encoding="utf-8",
                )
                jobs.append(job_file)

            self.prepare_and_confirm(root, jobs[0])
            self.prepare_and_confirm(root, jobs[1])
            first_run = production_tool.run_job(
                root, job_id="EP001-MOTION001", adapter_config=config
            )
            self.assertEqual(first_run["state"], "succeeded")

            # Editing shot 30 must neither invalidate confirmed shot 2 nor mark shot 1 stale in audit.
            video_md.write_text(
                video_md.read_text(encoding="utf-8").replace(
                    "Thirtieth shot original prompt.",
                    "Thirtieth shot revised prompt with extra camera notes.",
                ),
                encoding="utf-8",
            )
            self.assertEqual(
                production_tool.job_status(root, job_id="EP001-MOTION002")["state"],
                "confirmed",
            )
            audit_before = production_tool.audit_project(root)
            self.assertEqual(
                [p for p in audit_before["problems"] if p["code"] == "job_inputs_changed"],
                [],
            )
            second_run = production_tool.run_job(
                root, job_id="EP001-MOTION002", adapter_config=config
            )
            self.assertEqual(second_run["state"], "succeeded")
            audit_after = production_tool.audit_project(root)
            self.assertEqual(audit_after["status"], "pass")

            # Editing shot 2 itself must flag job_inputs_changed and require reconfirmation.
            video_md.write_text(
                video_md.read_text(encoding="utf-8").replace(
                    "Second shot prompt.",
                    "Second shot changed prompt.",
                ),
                encoding="utf-8",
            )
            self.assertEqual(
                production_tool.job_status(root, job_id="EP001-MOTION002")["state"],
                "needs_reconfirmation",
            )
            self.assertEqual(
                production_tool.job_status(root, job_id="EP001-MOTION001")["state"],
                "succeeded",
            )
            audit_changed = production_tool.audit_project(root)
            self.assertEqual(
                [p["job_id"] for p in audit_changed["problems"] if p["code"] == "job_inputs_changed"],
                ["EP001-MOTION002"],
            )

    def test_alphanumeric_labels_and_same_file_multi_role_bindings_are_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            usb_img = root / "Đầu vào/usb.png"
            usb_img.write_bytes(b"usb-frame")
            video_md = root / "Tập phim/EP001/Prompt video.md"
            video_md.write_text(
                "# EP001 Prompt video\n\n"
                "## MOTION-EP001-001 · 循环Cú máy\n\n"
                "- Phân cảnh: SHOT-EP001-001\n"
                "- Ảnh tham chiếu đầu vào: REF-START（Thứ tự：1）· Đầu vào/usb.png《USB》"
                "（Vai trò：Khung hình đầu；Chi phối：Khung đầuBố cục；Không được chi phối：中段Chuyển động máy）；"
                "REF-END（Thứ tự：2）· Đầu vào/usb.png《Lead Hero》"
                "（Vai trò：Khung hình cuối；Chi phối：Khung cuối落幅；Không được chi phối：中段Chuyển động máy）\n\n"
                "### Prompt có thể sao chép\n"
                "> Seamless loop returning to the USB close-up.\n",
                encoding="utf-8",
            )
            job = root / "loop-job.json"
            job.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "job_id": "EP001-LOOP",
                        "modality": "video",
                        "adapter": "fixture",
                        "source": "Tập phim/EP001/Prompt video.md",
                        "source_entry": "MOTION-EP001-001",
                        "outputs": ["Tập phim/EP001/Kết quả sản xuất/video/SHOT-EP001-001.mp4"],
                        "parameters": {},
                        "overwrite": False,
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            preview = self.prepare_and_confirm(root, job)
            self.assertEqual(
                [(b["label"], b["role"]) for b in preview["reference_bindings"]],
                [("USB", "first_frame"), ("Lead Hero", "last_frame")],
            )
            result = production_tool.run_job(
                root,
                job_id="EP001-LOOP",
                adapter_config=self.adapter_config(directory),
            )
            self.assertEqual(result["state"], "succeeded")

            # Identical (path, role) pair is still rejected.
            dup_job = root / "dup-role-job.json"
            dup_job.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "job_id": "EP001-DUP",
                        "modality": "video",
                        "adapter": "fixture",
                        "prompt": "Loop.",
                        "reference_bindings": [
                            {
                                "slot_id": "REF-A",
                                "order": 1,
                                "path": "Đầu vào/usb.png",
                                "label": "USB",
                                "role": "first_frame",
                                "may_control": ["Khung đầu"],
                                "must_not_control": ["Chuyển động máy"],
                            },
                            {
                                "slot_id": "REF-B",
                                "order": 2,
                                "path": "Đầu vào/usb.png",
                                "label": "USB 2",
                                "role": "first_frame",
                                "may_control": ["Khung đầu"],
                                "must_not_control": ["Chuyển động máy"],
                            },
                        ],
                        "outputs": ["Tập phim/EP001/Kết quả sản xuất/video/SHOT-EP001-002.mp4"],
                        "parameters": {},
                        "overwrite": False,
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, r"\(path, role\)"):
                production_tool.prepare_job(root, dup_job)

    def test_source_markdown_auto_extracts_prompt_and_reference_bindings_including_voice(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            voice = root / "Đầu vào/hero_voice.wav"
            voice.write_bytes(b"RIFF\x24\x00\x00\x00WAVEfmt ")
            storyboard = root / "Tập phim/EP001/Phân cảnh.md"
            storyboard.write_text(
                "# EP001 Phân cảnh\n\n"
                "## SHOT-EP001-001 · Đêm mưa门口\n\n"
                "- Cảnh: EP001-SC001\n"
                "- Ảnh tham chiếu đầu vào: REF-HERO（Thứ tự：1）· Đầu vào/reference.png《女主定妆》"
                "（Vai trò：Ngoại hình；Chi phối：五官、Trang phục；Không được chi phối：Bố cục）；"
                "PLAN-START（Thứ tự：2）· SHOT-EP001-001《Khung hình đầu计划》"
                "（Vai trò：Khung hình đầu；Chi phối：Bố cục；Không được chi phối：Nhân vật替换）\n\n"
                "### Prompt khung đầu\n"
                "> Rain-soaked doorway medium close-up.\n",
                encoding="utf-8",
            )
            shot_job = root / "shot-auto.json"
            shot_job.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "job_id": "EP001-SHOT001-KEYFRAME",
                        "modality": "image",
                        "adapter": "fixture",
                        "source": "Tập phim/EP001/Phân cảnh.md",
                        "source_entry": "SHOT-EP001-001",
                        "outputs": ["Tập phim/EP001/Kết quả sản xuất/image/SHOT-EP001-001.png"],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            shot_preview = self.prepare_and_confirm(root, shot_job)
            self.assertEqual(shot_preview["prompt"], "Rain-soaked doorway medium close-up.")
            self.assertEqual(len(shot_preview["reference_bindings"]), 1)
            self.assertEqual(shot_preview["reference_bindings"][0]["slot_id"], "REF-HERO")
            self.assertEqual(shot_preview["reference_bindings"][0]["role"], "reference_image")
            # Ensure stored job round-trips through status/run without prefix mismatch on Phân cảnh.md.
            self.assertEqual(
                production_tool.run_job(
                    root,
                    job_id="EP001-SHOT001-KEYFRAME",
                    adapter_config=self.adapter_config(directory),
                )["state"],
                "succeeded",
            )

            video_md = root / "Tập phim/EP001/Prompt video.md"
            video_md.write_text(
                "# EP001 Prompt video\n\n"
                "## MOTION-EP001-001 · 开口质问\n\n"
                "- Phân cảnh: SHOT-EP001-001\n"
                "- Ảnh tham chiếu đầu vào: REF-START（Thứ tự：1）· "
                "Tập phim/EP001/Kết quả sản xuất/image/SHOT-EP001-001.png《Đêm mưaKhung đầu》"
                "（Vai trò：Khung hình đầu；Chi phối：Khung đầuBố cục；Không được chi phối：口型）\n"
                "- Âm thanh tham chiếu: REF-VOICE（Thứ tự：1）· Đầu vào/hero_voice.wav《女主Âm sắc样音》"
                "（Vai trò：Âm sắc；Vai diễn：沈知意；Chi phối：Âm sắc、咬字；Không được chi phối：Lời thoại、语气、Cảm xúc）\n\n"
                "### Prompt có thể sao chép\n"
                "> She steps forward and speaks calmly.\n",
                encoding="utf-8",
            )
            motion_job = root / "motion-auto.json"
            motion_job.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "job_id": "EP001-MOTION001-VOICE",
                        "modality": "video",
                        "adapter": "fixture",
                        "source": "Tập phim/EP001/Prompt video.md",
                        "source_entry": "MOTION-EP001-001",
                        "outputs": ["Tập phim/EP001/Kết quả sản xuất/video/SHOT-EP001-001.mp4"],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            motion_preview = self.prepare_and_confirm(root, motion_job)
            self.assertEqual(
                [(b["slot_id"], b["role"], b.get("character")) for b in motion_preview["reference_bindings"]],
                [
                    ("REF-START", "first_frame", None),
                    ("REF-VOICE", "reference_audio", "沈知意"),
                ],
            )
    def test_unsubmitted_preflight_error_keeps_confirmation_reusable_and_surfaces_safe_detail(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_job(root)
            raw = json.loads(job.read_text(encoding="utf-8"))
            raw.update(adapter="flow2api", parameters={}, references=[])
            job.write_text(json.dumps(raw), encoding="utf-8")
            self.prepare_and_confirm(root, job)
            cfg = Path(directory) / "gateway.json"
            cfg.write_text(json.dumps({"adapters": {"flow2api": {"command": [
                sys.executable, str(PRODUCTION_SCRIPT.with_name("provider_adapters.py")), "flow2api"
            ]}}}), encoding="utf-8")
            with mock.patch.dict(os.environ, {"FLOW2API_API_KEY": " ", "FLOW2API_BASE_URL": "http://localhost:8000"}):
                with self.assertRaises(production_tool.AdapterError) as failure:
                    production_tool.run_job(root, job_id=raw["job_id"], adapter_config=cfg)
            self.assertEqual(failure.exception.public_error["submitted"], False)
            self.assertIn("FLOW2API_API_KEY", failure.exception.public_error["detail"])
            self.assertEqual(production_tool.job_status(root, job_id=raw["job_id"])["state"], "confirmed")

    def test_batch_prepare_confirm_and_run_workflow(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            config = self.adapter_config(directory)
            job_paths = []
            for idx in (1, 2, 3):
                path = root / f"batch-job-{idx}.json"
                path.write_text(
                    json.dumps(
                        {
                            "schema_version": "1.0",
                            "job_id": f"EP001-BATCH-00{idx}",
                            "modality": "image",
                            "adapter": "fixture",
                            "prompt": f"Batch keyframe {idx}",
                            "outputs": [
                                f"Tập phim/EP001/Kết quả sản xuất/image/BATCH-00{idx}.png"
                            ],
                            "parameters": {"size": "1024x1536"},
                        },
                        ensure_ascii=False,
                    ),
                    encoding="utf-8",
                )
                job_paths.append(str(path))

            prepared = subprocess.run(
                [
                    sys.executable,
                    str(TRANSPORT_HARNESS),
                    "prepare-batch",
                    str(root),
                    "--jobs",
                    *job_paths,
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(prepared.returncode, 0, prepared.stderr)
            batch_preview = json.loads(prepared.stdout)
            self.assertEqual(batch_preview["job_count"], 3)
            self.assertTrue(
                batch_preview["confirmation"].startswith("CONFIRM BATCH ")
            )

            # Running batch before confirmation must fail without writing any outputs.
            premature = subprocess.run(
                [
                    sys.executable,
                    str(TRANSPORT_HARNESS),
                    "run-batch",
                    str(root),
                    "--batch-id",
                    batch_preview["batch_id"],
                    "--adapter-config",
                    str(config),
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(premature.returncode, 0)
            for idx in (1, 2, 3):
                self.assertFalse(
                    (root / f"Tập phim/EP001/Kết quả sản xuất/image/BATCH-00{idx}.png").exists()
                )

            confirmed = subprocess.run(
                [
                    sys.executable,
                    str(TRANSPORT_HARNESS),
                    "confirm",
                    str(root),
                    "--confirmation",
                    batch_preview["confirmation"],
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(confirmed.returncode, 0, confirmed.stderr)
            self.assertEqual(json.loads(confirmed.stdout)["state"], "confirmed")

            executed = subprocess.run(
                [
                    sys.executable,
                    str(TRANSPORT_HARNESS),
                    "run-batch",
                    str(root),
                    "--batch-id",
                    batch_preview["batch_id"],
                    "--adapter-config",
                    str(config),
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(executed.returncode, 0, executed.stderr)
            payload = json.loads(executed.stdout)
            self.assertEqual(payload["state"], "succeeded")
            self.assertEqual(len(payload["succeeded"]), 3)
            for idx in (1, 2, 3):
                self.assertTrue(
                    (root / f"Tập phim/EP001/Kết quả sản xuất/image/BATCH-00{idx}.png").is_file()
                )

    def test_shot_keyframe_strips_leading_middle_plan_slots_pending_notes_and_nested_empty_parens(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            (root / "Đầu vào/room.png").write_bytes(b"room-ref")
            storyboard = root / "Tập phim/EP001/Phân cảnh.md"
            storyboard.write_text(
                "# EP001 Phân cảnh\n\n"
                "## SHOT-EP001-001 · Đêm mưa门口\n\n"
                "- Ảnh tham chiếu đầu vào: "
                "PLAN-PROP（Thứ tự：1）· IMG-PROP-01《旧伞Thiết kế》（Vai trò：Đạo cụTham chiếu；Chi phối：伞骨；Không được chi phối：Nhân vật）；"
                "REF-HERO（Thứ tự：2）· Đầu vào/reference.png《女主定妆照》（Vai trò：Nhân vậtTham chiếu；Chi phối：Nhận diện；Không được chi phối：Bố cục）；"
                "PLAN-COAT（Thứ tự：3）· IMG-CHAR-02《风衣Thiết kế》（Vai trò：Trang phụcTham chiếu；Chi phối：外衣；Không được chi phối：表情）；"
                "REF-ROOM（Thứ tự：4）· Đầu vào/room.png《玄关Không gian cảnh》（Vai trò：Không gian cảnhTham chiếu；Chi phối：门框Không gian；Không được chi phối：Nhân vật）；"
                "Ảnh tham chiếu cần bổ sung：许棠配饰图（IMG-PROP-02）。\n\n"
                "### Prompt khung đầu\n"
                "> Doorway keyframe with rain on the threshold.\n\n"
                "## SHOT-EP001-002 · 空镜\n\n"
                "- Ảnh tham chiếu đầu vào: Không（Ảnh tham chiếu cần bổ sung：许棠Nhân vật图（IMG-CHAR-01））。\n\n"
                "### Prompt khung đầu\n"
                "> Empty corridor with wet floor reflections.\n",
                encoding="utf-8",
            )
            shot1_job = root / "shot1.json"
            shot1_job.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "job_id": "EP001-SHOT001-RENUM",
                        "modality": "image",
                        "adapter": "fixture",
                        "source": "Tập phim/EP001/Phân cảnh.md",
                        "source_entry": "SHOT-EP001-001",
                        "outputs": ["Tập phim/EP001/Kết quả sản xuất/image/SHOT-EP001-001.png"],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            preview1 = self.prepare_and_confirm(root, shot1_job)
            self.assertEqual(
                [(b["slot_id"], b["order"], b["role"]) for b in preview1["reference_bindings"]],
                [
                    ("REF-HERO", 1, "reference_image"),
                    ("REF-ROOM", 2, "reference_image"),
                ],
            )
            self.assertEqual(
                production_tool.run_job(
                    root,
                    job_id="EP001-SHOT001-RENUM",
                    adapter_config=self.adapter_config(directory),
                )["state"],
                "succeeded",
            )

            shot2_job = root / "shot2.json"
            shot2_job.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "job_id": "EP001-SHOT002-EMPTY-NESTED",
                        "modality": "image",
                        "adapter": "fixture",
                        "source": "Tập phim/EP001/Phân cảnh.md",
                        "source_entry": "SHOT-EP001-002",
                        "outputs": ["Tập phim/EP001/Kết quả sản xuất/image/SHOT-EP001-002.png"],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            preview2 = self.prepare_and_confirm(root, shot2_job)
            self.assertEqual(preview2["reference_bindings"], [])

    def test_run_batch_partial_failure_modes_and_preflight_guards(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            failing_adapter = Path(directory) / "fail_adapter.py"
            failing_adapter.write_text(
                "import json, sys\n"
                "json.dump({'error': {'provider': 'flaky', 'category': 'server', "
                "'code': 'upstream_500', 'http_status': 500, 'retryable': True, 'submitted': True}}, sys.stdout)\n"
                "raise SystemExit(1)\n",
                encoding="utf-8",
            )
            config = Path(directory) / "mixed-adapters.json"
            config.write_text(
                json.dumps(
                    {
                        "adapters": {
                            "fixture": {
                                "command": [sys.executable, str(FIXTURE_ADAPTER)],
                                "timeout_seconds": 30,
                            },
                            "flaky": {
                                "command": [sys.executable, str(failing_adapter)],
                                "timeout_seconds": 30,
                            },
                        }
                    }
                ),
                encoding="utf-8",
            )

            def write_batch_jobs(overwrite: bool = False) -> list[Path]:
                specs = [
                    ("EP001-B1", "fixture", "Prompt 1", "Tập phim/EP001/Kết quả sản xuất/image/B1.png"),
                    ("EP001-B2", "flaky", "Prompt 2", "Tập phim/EP001/Kết quả sản xuất/image/B2.png"),
                    ("EP001-B3", "fixture", "Prompt 3", "Tập phim/EP001/Kết quả sản xuất/image/B3.png"),
                ]
                paths: list[Path] = []
                for jid, adapter, prompt, output in specs:
                    p = root / f"{jid}.json"
                    p.write_text(
                        json.dumps(
                            {
                                "schema_version": "1.0",
                                "job_id": jid,
                                "modality": "image",
                                "adapter": adapter,
                                "prompt": prompt,
                                "outputs": [output],
                                "overwrite": overwrite,
                            },
                            ensure_ascii=False,
                        ),
                        encoding="utf-8",
                    )
                    paths.append(p)
                return paths

            job_files = write_batch_jobs()
            batch1 = production_tool.prepare_batch(root, job_files)
            production_tool.confirm_batch(
                root,
                batch_id=batch1["batch_id"],
                confirmation=batch1["confirmation"],
            )
            stopped = production_tool.run_batch(
                root, adapter_config=config, batch_id=batch1["batch_id"], stop_on_error=True
            )
            self.assertEqual(stopped["state"], "failed")
            self.assertEqual([item["job_id"] for item in stopped["succeeded"]], ["EP001-B1"])
            self.assertEqual([item["job_id"] for item in stopped["failed"]], ["EP001-B2"])
            self.assertEqual(stopped["remaining"], ["EP001-B3"])
            self.assertFalse((root / "Tập phim/EP001/Kết quả sản xuất/image/B3.png").exists())

            job_files = write_batch_jobs(overwrite=True)
            batch2 = production_tool.prepare_batch(root, job_files)
            production_tool.confirm_batch(
                root,
                batch_id=batch2["batch_id"],
                confirmation=batch2["confirmation"],
            )
            continued_cli = subprocess.run(
                [
                    sys.executable,
                    str(TRANSPORT_HARNESS),
                    "run-batch",
                    str(root),
                    "--batch-id",
                    batch2["batch_id"],
                    "--adapter-config",
                    str(config),
                    "--continue-on-error",
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(continued_cli.returncode, 0)
            continued = json.loads(continued_cli.stdout)
            self.assertEqual([item["job_id"] for item in continued["succeeded"]], ["EP001-B1", "EP001-B3"])
            self.assertEqual([item["job_id"] for item in continued["failed"]], ["EP001-B2"])
            self.assertEqual(continued["remaining"], [])
            self.assertTrue((root / "Tập phim/EP001/Kết quả sản xuất/image/B3.png").is_file())

            # Re-preparing one job after prepare_batch must fail closed with batch_inputs_changed.
            job_files = write_batch_jobs(overwrite=True)
            batch3 = production_tool.prepare_batch(root, job_files)
            production_tool.confirm_batch(
                root,
                batch_id=batch3["batch_id"],
                confirmation=batch3["confirmation"],
            )
            mutated = json.loads(job_files[0].read_text(encoding="utf-8"))
            mutated["prompt"] = "Mutated after prepare-batch"
            job_files[0].write_text(json.dumps(mutated, ensure_ascii=False), encoding="utf-8")
            reprepared = production_tool.prepare_job(root, job_files[0])
            production_tool.confirm_job(
                root, job_id="EP001-B1", confirmation=reprepared["confirmation"]
            )
            with self.assertRaisesRegex(
                production_tool.ConfirmationRequiredError, "batch_inputs_changed"
            ):
                production_tool.run_batch(
                    root, adapter_config=config, batch_id=batch3["batch_id"]
                )

            # Explicit job_ids reject duplicate job_ids and colliding outputs before running job 1.
            with self.assertRaisesRegex(ValueError, "duplicate job_id"):
                production_tool.run_batch(
                    root, adapter_config=config, job_ids=["EP001-B1", "EP001-B1"]
                )
            collide_a = root / "collide-a.json"
            collide_b = root / "collide-b.json"
            for jid, path in (("EP001-CA", collide_a), ("EP001-CB", collide_b)):
                path.write_text(
                    json.dumps(
                        {
                            "schema_version": "1.0",
                            "job_id": jid,
                            "modality": "image",
                            "adapter": "fixture",
                            "prompt": f"Collide {jid}",
                            "outputs": ["Tập phim/EP001/Kết quả sản xuất/image/SHARED.png"],
                        },
                        ensure_ascii=False,
                    ),
                    encoding="utf-8",
                )
                self.prepare_and_confirm(root, path)
            with self.assertRaisesRegex(ValueError, "duplicate output path"):
                production_tool.run_batch(
                    root, adapter_config=config, job_ids=["EP001-CA", "EP001-CB"]
                )
            self.assertFalse((root / "Tập phim/EP001/Kết quả sản xuất/image/SHARED.png").exists())

    def test_safe_error_detail_redacts_secrets_urls_and_local_paths(self) -> None:
        self.assertEqual(
            production_tool._safe_error_detail("  SEEDANCE_MODEL   is required "),
            "SEEDANCE_MODEL is required",
        )
        for unsafe in (
            "Authorization: Bearer tok-secret-123",
            "invalid key sk-abcdefghijkl123456",
            "api_key=my-secret-value",
            "upstream https://api.example.com/v1/tasks failed",
            "failed reading /Users/alice/private/config.json",
            r"failed reading C:\Users\alice\secret.json",
        ):
            with self.subTest(unsafe=unsafe):
                self.assertIsNone(production_tool._safe_error_detail(unsafe))
                parsed = production_tool._parse_public_adapter_error(
                    json.dumps(
                        {
                            "error": {
                                "provider": "flow2api",
                                "category": "invalid_request",
                                "code": "bad_config",
                                "retryable": False,
                                "submitted": False,
                                "detail": unsafe,
                            }
                        }
                    ).encode("utf-8"),
                    profile="flow2api",
                    returncode=1,
                )
                self.assertNotIn("detail", parsed)

    def test_job_status_prioritizes_running_and_resets_after_reprepare(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            config = self.adapter_config(directory)
            job_file = root / "status-reprepare.json"
            payload = {
                "schema_version": "1.0",
                "job_id": "EP001-STATUS-REPREP",
                "modality": "image",
                "adapter": "fixture",
                "prompt": "Initial portrait",
                "outputs": ["Tập phim/EP001/Kết quả sản xuất/image/STATUS-REPREP.png"],
                "overwrite": True,
            }
            job_file.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            preview = production_tool.prepare_job(root, job_file)
            self.assertEqual(
                production_tool.job_status(root, job_id="EP001-STATUS-REPREP")["state"],
                "needs_confirmation",
            )
            production_tool.confirm_job(
                root,
                job_id="EP001-STATUS-REPREP",
                confirmation=preview["confirmation"],
            )
            self.assertEqual(
                production_tool.job_status(root, job_id="EP001-STATUS-REPREP")["state"],
                "confirmed",
            )
            production_tool.run_job(
                root, job_id="EP001-STATUS-REPREP", adapter_config=config
            )
            self.assertEqual(
                production_tool.job_status(root, job_id="EP001-STATUS-REPREP")["state"],
                "succeeded",
            )

            # Re-preparing the same job_id with a new prompt changes the fingerprint
            # and must reset status to needs_confirmation instead of stale succeeded.
            payload["prompt"] = "Updated portrait after creative revision"
            payload["references"] = ["Đầu vào/reference.png"]
            job_file.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            production_tool.prepare_job(root, job_file)
            self.assertEqual(
                production_tool.job_status(root, job_id="EP001-STATUS-REPREP")["state"],
                "needs_confirmation",
            )

            # An active running record takes precedence even if an input changes on disk.
            stored_job = production_tool._read_job(root, "EP001-STATUS-REPREP")
            production_tool._write_run(
                root,
                "EP001-STATUS-REPREP",
                {
                    "schema_version": "1.0",
                    "run_id": "run-live-check",
                    "job_id": "EP001-STATUS-REPREP",
                    "fingerprint": stored_job["fingerprint"],
                    "status": "running",
                    "started_at": production_tool.utc_now(),
                    "finished_at": None,
                    "outputs": [],
                },
            )
            (root / "Đầu vào/reference.png").write_bytes(b"mutated-while-running")
            self.assertEqual(
                production_tool.job_status(root, job_id="EP001-STATUS-REPREP")["state"],
                "running",
            )

    def test_crlf_markdown_sources_heading_whitespace_and_symlink_guards(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            lf_text = (
                "# EP001 Prompt ảnh\n\n"
                "## IMG-EP001-001 · Đêm mưaThiết kế\n\n"
                "- Tham chiếu: REF-HERO（Thứ tự：1）· Đầu vào/reference.png《女主定妆照》"
                "（Vai trò：Nhân vậtTham chiếu；Chi phối：Nhận diện；Không được chi phối：Bố cục）\n\n"
                "### Prompt có thể sao chép\n"
                "> Cinematic rain portrait.\n"
                "> Moody key light.\n\n"
                "## IMG-EP001-002 · 后镜\n\n"
                "- Tham chiếu: Không\n\n"
                "### Prompt có thể sao chép\n"
                "> Empty street.\n"
            )
            md_path = root / "Tập phim/EP001/Prompt ảnh.md"
            md_path.write_bytes(lf_text.encode("utf-8"))
            job_file = root / "crlf-job.json"
            job_file.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "job_id": "EP001-CRLF-001",
                        "modality": "image",
                        "adapter": "fixture",
                        "source": "Tập phim/EP001/Prompt ảnh.md",
                        "source_entry": "IMG-EP001-001",
                        "prompt": "Cinematic rain portrait.\nMoody key light.",
                        "outputs": ["Tập phim/EP001/Kết quả sản xuất/image/CRLF-001.png"],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            lf_preview = production_tool.prepare_job(root, job_file)

            # Converting the Markdown file to CRLF must keep the section hash and
            # confirmation valid without invalidating the prepared job.
            md_path.write_bytes(lf_text.replace("\n", "\r\n").encode("utf-8"))
            production_tool.confirm_job(
                root,
                job_id="EP001-CRLF-001",
                confirmation=lf_preview["confirmation"],
            )
            ran = production_tool.run_job(
                root,
                job_id="EP001-CRLF-001",
                adapter_config=self.adapter_config(directory),
            )
            self.assertEqual(ran["state"], "succeeded")

            # Horizontal whitespace only: `##\nIMG-...` must not match as a heading.
            with self.assertRaisesRegex(ValueError, "missing from Markdown"):
                production_tool._markdown_section(
                    "##\nIMG-EP001-009\n### Prompt có thể sao chép\n> Prompt\n",
                    "IMG-EP001-009",
                )
            with self.assertRaisesRegex(ValueError, "no copyable prompt"):
                production_tool._copyable_prompt("###\nPrompt có thể sao chép\n> Prompt\n")

            # Symlinked Markdown sources must be rejected by _read_project_input_bytes.
            outside = Path(directory) / "outside.md"
            outside.write_text(lf_text, encoding="utf-8")
            md_path.unlink()
            try:
                md_path.symlink_to(outside)
            except (OSError, NotImplementedError):
                self.skipTest("symlinks unavailable")
            symlink_job = root / "symlink-md.json"
            symlink_job.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "job_id": "EP001-SYMLINK-MD",
                        "modality": "image",
                        "adapter": "fixture",
                        "source": "Tập phim/EP001/Prompt ảnh.md",
                        "source_entry": "IMG-EP001-001",
                        "outputs": ["Tập phim/EP001/Kết quả sản xuất/image/SYM.png"],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "symlink|unsafe job input path"):
                production_tool.prepare_job(root, symlink_job)

    def test_batch_resume_skips_succeeded_jobs_and_status_supports_batch_id(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            counter_file = Path(directory) / "counts.json"
            flag_file = Path(directory) / "fail_second.flag"
            flag_file.write_text("fail", encoding="utf-8")
            counting_adapter = Path(directory) / "counting_adapter.py"
            counting_adapter.write_text(
                "import json, pathlib, sys\n"
                f"counts_path = pathlib.Path({str(counter_file)!r})\n"
                f"flag_path = pathlib.Path({str(flag_file)!r})\n"
                "payload = json.load(sys.stdin)\n"
                "jid = payload['job_id']\n"
                "counts = json.loads(counts_path.read_text('utf-8')) if counts_path.exists() else {}\n"
                "counts[jid] = counts.get(jid, 0) + 1\n"
                "counts_path.write_text(json.dumps(counts), 'utf-8')\n"
                "if jid == 'EP001-R2' and flag_path.exists():\n"
                "    json.dump({'error': {'provider': 'counting', 'category': 'server', "
                "'code': 'upstream_502', 'http_status': 502, 'retryable': True, 'submitted': True}}, sys.stdout)\n"
                "    raise SystemExit(1)\n"
                "out = pathlib.Path(payload['output_root']) / 'result.png'\n"
                "out.write_bytes(b'\\x89PNG\\r\\n\\x1a\\n' + jid.encode('ascii'))\n"
                "json.dump({'outputs': [{'target': payload['outputs'][0], 'source': str(out)}]}, sys.stdout)\n",
                encoding="utf-8",
            )
            config = Path(directory) / "counting-config.json"
            config.write_text(
                json.dumps(
                    {
                        "adapters": {
                            "counting": {
                                "command": [sys.executable, str(counting_adapter)],
                                "timeout_seconds": 30,
                            }
                        }
                    }
                ),
                encoding="utf-8",
            )
            job_files: list[Path] = []
            for jid in ("EP001-R1", "EP001-R2", "EP001-R3"):
                path = root / f"{jid}.json"
                path.write_text(
                    json.dumps(
                        {
                            "schema_version": "1.0",
                            "job_id": jid,
                            "modality": "image",
                            "adapter": "counting",
                            "prompt": f"Render {jid}",
                            "outputs": [f"Tập phim/EP001/Kết quả sản xuất/image/{jid}.png"],
                            "overwrite": False,
                        },
                        ensure_ascii=False,
                    ),
                    encoding="utf-8",
                )
                job_files.append(path)

            preview = production_tool.prepare_batch(root, job_files)
            for summary in preview["jobs"]:
                self.assertTrue(
                    summary["confirmation"].startswith(f"CONFIRM {summary['job_id']} ")
                )
            initial_status = subprocess.run(
                [
                    sys.executable,
                    str(TRANSPORT_HARNESS),
                    "status",
                    str(root),
                    "--batch-id",
                    preview["batch_id"],
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(initial_status.returncode, 0, initial_status.stderr)
            self.assertEqual(json.loads(initial_status.stdout)["state"], "needs_confirmation")

            production_tool.confirm_batch(
                root,
                batch_id=preview["batch_id"],
                confirmation=preview["confirmation"],
            )
            self.assertEqual(
                production_tool.batch_status(root, batch_id=preview["batch_id"])["state"],
                "confirmed",
            )

            first_run = production_tool.run_batch(
                root, adapter_config=config, batch_id=preview["batch_id"]
            )
            self.assertEqual(first_run["state"], "failed")
            self.assertEqual([item["job_id"] for item in first_run["succeeded"]], ["EP001-R1"])
            self.assertEqual([item["job_id"] for item in first_run["failed"]], ["EP001-R2"])
            self.assertEqual(first_run["remaining"], ["EP001-R3"])
            self.assertEqual(
                production_tool.batch_status(root, batch_id=preview["batch_id"])["state"],
                "failed",
            )

            # Fix R2, reconfirm only R2 with its per-job confirmation token from prepare_batch,
            # and resume run-batch: R1 must be skipped without re-invoking the adapter or failing overwrite=False.
            flag_file.unlink()
            production_tool.confirm_job(
                root,
                job_id="EP001-R2",
                confirmation=preview["jobs"][1]["confirmation"],
            )
            self.assertEqual(
                production_tool.batch_status(root, batch_id=preview["batch_id"])["state"],
                "confirmed",
            )
            resumed = production_tool.run_batch(
                root, adapter_config=config, batch_id=preview["batch_id"]
            )
            self.assertEqual(resumed["state"], "succeeded")
            self.assertEqual(resumed["skipped"], ["EP001-R1"])
            self.assertEqual(
                [item["job_id"] for item in resumed["succeeded"]],
                ["EP001-R1", "EP001-R2", "EP001-R3"],
            )
            counts = json.loads(counter_file.read_text(encoding="utf-8"))
            self.assertEqual(counts, {"EP001-R1": 1, "EP001-R2": 2, "EP001-R3": 1})
            self.assertEqual(
                production_tool.batch_status(root, batch_id=preview["batch_id"])["state"],
                "succeeded",
            )

    def test_superseded_failed_provider_handle_is_not_orphaned_or_recollected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            fail_flag = Path(directory) / "fail_first.flag"
            fail_flag.write_text("1", encoding="utf-8")
            recoverable_adapter = Path(directory) / "recoverable_adapter.py"
            recoverable_adapter.write_text(
                "import json, pathlib, sys\n"
                f"flag = pathlib.Path({str(fail_flag)!r})\n"
                "payload = json.load(sys.stdin)\n"
                "if flag.exists():\n"
                "    hp = pathlib.Path(payload['handle_path'])\n"
                "    hp.parent.mkdir(parents=True, exist_ok=True)\n"
                "    hp.write_text("
                "json.dumps({'provider_job_id': 'remote-attempt-1'}), 'utf-8')\n"
                "    json.dump({'error': {'provider': 'rec', 'category': 'timeout', "
                "'code': 'task_poll_timeout', 'retryable': True, 'submitted': True}}, sys.stdout)\n"
                "    raise SystemExit(1)\n"
                "out = pathlib.Path(payload['output_root']) / 'ok.mp4'\n"
                "out.write_bytes(b'\\x00\\x00\\x00\\x18ftypmp42\\x00\\x00\\x00\\x00mp42isom')\n"
                "json.dump({'outputs': [{'target': payload['outputs'][0], 'source': str(out)}], "
                "'provider_job_id': 'remote-attempt-2'}, sys.stdout)\n",
                encoding="utf-8",
            )
            config = Path(directory) / "rec-config.json"
            config.write_text(
                json.dumps(
                    {
                        "adapters": {
                            "rec": {
                                "command": [sys.executable, str(recoverable_adapter)],
                                "timeout_seconds": 30,
                            }
                        }
                    }
                ),
                encoding="utf-8",
            )
            job_file = root / "rec-job.json"
            job_file.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "job_id": "EP001-ORPHAN-SUPERSEDED",
                        "modality": "video",
                        "adapter": "rec",
                        "prompt": "Push in through rain.",
                        "outputs": ["Tập phim/EP001/Kết quả sản xuất/video/ORPHAN.mp4"],
                        "overwrite": True,
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            preview = self.prepare_and_confirm(root, job_file)
            with self.assertRaises(production_tool.AdapterError):
                production_tool.run_job(
                    root, job_id="EP001-ORPHAN-SUPERSEDED", adapter_config=config
                )
            audit_before = production_tool.audit_project(root)
            self.assertIn(
                "orphaned_provider_job",
                {item["code"] for item in audit_before["problems"]},
            )

            # Reconfirm and succeed under the exact same job fingerprint.
            fail_flag.unlink()
            production_tool.confirm_job(
                root,
                job_id="EP001-ORPHAN-SUPERSEDED",
                confirmation=preview["confirmation"],
            )
            second = production_tool.run_job(
                root, job_id="EP001-ORPHAN-SUPERSEDED", adapter_config=config
            )
            self.assertEqual(second["state"], "succeeded")

            audit_after = production_tool.audit_project(root)
            self.assertEqual(audit_after["problems"], [])
            with self.assertRaisesRegex(RuntimeError, "nothing to collect"):
                production_tool.collect_job(
                    root, job_id="EP001-ORPHAN-SUPERSEDED", adapter_config=config
                )

    def test_motion_empty_reference_accepts_only_explicit_t2v_and_rejects_pending_or_unsubmittable(
        self,
    ) -> None:
        for valid_empty in ("Không", "Không。", "Không (Văn bản thành video)", "Không (Văn bản thành video)."):
            with self.subTest(valid_empty=valid_empty):
                with tempfile.TemporaryDirectory() as directory:
                    root = self.make_project(directory)
                    job = self.write_creator_video_job(root)
                    source = root / "Tập phim/EP001/Prompt video.md"
                    source.write_text(
                        source.read_text(encoding="utf-8").replace(
                            "- Ảnh tham chiếu đầu vào: REF-HERO（Thứ tự：1）· "
                            "Đầu vào/reference.png《女主定妆照》"
                            "（Chi phối：Nhận diện、Tạo hình；Không được chi phối：Bố cục、Hành động）",
                            f"- Ảnh tham chiếu đầu vào: {valid_empty}",
                        ),
                        encoding="utf-8",
                    )
                    document = json.loads(job.read_text(encoding="utf-8"))
                    document["reference_bindings"] = []
                    job.write_text(
                        json.dumps(document, ensure_ascii=False), encoding="utf-8"
                    )
                    preview = production_tool.prepare_job(root, job)
                    self.assertEqual(preview["reference_bindings"], [])

        for blocked in (
            "Không（Ảnh tham chiếu cần bổ sung：IMG-EP001-001）",
            "Không（待续接上一段Video，Chưa thể gửi）",
            "Không（Ảnh tham chiếu cần bổ sung：女主角图（IMG-EP001-HERO））。",
            "REF-HERO（Thứ tự：1）· Đầu vào/reference.png《女主定妆照》"
            "（Chi phối：Nhận diện、Tạo hình；Không được chi phối：Bố cục、Hành động）；Ảnh tham chiếu cần bổ sung：IMG-EP001-002",
        ):
            with self.subTest(blocked=blocked):
                with tempfile.TemporaryDirectory() as directory:
                    root = self.make_project(directory)
                    job = self.write_creator_video_job(root)
                    source = root / "Tập phim/EP001/Prompt video.md"
                    source.write_text(
                        source.read_text(encoding="utf-8").replace(
                            "- Ảnh tham chiếu đầu vào: REF-HERO（Thứ tự：1）· "
                            "Đầu vào/reference.png《女主定妆照》"
                            "（Chi phối：Nhận diện、Tạo hình；Không được chi phối：Bố cục、Hành động）",
                            f"- Ảnh tham chiếu đầu vào: {blocked}",
                        ),
                        encoding="utf-8",
                    )
                    document = json.loads(job.read_text(encoding="utf-8"))
                    if not blocked.startswith("REF-HERO"):
                        document["reference_bindings"] = []
                    job.write_text(
                        json.dumps(document, ensure_ascii=False), encoding="utf-8"
                    )
                    with self.assertRaisesRegex(
                        ValueError, "pending or unsubmittable"
                    ):
                        production_tool.prepare_job(root, job)

        # SHOT-* in Phân cảnh.md renders its own keyframe image, so pending input notes remain allowed there.
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            storyboard = root / "Tập phim/EP001/Phân cảnh.md"
            shot_prompt = "Medium close-up of a woman standing in rain light."
            storyboard.write_text(
                "# EP001 Phân cảnh\n\n"
                "## SHOT-EP001-001 · 雨门前\n\n"
                "- Ảnh tham chiếu đầu vào: Không（Ảnh tham chiếu cần bổ sung：IMG-EP001-HERO）\n\n"
                "### Prompt khung đầu\n"
                f"> {shot_prompt}\n",
                encoding="utf-8",
            )
            shot_job = root / "shot-job.json"
            shot_job.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "job_id": "EP001-SHOT001-KEYFRAME",
                        "modality": "image",
                        "adapter": "fixture",
                        "prompt": shot_prompt,
                        "source": "Tập phim/EP001/Phân cảnh.md",
                        "source_entry": "SHOT-EP001-001",
                        "outputs": ["Tập phim/EP001/Kết quả sản xuất/image/SHOT-001.png"],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            shot_preview = production_tool.prepare_job(root, shot_job)
            self.assertEqual(shot_preview["source_entry"], "SHOT-EP001-001")

        # Strict creator section heading & copyable prompt heading alignment.
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job = self.write_creator_image_job(root)
            img_doc = root / "Tập phim/EP001/Prompt ảnh.md"
            original = img_doc.read_text(encoding="utf-8")
            img_doc.write_text(
                original.replace("### Prompt có thể sao chép", "### Prompt chung có thể sao chép"),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "no copyable prompt"):
                production_tool.prepare_job(root, job)

            img_doc.write_text(
                original.replace(
                    "## IMG-EP001-HERO · 女主Vai diễn板",
                    "## `IMG-EP001-HERO` · 女主Vai diễn板",
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "missing from Markdown"):
                production_tool.prepare_job(root, job)

    def test_run_job_does_not_clobber_run_already_succeeded_by_collect_job(
        self,
    ) -> None:
        for adapter_outcome in ("raises_after_collect", "returns_stale_after_collect"):
            with self.subTest(adapter_outcome=adapter_outcome):
                with tempfile.TemporaryDirectory() as directory:
                    root = self.make_project(directory)
                    config = Path(directory) / "race-config.json"
                    config.write_text(
                        json.dumps(
                            {
                                "adapters": {
                                    "fixture": {
                                        "command": [sys.executable, str(FIXTURE_ADAPTER)],
                                        "timeout_seconds": 30,
                                    }
                                }
                            }
                        ),
                        encoding="utf-8",
                    )
                    job_file = self.write_job(
                        root,
                        job_id="EP001-RACE",
                        modality="image",
                        overwrite=True,
                    )
                    self.prepare_and_confirm(root, job_file)
                    collected_bytes = b"\x89PNG\r\n\x1a\ncollected-winner"
                    stale_bytes = b"\x89PNG\r\n\x1a\nstale-runner"

                    def fake_run_adapter(
                        command,
                        timeout,
                        payload,
                        project_root,
                        *,
                        consumes_confirmation=True,
                        _collected_bytes=collected_bytes,
                        _stale_bytes=stale_bytes,
                        _root=root,
                        _config=config,
                        _adapter_outcome=adapter_outcome,
                    ):
                        out_dir = Path(payload["output_root"])
                        target_rel = payload["outputs"][0]
                        if payload.get("collect_provider_job_id"):
                            collected_src = out_dir / "collected.png"
                            collected_src.write_bytes(_collected_bytes)
                            return {
                                "outputs": [
                                    {"target": target_rel, "source": str(collected_src)}
                                ],
                                "provider_job_id": payload["collect_provider_job_id"],
                            }
                        handle_path = Path(payload["handle_path"])
                        handle_path.parent.mkdir(parents=True, exist_ok=True)
                        handle_path.write_text(
                            json.dumps({"provider_job_id": "remote-race-handle"}),
                            encoding="utf-8",
                        )
                        collected = production_tool.collect_job(
                            _root, job_id="EP001-RACE", adapter_config=_config
                        )
                        self.assertEqual(collected["state"], "succeeded")
                        if _adapter_outcome == "raises_after_collect":
                            raise production_tool.AdapterError(
                                "poll timed out after collect already finished",
                                public_error={
                                    "provider": "race",
                                    "category": "timeout",
                                    "code": "task_poll_timeout",
                                    "retryable": True,
                                    "submitted": True,
                                },
                            )
                        stale_src = out_dir / "stale.png"
                        stale_src.write_bytes(_stale_bytes)
                        return {
                            "outputs": [{"target": target_rel, "source": str(stale_src)}],
                            "provider_job_id": "remote-race-handle",
                        }

                    with mock.patch.object(
                        production_tool, "_run_adapter", side_effect=fake_run_adapter
                    ):
                        expected_exc = (
                            production_tool.AdapterError
                            if adapter_outcome == "raises_after_collect"
                            else RuntimeError
                        )
                        with self.assertRaises(expected_exc):
                            production_tool.run_job(
                                root, job_id="EP001-RACE", adapter_config=config
                            )

                    status = production_tool.job_status(root, job_id="EP001-RACE")
                    self.assertEqual(status["state"], "succeeded")
                    history = production_tool._read_run_history(root, "EP001-RACE")
                    self.assertEqual(len(history), 1)
                    self.assertEqual(history[0]["status"], "succeeded")
                    output_file = root / "Tập phim/EP001/Kết quả sản xuất/image/EP001-RACE.png"
                    self.assertEqual(output_file.read_bytes(), collected_bytes)
                    self.assertEqual(production_tool.audit_project(root)["problems"], [])

    def test_collect_job_preflights_all_output_targets_before_adapter_and_before_disk_write(
        self,
    ) -> None:
        for stage in ("before_adapter", "during_adapter"):
            with self.subTest(stage=stage):
                with tempfile.TemporaryDirectory() as directory:
                    root = self.make_project(directory)
                    config = Path(directory) / "multi-collect-config.json"
                    config.write_text(
                        json.dumps(
                            {
                                "adapters": {
                                    "fixture": {
                                        "command": [sys.executable, str(FIXTURE_ADAPTER)],
                                        "timeout_seconds": 30,
                                    }
                                }
                            }
                        ),
                        encoding="utf-8",
                    )
                    out1 = "Tập phim/EP001/Kết quả sản xuất/image/MULTI-1.png"
                    out2 = "Tập phim/EP001/Kết quả sản xuất/image/MULTI-2.png"
                    job_file = root / "multi-collect-job.json"
                    job_file.write_text(
                        json.dumps(
                            {
                                "schema_version": "1.0",
                                "job_id": "EP001-MULTI-COLLECT",
                                "modality": "image",
                                "adapter": "fixture",
                                "prompt": "Two frames",
                                "outputs": [out1, out2],
                                "overwrite": False,
                            },
                            ensure_ascii=False,
                        ),
                        encoding="utf-8",
                    )
                    self.prepare_and_confirm(root, job_file)

                    def fail_with_handle(command, timeout, payload, project_root):
                        hp = Path(payload["handle_path"])
                        hp.parent.mkdir(parents=True, exist_ok=True)
                        hp.write_text(
                            json.dumps({"provider_job_id": "remote-multi-1"}),
                            encoding="utf-8",
                        )
                        raise production_tool.AdapterError(
                            "interrupted",
                            public_error={
                                "provider": "fixture",
                                "category": "timeout",
                                "code": "task_poll_timeout",
                                "retryable": True,
                                "submitted": True,
                            },
                        )

                    with mock.patch.object(
                        production_tool, "_run_adapter", side_effect=fail_with_handle
                    ):
                        with self.assertRaises(production_tool.AdapterError):
                            production_tool.run_job(
                                root,
                                job_id="EP001-MULTI-COLLECT",
                                adapter_config=config,
                            )

                    out2_path = root / out2
                    out2_path.parent.mkdir(parents=True, exist_ok=True)
                    if stage == "before_adapter":
                        out2_path.write_bytes(b"\x89PNG\r\n\x1a\nexisting-second")

                    adapter_calls = 0

                    def collect_adapter(
                        command,
                        timeout,
                        payload,
                        project_root,
                        *,
                        consumes_confirmation=True,
                        _stage=stage,
                        _out2_path=out2_path,
                        _out1=out1,
                        _out2=out2,
                    ):
                        nonlocal adapter_calls
                        adapter_calls += 1
                        out_dir = Path(payload["output_root"])
                        s1 = out_dir / "1.png"
                        s2 = out_dir / "2.png"
                        s1.write_bytes(b"\x89PNG\r\n\x1a\nnew-first")
                        s2.write_bytes(b"\x89PNG\r\n\x1a\nnew-second")
                        if _stage == "during_adapter":
                            _out2_path.write_bytes(b"\x89PNG\r\n\x1a\nappeared-mid-collect")
                        return {
                            "outputs": [
                                {"target": _out1, "source": str(s1)},
                                {"target": _out2, "source": str(s2)},
                            ],
                            "provider_job_id": "remote-multi-1",
                        }

                    with mock.patch.object(
                        production_tool, "_run_adapter", side_effect=collect_adapter
                    ):
                        with self.assertRaises(FileExistsError):
                            production_tool.collect_job(
                                root,
                                job_id="EP001-MULTI-COLLECT",
                                adapter_config=config,
                            )

                    if stage == "before_adapter":
                        self.assertEqual(adapter_calls, 0)
                    else:
                        self.assertEqual(adapter_calls, 1)
                    self.assertFalse(
                        (root / out1).exists(),
                        "第一个输出文件不应Trong cú máy二个输出Xung đột时被半途写入磁盘",
                    )

    def test_cli_batch_id_and_confirm_batch_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job1 = self.write_job(root, job_id="EP001-CLI-B1")
            job2_doc = json.loads(job1.read_text(encoding="utf-8"))
            job2_doc["job_id"] = "EP001-CLI-B2"
            job2_doc["outputs"] = ["Tập phim/EP001/Kết quả sản xuất/image/EP001-CLI-B2.png"]
            job2 = root / "job2.json"
            job2.write_text(
                json.dumps(job2_doc, ensure_ascii=False), encoding="utf-8"
            )

            def run_cli(*args: str) -> dict:
                proc = subprocess.run(
                    [sys.executable, "-B", str(TRANSPORT_HARNESS), *args],
                    capture_output=True,
                    text=True,
                    check=True,
                    env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
                )
                return json.loads(proc.stdout)

            prepared = run_cli(
                "prepare-batch",
                str(root),
                "--jobs",
                str(job1),
                str(job2),
                "--batch-id",
                "batch-cli-round3",
            )
            self.assertEqual(prepared["batch_id"], "batch-cli-round3")

            confirmed = run_cli(
                "confirm-batch",
                str(root),
                "--batch-id",
                "batch-cli-round3",
                "--confirmation",
                prepared["confirmation"],
            )
            self.assertEqual(confirmed["state"], "confirmed")

            # `confirm --batch-id` also accepts the batch confirmation token via the single-command alias.
            prepared2 = run_cli(
                "prepare-batch",
                str(root),
                "--jobs",
                str(job1),
                str(job2),
                "--batch-id",
                "batch-cli-alias",
            )
            confirmed2 = run_cli(
                "confirm",
                str(root),
                "--batch-id",
                "batch-cli-alias",
                "--confirmation",
                prepared2["confirmation"],
            )
            self.assertEqual(confirmed2["state"], "confirmed")


    def test_collect_terminal_failure_unlocks_interrupted_running_job_and_clears_audit(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            config = self.adapter_config(directory)
            job_file = self.write_job(root, job_id="EP001-COLLECT-TERM", modality="video")
            self.prepare_and_confirm(root, job_file)

            def interrupt_after_submit(
                command, timeout, payload, adapter_root, *, consumes_confirmation=True
            ):
                hp = Path(payload["handle_path"])
                hp.parent.mkdir(parents=True, exist_ok=True)
                hp.write_text(
                    json.dumps({"provider_job_id": "remote-term-99"}), encoding="utf-8"
                )
                raise KeyboardInterrupt("simulated operator ctrl-c")

            with mock.patch.object(
                production_tool, "_run_adapter", side_effect=interrupt_after_submit
            ):
                with self.assertRaises(KeyboardInterrupt):
                    production_tool.run_job(
                        root, job_id="EP001-COLLECT-TERM", adapter_config=config
                    )

            self.assertEqual(
                production_tool.job_status(root, job_id="EP001-COLLECT-TERM")["state"],
                "running",
            )

            terminal_script = Path(directory) / "terminal_collect.py"
            terminal_script.write_text(
                "import json, sys\n"
                "job = json.load(sys.stdin)\n"
                'print(json.dumps({"error": {"provider": job["adapter"], "category": "provider_task", '
                '"code": "task_failed", "retryable": False, "submitted": True, '
                '"request_id": job["collect_provider_job_id"], '
                '"detail": "Remote generation rejected"}}))\n'
                "raise SystemExit(1)\n",
                encoding="utf-8",
            )
            term_config = Path(directory) / "term-config.json"
            term_config.write_text(
                json.dumps(
                    {
                        "adapters": {
                            "fixture": {
                                "command": [sys.executable, str(terminal_script)],
                                "timeout_seconds": 30,
                            }
                        }
                    }
                ),
                encoding="utf-8",
            )

            with self.assertRaises(production_tool.AdapterError) as ctx:
                production_tool.collect_job(
                    root, job_id="EP001-COLLECT-TERM", adapter_config=term_config
                )
            self.assertIn("confirmation was not required", str(ctx.exception))
            self.assertNotIn("confirmation was consumed", str(ctx.exception))

            status = production_tool.job_status(root, job_id="EP001-COLLECT-TERM")
            self.assertEqual(status["state"], "failed")
            last_run = production_tool._read_run_history(root, "EP001-COLLECT-TERM")[-1]
            self.assertEqual(last_run["status"], "failed")
            self.assertTrue(last_run["collected"])
            self.assertEqual(last_run["provider_job_id"], "remote-term-99")
            audit_codes = [
                item["code"] for item in production_tool.audit_project(root)["problems"]
            ]
            self.assertNotIn("orphaned_provider_job", audit_codes)
            self.assertNotIn("running_attempt", audit_codes)
            self.assertEqual(audit_codes, ["terminal_failure"])

            # Job is unlocked: creator can re-prepare, confirm, and run cleanly.
            self.prepare_and_confirm(root, job_file)
            rerun = production_tool.run_job(
                root, job_id="EP001-COLLECT-TERM", adapter_config=config
            )
            self.assertEqual(rerun["state"], "succeeded")
            self.assertEqual(production_tool.audit_project(root)["problems"], [])

    def test_group_source_entries_opus_audio_refs_and_pending_ref_guards(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            opus_bytes = b"OggS" + b"\x00" * 24 + b"OpusHead" + b"\x01\x02\x00\x00"
            (root / "Đầu vào/voice.opus").write_bytes(opus_bytes)
            video_md = root / "Tập phim/EP001/Prompt video.md"
            video_md.write_text(
                "# EP001 Prompt video\n\n"
                "## MOTION-EP001-001 · 首镜\n"
                "- Phân cảnh: SHOT-EP001-001\n"
                "- Ảnh tham chiếu đầu vào: Không (Văn bản thành video)\n\n"
                "### Prompt có thể sao chép\n"
                "> Cú máy1\n\n"
                "## GROUP-EP001-01 · 双镜合拍（省Ảnh tham chiếu đầu vào + opus Âm thanh tham chiếu）\n"
                "- Thành viên: MOTION-EP001-001\n"
                "- Thời lượng: 5s\n"
                "- Âm thanh tham chiếu: REF-VOICE-01（Thứ tự：1）· Đầu vào/voice.opus《男主Âm sắc》（Vai trò：Giọng tham chiếu；Vai diễn：Giang Thần；Chi phối：Âm sắc；Không được chi phối：Lời thoại）\n\n"
                "### Prompt có thể sao chép\n"
                "> Cú máy1：Giang Thần低声开口。\n\n"
                "## GROUP-EP001-02 · 带Ảnh tham chiếu đầu vào的合拍\n"
                "- Thành viên: MOTION-EP001-001\n"
                "- Ảnh tham chiếu đầu vào: REF-HERO-01（Thứ tự：1）· Đầu vào/reference.png《定妆》（Vai trò：Chủ thể；Chi phối：Ngoại hình；Không được chi phối：Hành động）\n\n"
                "### Prompt có thể sao chép\n"
                "> Cú máy1：Giang Thần转身。\n\n"
                "## GROUP-EP001-03 · Ảnh tham chiếu cần bổ sung的合拍\n"
                "- Thành viên: MOTION-EP001-001\n"
                "- Ảnh tham chiếu đầu vào: Không；Ảnh tham chiếu cần bổ sung：等Khung đầu定稿\n\n"
                "### Prompt có thể sao chép\n"
                "> Cú máy1：草稿。\n",
                encoding="utf-8",
            )

            g1_job = root / "g1.json"
            g1_job.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "job_id": "EP001-GROUP-01",
                        "modality": "video",
                        "adapter": "fixture",
                        "source": "Tập phim/EP001/Prompt video.md",
                        "source_entry": "GROUP-EP001-01",
                        "outputs": ["Tập phim/EP001/Kết quả sản xuất/video/GROUP-01.mp4"],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            prepared_g1 = production_tool.prepare_job(root, g1_job)
            stored_g1 = production_tool._read_job(root, "EP001-GROUP-01")
            self.assertEqual(len(stored_g1["reference_bindings"]), 1)
            self.assertEqual(
                stored_g1["reference_bindings"][0]["path"], "Đầu vào/voice.opus"
            )
            self.assertEqual(
                stored_g1["reference_bindings"][0]["role"], "reference_audio"
            )
            production_tool.confirm_job(
                root,
                job_id="EP001-GROUP-01",
                confirmation=prepared_g1["confirmation"],
            )
            audio_cfg = Path(directory) / "audio-adapters.json"
            audio_cfg.write_text(
                json.dumps(
                    {
                        "adapters": {
                            "fixture": {
                                "command": [sys.executable, str(FIXTURE_ADAPTER)],
                                "timeout_seconds": 30,
                                "reference_roles": ["reference_audio", "reference_image"],
                            }
                        }
                    }
                ),
                encoding="utf-8",
            )
            ran_g1 = production_tool.run_job(
                root, job_id="EP001-GROUP-01", adapter_config=audio_cfg
            )
            self.assertEqual(ran_g1["state"], "succeeded")

            g2_job = root / "g2.json"
            g2_job.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "job_id": "EP001-GROUP-02",
                        "modality": "video",
                        "adapter": "fixture",
                        "source": "Tập phim/EP001/Prompt video.md",
                        "source_entry": "GROUP-EP001-02",
                        "outputs": ["Tập phim/EP001/Kết quả sản xuất/video/GROUP-02.mp4"],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            production_tool.prepare_job(root, g2_job)
            stored_g2 = production_tool._read_job(root, "EP001-GROUP-02")
            self.assertEqual(len(stored_g2["reference_bindings"]), 1)

            g3_job = root / "g3.json"
            g3_job.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "job_id": "EP001-GROUP-03",
                        "modality": "video",
                        "adapter": "fixture",
                        "source": "Tập phim/EP001/Prompt video.md",
                        "source_entry": "GROUP-EP001-03",
                        "outputs": ["Tập phim/EP001/Kết quả sản xuất/video/GROUP-03.mp4"],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "pending or unsubmittable"):
                production_tool.prepare_job(root, g3_job)

            # IMG-* `- Tham chiếu: Không；Ảnh tham chiếu cần bổ sung：…` must also be blocked rather than returning [].
            img_md = root / "Tập phim/EP001/Prompt ảnh.md"
            img_md.write_bytes(
                (
                    "\ufeff# EP001 Prompt ảnh\r\n\r\n"
                    "## IMG-EP001-001 · 正常条目\r\n"
                    "- Tham chiếu: Không（Văn bản thành ảnh（首版））\r\n\r\n"
                    "### Prompt có thể sao chép\r\n"
                    "> Keep literal `<!-- tag -->` in prompt\r\n"
                    "#### 附注\r\n"
                    "<!-- unclosed trailing comment\r\n"
                ).encode("utf-8")
            )
            img_ok_job = root / "img-ok.json"
            img_ok_job.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "job_id": "EP001-IMG-BOM-CRLF",
                        "modality": "image",
                        "adapter": "fixture",
                        "source": "Tập phim/EP001/Prompt ảnh.md",
                        "source_entry": "IMG-EP001-001",
                        "outputs": ["Tập phim/EP001/Kết quả sản xuất/image/IMG-001.png"],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            prepared_img = production_tool.prepare_job(root, img_ok_job)
            self.assertTrue(prepared_img["confirmation"])
            stored_img = production_tool._read_job(root, "EP001-IMG-BOM-CRLF")
            self.assertEqual(
                stored_img["prompt"], "Keep literal `<!-- tag -->` in prompt"
            )

            img_md.write_text(
                "# EP001 Prompt ảnh\n\n"
                "## IMG-EP001-002 · Cần bổ sung条目\n"
                "- Tham chiếu: Không；Ảnh tham chiếu cần bổ sung：等外景Tham chiếu\n\n"
                "### Prompt có thể sao chép\n"
                "> Pending ref prompt\n",
                encoding="utf-8",
            )
            img_pending_job = root / "img-pending.json"
            img_pending_job.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "job_id": "EP001-IMG-PENDING",
                        "modality": "image",
                        "adapter": "fixture",
                        "source": "Tập phim/EP001/Prompt ảnh.md",
                        "source_entry": "IMG-EP001-002",
                        "outputs": ["Tập phim/EP001/Kết quả sản xuất/image/IMG-002.png"],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "pending or unsubmittable"):
                production_tool.prepare_job(root, img_pending_job)

    def test_prepare_enforces_input_budget_and_multi_output_commit_rolls_back_atomically(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            job_file = self.write_job(root, job_id="EP001-BUDGET")
            with mock.patch.object(production_tool, "MAX_TOTAL_INPUT_BYTES", 8):
                with self.assertRaisesRegex(ValueError, "exceed the production size limit"):
                    production_tool.prepare_job(root, job_file)

            out1 = "Tập phim/EP001/Kết quả sản xuất/image/STAGE-1.png"
            out2 = "Tập phim/EP001/Kết quả sản xuất/image/STAGE-2.png"
            multi_job = root / "stage-multi.json"
            multi_job.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "job_id": "EP001-STAGE-MULTI",
                        "modality": "image",
                        "adapter": "fixture",
                        "prompt": "Two outputs",
                        "outputs": [out1, out2],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            self.prepare_and_confirm(root, multi_job)

            bad_multi_script = Path(directory) / "bad_multi.py"
            bad_multi_script.write_text(
                "import json, pathlib, sys\n"
                "job = json.load(sys.stdin)\n"
                "out = pathlib.Path(job['output_root'])\n"
                "s1 = out / 'good.png'\n"
                "s2 = out / 'bad_dir_output'\n"
                "s1.write_bytes(b'\\x89PNG\\r\\n\\x1a\\ngood')\n"
                "s2.mkdir()\n"
                "print(json.dumps({'outputs': [\n"
                "  {'target': job['outputs'][0], 'source': str(s1)},\n"
                "  {'target': job['outputs'][1], 'source': str(s2)},\n"
                "]}))\n",
                encoding="utf-8",
            )
            bad_multi_cfg = Path(directory) / "bad-multi-cfg.json"
            bad_multi_cfg.write_text(
                json.dumps(
                    {
                        "adapters": {
                            "fixture": {
                                "command": [sys.executable, str(bad_multi_script)],
                                "timeout_seconds": 30,
                            }
                        }
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(production_tool.AdapterError, "unsafe"):
                production_tool.run_job(
                    root,
                    job_id="EP001-STAGE-MULTI",
                    adapter_config=bad_multi_cfg,
                )
            self.assertFalse((root / out1).exists())
            self.assertFalse((root / out2).exists())
            out_dir = (root / out1).parent
            if out_dir.exists():
                self.assertEqual(list(out_dir.glob(".short-drama-tmp-*")), [])

    def test_resumed_batch_consumes_reusable_job_receipt_and_marks_batch_succeeded(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            j1 = self.write_job(root, job_id="EP001-RESUME-1", overwrite=True)
            j2_doc = json.loads(j1.read_text(encoding="utf-8"))
            j2_doc["job_id"] = "EP001-RESUME-2"
            j2_doc["outputs"] = ["Tập phim/EP001/Kết quả sản xuất/image/EP001-RESUME-2.png"]
            j2 = root / "resume-2.json"
            j2.write_text(json.dumps(j2_doc, ensure_ascii=False), encoding="utf-8")

            flaky_marker = Path(directory) / "fail-once.flag"
            flaky_marker.write_text("fail", encoding="utf-8")
            flaky_adapter = Path(directory) / "flaky_adapter.py"
            flaky_adapter.write_text(
                "import json, pathlib, sys\n"
                "job = json.load(sys.stdin)\n"
                f"flag = pathlib.Path({str(flaky_marker)!r})\n"
                "if job['job_id'] == 'EP001-RESUME-2' and flag.exists():\n"
                "    flag.unlink()\n"
                "    print(json.dumps({'error': {'provider': 'fixture', 'category': 'remote',\n"
                "        'code': 'upstream_500', 'retryable': True, 'submitted': True}}))\n"
                "    raise SystemExit(1)\n"
                "out = pathlib.Path(job['output_root']) / 'ok.png'\n"
                "out.write_bytes(b'\\x89PNG\\r\\n\\x1a\\nok')\n"
                "print(json.dumps({'outputs': [{'target': job['outputs'][0], 'source': str(out)}]}))\n",
                encoding="utf-8",
            )
            cfg = Path(directory) / "flaky-cfg.json"
            cfg.write_text(
                json.dumps(
                    {
                        "adapters": {
                            "fixture": {
                                "command": [sys.executable, str(flaky_adapter)],
                                "timeout_seconds": 30,
                            }
                        }
                    }
                ),
                encoding="utf-8",
            )

            prepared = production_tool.prepare_batch(
                root, [j1, j2], batch_id="batch-resume"
            )
            production_tool.confirm_batch(
                root, confirmation=prepared["confirmation"], batch_id="batch-resume"
            )
            first = production_tool.run_batch(
                root, adapter_config=cfg, batch_id="batch-resume"
            )
            self.assertEqual(first["state"], "failed")
            self.assertEqual([item["job_id"] for item in first["succeeded"]], ["EP001-RESUME-1"])
            self.assertEqual([item["job_id"] for item in first["failed"]], ["EP001-RESUME-2"])

            # Re-confirm batch to retry the failed job while reusing EP001-RESUME-1.
            production_tool.confirm_batch(
                root, confirmation=prepared["confirmation"], batch_id="batch-resume"
            )
            second = production_tool.run_batch(
                root, adapter_config=cfg, batch_id="batch-resume"
            )
            self.assertEqual(second["state"], "succeeded")
            self.assertEqual(second["skipped"], ["EP001-RESUME-1"])
            self.assertEqual(
                production_tool.job_status(root, job_id="EP001-RESUME-1")["state"],
                "succeeded",
            )
            self.assertEqual(
                production_tool.batch_status(root, batch_id="batch-resume")["state"],
                "succeeded",
            )
            with self.assertRaises(production_tool.ConfirmationRequiredError):
                production_tool.run_job(
                    root, job_id="EP001-RESUME-1", adapter_config=cfg
                )

    def test_bold_colon_inside_emphasis_fields_never_drops_refs_or_voice(self) -> None:
        # Colon INSIDE emphasis (`- **Ảnh tham chiếu đầu vào：** REF-...`, `- **Âm thanh tham chiếu：** REF-...`,
        # `- **Cách tạo：** ...`, `* *Tham chiếu:* ...`, `- **_Ảnh tham chiếu đầu vào：_** ...`) must parse
        # identically to `- **字段**：...` and `- 字段：...`, especially on GROUP-* where
        # `Ảnh tham chiếu đầu vào` is optional and would otherwise be silently dropped.
        self.assertEqual(
            production_tool._unwrap_field_key_value("**Ảnh tham chiếu đầu vào", "** REF-1"),
            ("Ảnh tham chiếu đầu vào", "REF-1"),
        )
        self.assertEqual(
            production_tool._unwrap_field_key_value("**Ảnh tham chiếu đầu vào**", "**保留值加粗**"),
            ("Ảnh tham chiếu đầu vào", "**保留值加粗**"),
        )
        self.assertEqual(
            production_tool._unwrap_field_key_value("**_Ảnh tham chiếu đầu vào", "_** REF-1"),
            ("Ảnh tham chiếu đầu vào", "REF-1"),
        )
        self.assertEqual(
            production_tool._unwrap_field_key_value("***Cách tạo", "*** Ảnh thành video"),
            ("Cách tạo", "Ảnh thành video"),
        )

        with tempfile.TemporaryDirectory() as directory:
            root = self.make_project(directory)
            (root / "Đầu vào/voice.wav").write_bytes(b"RIFF\x24\x00\x00\x00WAVEfmt ")
            video_md = root / "Tập phim/EP001/Prompt video.md"
            video_md.write_text(
                "# EP001 Prompt video\n\n"
                "## MOTION-EP001-001 · 冒号在加粗内\n"
                "- **Phân cảnh：** SHOT-EP001-001\n"
                "- **Cách tạo：** Ảnh thành video\n"
                "- **Ảnh tham chiếu đầu vào：** REF-HERO（Thứ tự：1）· Đầu vào/reference.png《女主定妆照》"
                "（Vai trò：Khung hình đầu；Chi phối：Khung đầuBố cục；Không được chi phối：Hành động）\n"
                "- **Âm thanh tham chiếu：** REF-VOICE（Thứ tự：1）· Đầu vào/voice.wav《女主Âm sắc》"
                "（Vai trò：Âm sắc；Vai diễn：Giang Thần；Chi phối：Âm sắc；Không được chi phối：Lời thoại）\n\n"
                "### Prompt có thể sao chép\n"
                "> She speaks softly in the rain.\n\n"
                "## GROUP-EP001-01 · 合拍冒号在加粗内\n"
                "- **Thành viên：** MOTION-EP001-001\n"
                "- **Ảnh tham chiếu đầu vào：** REF-HERO（Thứ tự：1）· Đầu vào/reference.png《女主定妆照》"
                "（Vai trò：Chủ thể；Chi phối：Ngoại hình；Không được chi phối：Hành động）\n"
                "* *Âm thanh tham chiếu:* REF-VOICE（Thứ tự：1）· Đầu vào/voice.wav《女主Âm sắc》"
                "（Vai trò：Âm sắc；Vai diễn：Giang Thần；Chi phối：Âm sắc；Không được chi phối：Lời thoại）\n\n"
                "### Prompt có thể sao chép\n"
                "> Multi-shot group sequence.\n\n"
                "## GROUP-EP001-02 · 合拍Ảnh tham chiếu cần bổ sung不得静默放过\n"
                "- **Thành viên：** MOTION-EP001-001\n"
                "- **Ảnh tham chiếu đầu vào：** Không；Ảnh tham chiếu cần bổ sung：等Khung đầu定稿\n\n"
                "### Prompt có thể sao chép\n"
                "> Draft group.\n",
                encoding="utf-8",
            )
            for job_id, entry, expected_roles in (
                ("EP001-BOLD-MOTION", "MOTION-EP001-001", ["first_frame", "reference_audio"]),
                ("EP001-BOLD-GROUP", "GROUP-EP001-01", ["reference_image", "reference_audio"]),
            ):
                with self.subTest(entry=entry):
                    job_file = root / f"{job_id}.json"
                    job_file.write_text(
                        json.dumps(
                            {
                                "schema_version": "1.0",
                                "job_id": job_id,
                                "modality": "video",
                                "adapter": "fixture",
                                "source": "Tập phim/EP001/Prompt video.md",
                                "source_entry": entry,
                                "outputs": [f"Tập phim/EP001/Kết quả sản xuất/video/{job_id}.mp4"],
                                "parameters": {"prompt_language": "zh-CN"},
                            },
                            ensure_ascii=False,
                        ),
                        encoding="utf-8",
                    )
                    preview = production_tool.prepare_job(root, job_file)
                    self.assertEqual(
                        [b["role"] for b in preview["reference_bindings"]],
                        expected_roles,
                    )
                    self.assertEqual(
                        [b["path"] for b in preview["reference_bindings"]],
                        ["Đầu vào/reference.png", "Đầu vào/voice.wav"],
                    )

            pending_group = root / "pending-group.json"
            pending_group.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "job_id": "EP001-BOLD-PENDING",
                        "modality": "video",
                        "adapter": "fixture",
                        "source": "Tập phim/EP001/Prompt video.md",
                        "source_entry": "GROUP-EP001-02",
                        "outputs": ["Tập phim/EP001/Kết quả sản xuất/video/GROUP-02.mp4"],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "pending or unsubmittable"):
                production_tool.prepare_job(root, pending_group)

            img_md = root / "Tập phim/EP001/Prompt ảnh.md"
            img_md.write_text(
                "# EP001 Prompt ảnh\n\n"
                "## IMG-EP001-01 · 冒号在加粗内\n"
                "- __Tham chiếu：__ REF-HERO（Thứ tự：1）· Đầu vào/reference.png《女主定妆照》"
                "（Vai trò：Ngoại hình；Chi phối：脸型；Không được chi phối：Bố cục）\n\n"
                "### Prompt có thể sao chép\n"
                "> Vertical portrait of heroine.\n",
                encoding="utf-8",
            )
            img_job = root / "bold-img.json"
            img_job.write_text(
                json.dumps(
                    {
                        "schema_version": "1.0",
                        "job_id": "EP001-BOLD-IMG",
                        "modality": "image",
                        "adapter": "fixture",
                        "source": "Tập phim/EP001/Prompt ảnh.md",
                        "source_entry": "IMG-EP001-01",
                        "outputs": ["Tập phim/EP001/Kết quả sản xuất/image/IMG-01.png"],
                        "parameters": {"prompt_language": "zh-CN"},
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            img_preview = production_tool.prepare_job(root, img_job)
            self.assertEqual(img_preview["references"], ["Đầu vào/reference.png"])




if __name__ == "__main__":
    unittest.main()
