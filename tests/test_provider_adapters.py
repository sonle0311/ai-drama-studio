"""Contract, recovery and filesystem tests against an isolated Flow2API HTTP stub."""

from __future__ import annotations

import base64
import hashlib
import importlib.util
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import unittest
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

SUITE = Path(__file__).resolve().parents[1]
SCRIPTS = SUITE / "skills/short-drama-produce/scripts"
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)
MP4 = b"\x00\x00\x00\x18ftypisom" + b"\0" * 32


def load(name):
    spec = importlib.util.spec_from_file_location(
        "test_real_" + name, SCRIPTS / (name + ".py")
    )
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


adapter = load("provider_adapters")
production = load("production_tool")


@contextmanager
def fake_gateway():
    class Gateway(BaseHTTPRequestHandler):
        posts = []
        jobs = {}
        polls = []
        media_auth = []
        drop = False
        poll_error = None
        terminal = "succeeded"
        redirect_to = ""

        def log_message(self, *_):
            pass

        def send_data(self, status, content, kind="application/json"):
            body = (
                json.dumps(content).encode() if kind == "application/json" else content
            )
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):
            if (
                self.path != "/proxy/v1/jobs"
                or self.headers.get("Authorization") != "Bearer offline-key"
            ):
                self.send_data(403, {"error": {"code": "model_not_allowed"}})
                return
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            key = self.headers["Idempotency-Key"]
            self.posts.append((key, body))
            digest = hashlib.sha256(
                json.dumps(body, sort_keys=True).encode()
            ).hexdigest()
            if key not in self.jobs:
                self.jobs[key] = (
                    "job_" + str(len(self.jobs) + 1),
                    digest,
                    "image" if "image" in body["model"] else "video",
                )
            job, original, _ = self.jobs[key]
            if digest != original:
                self.send_data(409, {"error": {"code": "idempotency_key_reused"}})
            elif self.drop:
                # The POST was accepted; simulate losing just its HTTP reply.
                type(self).drop = False
                self.close_connection = True
            else:
                self.send_data(202, {"id": job, "status": "queued"})

        def do_GET(self):
            if self.path == "/proxy/redirect":
                self.send_response(302)
                self.send_header("Location", self.redirect_to)
                self.end_headers()
                return
            if self.path == "/proxy/take.mp4":
                self.media_auth.append(self.headers.get("Authorization"))
                self.send_data(200, MP4, "video/mp4")
                return
            target = self.path.rsplit("/", 1)[-1]
            self.polls.append(target)
            if self.poll_error:
                self.send_data(
                    self.poll_error,
                    {"error": {"code": "server_busy", "message": "secret body"}},
                )
                return
            kind = next(
                (kind for job, _, kind in self.jobs.values() if job == target), None
            )
            if not kind:
                self.send_data(404, {})
                return
            url = "data:image/png;base64," + base64.b64encode(PNG).decode()
            content = (
                "![image](" + url + ")"
                if kind == "image"
                else '<video src="take.mp4" data-media-id="synthetic-media-1"></video>'
            )
            self.send_data(
                200,
                {
                    "id": target,
                    "status": self.terminal,
                    "result": {"choices": [{"message": {"content": content}}]},
                },
            )

    server = ThreadingHTTPServer(("127.0.0.1", 0), Gateway)
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        yield Gateway, "http://127.0.0.1:" + str(server.server_port) + "/proxy"
    finally:
        server.shutdown()
        worker.join()
        server.server_close()


class ContractTests(unittest.TestCase):
    def job(self, modality="image", **parameters):
        return {
            "job_id": "demo",
            "modality": modality,
            "prompt": "Cảnh mưa.",
            "references": [],
            "outputs": ["production/demo." + ("png" if modality == "image" else "mp4")],
            "parameters": parameters,
        }

    def test_models_modes_geometry_and_drafts(self):
        default = adapter.build_request(self.job())
        self.assertEqual(default["model"], "gemini-3.1-flash-image")
        self.assertEqual(
            default["generationConfig"]["imageConfig"],
            {"aspectRatio": "9:16", "imageSize": "1K"},
        )
        for model in adapter.IMAGE_MODELS:
            for size in ("1K", "2K", "4K"):
                self.assertEqual(
                    adapter.settings(self.job(model=model, size=size))["size"], size
                )
        draft = adapter.build_request(self.job("video", duration=5, draft=True))
        self.assertEqual(draft["model"], "omni-1.2-flash-360p-5s-portrait")
        self.assertNotIn("generationConfig", draft)
        for mode in ("extend", "edit"):
            b = adapter.build_request(
                self.job(
                    "video", mode=mode, source_media_id="synthetic-original", duration=5
                )
            )
            self.assertEqual(
                b["messages"][0]["content"][-1]["image_url"]["url"],
                "extend://synthetic-original",
            )
        for job in [
            self.job("video", mode="extend"),
            self.job("video", mode="edit", source_media_id="abc"),
            self.job("video", mode="i2v"),
            self.job("video", duration=True),
            self.job("video", duration=25),
            self.job("video", model="veo-3.1-quality", mode="t2v"),
            self.job("video", model="veo-3.1-fast", mode="t2v"),
            self.job("video", model="omni-1.1-flash", mode="auto"),
            self.job(model="foreign-provider"),
            self.job(mode="t2v"),
            self.job("video", source_media_id="abc"),
            self.job(size="6K"),
            self.job("music"),
            self.job("tts"),
            self.job("video", draft="yes"),
        ]:
            with self.subTest(job=job), self.assertRaises(ValueError):
                adapter.build_request(job)

    def test_reference_order_scope_attachments_and_limits(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.png").write_bytes(PNG)
            (root / "b.png").write_bytes(PNG)
            j = self.job(
                "video",
                model="veo-3.1-lite",
                mode="i2v",
                duration=6,
                prompt_language="vi",
            )
            j.update(
                project_root=tmp,
                references=["a.png", "b.png"],
                reference_bindings=[
                    {
                        "path": name,
                        "role": role,
                        "label": name,
                        "may_control": ["tóc"],
                        "must_not_control": ["ánh sáng"],
                    }
                    for name, role in zip(
                        ["a.png", "b.png"], ["first_frame", "last_frame"]
                    )
                ],
            )
            b = adapter.build_request(j)
            content = b["messages"][0]["content"]
            self.assertIn("Ánh".lower(), content[0]["text"])
            self.assertEqual(
                base64.b64decode(content[1]["image_url"]["url"].split(",")[1]), PNG
            )
            self.assertEqual(len(content), 3)
            j["parameters"]["duration"] = 8
            with self.assertRaises(ValueError):
                adapter.build_request(j)
            j["parameters"].update(model="omni-1.2-flash", duration=12)
            with self.assertRaises(ValueError):
                adapter.build_request(j)
            j["parameters"]["duration"] = 6
            with (
                mock.patch.object(adapter, "MAX_REF_BYTES", len(PNG) - 1),
                self.assertRaises(ValueError),
            ):
                adapter.build_request(j)
            (root / "a.png").write_bytes(b"wrong bytes")
            with self.assertRaises(ValueError):
                adapter.build_request(j)
            j["references"].reverse()
            with self.assertRaises(ValueError):
                adapter.build_request(j)

    def test_zero_credit_veo_and_media2api_env_config(self):
        z = adapter.build_request(
            self.job(
                "video",
                model="veo-3.1-lite-lower-priority",
                mode="t2v",
                duration=6,
                aspect="9:16",
            )
        )
        self.assertEqual(z["model"], "veo-3.1-lite-lower-priority")
        self.assertEqual(
            z["generationConfig"]["videoConfig"],
            {"mode": "t2v", "aspectRatio": "9:16", "durationSeconds": 6},
        )
        nb = adapter.build_request(
            self.job("image", model="gemini-nano-banana-3", size="2K", aspect="16:9")
        )
        self.assertEqual(nb["model"], "gemini-nano-banana-3")
        with mock.patch.dict(
            os.environ,
            {
                "MEDIA2API_BASE_URL": "https://gateway.example/v1",
                "MEDIA2API_API_KEY": "m2a-key",
                "MEDIA2API_EXTRA_HEADERS": "CF-Access-Client-Id: id1; CF-Access-Client-Secret: sec1",
                "FLOW2API_BASE_URL": "http://localhost:8000",
                "FLOW2API_API_KEY": "legacy-key",
            },
            clear=False,
        ):
            base, key, extra = adapter._config_with_headers()
            self.assertEqual(base, "https://gateway.example")
            self.assertEqual(key, "m2a-key")
            self.assertEqual(
                extra,
                {"CF-Access-Client-Id": "id1", "CF-Access-Client-Secret": "sec1"},
            )

    def test_untrusted_urls_and_wrong_media_remain_local(self):
        for url in (
            "file:///secrets",
            "http://external.test",
            "https://user:pw@example.test/path",
        ):
            self.assertFalse(adapter._url_allowed(url))
        self.assertTrue(adapter._url_allowed("http://localhost:8000"))
        self.assertTrue(adapter._url_allowed("https://gateway.example/v1"))
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(adapter.FlowError):
            adapter._download(
                "data:image/png;base64,eA==", "", "", Path(tmp) / "bad.png"
            )

    def test_download_retains_credentials_only_when_redirect_stays_at_the_gateway(self):
        self.assertTrue(adapter._same_origin("https://EXAMPLE.test/v1", "https://example.test:443/out"))
        with fake_gateway() as (gateway, base), fake_gateway() as (cdn, other), tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "ket-qua.mp4"
            gateway.redirect_to = "/proxy/take.mp4"
            adapter._download("redirect", base, "gateway-only", target)
            self.assertEqual(gateway.media_auth, ["Bearer gateway-only"])
            gateway.redirect_to = other + "/take.mp4"
            with self.assertRaises(adapter.FlowError):
                adapter._download("redirect", base, "gateway-only", target)
            self.assertEqual(cdn.media_auth, [])
            self.assertEqual(target.read_bytes(), MP4)
            req = adapter.urllib.request.Request(base + "/initial")
            req.add_unredirected_header("Authorization", "Bearer gateway-only")
            redirect = adapter._Redirect(base, media=True)
            external = redirect.redirect_request(req, None, 302, "", {}, "https://cdn.example.test/ok.mp4")
            self.assertIsNone(external.get_header("Authorization"))

    def test_remote_media_uses_a_checked_public_address_and_original_tls_name(self):
        conn = adapter._PublicMediaConnection("cdn.example.test")
        def resolve(ip):
            return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (ip, 443))]
        with mock.patch.object(adapter.socket, "getaddrinfo", return_value=resolve("10.0.0.1")), \
                mock.patch.object(adapter.socket, "socket") as open_socket:
            with self.assertRaises(adapter.FlowError):
                conn.connect()
            open_socket.assert_not_called()
        with mock.patch.object(adapter.socket, "getaddrinfo", return_value=resolve("8.8.8.8")) as dns, \
                mock.patch.object(adapter.socket, "socket") as open_socket, \
                mock.patch.object(adapter.ssl, "create_default_context") as tls:
            conn.connect()
            dns.assert_called_once()
            open_socket.return_value.connect.assert_called_once_with(("8.8.8.8", 443))
            tls.return_value.wrap_socket.assert_called_once_with(open_socket.return_value, server_hostname="cdn.example.test")

    @unittest.skipUnless(shutil.which("ffmpeg"), "Cần FFmpeg để đổi định dạng ảnh.")
    def test_gateway_image_is_encoded_for_the_confirmed_target(self):
        png_url = "data:image/png;base64," + base64.b64encode(PNG).decode("ascii")
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "nhan-vat.jpg"
            adapter._download(png_url, "http://localhost", "offline", target)
            self.assertTrue(target.read_bytes().startswith(b"\xff\xd8\xff"))
            self.assertEqual(list(target.parent.iterdir()), [target])

    def test_only_builtin_flow_is_selected(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "p"
            project.mkdir()
            cfg = Path(tmp) / "config.json"
            cfg.write_text('{"adapters":{"flow2api":{"command":["elsewhere"]}}}')
            with self.assertRaises(ValueError):
                production._load_adapter(cfg, "flow2api", project)
            with self.assertRaises(ValueError):
                production._load_adapter(None, "external", project)
            in_project = project / "settings.json"
            in_project.write_text('{"timeout_seconds": 100}')
            with self.assertRaises(ValueError):
                production._load_adapter(in_project, "flow2api", project)
            cfg.write_text('{"timeout_seconds": 25}')
            self.assertEqual(production._load_adapter(cfg, "flow2api", project)[1], 25)
            cmd = production._load_adapter(None, "flow2api", project)[0]
            self.assertEqual(Path(cmd[1]).resolve(), SCRIPTS / "provider_adapters.py")


class GatewayTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "short-drama.json").write_text("{}", encoding="utf-8")
        gateway = fake_gateway()
        self.gateway, base = gateway.__enter__()
        self.addCleanup(gateway.__exit__, None, None, None)
        patch = mock.patch.dict(
            os.environ,
            {
                "FLOW2API_BASE_URL": base,
                "FLOW2API_API_KEY": "offline-key",
                "PYTHONDONTWRITEBYTECODE": "1",
            },
        )
        patch.start()
        self.addCleanup(patch.stop)

    def prepare(self, *, video=False):
        job = {
            "job_id": "demo",
            "modality": "video" if video else "image",
            "prompt": "Một người đi dưới mưa.",
            "outputs": ["production/ket-qua." + ("mp4" if video else "png")],
        }
        p = self.root / "job.json"
        p.write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
        preview = production.prepare_job(self.root, p)
        self.assertEqual(preview["adapter"], "flow2api")
        self.assertIn("model", preview["parameters"])
        with self.assertRaises(production.ConfirmationRequiredError):
            production.run_job(self.root, job_id="demo")
        self.assertFalse(self.gateway.posts)
        production.confirm_job(
            self.root, job_id="demo", confirmation=preview["confirmation"]
        )
        return preview

    def test_real_cli_executes_confirmed_video_via_proxy_and_persists_media_id(self):
        self.prepare(video=True)
        proc = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SCRIPTS / "production_tool.py"),
                "run",
                str(self.root),
                "--job-id",
                "demo",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
        self.assertEqual((self.root / "production/ket-qua.mp4").read_bytes(), MP4)
        self.assertEqual(self.gateway.media_auth, ["Bearer offline-key"])
        status = production.job_status(self.root, job_id="demo")
        self.assertEqual(status["latest_run"]["media_id"], "synthetic-media-1")
        self.assertEqual(len(self.gateway.jobs), 1)

    def test_language_is_resolved_at_prepare_and_retained_after_project_settings_change(self):
        manifest_path = self.root / "short-drama.json"
        manifest = {"format": {"prompt_language": "vi-VN"}, "creator_authority": {
            "production_profile": {"choices": {"video_prompt_language": "en"}}}}
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        (self.root / "an.png").write_bytes(PNG)
        job = {
            "job_id": "an", "modality": "image", "prompt": "An trên bến tàu.",
            "outputs": ["production/an.png"], "references": ["an.png"],
            "reference_bindings": [{"slot_id": "REF-AN", "order": 1, "path": "an.png",
                "label": "An", "role": "reference_image", "may_control": ["tóc"], "must_not_control": ["áo"]}],
        }
        source = self.root / "job.json"
        def prepare():
            source.write_text(json.dumps(job), encoding="utf-8")
            return production.prepare_job(self.root, source)

        job["parameters"] = {"prompt_language": "en"}
        override = prepare()
        self.assertEqual(override["parameters"]["prompt_language"], "en")
        del job["parameters"]
        job.update(modality="video", outputs=["production/an.mp4"])
        self.assertEqual(prepare()["parameters"]["prompt_language"], "en")
        job.update(modality="image", outputs=["production/an.png"])
        preview = prepare()
        self.assertEqual(preview["parameters"]["prompt_language"], "vi-VN")
        self.assertNotEqual(override["confirmation"], preview["confirmation"])
        manifest["format"]["prompt_language"] = "en"
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        production.confirm_job(self.root, job_id="an", confirmation=preview["confirmation"])
        production.run_job(self.root, job_id="an")
        body = self.gateway.posts[0][1]["messages"][0]["content"]
        self.assertIn("Ảnh 1 (An): dùng cho tóc", body[0]["text"])

    def test_legacy_confirmed_job_keeps_english_request_and_fingerprint(self):
        (self.root / "short-drama.json").write_text('{"format":{"prompt_language":"vi-VN"}}', encoding="utf-8")
        (self.root / "an.png").write_bytes(PNG)
        job = {
            "job_id": "old", "modality": "image", "prompt": "An cạnh cửa.",
            "outputs": ["production/old.png"], "references": ["an.png"],
            "reference_bindings": [{"slot_id": "REF-AN", "order": 1, "path": "an.png",
                "label": "An", "role": "reference_image", "may_control": ["tóc"], "must_not_control": ["áo"]}],
        }
        source = self.root / "job.json"
        source.write_text(json.dumps(job), encoding="utf-8")
        production.prepare_job(self.root, source)
        archived = production._read_job(self.root, "old")
        del archived["parameters"]["prompt_language"]
        archived["fingerprint"] = production.sha256_bytes(production._canonical(
            {field: archived[field] for field in production.STORED_EXECUTION_KEYS}))
        production._metadata_atomic_json(self.root, ("jobs",), production._job_key("old")+".json", archived)
        code = production._preview(archived)["confirmation"]
        production.confirm_job(self.root, job_id="old", confirmation=code)
        production.run_job(self.root, job_id="old")
        body = self.gateway.posts[0][1]["messages"][0]["content"]
        self.assertIn("Image 1 (An): use for tóc", body[0]["text"])

    def test_lost_submit_reply_is_replayed_with_same_body_and_key(self):
        preview = self.prepare()
        self.gateway.drop = True
        with self.assertRaises(production.AdapterError):
            production.run_job(self.root, job_id="demo")
        with self.assertRaises(RuntimeError):
            production.confirm_job(
                self.root, job_id="demo", confirmation=preview["confirmation"]
            )
        audit = production.audit_project(self.root)
        self.assertIn("collect_before_retry", json.dumps(audit))
        with (
            mock.patch.dict(os.environ, {"FLOW2API_API_KEY": "another-account"}),
            self.assertRaises(production.AdapterError),
        ):
            production.collect_job(self.root, job_id="demo")
        self.assertEqual(len(self.gateway.posts), 1)
        result = production.collect_job(self.root, job_id="demo")
        self.assertEqual(result["provider_job_id"], "job_1")
        self.assertEqual(self.gateway.posts[0], self.gateway.posts[1])
        self.assertEqual(len(self.gateway.jobs), 1)
        self.assertEqual((self.root / "production/ket-qua.png").read_bytes(), PNG)

    def test_poll_interruption_only_fetches_known_job_and_terminal_failure_unlocks(
        self,
    ):
        self.prepare()
        self.gateway.poll_error = 503
        with self.assertRaises(production.AdapterError) as failure:
            production.run_job(self.root, job_id="demo")
        self.assertNotIn("secret body", str(failure.exception))
        self.gateway.poll_error = None
        self.gateway.terminal = "failed"
        with self.assertRaises(production.AdapterError):
            production.collect_job(self.root, job_id="demo")
        self.assertTrue(
            production.job_status(self.root, job_id="demo")["latest_run"]["collected"]
        )
        self.assertEqual(len(self.gateway.posts), 1)

    def test_invalid_reference_preserves_confirmation_without_submitting(self):
        (self.root / "bad.png").write_bytes(b"wrong")
        p = self.root / "job.json"
        p.write_text(
            json.dumps(
                {
                    "job_id": "bad",
                    "modality": "image",
                    "prompt": "Cảnh mưa",
                    "references": ["bad.png"],
                    "outputs": ["production/bad.png"],
                }
            )
        )
        preview = production.prepare_job(self.root, p)
        production.confirm_job(
            self.root, job_id="bad", confirmation=preview["confirmation"]
        )
        with self.assertRaises(production.AdapterError):
            production.run_job(self.root, job_id="bad")
        self.assertEqual(
            production.job_status(self.root, job_id="bad")["state"], "confirmed"
        )
        self.assertFalse(self.gateway.posts)


if __name__ == "__main__":
    unittest.main()
