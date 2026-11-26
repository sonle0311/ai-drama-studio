"""Vietnamese formatting at CLI and HTTP boundaries of standalone skills."""

from __future__ import annotations

import argparse
import json
import re
import sys
from functools import lru_cache
from pathlib import Path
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
