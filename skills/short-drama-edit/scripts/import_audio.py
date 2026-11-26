"""Đưa giọng đọc hoặc nhạc đã thu vào thư mục tư liệu của một tập phim."""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

import json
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
AUDIO_TYPES = {".aac", ".aif", ".aiff", ".flac", ".m4a", ".mp3", ".ogg", ".opus", ".wav"}
AUDIO_FOLDERS = {"giong-doc": "Giọng đọc", "nhac": "Nhạc"}


def _digest(path: Path) -> bytes:
    checksum = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(chunk)
    return checksum.digest()


def _directory(parent: Path, name: str, *, create: bool = False) -> Path:
    child = parent / name
    if create:
        child.mkdir(exist_ok=True)
    if child.is_symlink() or not child.is_dir():
        raise ValueError(f"Cần thư mục thật để nhập âm thanh: {name}")
    return child


def import_audio(project: Path, episode: str, kind: str, source: Path) -> Path:
    if project.is_symlink() or not project.is_dir():
        raise ValueError("Thư mục dự án không hợp lệ.")
    if not re.fullmatch(r"EP[0-9]{3,}", episode):
        raise ValueError("Mã tập phải có dạng EP001.")
    if kind not in AUDIO_FOLDERS:
        raise ValueError("Chọn giong-doc hoặc nhac.")
    root = project.resolve()
    config = root / "short-drama.json"
    if config.is_symlink() or not config.is_file():
        raise ValueError("Thiếu cấu hình short-drama.json của dự án.")
    episode_dir = _directory(_directory(root, "Tập phim"), episode)
    name = unicodedata.normalize("NFC", source.name)
    if Path(name).suffix.lower() not in AUDIO_TYPES:
        raise ValueError("Định dạng âm thanh chưa được hỗ trợ: " + Path(name).suffix)
    if (not name or name.startswith(".") or
            any(ord(c) < 32 or c in '<>:"/\\|?*' for c in name)):
        raise ValueError("Tên tệp chứa ký tự không dùng được trong dự án.")
    if source.is_symlink() or not source.is_file():
        raise ValueError("Tệp âm thanh phải là tệp thường có thể đọc được.")
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise ValueError("Cần ffprobe trên PATH để kiểm tra tệp âm thanh.")
    dest_dir = episode_dir
    for part in ("Kết quả sản xuất", "Âm thanh", AUDIO_FOLDERS[kind]):
        dest_dir = _directory(dest_dir, part, create=True)
    dest = dest_dir / name
    with tempfile.NamedTemporaryFile(dir=dest_dir, prefix=".nhap-", suffix=dest.suffix, delete=False) as handle:
        stage = Path(handle.name)
    try:
        descriptor = os.open(source, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
        with os.fdopen(descriptor, "rb") as stream, stage.open("wb") as output:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise ValueError("Chỉ nhập được tệp âm thanh thường.")
            shutil.copyfileobj(stream, output)
        probe = subprocess.run(
            [ffprobe, "-v", "error", "-protocol_whitelist", "file,pipe",
             "-select_streams", "a:0", "-show_entries", "stream=codec_type",
             "-of", "csv=p=0", str(stage)],
            capture_output=True, text=True, timeout=60, check=False,
        )
        if probe.returncode or probe.stdout.strip() != "audio":
            raise ValueError("Không tìm thấy luồng âm thanh có thể đọc được trong tệp.")
        try:
            os.link(stage, dest)
        except FileExistsError:
            if dest.is_symlink() or not dest.is_file() or _digest(dest) != _digest(stage):
                raise ValueError(f"Đã có một tệp khác tên {name}. Hãy đổi tên tệp muốn nhập.") from None
        return dest.relative_to(episode_dir)
    finally:
        with contextlib.suppress(FileNotFoundError):
            stage.unlink()


def main() -> int:
    parser = VietnameseArgumentParser(description=__doc__, usage="%(prog)s DỰ_ÁN EP001 {giong-doc,nhac} TỆP")
    parser.add_argument("project", type=Path, metavar="DỰ_ÁN")
    parser.add_argument("episode", metavar="TẬP")
    parser.add_argument("kind", metavar="LOẠI")
    parser.add_argument("file", type=Path, metavar="TỆP")
    args = parser.parse_args()
    try:
        path = import_audio(args.project, args.episode, args.kind, args.file)
    except subprocess.TimeoutExpired:
        print("Lỗi: hết thời gian kiểm tra âm thanh.", file=sys.stderr)
        return 1
    except ValueError as error:
        print(f"Lỗi: {error}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"Lỗi: không thể đọc hoặc lưu tệp (mã hệ thống {error.errno}).", file=sys.stderr)
        return 1
    print(f"Đã nhập {path.as_posix()}")
    label = "Lồng tiếng" if args.kind == "giong-doc" else "Âm thanh môi trường"
    print(f"- {label}: 0.0 {path.as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
