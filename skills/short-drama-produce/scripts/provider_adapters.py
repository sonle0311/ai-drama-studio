#!/usr/bin/env python3
"""Bộ kết nối ảnh và video dùng API tác vụ của Flow2API."""

from __future__ import annotations

import argparse
import base64
import binascii
import contextlib
import hashlib
import http.client
import importlib.util
import ipaddress
import json
import os
import re
import shutil
import socket
import ssl
import stat
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Mapping, Sequence

from functools import lru_cache
from typing import NoReturn


# BEGIN SHARED: vi_cli
@lru_cache(maxsize=1)
def _vi_message_catalog() -> dict[str, str]:
    """Load the consumer skill’s Vietnamese interface messages."""
    location = Path(__file__).resolve().parents[1] / "assets" / "cli-vi.json"
    if not location.is_file():
        return {}
    value = json.loads(location.read_text(encoding="utf-8"))
    return {str(k): str(v) for k, v in value.items()}


def vi_message(value: object) -> str:
    """Translate a diagnostic at the display boundary and retain its arguments."""
    if isinstance(value, OSError) and value.filename is not None:
        labels = {2: "Không tìm thấy", 13: "Không có quyền truy cập", 17: "Đã tồn tại",
                  20: "Cần đường dẫn thư mục", 21: "Cần đường dẫn tệp", 28: "Hết dung lượng"}
        detail = labels.get(value.errno or 0, f"Lỗi hệ thống {value.errno}")
        return f"{detail}: {value.filename}"
    if isinstance(value, json.JSONDecodeError):
        return f"JSON không hợp lệ tại dòng {value.lineno}, cột {value.colno}."
    message = str(value)
    catalog = _vi_message_catalog()
    if message in catalog:
        return catalog[message]
    for template, translation in catalog.items():
        if "{}" in template:
            pattern = "(.*?)".join(re.escape(part) for part in template.split("{}"))
            match = re.fullmatch(pattern, message, re.DOTALL)
            if match:
                return translation.format(*(catalog.get(group, group) for group in match.groups()))
    return message


def _vi_argparse(text: str) -> str:
    # argparse's headings and diagnostics differ slightly across Python releases.
    phrases = {
        "usage: ": "Cách dùng: ", "positional arguments:": "Tham số vị trí:",
        "optional arguments:": "Tùy chọn:", "options:": "Tùy chọn:",
        "show this help message and exit": "hiển thị hướng dẫn rồi thoát",
        "the following arguments are required: ": "thiếu tham số bắt buộc: ",
        "unrecognized arguments: ": "tham số không hợp lệ: ",
        "invalid choice: ": "giá trị không hợp lệ: ", "(choose from ": "(chọn trong ",
        "invalid int value: ": "cần số nguyên, đã nhận: ",
        "invalid float value: ": "cần một số, đã nhận: ",
        "expected one argument": "cần một giá trị",
        "expected at least one argument": "cần ít nhất một giá trị",
        "not allowed with argument ": "không dùng chung với ",
        "one of the arguments ": "cần một trong các tham số ",
        " is required": " (bắt buộc)", "argument ": "tham số ",
    }
    for original, translated in phrases.items():
        text = text.replace(original, translated)
    return text


def vi_console_text(message: str, encoding: str | None) -> str:
    """Keep redirected CLI output portable on legacy non-Unicode terminals."""
    if (encoding or "utf8").lower().replace("-", "").replace("_", "") in {"utf8", "cp65001"}:
        return message
    import unicodedata
    folded = unicodedata.normalize("NFD", message.replace("đ", "d").replace("Đ", "D"))
    plain = "".join(c for c in folded if not unicodedata.combining(c))
    return plain.encode("ascii", "backslashreplace").decode("ascii")


class VietnameseArgumentParser(argparse.ArgumentParser):
    def format_help(self) -> str:
        return vi_console_text(_vi_argparse(super().format_help()), sys.stdout.encoding)

    def format_usage(self) -> str:
        return vi_console_text(_vi_argparse(super().format_usage()), sys.stderr.encoding)

    def error(self, message: str) -> NoReturn:
        self.print_usage(sys.stderr)
        notice = f"{self.prog}: lỗi: {_vi_argparse(vi_message(message))}\n"
        self.exit(2, vi_console_text(notice, sys.stderr.encoding))
# END SHARED: vi_cli


MINIMUM_PYTHON = (3, 9)
if sys.version_info < MINIMUM_PYTHON:
    raise SystemExit("Cần Python {}.{} trở lên.".format(*MINIMUM_PYTHON))

IMAGE_MODELS = {
    "gemini-3.1-flash-image",
    "gemini-3.1-flash-lite-image",
    "gemini-3.0-pro-image",
    "gemini-nano-banana-3",
}
VEO_MODELS = {
    "veo-3.1-lite",
    "veo-3.1-lite-lower-priority",
}
OMNI_MODELS = {"omni-1.2-flash"}
RETIRED_MODELS = {
    "veo-3.1-fast": "veo-3.1-lite hoặc veo-3.1-lite-lower-priority (0 credit)",
    "veo-3.1-quality": "veo-3.1-lite hoặc omni-1.2-flash",
    "omni-1.1-flash": "omni-1.2-flash",
}
USER_AGENT = "ai-drama-studio/1.0"
DEFAULT_IMAGE = "gemini-3.1-flash-image"
DEFAULT_VIDEO = "omni-1.2-flash"
FRAME_ROLES = {"first_frame", "last_frame"}
MAX_REF_BYTES = 20 * 1024 * 1024
MAX_TOTAL_REF_BYTES = 60 * 1024 * 1024
MAX_RESPONSE_BYTES = 30 * 1024 * 1024
MAX_MEDIA_BYTES = 512 * 1024 * 1024
PUBLIC_TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,199}")
MIME = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}
GATEWAY_CODES = {
    "model_not_allowed",
    "credit_budget_exceeded",
    "rate_limit_exceeded",
    "server_busy",
    "job_limit_exceeded",
    "concurrency_limit_exceeded",
    "idempotency_key_reused",
    "invalid_request",
    "server_restarted",
    "unauthorized",
    "not_found",
}


class FlowError(ValueError):
    def __init__(
        self,
        detail: str,
        code: str = "invalid_request",
        *,
        category: str = "invalid_request",
        submitted: bool = False,
        retryable: bool = False,
        http_status: int | None = None,
    ) -> None:
        super().__init__(detail)
        self.public: dict[str, Any] = {
            "provider": "flow2api",
            "category": category,
            "code": code,
            "detail": detail,
            "submitted": submitted,
            "retryable": retryable,
        }
        if http_status is not None:
            self.public["http_status"] = http_status


def _safe_token(value: object) -> str | None:
    if isinstance(value, str) and PUBLIC_TOKEN.fullmatch(value):
        return value
    if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
        return str(value)
    return None


def settings(job: Mapping[str, Any]) -> dict[str, Any]:
    """Kiểm tra chế độ, số ảnh và các tham số trước khi xin xác nhận."""
    modality = job.get("modality")
    if modality not in ("image", "video"):
        raise FlowError(
            "Flow2API chỉ tạo ảnh và video. Dùng tệp âm thanh khi dựng phim."
        )
    params = dict(job.get("parameters", {}))
    common = {"model", "aspect", "prompt_language"}
    allowed = (
        {"size"}
        if modality == "image"
        else {"duration", "mode", "source_media_id", "draft"}
    )
    if params.keys() - (common | allowed):
        raise FlowError(
            "Phiếu chứa tham số ngoài hợp đồng tạo ảnh hoặc video của Flow2API."
        )
    outputs = job.get("outputs", [])
    if len(outputs) != 1:
        raise FlowError(
            "Mỗi tác vụ Flow2API trả về một tệp. Dùng một phiếu cho mỗi kết quả."
        )
    suffix = Path(outputs[0]).suffix.lower()
    if suffix not in (set(MIME) if modality == "image" else {".mp4"}):
        raise FlowError(
            "Đuôi tệp xuất phải là PNG, JPEG, WebP đối với ảnh hoặc MP4 đối với video."
        )
    model = params.setdefault(
        "model", DEFAULT_IMAGE if modality == "image" else DEFAULT_VIDEO
    )
    aspect = params.setdefault("aspect", "9:16")
    if aspect not in (
        ("9:16", "16:9", "1:1", "3:4", "4:3")
        if modality == "image"
        else ("9:16", "16:9")
    ):
        raise FlowError("Tỷ lệ khung hình không được hỗ trợ cho tác vụ này.")
    refs = job.get("references", [])
    bindings = job.get("reference_bindings", [])
    if bindings and [b.get("path") for b in bindings] != list(refs):
        raise FlowError("Thứ tự ảnh phải khớp các mục tham chiếu đã duyệt.")
    if any(Path(ref).suffix.lower() not in MIME for ref in refs):
        raise FlowError("Tham chiếu tải lên Flow2API phải là ảnh PNG, JPEG hoặc WebP.")
    roles = [b.get("role") for b in bindings]
    if any(r in {"reference_audio", "reference_video"} for r in roles):
        raise FlowError(
            "Flow2API không nhận tệp video hoặc âm thanh làm ảnh tham chiếu."
        )
    if not isinstance(model, str):
        raise FlowError("Mã mô hình phải là văn bản.")
    if model in RETIRED_MODELS:
        raise FlowError(
            f"Mô hình {model} đã bị Flow gỡ bỏ. Hãy chuyển sang {RETIRED_MODELS[model]}."
        )
    if modality == "image":
        if model not in IMAGE_MODELS or params.setdefault("size", "1K") not in (
            "1K",
            "2K",
            "4K",
        ):
            raise FlowError(
                "Hãy chọn mô hình Gemini Image và kích thước 1K, 2K hoặc 4K."
            )
        return params
    if model not in OMNI_MODELS | VEO_MODELS:
        raise FlowError("Mô hình video chưa được hỗ trợ. Chọn Omni hoặc Veo.")
    frames = any(r in FRAME_ROLES for r in roles)
    default_mode = (
        "i2v"
        if frames
        else ("auto" if model in OMNI_MODELS else ("r2v" if refs else "t2v"))
    )
    mode = params.setdefault("mode", default_mode)
    duration = params.setdefault(
        "duration", 4 if model in VEO_MODELS and mode == "i2v" else 8
    )
    if type(duration) is not int:
        raise FlowError("Thời lượng video phải là số giây nguyên.")
    count = len(refs)
    source = params.get("source_media_id")
    if mode in ("extend", "edit"):
        if not isinstance(source, str) or not PUBLIC_TOKEN.fullmatch(source):
            raise FlowError(
                "Nối hoặc chỉnh video cần source_media_id của clip Flow2API gốc."
            )
        if mode == "edit" and "duration" not in job.get("parameters", {}):
            raise FlowError("Chỉnh video cần khai báo thời lượng thực của clip gốc.")
    elif source is not None:
        raise FlowError("source_media_id chỉ dùng khi nối hoặc chỉnh video.")
    if frames and (
        mode != "i2v" or roles not in (["first_frame"], ["first_frame", "last_frame"])
    ):
        raise FlowError("Đặt khung đầu trước khung cuối và dùng chế độ i2v.")
    options: dict[str, tuple[Sequence[int], int, int]]
    if model == DEFAULT_VIDEO:
        options = {
            "auto": (range(3, 16), 0, 10),
            "i2v": (range(3, 16), 1, 2 if duration <= 10 else 1),
            "extend": (range(3, 11), 0, 0),
            "edit": (range(3, 16), 0, 0),
        }
    else:
        options = {
            "t2v": ((4, 6, 8), 0, 0),
            "i2v": ((4, 6), 1, 2),
            "r2v": ((8,), 1, 3),
        }
    if not isinstance(mode, str) or mode not in options:
        raise FlowError("Chế độ tạo video không được mô hình này hỗ trợ.")
    durations, minimum, maximum = options[mode]
    if duration not in durations or not minimum <= count <= maximum:
        raise FlowError(
            f"Thời lượng hoặc số ảnh chưa hợp lệ. Chế độ {mode} nhận {minimum}–{maximum} ảnh."
        )
    draft = params.get("draft", False)
    if not isinstance(draft, bool) or (
        draft and (model != DEFAULT_VIDEO or mode not in ("auto", "i2v"))
    ):
        raise FlowError("Bản nháp 360p chỉ dùng cho Omni 1.2 ở chế độ auto hoặc i2v.")
    return params


def _media_matches(suffix: str, header: bytes) -> bool:
    return {
        ".png": header.startswith(b"\x89PNG\r\n\x1a\n"),
        ".jpg": header.startswith(b"\xff\xd8\xff"),
        ".jpeg": header.startswith(b"\xff\xd8\xff"),
        ".webp": header.startswith(b"RIFF") and header[8:12] == b"WEBP",
        ".mp4": header[4:8] == b"ftyp",
    }.get(suffix, False)


def build_request(job: Mapping[str, Any]) -> dict[str, Any]:
    params = settings(job)
    prompt = job.get("prompt")
    if not isinstance(prompt, str) or not prompt.strip():
        raise FlowError("Tác vụ cần có prompt đã duyệt.")
    parts: list[dict[str, Any]] = [{"type": "text", "text": prompt}]
    bindings = job.get("reference_bindings", [])
    if bindings:
        guidance = []
        # Older confirmed jobs lack this field and were previewed with English wording.
        language = str(params.get("prompt_language", "en")).lower()
        vi = language == "vi" or language.startswith("vi-")
        for i, binding in enumerate(bindings, 1):
            name = binding.get("label", "")
            allow = ", ".join(binding.get("may_control", []))
            exclude = ", ".join(binding.get("must_not_control", []))
            guidance.append(
                (
                    f"Ảnh {i} ({name}): dùng cho {allow}; không dùng cho {exclude}."
                    if vi
                    else f"Image {i} ({name}): use for {allow}; exclude {exclude}."
                )
            )
        parts[0]["text"] = prompt + "\n" + "\n".join(guidance)
    total = 0
    for ref in job.get("references", []):
        root = Path(job["project_root"]).resolve()
        path = root / ref
        if not path.resolve().is_relative_to(root) or path.is_symlink():
            raise FlowError("Ảnh tham chiếu nằm ngoài phạm vi dự án.")
        fd = os.open(
            path,
            os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0),
        )
        with os.fdopen(fd, "rb") as f:
            if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
                raise FlowError("Tham chiếu phải là tệp ảnh thông thường.")
            data = f.read(MAX_REF_BYTES + 1)
        total += len(data)
        suffix = path.suffix.lower()
        if (
            len(data) > MAX_REF_BYTES
            or total > MAX_TOTAL_REF_BYTES
            or not _media_matches(suffix, data[:16])
        ):
            raise FlowError(
                "Sai định dạng hoặc vượt giới hạn ảnh tham chiếu (20 MiB/ảnh, tổng 60 MiB)."
            )
        uri = (
            "data:" + MIME[suffix] + ";base64," + base64.b64encode(data).decode("ascii")
        )
        parts.append({"type": "image_url", "image_url": {"url": uri}})
    if params.get("source_media_id"):
        parts.append(
            {
                "type": "image_url",
                "image_url": {"url": "extend://" + params["source_media_id"]},
            }
        )
    body = {
        "model": params["model"],
        "messages": [{"role": "user", "content": parts if len(parts) > 1 else prompt}],
        "stream": False,
    }
    ratio = params["aspect"]
    if job["modality"] == "image":
        body["generationConfig"] = {
            "imageConfig": {"aspectRatio": ratio, "imageSize": params["size"]}
        }
    elif params.get("draft"):
        segment = "-i2v" if params["mode"] == "i2v" else ""
        orientation = "portrait" if ratio == "9:16" else "landscape"
        body["model"] = (
            f"{DEFAULT_VIDEO}-360p{segment}-{params['duration']}s-{orientation}"
        )
    else:
        body["generationConfig"] = {
            "videoConfig": {
                "mode": params["mode"],
                "aspectRatio": ratio,
                "durationSeconds": params["duration"],
            }
        }
    return body


def _same_origin(first: str, second: str) -> bool:
    def origin(url: str) -> tuple[str, str | None, int | None]:
        parsed = urllib.parse.urlsplit(url)
        default_port = {"https": 443, "http": 80}.get(parsed.scheme)
        return parsed.scheme, parsed.hostname, default_port if parsed.port is None else parsed.port

    return origin(first) == origin(second)


def _url_allowed(url: str) -> bool:
    try:
        info = urllib.parse.urlsplit(url)
        if info.username or info.password or not info.hostname or info.fragment or info.port == 0:
            return False
    except ValueError:
        return False
    if info.scheme == "https":
        return True
    try:
        local = ipaddress.ip_address(info.hostname).is_loopback
    except ValueError:
        local = info.hostname == "localhost"
    return info.scheme == "http" and local


def _parse_extra_headers(raw: str) -> dict[str, str]:
    headers: dict[str, str] = {}
    for part in raw.split(";"):
        name, sep, value = part.partition(":")
        if sep and name.strip() and value.strip():
            headers[name.strip()] = value.strip()
    return headers


def _ssl_context() -> ssl.SSLContext:
    cafile = os.environ.get("SSL_CERT_FILE") or os.environ.get("REQUESTS_CA_BUNDLE")
    if cafile and Path(cafile).is_file():
        return ssl.create_default_context(cafile=cafile)
    return ssl.create_default_context()


def _config_with_headers() -> tuple[str, str, dict[str, str]]:
    env = dict(os.environ)
    file_vals: dict[str, str] = {}
    all_names = {
        "MEDIA2API_BASE_URL",
        "MEDIA2API_API_KEY",
        "MEDIA2API_EXTRA_HEADERS",
        "FLOW2API_BASE_URL",
        "FLOW2API_API_KEY",
        "FLOW2API_EXTRA_HEADERS",
    }
    env_files = (
        Path.home() / ".config" / "media2api" / "env",
        Path.home() / ".config" / "flow2api" / "env",
    )
    for path in env_files:
        try:
            for line in path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                name, sep, value = line.partition("=")
                key_name = name.strip()
                if sep and key_name in all_names and not file_vals.get(key_name):
                    file_vals[key_name] = value.strip().strip("\"'")
        except FileNotFoundError:
            pass
    # Explicit process environment variables always take priority over ~/.config/*/env files
    base = (
        env.get("MEDIA2API_BASE_URL")
        or env.get("FLOW2API_BASE_URL")
        or file_vals.get("MEDIA2API_BASE_URL")
        or file_vals.get("FLOW2API_BASE_URL")
        or "http://localhost:8000"
    ).rstrip("/")
    if base.endswith("/v1"):
        base = base[:-3]
    key = (
        env.get("MEDIA2API_API_KEY")
        or env.get("FLOW2API_API_KEY")
        or file_vals.get("MEDIA2API_API_KEY")
        or file_vals.get("FLOW2API_API_KEY")
        or ""
    )
    extra_raw = (
        env.get("MEDIA2API_EXTRA_HEADERS")
        or env.get("FLOW2API_EXTRA_HEADERS")
        or file_vals.get("MEDIA2API_EXTRA_HEADERS")
        or file_vals.get("FLOW2API_EXTRA_HEADERS")
        or ""
    )
    if not _url_allowed(base) or urllib.parse.urlsplit(base).query:
        raise FlowError(
            "Đặt MEDIA2API_BASE_URL/FLOW2API_BASE_URL là HTTPS hoặc HTTP trên máy cục bộ.",
            category="configuration",
        )
    if not key or any(ord(ch) <= 32 or ord(ch) >= 127 for ch in key):
        raise FlowError(
            "Thiếu hoặc sai MEDIA2API_API_KEY/FLOW2API_API_KEY. Cấu hình khóa bên ngoài dự án.",
            category="configuration",
        )
    return base, key, _parse_extra_headers(extra_raw)


def _config() -> tuple[str, str]:
    base, key, _ = _config_with_headers()
    return base, key


def _allowed_destination(url: str, origin: str, media: bool) -> bool:
    return _url_allowed(url) and (
        _same_origin(origin, url) or (media and urllib.parse.urlsplit(url).scheme == "https")
    )


class _PublicMediaConnection(http.client.HTTPSConnection):
    """Connect directly to the checked address, verifying TLS for the original hostname."""

    def connect(self) -> None:
        addresses = socket.getaddrinfo(self.host, self.port, type=socket.SOCK_STREAM)
        public = [ipaddress.ip_address(item[4][0]) for item in addresses]
        if not public or any(not ip.is_global or ip.is_multicast for ip in public):
            raise FlowError(
                "URL media ngoài gateway phải trỏ đến máy chủ HTTPS công khai.",
                "invalid_media_url", submitted=True,
            )
        context = _ssl_context()
        for index, (family, kind, proto, _, address) in enumerate(addresses):
            sock = socket.socket(family, kind, proto)
            try:
                sock.settimeout(90)
                sock.connect(address)
                self.sock = context.wrap_socket(sock, server_hostname=self.host)
                return
            except OSError:
                sock.close()
                if index + 1 == len(addresses):
                    raise


class _MediaProxy(urllib.request.ProxyHandler):
    def __init__(self, origin: str) -> None:
        super().__init__()
        self.origin = origin

    def proxy_open(self, req: Any, proxy: str, type: str) -> Any:
        if _same_origin(self.origin, req.full_url):
            return super().proxy_open(req, proxy, type)
        # The CDN connection pins the public address locally instead of relying on proxy DNS.
        return None


class _MediaHTTPS(urllib.request.HTTPSHandler):
    def __init__(self, origin: str) -> None:
        super().__init__()
        self.origin = origin

    def https_open(self, req: Any) -> Any:
        if _same_origin(self.origin, req.full_url):
            return super().https_open(req)
        return self.do_open(_PublicMediaConnection, req)


class _Redirect(urllib.request.HTTPRedirectHandler):
    def __init__(self, origin: str, *, media: bool = False) -> None:
        super().__init__()
        self.origin = origin
        self.media = media

    def redirect_request(
        self, req: Any, fp: Any, code: int, msg: str, headers: Any, newurl: str
    ) -> Any:
        if req.get_method() != "GET" or not _allowed_destination(newurl, self.origin, self.media):
            raise FlowError(
                "Gateway trả về chuyển hướng ngoài hợp đồng.",
                "redirect_refused",
                submitted=True,
            )
        redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
        auth = req.get_header("Authorization")
        if redirected is not None and auth and _same_origin(req.full_url, newurl):
            redirected.add_unredirected_header("Authorization", auth)
        return redirected


def _request(
    url: str, key: str, *, body: dict[str, Any] | None = None, idem: str | None = None,
    media_gateway: str | None = None, extra_headers: Mapping[str, str] | None = None
) -> Any:
    data = (
        json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode()
        if body is not None
        else None
    )
    req = urllib.request.Request(url, data=data)  # noqa: S310
    req.add_header("User-Agent", USER_AGENT)
    if data is not None:
        req.add_header("Content-Type", "application/json")
    if key:
        req.add_unredirected_header("Authorization", "Bearer " + key)
    if idem:
        req.add_header("Idempotency-Key", idem)
    if extra_headers and (media_gateway is None or _same_origin(media_gateway, url)):
        for h_name, h_val in extra_headers.items():
            req.add_unredirected_header(h_name, h_val)
    try:
        redirect = _Redirect(media_gateway or url, media=media_gateway is not None)
        https_handler = urllib.request.HTTPSHandler(context=_ssl_context())
        if media_gateway is None:
            opener = urllib.request.build_opener(redirect, https_handler)
        else:
            opener = urllib.request.build_opener(
                redirect, _MediaProxy(media_gateway), _MediaHTTPS(media_gateway)
            )
        return opener.open(req, timeout=90)
    except urllib.error.HTTPError as exc:
        code = f"http_{exc.code}"
        with contextlib.suppress(ValueError, AttributeError, OSError):
            candidate = json.loads(exc.read(65536)).get("error", {}).get("code")
            if isinstance(candidate, str) and candidate in GATEWAY_CODES:
                code = candidate
        category = {401: "authentication", 403: "permission", 429: "rate_limit"}.get(
            exc.code, "server" if exc.code >= 500 else "invalid_request"
        )
        raise FlowError(
            f"Flow2API trả về HTTP {exc.code}.",
            code,
            category=category,
            submitted=True,
            retryable=exc.code in {408, 429} or exc.code >= 500,
            http_status=exc.code,
        ) from exc
    except (urllib.error.URLError, OSError) as exc:
        raise FlowError(
            "Mất kết nối Flow2API. Dùng collect để tiếp tục.",
            "connection_failed",
            category="network",
            submitted=True,
            retryable=True,
        ) from exc


def _json_request(url: str, key: str, **kwargs: Any) -> dict[str, Any]:
    with _request(url, key, **kwargs) as response:
        raw = response.read(MAX_RESPONSE_BYTES + 1)
    if len(raw) <= MAX_RESPONSE_BYTES:
        with contextlib.suppress(ValueError, UnicodeError):
            obj = json.loads(raw)
            if isinstance(obj, dict):
                return obj
    raise FlowError(
        "Phản hồi JSON của Flow2API không hợp lệ.",
        "invalid_response",
        submitted=True,
        retryable=True,
    )


def _record_handle(job: Mapping[str, Any], value: str | None) -> None:
    """Use the same no-symlink, atomic metadata writer as the production journal."""
    path = Path(job["handle_path"])
    if tuple(path.parts[-5:-2]) != (".short-drama", "production", "handles"):
        raise FlowError("Sai vị trí lưu biên nhận tác vụ.")
    script = Path(__file__).with_name("production_tool.py")
    spec = importlib.util.spec_from_file_location("flow_production_journal", script)
    if spec is None or spec.loader is None:
        raise FlowError("Không mở được sổ tác vụ Flow2API.", category="configuration")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module._metadata_atomic_json(
        path.parents[4],
        ("handles", path.parent.name),
        path.name,
        {"provider_job_id": value},
    )


def _result(document: Mapping[str, Any]) -> tuple[str, str | None]:
    content = ""
    with contextlib.suppress(KeyError, IndexError, TypeError):
        content = document["result"]["choices"][0]["message"]["content"]
    if not isinstance(content, str):
        content = ""
    url = document.get("output_url")
    if not isinstance(url, str) or not url:
        image = re.search(r"!\[[^\]]*\]\(([^\s)]+)\)", content)
        video = re.search(r"""<video\b[^>]*\bsrc=["']([^"']+)["']""", content, re.I)
        found = image or video
        if not found:
            raise FlowError(
                "Tác vụ hoàn tất nhưng không có tệp đầu ra.",
                "missing_media",
                submitted=True,
            )
        url = found.group(1)
    marker = re.search(r"""data-media-id=["']([^"']+)["']""", content)
    return str(url), _safe_token(marker.group(1)) if marker else None


def _download(
    url: str,
    base: str,
    key: str,
    target: Path,
    extra_headers: Mapping[str, str] | None = None,
) -> None:
    if url.startswith("data:"):
        data_header, _, encoded = url.partition(",")
        if (
            data_header not in {"data:" + mime + ";base64" for mime in MIME.values()}
            or len(encoded) > MAX_RESPONSE_BYTES
        ):
            raise FlowError(
                "Dữ liệu ảnh trả về không hợp lệ.", "invalid_media", submitted=True
            )
        try:
            target.write_bytes(base64.b64decode(encoded, validate=True))
        except binascii.Error as exc:
            raise FlowError(
                "Ảnh mã hóa sai định dạng.", "invalid_media", submitted=True
            ) from exc
    else:
        resolved = urllib.parse.urljoin(base + "/", url)
        if not _allowed_destination(resolved, base, True):
            raise FlowError(
                "Địa chỉ tải media không hợp lệ.", "invalid_media_url", submitted=True
            )
        same_origin = _same_origin(base, resolved)
        with (
            _request(
                resolved,
                key if same_origin else "",
                media_gateway=base,
                extra_headers=extra_headers if same_origin else None,
            ) as response,
            target.open("wb") as stream,
        ):
            total = 0
            while True:
                chunk = response.read(65536)
                if not chunk:
                    break
                total += len(chunk)
                if total > MAX_MEDIA_BYTES:
                    raise FlowError(
                        "Tệp đầu ra vượt 512 MiB.", "media_too_large", submitted=True
                    )
                stream.write(chunk)
    suffix = target.suffix.lower()
    with target.open("rb") as stream:
        header = stream.read(16)
    if _media_matches(suffix, header):
        return
    if suffix not in MIME or not any(_media_matches(ext, header) for ext in MIME):
        raise FlowError(
            "Kiểu dữ liệu thực khác sản phẩm đã duyệt.",
            "invalid_media_type",
            submitted=True,
        )
    # Flow chooses its own image encoding. Keep the exact promised name, even
    # when the gateway returns JPEG for an approved PNG target.
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise FlowError(
            "Cần ffmpeg để đổi định dạng ảnh. Cài ffmpeg rồi dùng collect để lấy ảnh cũ.",
            "image_encoder_missing",
            category="configuration",
            submitted=True,
            retryable=True,
        )
    converted = target.with_name("converted" + suffix)
    try:
        subprocess.run(
            [
                ffmpeg,
                "-nostdin",
                "-v",
                "error",
                "-y",
                "-i",
                str(target),
                "-frames:v",
                "1",
                str(converted),
            ],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=120,
            check=True,
        )
        with converted.open("rb") as stream:
            if not _media_matches(suffix, stream.read(16)):
                raise ValueError("invalid encoded image")
        os.replace(converted, target)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        raise FlowError(
            "Không đổi được định dạng ảnh. Sửa bộ mã hóa rồi lấy lại tác vụ cũ.",
            "image_encode_failed",
            submitted=True,
            retryable=True,
        ) from exc


def run(job: Mapping[str, Any]) -> dict[str, Any]:
    base, key, extra_headers = _config_with_headers()
    handle = job.get("collect_provider_job_id")
    output = Path(job["output_root"])
    if not output.is_dir() or output.is_symlink():
        raise FlowError("Thư mục trung chuyển không hợp lệ.")
    if not handle or str(handle).startswith("pending."):
        body = build_request(job)
        payload_hash = hashlib.sha256(
            json.dumps(body, sort_keys=True, ensure_ascii=False).encode()
        ).hexdigest()
        identity = hashlib.sha256(
            (
                base + "\0" + key + "\0" + str(job["run_id"]) + "\0" + payload_hash
            ).encode()
        ).hexdigest()
        if handle:
            parts = str(handle).split(".")
            if (
                len(parts) != 3
                or not parts[1].isdigit()
                or parts[2] != identity
                or not (0 <= time.time() - int(parts[1]) < 6 * 86400)
            ):
                raise FlowError(
                    "Không thể phát lại an toàn. Kiểm tra tác vụ trong gateway trước khi duyệt phiếu mới.",
                    "reconcile_required",
                    category="configuration",
                    submitted=True,
                    retryable=True,
                )
        else:
            # The gateway retains completed jobs for seven days. A shorter window avoids replaying an expired key.
            handle = f"pending.{int(time.time())}.{identity}"
            _record_handle(job, handle)
        try:
            response = _json_request(
                base + "/v1/jobs",
                key,
                body=body,
                idem=identity,
                extra_headers=extra_headers,
            )
        except FlowError as exc:
            # Admission rejected this submission. A previous ambiguous attempt must still be reconciled.
            if not job.get("collect_provider_job_id") and exc.public.get(
                "http_status"
            ) in {400, 401, 403, 404, 422, 429}:
                _record_handle(job, None)
            raise
        handle = _safe_token(response.get("id"))
        if handle is None:
            raise FlowError(
                "Gateway chưa trả mã tác vụ; lấy lại bằng collect.",
                "missing_handle",
                submitted=True,
                retryable=True,
            )
        _record_handle(job, handle)
    if not isinstance(handle, str) or _safe_token(handle) is None:
        raise FlowError("Mã tác vụ Flow2API không hợp lệ.")
    poll_url = base + "/v1/jobs/" + urllib.parse.quote(handle, safe="")
    deadline = time.monotonic() + 3500
    while True:
        doc = _json_request(poll_url, key, extra_headers=extra_headers)
        status = doc.get("status")
        if status == "succeeded":
            break
        if status in ("failed", "canceled"):
            code = doc.get("error", {})
            reason = code.get("code") if isinstance(code, Mapping) else None
            label = (
                f" ({reason})"
                if isinstance(reason, str) and reason in GATEWAY_CODES
                else ""
            )
            raise FlowError(
                f"Flow2API đã kết thúc tác vụ mà chưa tạo được sản phẩm{label}.",
                "job_" + str(status),
                category="provider_response",
                submitted=True,
            )
        if status not in ("queued", "running") or time.monotonic() >= deadline:
            raise FlowError(
                "Chưa nhận được kết quả. Dùng collect để tiếp tục theo mã tác vụ.",
                "poll_interrupted",
                category="timeout",
                submitted=True,
                retryable=True,
            )
        time.sleep(5)
    url, media_id = _result(doc)
    dest = output / ("ket-qua" + Path(job["outputs"][0]).suffix.lower())
    _download(url, base, key, dest, extra_headers=extra_headers)
    result = {
        "provider_job_id": handle,
        "outputs": [{"target": job["outputs"][0], "source": str(dest)}],
    }
    if media_id:
        result["media_id"] = media_id
    return result


def main(argv: Sequence[str] | None = None) -> int:
    parser = VietnameseArgumentParser(description=__doc__)
    parser.add_argument(
        "provider", nargs="?", choices=("flow2api",), default="flow2api"
    )
    parser.parse_args(argv)
    try:
        job = json.load(sys.stdin)
        sys.stdout.write(json.dumps(run(job), ensure_ascii=False))
    except FlowError as exc:
        print(json.dumps({"error": exc.public}, ensure_ascii=False))
        return 1
    except (ValueError, TypeError, OSError, KeyError) as exc:
        # Never echo raw HTTP bodies, credentials, source URLs or project paths.
        err = FlowError(
            "Không đọc được cấu hình, phiếu hoặc tệp trung chuyển.",
            "local_io_error",
            category="configuration",
            retryable=True,
        )
        if isinstance(exc, OSError):
            err.public.pop("submitted", None)
        print(json.dumps({"error": err.public}, ensure_ascii=False))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
