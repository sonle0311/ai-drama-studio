#!/usr/bin/env python3
"""Validate the executable cross-document contract of one creator-first episode."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import unicodedata
from pathlib import Path, PurePosixPath
from collections.abc import Iterable, Mapping
from typing import Any, NamedTuple, Optional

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
    raise SystemExit(
        "creator_markdown_check.py requires Python {}.{}, running {}.{}".format(
            *MINIMUM_PYTHON, sys.version_info.major, sys.version_info.minor
        )
    )


REQUIRED_DOCUMENTS = (
    "Kịch bản.md",
    "Thiết kế hình ảnh.md",
    "Prompt ảnh.md",
    "Phân cảnh.md",
    "Prompt video.md",
)
SECTION_RE = re.compile(
    r"^##[ \t\u3000]+((?:IMG|SHOT|MOTION|GROUP|MUSIC)-[A-Z0-9-]+)\b", re.MULTILINE
)
ANY_SECTION_RE = re.compile(r"^##[ \t\u3000]+", re.MULTILINE)
IMG_RE = re.compile(r"\b(IMG-[A-Z0-9-]+)《([^》]+)》（Chi phối：([^）]+)）")
REF_SLOT_ID_PATTERN = r"REF-[A-Z0-9][A-Z0-9-]{0,79}"
PLAN_SLOT_ID_PATTERN = r"PLAN-[A-Z0-9][A-Z0-9-]{0,79}"
# Vai trò is optional in the pattern on purpose: a declaration written before this
# field existed still parses, so the creator gets "REF 缺少Vai trò" instead of the
# generic syntax error that gives no hint about what to add.
REF_RE = re.compile(
    r"(" + REF_SLOT_ID_PATTERN + r")（Thứ tự：([1-9]\d*)）· "
    r"([^；\n]+?\.(?i:png|jpe?g|webp))《([^》\n]+)》"
    r"（(?:Vai trò：([^；）\n]+)；)?Chi phối：([^；）]+)；Không được chi phối：([^）]+)）"
)
# The same slot grammar, but the locator is a document entry instead of a file.
# A creator who generates in an external tool never has the file inside the
# project, and the copyable body only ever needed Thứ tự and Vai trò -- the path is a
# production input, not a prompt input. PLAN says "this picture does not exist
# here; attach it yourself in this order", which is a different claim from
# 「Ảnh hiện có」 and from 「Cần bổ sung」.
PLAN_RE = re.compile(
    r"(" + PLAN_SLOT_ID_PATTERN + r")（Thứ tự：([1-9]\d*)）· "
    r"((?:IMG|SHOT)-[A-Z0-9-]+)《([^》\n]+)》"
    r"（(?:Vai trò：([^；）\n]+)；)?Chi phối：([^；）]+)；Không được chi phối：([^）]+)）"
)
MALFORMED_SLOT_ID_RE = re.compile(
    r"(?:(?i:ref|plan)-[A-Za-z0-9-]*[a-z][A-Za-z0-9-]*|(?:REF|PLAN)-[A-Z0-9-]{81,})（Thứ tự："
)
# One picture takes one slot, and its Vai trò names the slot's main job (a second
# job goes in Chi phối, per references/vai-tro-anh-tham-chieu.md). That single purpose is
# what makes a slot translatable into a provider role, so the vocabulary is
# closed rather than free prose.
REF_PURPOSES = (
    "Ngoại hình",
    "Trạng thái tạo hình",
    "Bố trí không gian",
    "Bố cục",
    "Tỷ lệ",
    "Hiệu ứng",
    "Khung hình đầu",
    "Khung hình cuối",
    "Chủ thể",
    "Phong cách",
)
# A character's voice travels on its own line, `- Âm thanh tham chiếu：`, never inside
# Ảnh tham chiếu đầu vào: the picture slots number `@Hình ảnh tĩnhN`/`<Picture N>`/`图N` and the audio
# slots number `@Âm thanhN`/`<Audio N>`/`Âm thanhN`, each from 1, so mixing them in one
# field would renumber every picture after the first voice.
# BEGIN SHARED: vi_markdown
_VI_CONTRACT_FIELDS = frozenset({
    "Ảnh tham chiếu đầu vào", "Âm thanh tham chiếu", "Tham chiếu", "Mục prompt ảnh",
    "Thiết kế xuất hiện", "Khóa liên tục", "Cảnh không quay", "Giọng tham chiếu",
})
_VI_FIELD = re.compile(r"^(?P<start>[ \t\u3000]*[-*+][ \t\u3000]*)(?P<name>[^：:\r\n]+)(?P<colon>[:：])(?P<value>[^\r\n]*)$", re.M)
_VI_SUBFIELD = re.compile(
    r"(Thứ tự|Vai trò|Không được chi phối|Chi phối|Cú máy|Mục prompt ảnh|"
    r"Cụm từ cố định|Lý do|Ngoài hình|Ảnh tham chiếu cần bổ sung)[ \t]*[:：][ \t]*"
)


_VI_MEDIA_PATH = re.compile(
    r"(?<=·)([ \t]*[^\n；]*?\.(?:png|jpe?g|webp|wav|mp3|m4a|aac|flac|ogg|opus))"
    r"(?=[ \t]*[《«\[])", re.I,
)


def _vi_metadata_delimiters(value: str) -> str:
    """Recognize keyboard-friendly punctuation for one non-path metadata span."""
    value = re.sub(r'\[([^\[\]\r\n]+)\](?=[ \t]*(?:·|[(（]))', r'《\1》', value)
    value = re.sub(r'(Nhân vật|Tạo hình|Bối cảnh|Đạo cụ)[ \t]*"([^"\r\n]+)"', r'\1「\2」', value)
    value = value.translate(str.maketrans("«»“”", "《》「」"))
    value = re.sub(r"[ \t]*(《|「)", r"\1", value)
    value = re.sub(r"[ \t]*\([ \t]*", "（", value)
    value = re.sub(r"[ \t]*\)", "）", value)
    value = re.sub(r"[ \t]*;[ \t]*", "；", value)
    value = re.sub(r"[ \t]*·[ \t]*", "· ", value).replace("》· ", "》·")
    return _VI_SUBFIELD.sub(lambda item: item[1] + "：", value)


def normalize_vi_contract_fields(document: str) -> str:
    """Read Vietnamese metadata without changing file locators or quoted prompts."""
    def field(match: "re.Match[str]") -> str:
        name = unicodedata.normalize("NFC", match["name"])
        value = match["value"]
        if name.strip("*_ \t") in _VI_CONTRACT_FIELDS:
            pieces = _VI_MEDIA_PATH.split(value)
            value = "".join(
                part.lstrip(" \t") if index % 2 else _vi_metadata_delimiters(part)
                for index, part in enumerate(pieces)
            )
            if value.endswith("."):
                value = value[:-1] + "。"
        return match["start"] + name + match["colon"] + value

    return _VI_FIELD.sub(field, document)
# END SHARED: vi_markdown


def _normalize_text(text: str) -> str:
    """Strip a leading UTF-8 BOM and normalize CRLF/CR line endings to LF."""
    if text.startswith("\ufeff"):
        text = text[1:]
    if "\r" in text:
        text = text.replace("\r\n", "\n").replace("\r", "\n")
    return normalize_vi_contract_fields(text)


def _emph_key(label: str) -> str:
    escaped = re.escape(label)
    return (
        rf"(?:\*\*\*{escaped}\*\*\*|___{escaped}___"
        rf"|\*\*{escaped}\*\*|__{escaped}__"
        rf"|\*{escaped}\*|_{escaped}_|{escaped})"
    )


def _emph_field_head(label: str) -> str:
    escaped = re.escape(label)
    ws = r"[ \t\u3000]*"
    return (
        rf"(?:{_emph_key(label)}{ws}[：:]"
        rf"|\*\*\*{escaped}{ws}[：:]{ws}\*\*\*"
        rf"|___{escaped}{ws}[：:]{ws}___"
        rf"|\*\*{escaped}{ws}[：:]{ws}\*\*"
        rf"|__{escaped}{ws}[：:]{ws}__"
        rf"|\*{escaped}{ws}[：:]{ws}\*"
        rf"|_{escaped}{ws}[：:]{ws}_)"
    )


_EMPH_MARKERS = ("***", "___", "**", "__", "*", "_")


def _strip_key_emphasis(key: str) -> str:
    stripped = re.sub(r"[ \t\u3000]*[：:]$", "", key.strip()).strip()
    peeled = False
    changed = True
    while changed:
        changed = False
        for marker in _EMPH_MARKERS:
            if (
                len(stripped) > 2 * len(marker)
                and stripped.startswith(marker)
                and stripped.endswith(marker)
            ):
                inner = stripped[len(marker) : -len(marker)]
                if marker[0] not in inner:
                    stripped = inner.strip()
                    peeled = True
                    changed = True
                    break
    if peeled:
        stripped = re.sub(r"[ \t\u3000]*[：:]$", "", stripped).strip()
    return stripped


_FENCE_OPEN_RE = re.compile(r"^[ \t]{0,3}(`{3,}|~{3,})([^\r\n]*)\r?$", re.MULTILINE)
_COPYABLE_BLOCK_RE = re.compile(
    r"^###[ \t\u3000]+(?:Prompt có thể sao chép|Prompt khung đầu|Prompt khung cuối)[ \t\u3000]*\r?$",
    re.MULTILINE,
)
_COPYABLE_END_RE = re.compile(r"^#{1,6}[ \t\u3000]+", re.MULTILINE)
_INLINE_TICK_RE = re.compile(r"`+")


def _line_opens_multiline_comment(line: str) -> bool:
    idx = 0
    while True:
        open_at = line.find("<!--", idx)
        if open_at == -1:
            return False
        close_at = line.find("-->", open_at + 4)
        if close_at == -1:
            return True
        idx = close_at + 3


def _copyable_protected_end(text: str, heading_end: int) -> int:
    length = len(text)
    cursor = heading_end
    if cursor < length and text[cursor] == "\r":
        cursor += 1
    if cursor < length and text[cursor] == "\n":
        cursor += 1
    last_quote_end: Optional[int] = None
    while cursor < length:
        nl = text.find("\n", cursor)
        line_end = length if nl == -1 else nl + 1
        raw_line = text[cursor:line_end].rstrip("\r\n")
        if _COPYABLE_END_RE.match(raw_line):
            break
        if raw_line.lstrip(" \t\u3000").startswith(">"):
            last_quote_end = line_end
        elif _line_opens_multiline_comment(raw_line):
            break
        cursor = line_end
    return last_quote_end if last_quote_end is not None else heading_end


def _scan_html_comments(
    text: str, *, preserve_copyable: bool = False
) -> tuple[str, bool]:
    """Strip HTML comments outside protected Markdown spans while keeping line numbers.

    Returns ``(stripped_text, has_unclosed_comment)``. Single-line backtick code
    spans, fenced code blocks, and (when ``preserve_copyable`` is True) copyable
    prompt blocks protect literal ``<!--`` from starting a comment.
    """
    text = _normalize_text(text)
    if "<!--" not in text:
        return text, False
    out: list[str] = []
    pos = 0
    length = len(text)
    unclosed = False
    while pos < length:
        comment_idx = text.find("<!--", pos)
        if comment_idx == -1:
            out.append(text[pos:])
            break
        candidates: list[tuple[int, str, object]] = []
        fence = _FENCE_OPEN_RE.search(text, pos)
        while (
            fence is not None
            and fence.start() <= comment_idx
            and fence.group(1)[0] == "`"
            and "`" in fence.group(2)
        ):
            fence = _FENCE_OPEN_RE.search(text, fence.end())
        if fence is not None and fence.start() <= comment_idx:
            candidates.append((fence.start(), "fence", fence))
        if preserve_copyable:
            copy_block = _COPYABLE_BLOCK_RE.search(text, pos)
            if copy_block is not None and copy_block.start() <= comment_idx:
                candidates.append((copy_block.start(), "copy", copy_block))
        tick = _INLINE_TICK_RE.search(text, pos)
        if tick is not None and tick.start() <= comment_idx:
            candidates.append((tick.start(), "tick", tick))
        if candidates:
            # At identical start offsets, block fences beat inline backtick runs.
            priority = {"fence": 0, "copy": 1, "tick": 2}
            candidates.sort(key=lambda item: (item[0], priority[item[1]]))
            kind = candidates[0][1]
            token = candidates[0][2]
            if kind == "fence":
                assert isinstance(token, re.Match)
                marker = token.group(1)
                after_open = text.find("\n", token.end())
                if after_open == -1:
                    protected_end = length
                else:
                    close_re = re.compile(
                        rf"^[ \t]{{0,3}}{re.escape(marker[0])}{{{len(marker)},}}[ \t]*\r?$",
                        re.MULTILINE,
                    )
                    close = close_re.search(text, after_open + 1)
                    protected_end = length if close is None else close.end()
                out.append(text[pos:protected_end])
                pos = protected_end
                continue
            if kind == "copy":
                assert isinstance(token, re.Match)
                protected_end = _copyable_protected_end(text, token.end())
                out.append(text[pos:protected_end])
                pos = protected_end
                continue
            assert isinstance(token, re.Match)
            run_len = len(token.group(0))
            line_end = text.find("\n", token.end())
            if line_end == -1:
                line_end = length
            close_tick_re = re.compile(rf"(?<!`){'`' * run_len}(?!`)")
            close_tick = close_tick_re.search(text, token.end(), line_end)
            if close_tick is not None:
                out.append(text[pos : close_tick.end()])
                pos = close_tick.end()
            else:
                out.append(text[pos : token.end()])
                pos = token.end()
            continue
        out.append(text[pos:comment_idx])
        close_comment = text.find("-->", comment_idx + 4)
        if close_comment == -1:
            out.append("\n" * text[comment_idx:].count("\n"))
            unclosed = True
            pos = length
            break
        comment_end = close_comment + 3
        out.append("\n" * text[comment_idx:comment_end].count("\n"))
        pos = comment_end
    return "".join(out), unclosed


def _strip_html_comments(text: str, *, preserve_copyable: bool = False) -> str:
    """Strip HTML comments outside Markdown fences while keeping line numbers."""
    stripped, _ = _scan_html_comments(text, preserve_copyable=preserve_copyable)
    return stripped


AUDIO_SUFFIXES = ("wav", "mp3", "m4a", "aac", "flac", "opus")
AUDIO_REF_RE = re.compile(
    r"(" + REF_SLOT_ID_PATTERN + r")（Thứ tự：([1-9]\d*)）· "
    r"([^；\n]+?\.(?i:" + "|".join(AUDIO_SUFFIXES) + r"))《([^》\n]+)》"
    r"（Vai trò：([^；）\n]+)；Vai diễn：([^；）\n]+)；Chi phối：([^；）]+)；Không được chi phối：([^）]+)）"
)
AUDIO_PURPOSE = "Âm sắc"
AUDIO_SYNTAX = (
    "REF-<Khe cắm>（Thứ tự: <n>）· <hiệu ứng>«<Tên>»"
    "（Vai trò：Âm sắc；Vai diễn：<Tên nhân vật>；Chi phối：<Phạm vi>；Không được chi phối：<Phạm vi>）"
)
# An audio file or Vai trò：Âm sắc in a picture field is a voice binding written in
# the wrong place; the generic "broken REF syntax" would not say where it goes.
AUDIO_IN_IMAGE_FIELD_RE = re.compile(
    r"\.(?:" + "|".join(AUDIO_SUFFIXES) + r")《|Vai trò：Âm sắc", re.IGNORECASE
)
# Where 《Thiết kế hình ảnh.md》 records a character's accepted voice reference: one
# line under that Nhân vật entry, path first.
VOICE_RECORD_RE = re.compile(
    rf"^[ \t\u3000]*[-*+][ \t\u3000]*{_emph_field_head('Giọng tham chiếu')}[ \t\u3000]*(.*)$",
    re.MULTILINE,
)
# Same filename rule as the binding's locator (`[^；\n]+?`), so any path a
# Âm thanh tham chiếu slot may name can also be the recorded one -- spaces included.
VOICE_RECORD_PATH_RE = re.compile(
    r"([^（；\n]+?\.(?:" + "|".join(AUDIO_SUFFIXES) + r"))(?=（|$)", re.IGNORECASE
)
# The screenplay's dialogue grammar, mirrored from the write skill's
# screenplay_index.py (DIALOGUE_RE, and TAG_RE + VOICE_TAG_BODY_RE for [VO] and
# [OS]). Each is matched against a whole paragraph, so a line that wraps onto
# the next physical line is still one line of dialogue.
_NOT_CLOCK_PREFIX = r"(?!\d{1,2}[:：]\d{2}(?:\D|$))"
_MAX_SPEAKER_LENGTH = 40
_SPEAKER_TOKEN = r"[^\s：:（）()\[\]#，。！？；,!?;—]+"
_SPEAKER_LABEL = (
    rf"(?=.{{1,{_MAX_SPEAKER_LENGTH}}}(?:[ \t\u3000]*[（(]|：|:))"
    rf"{_SPEAKER_TOKEN}(?: {_SPEAKER_TOKEN})*"
)
_OPTIONAL_CUE = r"(?:[ \t\u3000]*(?:（[^（）\r\n]+）|\([^()\r\n]+\)))?"
SCREENPLAY_DIALOGUE_RE = re.compile(
    rf"^{_NOT_CLOCK_PREFIX}(?P<speaker>{_SPEAKER_LABEL}){_OPTIONAL_CUE}[：:][ \t\u3000]*(?P<text>\S[\s\S]*)$"
)
SCREENPLAY_VOICE_TAG_RE = re.compile(
    rf"^\[(?:VO|OS)\][ \t\u3000]*{_NOT_CLOCK_PREFIX}(?P<speaker>{_SPEAKER_LABEL}){_OPTIONAL_CUE}[：:][ \t\u3000]*(?P<text>\S[\s\S]*)$"
)
# A later line of a paragraph that starts another block (the index's
# ASCII_DIALOGUE_RE, ANY_TAG_RE and MALFORMED_TAG_RE): the paragraph is missing
# a separator and the index emits no dialogue for it.
SCREENPLAY_BLOCK_START_RE = re.compile(
    rf"^{_NOT_CLOCK_PREFIX}{_SPEAKER_LABEL}{_OPTIONAL_CUE}:\s*\S"
    r"|^\[[^\]\r\n]+\]"
    r"|^\[(?:VO|OS|SFX|Chữ trên hình|Tính liên tục|Chuyển cảnh)(?:\s|：|:)"
)
CAST_LINE_RE = re.compile(
    r"^[ \t\u3000]*(?:[-*+][ \t\u3000]+)?(?:"
    r"Nhân vật[ \t\u3000]*[：:]"
    r"|\*\*\*Nhân vật(?:[ \t\u3000]*\*\*\*[ \t\u3000]*[：:]|[ \t\u3000]*[：:][ \t\u3000]*\*\*\*)"
    r"|___Nhân vật(?:[ \t\u3000]*___[ \t\u3000]*[：:]|[ \t\u3000]*[：:][ \t\u3000]*___)"
    r"|\*\*Nhân vật(?:[ \t\u3000]*\*\*[ \t\u3000]*[：:]|[ \t\u3000]*[：:][ \t\u3000]*\*\*)"
    r"|__Nhân vật(?:[ \t\u3000]*__[ \t\u3000]*[：:]|[ \t\u3000]*[：:][ \t\u3000]*__)"
    r"|\*Nhân vật(?:[ \t\u3000]*\*[ \t\u3000]*[：:]|[ \t\u3000]*[：:][ \t\u3000]*\*)"
    r"|_Nhân vật(?:[ \t\u3000]*_[ \t\u3000]*[：:]|[ \t\u3000]*[：:][ \t\u3000]*_)"
    r").*$"
)
# `EP001-SC001` is the documented shape, but a project that scopes ids by season
# writes `S01-EP001-SC001`. Both are one stable scene id, so the pattern takes
# any hyphenated prefix rather than exactly one segment.
SLOT_HEAD_RE = re.compile(
    r"(?:REF|PLAN)-[A-Za-z0-9][A-Za-z0-9-]*（Thứ tự：", re.IGNORECASE
)
SCENE_ID_PATTERN = r"(?:[A-Za-z0-9]+-)+SC[0-9]+"
SCENE_HEADING_RE = re.compile(
    r"^##[ \t\u3000]+(" + SCENE_ID_PATTERN + r")\b", re.MULTILINE
)
FULL_SCENE_HEADING_RE = re.compile(
    r"^##[ \t\u3000]+(?P<scene>(?:[A-Za-z0-9]+-)*?EP(?:[0-9]{3}|[1-9][0-9]{3,})-SC(?:[0-9]{3}|[1-9][0-9]{3,}))"
    r"(?:[ \t\u3000]+|[ \t\u3000]*·[ \t\u3000]*)(?P<space>Nội/Ngoại|Nội|Ngoại)"
    r"[ \t\u3000]*·[ \t\u3000]*(?P<location>[^·\r\n]+?)"
    r"[ \t\u3000]*·[ \t\u3000]*(?P<time>[^·\r\n]+?)[ \t\u3000]*\r?$",
    re.MULTILINE,
)
SCENE_LINE_CANDIDATE_RE = re.compile(
    r"^##(?![#])[^\r\n]*$", re.MULTILINE
)
BLOCKING_LINE_RE = re.compile(
    r"^#{2,4}[ \t\u3000]*Bố trí cảnh(?![ \t\u3000]*$)[^\r\n]*$", re.MULTILINE
)
BLOCKING_HEADING_RE = re.compile(
    r"^##[ \t\u3000]+Bố trí cảnh[ \t\u3000]*·[ \t\u3000]*("
    + SCENE_ID_PATTERN
    + r")[ \t\u3000]*·[ \t\u3000]*([^\r\n]+?)[ \t\u3000]*\r?$",
    re.MULTILINE,
)
SCENE_ID_RE = re.compile(SCENE_ID_PATTERN)
# A quoted span of the source line, 「…」, 『…』, “…” or "...".
QUOTE_RE = re.compile(r"「[^」]*」|『[^』]*』|“[^”]*”|\"[^\"]*\"")
# A scene the storyboard decided not to film. SHT-01 has always allowed the
# omission and always required a reason; without a place to write it the
# omission and an oversight look identical in the finished document.
UNFILMED_LINE_RE = re.compile(
    rf"^[ \t\u3000]*[-*+][ \t\u3000]*{_emph_field_head('Cảnh không quay')}[ \t\u3000]*(.*)$",
    re.MULTILINE,
)
UNFILMED_ENTRY_RE = re.compile(
    r"(" + SCENE_ID_PATTERN + r")（Lý do：([^）\n]+)）"
)
EXPLICIT_TEXT_TO_VIDEO = "Không（Văn bản thành video）"
PENDING_REFERENCE_SUFFIX_RE = re.compile(r"；Ảnh tham chiếu cần bổ sung：[^；。\n]+。?$")
VISUAL_CATEGORIES = ("Nhân vật", "Tạo hình", "Bối cảnh", "Đạo cụ")
# A malformed entry always tries to name something; a heading that is only the
# category word is a section divider ("## Nhân vật"), and rejecting it left the
# document with no way to group entries at all.
VISUAL_SETTING_LINE_RE = re.compile(
    r"^#{2,4}[ \t　]*(?:"
    + "|".join(VISUAL_CATEGORIES)
    + r")(?![ \t　]*$)[^\n]*$",
    re.MULTILINE,
)
VISUAL_SETTING_HEADING_RE = re.compile(
    r"^##[ \t\u3000]+(" + "|".join(VISUAL_CATEGORIES) + r") · (.+?)[ \t\u3000]*\r?$",
    re.MULTILINE,
)
# Any other `## <word> · <name>` heading, so an Thiết kế xuất hiện entry that fails to
# resolve can say "the entry is there, the section word is not one of the four"
# instead of blaming the storyboard for a `Thiết kế hình ảnh.md` problem.
OTHER_SETTING_HEADING_RE = re.compile(
    r"^##[ \t\u3000]+([^\r\n·]+?) · (.+?)[ \t\u3000]*\r?$", re.MULTILINE
)
# Tên dùng trong prompt is the one field the coverage check depends on, so — like a
# continuity lock — anything that looks like it has to parse rather than
# silently drop out.
# Anchored at the start of the line so a sentence that merely mentions the
# field is prose, not a malformed declaration.
SCREEN_NAME_LINE_RE = re.compile(
    r"^[ \t\u3000]*(?:[-+][ \t\u3000]*|\*[ \t\u3000]+)?[*_]*Tên dùng trong prompt[*_]*[ \t\u3000]*[：:][^\r\n]*$",
    re.MULTILINE,
)
SCREEN_NAME_RE = re.compile(
    rf"^[ \t\u3000]*[-*+][ \t\u3000]*{_emph_field_head('Tên dùng trong prompt')}[ \t\u3000]*(.+)$",
    re.MULTILINE,
)
ROLE_VOICE_LINE_RE = re.compile(
    r"^[ \t\u3000]*(?:[-+][ \t\u3000]*|\*[ \t\u3000]+)?[*_]*Chất giọng nhân vật[*_]*[ \t\u3000]*[：:][^\r\n]*$",
    re.MULTILINE,
)
ROLE_VOICE_RE = re.compile(
    rf"^[ \t\u3000]*[-*+][ \t\u3000]*{_emph_field_head('Chất giọng nhân vật')}[ \t\u3000]*(.+)$",
    re.MULTILINE,
)
VISUAL_BASIS_PREFIX = "《Thiết kế hình ảnh.md》·"
VISUAL_BASIS_ENTRY_RE = re.compile(
    r"(" + "|".join(VISUAL_CATEGORIES) + r")「([^」\n]+)」（Chi phối：([^）\n]+)）"
)
# A subject a keyframe names but does not show — an owner's abandoned bag, a
# name on a screen, a homonym of an entry name. SHT-22 excludes these from
# coverage, so the field needs a way to say so instead of forcing the creator
# to declare an absent subject as present.
OFFSCREEN_PREFIX = "；Ngoài hình："
OFFSCREEN_ENTRY_RE = re.compile(
    r"(" + "|".join(VISUAL_CATEGORIES) + r")「([^」\n]+)」"
)
# A declared lock must never become a no-op. Anything that *looks* like a lock
# line -- any list marker, any leading whitespace -- is captured here and then
# has to parse, so a creator who indents the bullet under Đặc điểm ngoại hình gets an error
# instead of silent non-enforcement.
IN_FRAME_SCOPE = "Trong hình"
LOCK_LINE_RE = re.compile(
    r"^[ \t\u3000]*(?:[-+][ \t\u3000]*|\*[ \t\u3000]+|\*(?![ \t\u3000]))[*_]*Khóa liên tục[*_]*[ \t\u3000]*[：:][^\r\n]*$",
    re.MULTILINE,
)
LOCK_RE = re.compile(
    rf"^[ \t\u3000]*[-*+][ \t\u3000]*{_emph_field_head('Khóa liên tục')}[ \t\u3000]*(LOCK-[A-Z0-9-]+)《([^》\n]+)》"
    r"（Cú máy：([^；）\n]+)"
    r"(?:；Mục prompt ảnh：([^；）\n]+))?）"
    r"· Cụm từ cố định：(.+)$"
)


def _sections(document: str, kind: str) -> dict[str, str]:
    """Each `## <kind>-...` entry, running up to the next second-level heading.

    The entry stops at *any* `## ` heading, not only the next entry of its own
    kind: a report or a delivery group written after the last shot would
    otherwise be read as that shot's fields.
    """
    document = _normalize_text(document)
    headings = [match.start() for match in ANY_SECTION_RE.finditer(document)]
    sections: dict[str, str] = {}
    for match in SECTION_RE.finditer(document):
        if not match.group(1).startswith(f"{kind}-"):
            continue
        end = next((start for start in headings if start > match.start()), None)
        sections.setdefault(match.group(1), document[match.start() : end])
    return sections


_PLAIN_KEY_CHARS = r"[^：:（()），,。；;\r\n]+?"
_STAR_KEY_CHARS = r"[^*：:（()），,。；;\r\n]+?"
_UNDER_KEY_CHARS = r"[^_：:（()），,。；;\r\n]+?"
_NOT_EMPH_CLOCK_PREFIX = (
    r"(?!\*{0,3}\d{1,2}[：:]\d{2}(?:\D|$)|_{0,3}\d{1,2}[：:]\d{2}(?:\D|$))"
)
FIELD_LINE_RE = re.compile(
    rf"^[ \t\u3000]*[-*+][ \t\u3000]+"
    rf"((?:"
    rf"\*\*\*{_NOT_CLOCK_PREFIX}{_STAR_KEY_CHARS}[ \t\u3000]*[：:][ \t\u3000]*\*\*\*"
    rf"|___{_NOT_CLOCK_PREFIX}{_UNDER_KEY_CHARS}[ \t\u3000]*[：:][ \t\u3000]*___"
    rf"|\*\*{_NOT_CLOCK_PREFIX}{_STAR_KEY_CHARS}[ \t\u3000]*[：:][ \t\u3000]*\*\*"
    rf"|__{_NOT_CLOCK_PREFIX}{_UNDER_KEY_CHARS}[ \t\u3000]*[：:][ \t\u3000]*__"
    rf"|\*{_NOT_CLOCK_PREFIX}{_STAR_KEY_CHARS}[ \t\u3000]*[：:][ \t\u3000]*\*"
    rf"|_{_NOT_CLOCK_PREFIX}{_UNDER_KEY_CHARS}[ \t\u3000]*[：:][ \t\u3000]*_"
    rf"|{_NOT_EMPH_CLOCK_PREFIX}{_PLAIN_KEY_CHARS}[ \t\u3000]*[：:]"
    rf"))[ \t\u3000]*(.+)$",
    re.MULTILINE,
)


def _fields(section: str, *, owner: str, errors: list[str]) -> dict[str, str]:
    section = _normalize_text(section)
    pairs = FIELD_LINE_RE.findall(section)
    fields: dict[str, str] = {}
    for key, value in pairs:
        # `- **Tham chiếu**：…` is ordinary Markdown and reads as the same field to a
        # human. Taking the emphasis literally turned it into a different key,
        # so the author got "缺少Tham chiếu字段" while looking straight at Tham chiếu.
        key = _strip_key_emphasis(key)
        if key in fields:
            errors.append(f"{owner}: trường bị lặp: {key}")
        fields[key] = value
    return fields


def _plain(value: str) -> str:
    return value.strip().rstrip("。")


def _contains_ref_token(value: str) -> bool:
    return "ref-" in value.casefold()


def _contains_plan_token(value: str) -> bool:
    return "plan-" in value.casefold()


def _contains_slot_token(value: str) -> bool:
    return _contains_ref_token(value) or _contains_plan_token(value)


def _is_none(value: str) -> bool:
    # `[^）]+` would stop at the first closing bracket, so a gap list that names
    # an entry in brackets -- 「许棠Nhân vật图（IMG-...）」 -- fell through to the REF
    # syntax error, whose obvious repair is deleting the gap record. That is the
    # silent downgrade this contract exists to prevent, so the note takes any
    # content as long as it is bracketed.
    return not _contains_slot_token(value) and bool(
        re.fullmatch(r"Không(?:（.+）)?", _plain(value), re.DOTALL)
    )


def _is_explicit_text_to_video(value: str) -> bool:
    return _plain(value) in {"Không", EXPLICIT_TEXT_TO_VIDEO}


def _has_pending_references(value: str) -> bool:
    plain = _plain(value)
    return plain.startswith("Không（Ảnh tham chiếu cần bổ sung") or bool(
        re.search(r"[；;]\s*Ảnh tham chiếu cần bổ sung[：:][^；;。\n]+。?$", value.strip())
    )


def _is_no_external_reference(value: str) -> bool:
    stripped = value.strip()
    return (
        not _contains_slot_token(stripped)
        and not _has_pending_references(stripped)
        and "Ảnh tham chiếu cần bổ sung" not in stripped
        and bool(
            re.fullmatch(
                r"(?:Không có tham chiếu ngoài|Không)(?:（[^）\n]+）|\([^)\n]+\))?(?:[；;][^\n]*)?。?",
                stripped,
            )
        )
    )


def _copyable_prompt(
    section: str, heading: str = "Prompt có thể sao chép"
) -> Optional[str]:
    section = _normalize_text(section)
    markers = list(
        re.finditer(rf"^###[ \t\u3000]+{heading}[ \t\u3000]*\r?$", section, re.MULTILINE)
    )
    if len(markers) != 1:
        return None
    body = section[markers[0].end() :]
    following = _COPYABLE_END_RE.search(body)
    if following is not None:
        body = body[: following.start()]
    lines = [line for line in body.splitlines() if line.strip()]
    if not lines or any(not line.startswith(">") for line in lines):
        return None
    prompt = "\n".join(line[1:].lstrip() for line in lines).strip()
    return prompt or None


def _copyable_prompt_cause(
    section: str, heading: str = "Prompt có thể sao chép"
) -> str:
    """Why `_copyable_prompt` returned None, as a suffix for the error.

    "缺少唯一且非空的Prompt có thể sao chép" is true of four different documents and tells
    the author nothing about which one they wrote. The expensive case is a
    single stray line -- a separator, an HTML comment, a note -- inside an
    otherwise complete block: the prompt is visibly right there, so the message
    reads as a checker bug and the real line goes unlooked at.
    """

    section = _normalize_text(section)
    # Name the heading the author actually has to write, not this one's default:
    # the keyframe caller passes a different one, and pointing at the wrong
    # heading is worse than saying nothing.
    label = "### " + re.sub(r"\(\?:([^)]*)\)\?", "", heading).replace("\\", "")
    markers = list(
        re.finditer(rf"^###[ \t\u3000]+{heading}[ \t\u3000]*\r?$", section, re.MULTILINE)
    )
    if not markers:
        return f": Không tìm thấy tiêu đề `{label}`"
    if len(markers) > 1:
        return f": Tiêu đề `{label}` xuất hiện {len(markers)} lần; chỉ giữ một"
    body = section[markers[0].end() :]
    following = _COPYABLE_END_RE.search(body)
    if following is not None:
        body = body[: following.start()]
    lines = [line for line in body.splitlines() if line.strip()]
    if not lines:
        return f": Mục `{label}` chưa có nội dung"
    intruders = [line for line in lines if not line.startswith(">")]
    if intruders:
        return (
            ": Dòng sau không bắt đầu bằng `>`. "
            f"Hãy bỏ dòng này hoặc chuyển ra ngoài mục prompt: {_excerpt(intruders[0])}"
        )
    return ": Khối trích dẫn chỉ chứa khoảng trắng"


def _portable_path(value: str) -> bool:
    if not value or "\\" in value or re.match(r"^[A-Za-z]:", value):
        return False
    parts = value.split("/")
    return not PurePosixPath(value).is_absolute() and not any(
        part in {"", ".", ".."} for part in parts
    )


def _inside(path: Path, root: Path) -> bool:
    resolved = path.resolve()
    resolved_root = root.resolve()
    return resolved == resolved_root or resolved_root in resolved.parents


class EntryIndex(NamedTuple):
    """The document entries a `PLAN-...` locator is allowed to name."""

    # None when that document is not part of a partial check: its locators
    # cannot be resolved, so they are not reported as missing either.
    images: Optional[dict[str, str]]
    shots: Optional[frozenset[str]]


def _slot_matches(value: str) -> list[tuple[int, int, str, tuple[Any, ...]]]:
    """Every `REF-...` and `PLAN-...` slot in `value`, in written order.

    The two patterns cannot match the same span: a REF locator has to be an
    image path and a PLAN locator has to be an `IMG-`/`SHOT-` id.
    """
    found: list[tuple[int, int, str, tuple[Any, ...]]] = []
    for kind, pattern in (("REF", REF_RE), ("PLAN", PLAN_RE)):
        for match in pattern.finditer(value):
            found.append((match.start(), match.end(), kind, match.groups()))
    found.sort(key=lambda item: item[0])
    return found


def _references(
    value: str,
    owner: str,
    project_root: Optional[Path],
    errors: list[str],
    entries: Optional[EntryIndex] = None,
) -> frozenset[str]:
    """Validate one Ảnh tham chiếu đầu vào/Tham chiếu declaration; return the slot kinds it uses."""
    if _is_none(value):
        return frozenset()
    if AUDIO_IN_IMAGE_FIELD_RE.search(value):
        errors.append(
            f"{owner}: Trường Ảnh tham chiếu đầu vào chỉ nhận ảnh. Ghi giọng nhân vật trong trường Âm thanh tham chiếu của mục MOTION ở Prompt video.md."
        )
        return frozenset()
    reference_value = PENDING_REFERENCE_SUFFIX_RE.sub("", value.strip())
    matches = _slot_matches(reference_value)
    cursor = 0
    separators_are_valid = True
    for index, (start, end, _kind, _groups) in enumerate(matches):
        if reference_value[cursor:start] != ("" if index == 0 else "；"):
            separators_are_valid = False
        cursor = end
    trailing = reference_value[cursor:]
    # Counted as slot heads on the same text the slots were matched in. A bare
    # token count would read the `ref-` in a real path like
    # `Đầu vào/Ảnh tham chiếu/ref-许棠.png` as a second slot and reject a correct declaration.
    declared = len(SLOT_HEAD_RE.findall(reference_value))
    kinds = frozenset(item[2] for item in matches)
    if (
        len(matches) != declared
        or not matches
        or not separators_are_valid
        or trailing not in {"", "。"}
    ):
        # A gap list joined with ； reads as a fourth REF slot and would otherwise
        # be reported as broken REF syntax, whose obvious repair is deleting the
        # gap record -- the silent downgrade this contract exists to prevent.
        if "Ảnh tham chiếu cần bổ sung" in value and not _has_pending_references(value):
            errors.append(
                f"{owner}: Ghi phần Ảnh tham chiếu cần bổ sung sau mục REF cuối cùng. "
                "Dùng dấu phẩy để tách các ảnh còn thiếu."
            )
        elif MALFORMED_SLOT_ID_RE.search(reference_value):
            errors.append(
                f"{owner}: Mã tham chiếu chỉ nhận chữ hoa, số và dấu gạch nối, tối đa 80 ký tự sau tiền tố "
                "（REF-[A-Z0-9][A-Z0-9-]{0,79}）"
            )
        elif _contains_plan_token(value) and not _contains_ref_token(value):
            errors.append(f"{owner}: Ảnh tham chiếu đầu vào phải khai báo đầy đủ PLAN theo đúng cú pháp")
        else:
            errors.append(f"{owner}: Ảnh tham chiếu đầu vào phải khai báo đầy đủ REF theo đúng cú pháp")
        return kinds
    groups = [item[3] for item in matches]
    slot_kinds = [item[2] for item in matches]
    slots = [group[0] for group in groups]
    orders = [int(group[1]) for group in groups]
    locators = [group[2] for group in groups]
    purposes = [(group[4] or "").strip() for group in groups]
    # A declaration made only of PLAN slots is not a REF declaration, so its
    # diagnostics must not send the creator looking for a REF line.
    noun = "PLAN" if kinds == frozenset({"PLAN"}) else "REF"
    if len(slots) != len(set(slots)):
        errors.append(f"{owner}: {noun} có mã vị trí bị trùng")
    if len(orders) != len(set(orders)) or sorted(orders) != list(
        range(1, len(orders) + 1)
    ):
        errors.append(f"{owner}: {noun} phải được đánh số liên tiếp từ 1, không trùng số")
    # One picture occupies one slot, except when a loop shot binds the exact
    # same frame as both Khung hình đầu and Khung hình cuối.
    for locator in sorted(set(locators)):
        indices = [i for i, item in enumerate(locators) if item == locator]
        if len(indices) <= 1:
            continue
        if len(indices) == 2 and {purposes[i] for i in indices} == {"Khung hình đầu", "Khung hình cuối"}:
            continue
        item_noun = "PLAN" if all(slot_kinds[i] == "PLAN" for i in indices) else "REF"
        errors.append(
            f"{owner}: {item_noun} chỉ được khai báo một lần cho mỗi ảnh: {locator};"
            " Giữ vai trò chính và ghi công dụng thứ hai vào mục Chi phối."
        )
    for slot, purpose in zip(slots, purposes):
        if not purpose:
            errors.append(
                f"{owner}: {noun} thiếu Vai trò: {slot}; chọn một trong các vai trò sau: "
                f"{'、'.join(REF_PURPOSES)}"
            )
        elif purpose not in REF_PURPOSES:
            errors.append(
                f"{owner}: {noun} có Vai trò ngoài danh sách cho phép: {slot}（{purpose}）;"
                f"Chỉ có thể là {'、'.join(REF_PURPOSES)}"
            )
    for role in ("Khung hình đầu", "Khung hình cuối"):
        if purposes.count(role) > 1:
            errors.append(f"{owner}: Mỗi mục chỉ có thể có một ảnh tham chiếu cho {role}")
    if "Khung hình cuối" in purposes and "Khung hình đầu" not in purposes:
        errors.append(f"{owner}: Khi dùng ảnh Khung hình cuối, hãy khai báo cả ảnh Khung hình đầu")
    for index, (kind, group) in enumerate(zip(slot_kinds, groups)):
        slot, raw_locator, label = group[0], group[2], group[3]
        may_control, must_not_control = group[5], group[6]
        if kind == "REF":
            _check_project_file(raw_locator, owner, project_root, errors)
        else:
            _plan_locator(
                raw_locator, label, owner, slot, purposes[index], entries, errors
            )
        if not label.strip():
            errors.append(f"{owner}: {kind} thiếu tên: {slot}")
        if not may_control.strip() or not must_not_control.strip():
            errors.append(f"{owner}: {kind} Cần phải tuyên bố đồng thời cả việc kiểm soát và không kiểm soát: {slot}")
        allowed = {item.strip() for item in re.split(r"[、,，]", may_control)}
        prohibited = {item.strip() for item in re.split(r"[、,，]", must_not_control)}
        if "" in allowed or "" in prohibited or allowed & prohibited:
            errors.append(f"{owner}: {kind} Phạm vi được phép chi phối chồng lấn phạm vi loại trừ: {slot}")
    return kinds


def _check_project_file(
    locator: str, owner: str, project_root: Optional[Path], errors: list[str]
) -> None:
    """A REF locator names a readable file inside the project, or it is a defect.

    Without a project root (a reader that only has the documents' text) the
    path's shape is still checked; whether the file exists is not.
    """
    if not _portable_path(locator):
        errors.append(f"{owner}: REF Đường dẫn không phải là đường dẫn tương đối so với thư mục dự án: {locator}")
        return
    if project_root is None:
        return
    reference_path = project_root / locator
    if not _inside(reference_path, project_root):
        errors.append(f"{owner}: REF đường dẫn vượt ra ngoài thư mục gốc dự án: {locator}")
    elif not reference_path.is_file():
        errors.append(f"{owner}: REF tệp không tồn tại: {locator}")


def _valid_scene_heading_id(line: str) -> Optional[str]:
    match = FULL_SCENE_HEADING_RE.fullmatch(line)
    if match is None:
        return None
    if not match.group("location").strip() or not match.group("time").strip():
        return None
    return match.group("scene")


def _screenplay_dialogue(screenplay: str) -> set[str]:
    """Every speaking character in Kịch bản.md, read the way screenplay_index.py reads it.

    Mirrors `_parse_screenplay` block by block: closed comments are stripped with
    line preservation, and an unclosed comment ends the parse; a heading sets or
    clears the scene (scene ids use FULL_SCENE_HEADING_RE); a paragraph runs
    until a blank line, a heading or a comment and counts only inside a scene; a
    later line that starts another block means a missing separator, so the
    paragraph is not dialogue.
    """
    screenplay = _strip_html_comments(screenplay)
    speakers: set[str] = set()
    scene: Optional[str] = None
    seen_first_scene = False
    at_scene_head = False
    lines = screenplay.splitlines()
    index = 0
    while index < len(lines):
        raw_line = lines[index]
        stripped = raw_line.strip()
        if not stripped:
            index += 1
            continue
        if stripped.startswith("<!--"):
            end = index
            while end < len(lines) and "-->" not in lines[end]:
                end += 1
            if end >= len(lines):
                break
            index = end + 1
            continue
        if stripped.startswith("#"):
            if re.match(r"^##(?![#])", stripped):
                seen_first_scene = True
                scene = _valid_scene_heading_id(stripped)
                at_scene_head = scene is not None
            else:
                if seen_first_scene:
                    scene = None
                    at_scene_head = False
            index += 1
            continue
        if (not seen_first_scene or at_scene_head) and CAST_LINE_RE.match(raw_line):
            index += 1
            continue
        was_before_first_scene = not seen_first_scene
        at_scene_head = False
        end = index
        while end + 1 < len(lines):
            next_raw = lines[end + 1]
            following = next_raw.strip()
            if not following or following.startswith(("#", "<!--")):
                break
            if was_before_first_scene and CAST_LINE_RE.match(next_raw):
                break
            end += 1
        paragraph = [line.strip() for line in lines[index : end + 1]]
        index = end + 1
        if scene is None or any(
            SCREENPLAY_DIALOGUE_RE.fullmatch(line) or SCREENPLAY_BLOCK_START_RE.match(line)
            for line in paragraph[1:]
        ):
            continue
        text = "\n".join(paragraph)
        match = SCREENPLAY_VOICE_TAG_RE.fullmatch(text) or SCREENPLAY_DIALOGUE_RE.fullmatch(
            text
        )
        if match is not None and match.group("text").strip():
            speakers.add(match.group("speaker"))
    return speakers


def _voice_records(visual: str, errors: list[str]) -> dict[str, str]:
    """Each Nhân vật entry's `- Giọng tham chiếu：` value, keyed by the entry name."""
    visual = _normalize_text(visual)
    headings = list(re.finditer(r"^##[ \t\u3000]+[^\n]*$", visual, re.MULTILINE))
    records: dict[str, str] = {}
    for index, heading in enumerate(headings):
        entry = VISUAL_SETTING_HEADING_RE.match(heading.group(0))
        if entry is None or entry.group(1) != "Nhân vật":
            continue
        end = headings[index + 1].start() if index + 1 < len(headings) else None
        declared = VOICE_RECORD_RE.findall(visual[heading.end() : end])
        if len(declared) > 1:
            errors.append(f"Thiết kế hình ảnh.md: Nhân vật {entry.group(2).strip()} có nhiều mục Giọng tham chiếu. Chỉ giữ một mục đã duyệt.")
        elif declared:
            records[entry.group(2).strip()] = _plain(declared[0])
    return records


def _role_voices(visual: str, errors: list[str]) -> dict[str, str]:
    """Each Nhân vật entry's `- Chất giọng nhân vật：` value, keyed by the entry name."""
    visual = _normalize_text(visual)
    for line in ROLE_VOICE_LINE_RE.findall(visual):
        match = ROLE_VOICE_RE.match(line)
        if match is None or not _plain(match.group(1)):
            errors.append(
                "Thiết kế hình ảnh.md: Giọng của nhân vật phải được ghi là `- Chất giọng nhân vật: <Giải thích giọng>`:" + _excerpt(line)
            )
    headings = list(re.finditer(r"^##[ \t\u3000]+[^\n]*$", visual, re.MULTILINE))
    voices: dict[str, str] = {}
    for index, heading in enumerate(headings):
        entry = VISUAL_SETTING_HEADING_RE.match(heading.group(0))
        if entry is None or entry.group(1) != "Nhân vật":
            continue
        end = headings[index + 1].start() if index + 1 < len(headings) else None
        declared = ROLE_VOICE_RE.findall(visual[heading.end() : end])
        if len(declared) > 1:
            errors.append(f"Thiết kế hình ảnh.md: Nhân vật“{entry.group(2).strip()}”Giọng của nhân vật bị trùng lặp, Chỉ có thể ghi một mục")
        elif declared:
            value = _plain(declared[0])
            if value:
                voices[entry.group(2).strip()] = value
    return voices


def _check_role_voices(
    visual_entries: list[VisualEntry],
    role_voices: dict[str, str],
    voices: "VoiceContext",
    errors: list[str],
) -> None:
    """When voice direction is declared, require it only on speaking characters."""
    if not (voices.has_visual and voices.has_screenplay) or not role_voices:
        return
    speaking = voices.dialogue
    for entry in visual_entries:
        if entry.category != "Nhân vật" or entry.name not in speaking:
            continue
        declared = role_voices.get(entry.name, "")
        if not declared or _is_none(declared):
            errors.append(
                f"Thiết kế hình ảnh.md: Nhân vật“{entry.name}”tại «Kịch bản.md»Bên trong có đoạn thoại, thiếu Chất giọng nhân vật"
            )


class VoiceContext(NamedTuple):
    """What a MOTION's Âm thanh tham chiếu line is checked against."""

    characters: frozenset[str]
    records: dict[str, str]
    dialogue: set[str]
    # False when that document is not part of a partial check: the checks
    # that read it are skipped instead of reporting every name as unknown.
    has_visual: bool = True
    has_screenplay: bool = True


def _audio_references(
    value: str,
    owner: str,
    project_root: Optional[Path],
    errors: list[str],
    *,
    image_slots: list[str],
    voices: VoiceContext,
) -> None:
    """Validate one MOTION's Âm thanh tham chiếu line against the character it names."""
    if _is_none(value):
        return
    plain = value.strip()
    matches = list(AUDIO_REF_RE.finditer(plain))
    cursor = 0
    for index, match in enumerate(matches):
        if plain[cursor : match.start()] != ("" if index == 0 else "；"):
            matches = []
            break
        cursor = match.end()
    if not matches or plain[cursor:] not in {"", "。"}:
        if MALFORMED_SLOT_ID_RE.search(plain):
            errors.append(
                f"{owner}: Vị trí tham khảo âm thanh ID Phải sử dụng chữ hoa、Số và dấu gạch ngang, không quá 80 ký tự"
                "（REF-[A-Z0-9][A-Z0-9-]{0,79}）"
            )
        else:
            errors.append(f"{owner}: Phải ghi rõ nội dung âm thanh tham khảo {AUDIO_SYNTAX}, ngăn các mục bằng; nối")
        return
    slots = [match.group(1) for match in matches]
    orders = sorted(int(match.group(2)) for match in matches)
    if len(set(slots)) != len(slots) or set(slots) & set(image_slots):
        errors.append(f"{owner}: Vị trí tham khảo âm thanh bị trùng lặp, Hoặc trùng với vị trí tham khảo hình ảnh")
    if orders != list(range(1, len(orders) + 1)):
        errors.append(f"{owner}: Đánh số tham chiếu âm thanh liên tiếp từ 1, tách khỏi số thứ tự của ảnh.")
    speakers = [match.group(6).strip() for match in matches]
    for name in sorted({name for name in speakers if speakers.count(name) > 1}):
        errors.append(f"{owner}: Nhân vật“{name}”Liên kết nhiều tham chiếu âm thanh")
    for match in matches:
        slot, _, locator, label, purpose, _, may, must = match.groups()
        name = match.group(6).strip()
        _check_project_file(locator, owner, project_root, errors)
        if purpose.strip() != AUDIO_PURPOSE:
            errors.append(
                f"{owner}: Tham chiếu {slot} cần vai trò {AUDIO_PURPOSE}, hiện ghi {purpose.strip()}."
            )
        if not label.strip():
            errors.append(f"{owner}: REF thiếu tên: {slot}")
        allowed = {item.strip() for item in re.split(r"[、,，]", may)}
        prohibited = {item.strip() for item in re.split(r"[、,，]", must)}
        if "" in allowed or "" in prohibited or allowed & prohibited:
            errors.append(f"{owner}: REF Phạm vi được phép chi phối chồng lấn phạm vi loại trừ: {slot}")
        if voices.has_visual and name not in voices.characters:
            errors.append(
                f"{owner}: Không tìm thấy nhân vật {name} trong Thiết kế hình ảnh.md."
            )
            continue
        if not voices.has_visual:
            continue
        record = voices.records.get(name)
        recorded = VOICE_RECORD_PATH_RE.match(record.strip()) if record else None
        if record is None:
            errors.append(
                f"{owner}: Chưa khai báo Giọng tham chiếu cho {name} trong Thiết kế hình ảnh.md."
            )
        elif recorded is None:
            errors.append(
                f"{owner}: «Thiết kế hình ảnh.md»Nhân vật“{name}”Đường dẫn âm thanh tham khảo chưa có:"
                f"{_excerpt(record, 24)}"
            )
        elif recorded.group(1) != locator:
            errors.append(
                f"{owner}: Tệp {locator} của {slot} không khớp với giọng đã đăng ký cho {name} trong Thiết kế hình ảnh.md: {recorded.group(1)}."
            )


def _plan_locator(
    locator: str,
    label: str,
    owner: str,
    slot: str,
    purpose: str,
    entries: Optional[EntryIndex],
    errors: list[str],
) -> None:
    """A planned picture still has to name an entry that exists today.

    The picture itself is the creator's to supply, but what it depicts is
    already decided by an `IMG-...` board or a `SHOT-...` frozen keyframe. A
    locator that resolves to neither is a reference nobody can act on.
    """
    if entries is None:
        return
    if locator.startswith("IMG-"):
        if entries.images is None:
            return
        if locator not in entries.images:
            errors.append(f"{owner}: PLAN trỏ đến mục IMG không tồn tại: {locator}")
        elif label != entries.images[locator]:
            errors.append(f"{owner}: Tên trong PLAN không khớp với tiêu đề IMG: {slot}")
    elif locator.startswith("SHOT-"):
        if entries.shots is None:
            return
        if locator not in entries.shots:
            errors.append(f"{owner}: PLAN trỏ đến mục SHOT không tồn tại: {locator}")
    else:
        errors.append(
            f"{owner}: PLAN Định vị chỉ có thể là IMG-... hoặc SHOT-...: {locator}"
        )


def _excerpt(value: str, limit: int = 60) -> str:
    """A short, single-line quote of an offending line for a diagnostic."""
    collapsed = re.sub(r"\s+", " ", value).strip()
    return collapsed if len(collapsed) <= limit else collapsed[: limit - 1] + "…"


def _unique(values: "Iterable[str]") -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        if value not in seen:
            seen.add(value)
            result.append(value)
    return result


class VisualEntry(NamedTuple):
    """One `Thiết kế hình ảnh.md` entry plus its declared screen-name designators."""

    category: str
    name: str
    designators: list[str]
    has_screen_name: bool = False

    @property
    def key(self) -> tuple[str, str]:
        return (self.category, self.name)


def _visual_entries(document: str, errors: list[str]) -> list[VisualEntry]:
    """Parse the Nhân vật/Tạo hình/Bối cảnh/Đạo cụ entries of one `Thiết kế hình ảnh.md`.

    A heading that *looks* like an entry but does not parse would silently drop
    out of the coverage check and then reappear as "Thiết kế xuất hiện names an entry that
    does not exist", so it is rejected here where the cause is visible.
    """
    document = _normalize_text(document)
    for line in VISUAL_SETTING_LINE_RE.findall(document):
        if VISUAL_SETTING_HEADING_RE.match(line) is None:
            errors.append(
                "Thiết kế hình ảnh.md: Tiêu đề phải được viết như thế này `## <Nhân vật|Tạo hình|Bối cảnh|Đạo cụ> · <Tên>`:"
                + _excerpt(line)
            )
    for line in SCREEN_NAME_LINE_RE.findall(document):
        if SCREEN_NAME_RE.match(line) is None:
            errors.append(
                "Thiết kế hình ảnh.md: Tên prompt phải ghi rõ `- Tên dùng trong prompt: <Chính tả trong văn bản>`:"
                + _excerpt(line)
            )
    any_headings = [match.start() for match in ANY_SECTION_RE.finditer(document)]
    headings = list(VISUAL_SETTING_HEADING_RE.finditer(document))
    entries: list[VisualEntry] = []
    seen: set[tuple[str, str]] = set()
    for heading in headings:
        end = next(
            (at for at in any_headings if at > heading.start()),
            len(document),
        )
        category, name = heading.group(1), heading.group(2).strip()
        if not name:
            errors.append(f"Thiết kế hình ảnh.md: {category} Mục thiếu tên")
            continue
        if (category, name) in seen:
            errors.append(f"Thiết kế hình ảnh.md: mục bị trùng: {category}“{name}”")
            continue
        seen.add((category, name))
        section_body = document[heading.end() : end]
        declared = SCREEN_NAME_RE.findall(section_body)
        if not declared:
            # No declaration: the entry's own name is the designator, which is
            # what a prompt body written in the project's own language calls it.
            designators = [name]
        elif all(_is_none(_plain(raw)) for raw in declared):
            # `Tên dùng trong prompt：Không` is the deliberate opt-out for a name too common to
            # match reliably in prose (Đạo cụ「手机」 against 手机店). It removes the
            # derived name too, otherwise the opt-out would do nothing.
            designators = []
        else:
            designators = []
            for raw in declared:
                value = _plain(raw)
                if _is_none(value):
                    continue
                for item in re.split(r"[、,，]", value):
                    item = item.strip()
                    if item and item not in designators:
                        designators.append(item)
        # Only a *declared* designator earns this diagnostic: the creator chose a
        # spelling the matcher cannot honour and deserves to know. A one-character
        # entry name they never declared is simply not name-matched, the same as
        # any entry in a project whose prompt body is written in another language.
        if declared:
            for designator in designators:
                if len(designator.strip()) < 2:
                    errors.append(
                        f"Thiết kế hình ảnh.md: {category}“{name}”Tên hướng dẫn “{designator}”"
                        "Quá ngắn, Không thể nhận dạng đáng tin cậy trong văn bản; hãy ghi ít nhất hai ký tự, Hoặc viết “Tên dùng trong prompt: Không”"
                    )
        entries.append(
            VisualEntry(
                category,
                name,
                designators,
                bool(declared),
            )
        )
    return entries


def _resolve_entry(
    key: tuple[str, str],
    known: set[tuple[str, str]],
    other_headings: dict[str, str],
    owner: str,
    errors: list[str],
) -> None:
    if key in known:
        return
    category, name = key
    section = other_headings.get(name)
    if section is not None:
        errors.append(
            f"{owner}: «Thiết kế hình ảnh.md»Bên trong có “{name}”, Nhưng phân đoạn của nó là “{section}”;"
            "Tiêu đề phải được viết như thế này `## <Nhân vật|Tạo hình|Bối cảnh|Đạo cụ> · <Tên>`"
        )
    else:
        errors.append(
            f"{owner}: Thiết kế xuất hiện tham chiếu tới mục không tồn tại trong Thiết kế hình ảnh.md: {category} “{name}”"
        )


def _visual_basis(
    value: str,
    owner: str,
    entries: list[VisualEntry],
    other_headings: dict[str, str],
    errors: list[str],
) -> None:
    """Validate one shot's Thiết kế xuất hiện and resolve it against `Thiết kế hình ảnh.md`."""
    if _is_none(value):
        return
    plain = _plain(value)
    offscreen_raw = ""
    if OFFSCREEN_PREFIX in plain:
        plain, _, offscreen_raw = plain.partition(OFFSCREEN_PREFIX)
    prefixed = plain.startswith(VISUAL_BASIS_PREFIX)
    body = plain[len(VISUAL_BASIS_PREFIX) :] if prefixed else ""
    matches = list(VISUAL_BASIS_ENTRY_RE.finditer(body)) if prefixed else []
    cursor = 0
    separators_are_valid = True
    for index, match in enumerate(matches):
        # Repeating 《Thiết kế hình ảnh.md》· before each entry says the same thing and
        # reads naturally; rejecting it would cost a round trip over nothing.
        separator = body[cursor : match.start()]
        allowed = (
            {""}
            if index == 0
            else {"；", "；" + VISUAL_BASIS_PREFIX}
        )
        if separator not in allowed:
            separators_are_valid = False
        cursor = match.end()
    if not prefixed or not matches or not separators_are_valid or body[cursor:]:
        errors.append(
            f"{owner}: Thiết kế xuất hiện cần đúng cú pháp: "
            "[Thiết kế hình ảnh.md] · <Nhân vật|Tạo hình|Bối cảnh|Đạo cụ> “<Tên>” (Chi phối: <Phạm vi>). Tách các mục bằng dấu chấm phẩy."
        )
        return
    known = {entry.key for entry in entries}
    declared: set[tuple[str, str]] = set()
    for match in matches:
        key = (match.group(1), match.group(2).strip())
        if key in declared:
            errors.append(f"{owner}: Mục “Thiết kế xuất hiện” trùng lặp: {key[0]}“{key[1]}”")
        declared.add(key)
        _resolve_entry(key, known, other_headings, owner, errors)
        if not match.group(3).strip():
            errors.append(f"{owner}: Mục “Thiết kế xuất hiện” thiếu phạm vi điều khiển: {key[0]}“{key[1]}”")
    if offscreen_raw:
        offscreen_raw = offscreen_raw.replace(VISUAL_BASIS_PREFIX, "")
        remainder = OFFSCREEN_ENTRY_RE.sub("", offscreen_raw).strip("；、 ")
        offscreen_matches = list(OFFSCREEN_ENTRY_RE.finditer(offscreen_raw))
        if not offscreen_matches or remainder:
            errors.append(
                f"{owner}: Danh sách “Phim toàn bộ“ phải ghi rõ `; Ngoài hình: <Nhân vật|Tạo hình|Bối cảnh|Đạo cụ>“<Tên>”`, Sử dụng nhiều; nối"
            )
            return
        for match in offscreen_matches:
            key = (match.group(1), match.group(2).strip())
            if key in declared:
                errors.append(
                    f"{owner}: {key[0]}“{key[1]}”Cần ghi cả thiết lập xuất hiện và danh sách phụ trợ"
                )
            _resolve_entry(key, known, other_headings, owner, errors)


class ContinuityLock(NamedTuple):
    """One declared cross-shot lock: the exact surface and where it applies."""

    lock_id: str
    surface: str
    shots: list[str]
    images: list[str]
    # The Nhân vật/Tạo hình/Bối cảnh/Đạo cụ entry the lock line sits under. `Cú máy：Trong hình` scopes
    # the lock to every shot whose Thiết kế xuất hiện lists that entry, so the lock can
    # be written before any shot exists.
    entry: Optional[tuple[str, str]] = None


def _continuity_locks(document: str, errors: list[str]) -> list[ContinuityLock]:
    """Parse the declared continuity locks of one Thiết kế hình ảnh.md."""
    document = _normalize_text(document)
    locks: list[ContinuityLock] = []
    seen: set[str] = set()
    sections = [match.start() for match in ANY_SECTION_RE.finditer(document)]
    for found in LOCK_LINE_RE.finditer(document):
        line = found.group(0)
        # Only the section the line actually sits in owns it; a lock under a
        # report or note heading belongs to no entry.
        start = next((at for at in reversed(sections) if at < found.start()), None)
        owner = (
            VISUAL_SETTING_HEADING_RE.match(document, start) if start is not None else None
        )
        entry = (owner.group(1), owner.group(2).strip()) if owner else None
        match = LOCK_RE.match(line)
        if match is None:
            errors.append(
                "Thiết kế hình ảnh.md: Khóa liên tục cần đúng cú pháp: " + _excerpt(line)
            )
            continue
        lock_id, label, scope, image_scope, surface = match.groups()
        if lock_id in seen:
            errors.append(f"{lock_id}: Mã khóa liên tục bị trùng")
            continue
        seen.add(lock_id)
        if not label.strip():
            errors.append(f"{lock_id}: Khóa liên tục thiếu tên")
        surface = _plain(surface)
        if not surface:
            errors.append(f"{lock_id}: Khóa liên tục thiếu từ khóa")
            continue
        shots = _unique(
            item.strip() for item in re.split(r"[、,，]", _plain(scope)) if item.strip()
        )
        if not shots:
            errors.append(f"{lock_id}: Khóa liên tục thiếu phạm vi khung hình")
            continue
        malformed = [
            item
            for item in shots
            if item not in ("Toàn tập", IN_FRAME_SCOPE) and not re.fullmatch(r"SHOT-[A-Z0-9-]+", item)
        ]
        if malformed:
            errors.append(
                f"{lock_id}: Phạm vi khung hình của khóa liên tục chỉ có thể ghi vào “Phim toàn bộ“、Toàn bộ hoặc SHOT-... Danh sách: {'、'.join(malformed)}"
            )
            continue
        if "Toàn tập" in shots and len(shots) != 1:
            errors.append(f"{lock_id}: Phạm vi Khóa liên tục không thể vừa ghi Toàn tập vừa liệt kê cú máy")
            continue
        if IN_FRAME_SCOPE in shots and len(shots) != 1:
            errors.append(f"{lock_id}: Phạm vi Trong hình không được liệt kê thêm cú máy")
            continue
        if shots == [IN_FRAME_SCOPE] and entry is None:
            errors.append(
                f"{lock_id}: Khóa có phạm vi Trong hình phải nằm dưới một mục Nhân vật, Tạo hình, Bối cảnh hoặc Đạo cụ"
            )
            continue
        images: list[str] = []
        if image_scope is not None and not _is_none(image_scope):
            images = _unique(
                item.strip()
                for item in re.split(r"[、,，]", _plain(image_scope))
                if item.strip()
            )
            if any(not item.startswith("IMG-") for item in images):
                errors.append(f"{lock_id}: Các mục từ ngữ hướng dẫn liên kết phải được sử dụng IMG-  ID")
                continue
        locks.append(ContinuityLock(lock_id, surface, shots, images, entry))
    return locks


_VI_NAME_MARK = re.compile(r"[ăâđêôơưãõĂÂĐÊÔƠƯÃÕ\u1ea0-\u1ef9]")


def _looks_vietnamese(text: str) -> bool:
    words = re.findall(r"[^\W\d_]+", unicodedata.normalize("NFC", text))
    marked = sum(bool(_VI_NAME_MARK.search(word)) for word in words)
    return bool(marked and (len(words) <= 2 or marked >= max(2, len(words) // 6)))


def _infer_prompt_language(
    copyable_prompts: Iterable[Optional[str]],
    fallback_texts: Iterable[str] = (),
) -> str:
    unquoted_prompts = [
        QUOTE_RE.sub("", re.sub(r"<d>[\s\S]*?</d>", "", prompt))
        for prompt in copyable_prompts
        if prompt is not None and prompt.strip()
    ]
    if unquoted_prompts:
        combined = "\n".join(unquoted_prompts)
        cjk_count = len(re.findall(r"[\u3400-\u9fff]", combined))
        ascii_alpha_count = len(re.findall(r"[A-Za-z]", combined))
        if cjk_count > 0 and cjk_count * 3 >= ascii_alpha_count:
            return "zh-CN"
        return "vi" if _looks_vietnamese(combined) else "en"
    for text in fallback_texts:
        if text and _looks_vietnamese(text):
            return "vi"
        if text and re.search(r"[\u3400-\u9fff]", text):
            return "zh-CN"
    return "en"


def _load_manifest_dict(project_root: Optional[Path]) -> Optional[dict[str, Any]]:
    if project_root is None:
        return None
    configuration = project_root / "short-drama.json"
    if not configuration.is_file():
        return None
    try:
        project = json.loads(configuration.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return project if isinstance(project, dict) else None


def _prompt_language(
    project_root: Optional[Path],
    *,
    family: str = "image",
    copyable_prompts: Iterable[Optional[str]] = (),
    fallback_texts: Iterable[str] = (),
) -> str:
    """The language a copyable prompt body is written in for ``family``.

    Reads `short-drama.json` when present (`format.prompt_language` for image
    and keyframe prompts; accepted `video_prompt_language` falling back to
    `format.prompt_language` for video prompts); otherwise infers `zh-CN` vs
    `en` from actual unquoted prompt text (or present Chinese documents before
    prompts exist) instead of blindly forcing `en`.
    """
    if project_root is None:
        return ""
    project = _load_manifest_dict(project_root)
    if project is None:
        return _infer_prompt_language(copyable_prompts, fallback_texts)
    formats = project.get("format")
    general = formats.get("prompt_language") if isinstance(formats, dict) else None
    general_lang = general if isinstance(general, str) and general else "en"
    if family == "video":
        authority = project.get("creator_authority")
        profile = (
            authority.get("production_profile") if isinstance(authority, dict) else None
        )
        if isinstance(profile, dict) and profile.get("status") == "accepted":
            choices = profile.get("choices")
            if isinstance(choices, dict):
                declared = choices.get("video_prompt_language")
                if isinstance(declared, str) and declared:
                    return declared
    return general_lang


def _check_language_designators(
    project_root: Optional[Path],
    *,
    entries: list[VisualEntry],
    warnings: list[str],
    has_image_family: bool = False,
    has_video_family: bool = False,
    image_prompts: Iterable[Optional[str]] = (),
    video_prompts: Iterable[Optional[str]] = (),
    copyable_prompts: Iterable[Optional[str]] = (),
    fallback_texts: Iterable[str] = (),
) -> None:
    """Emit soft warnings when a character lacks a cross-language prompt designator."""
    if project_root is None:
        # Without a project root the prompt language is unknown; validate_documents
        # promises to skip what needs the disk rather than guess a language.
        return
    project = _load_manifest_dict(project_root)
    active_languages: list[str] = []
    if project is not None:
        img_lang = _prompt_language(project_root, family="image")
        vid_lang = _prompt_language(project_root, family="video")
        if has_image_family:
            active_languages.append(img_lang)
        if has_video_family:
            active_languages.append(vid_lang)
        if not active_languages:
            active_languages.extend([img_lang, vid_lang])
    else:
        img_texts = [p for p in image_prompts if p is not None and p.strip()]
        vid_texts = [p for p in video_prompts if p is not None and p.strip()]
        legacy_texts = [p for p in copyable_prompts if p is not None and p.strip()]
        if img_texts:
            active_languages.append(_infer_prompt_language(img_texts))
        if vid_texts:
            active_languages.append(_infer_prompt_language(vid_texts))
        if not active_languages and legacy_texts:
            active_languages.append(_infer_prompt_language(legacy_texts))
        if not active_languages:
            active_languages.append(_infer_prompt_language((), fallback_texts))
    has_zh_prompt = any(lang.casefold().startswith("zh") for lang in active_languages)
    has_non_zh_prompt = any(
        not lang.casefold().startswith("zh") for lang in active_languages
    )
    for entry in entries:
        if entry.category != "Nhân vật":
            continue
        if not entry.has_screen_name and entry.designators == [entry.name]:
            name_has_zh = bool(re.search(r"[\u3400-\u9fff]", entry.name))
            name_has_vi = bool(_VI_NAME_MARK.search(unicodedata.normalize("NFC", entry.name)))
            different_prompt_language = any(not lang.casefold().startswith("vi") for lang in active_languages)
            if (name_has_zh and has_non_zh_prompt) or (not name_has_zh and has_zh_prompt) or (name_has_vi and different_prompt_language):
                warnings.append(
                    f'Thiết kế hình ảnh.md: Nhân vật “{entry.name}” thiếu Tên dùng trong prompt. '
                    'Ghi cách viết tên trong prompt, hoặc ghi “Tên dùng trong prompt: Không” '
                    'nếu prompt không gọi tên nhân vật.'
                )


def _declared_seconds(value: str) -> Optional[float]:
    """The number of seconds a Thời lượng field declares, however it is spelled.

    `4s`, `4 giây` and `4giây` are the same duration. Returning None for anything
    else keeps an unparseable value out of the comparison instead of turning a
    formatting difference into a false duration conflict.
    """
    match = re.search(r"(\d+(?:\.\d+)?)", value or "")
    return float(match.group(1)) if match else None


MIN_SPEECH_RATE = 1e-3
SPEECH_RATE_WARN_RATIO = 1.35
_WORD_SCRIPTS = ("LATIN", "CYRILLIC", "GREEK")
_WORD_JOINERS = frozenset("'’-")
_CJK_PUNCT_RE = re.compile(r"[，。！？、；：「」『』《》【】￥…]")
_ASCII_NUMERIC_TOKEN_CUE_RE = re.compile(r"[$€£¢%/!?.]")
_D_TAG_RE = re.compile(r"<d>([\s\S]*?)</d>", re.IGNORECASE)
_D_LANG_PREFIX_RE = re.compile(r"^\s*\[[^\]\r\n]{1,32}\]\s*")
_D_CONTROL_TAG_RE = re.compile(r"<(?:scenetrans|cutoff)\s*/?>", re.IGNORECASE)
_BRACE_SPEECH_RE = re.compile(r"\{([^{}\r\n]+)\}")
_BRACE_UNQUOTED_SPEECH_RE = re.compile(
    r"(?:nói|hỏi|đáp|trả lời|thì thầm|说道|说|讲|喊|叫|问|答|回|念|读|(?<![写报知])道)[：:]\s*(\S[\s\S]*)$"
)
_CLAUSE_SPLIT_RE = re.compile(r"[。！？；.!?\n]")
_SPEECH_CUE_RE = re.compile(
    r"(?:说道|说着|说|讲道|讲|喊道|喊出|大喊|高喊|喊|叫道|叫|问道|追问|反问|喝问|问"
    r"|答道|抢答|回答|答|回道|喝道|骂道|怒骂|叹道|念道|念出|念|读出|低语|耳语|开口"
    r"|冷笑道|笑道|沉声道|低声道|厉声道|轻声道|怒道|(?<![写报知通轨跑走街楼渠频])道(?=[ \t\u3000]*[：:])"
    r"|吐出|吐字|叮嘱|宣布|打断|补刀|尖叫|Lời dẫn|心声|独白|Lời thoại|原话|Lồng tiếng|Thuyết minh ngoài hình)"
    r"|\b(?:nói|bảo|hỏi|đáp|trả lời|thì thầm|thốt lên|quát|gọi to|hô lên|đọc to|lời dẫn|lời thoại)\b"
    r"|\b(?:say(?:s|ing)?|said|speak(?:s|ing)?|spoke|call(?:s|ed|ing)?"
    r"|answer(?:s|ed|ing)?|ask(?:s|ed|ing)?|repl(?:y|ies|ied|ying)"
    r"|shout(?:s|ed|ing)?|whisper(?:s|ed|ing)?|mutter(?:s|ed|ing)?"
    r"|yell(?:s|ed|ing)?|cr(?:y|ies|ied|ying)|exclaim(?:s|ed|ing)?"
    r"|snap(?:s|ped|ping)?|growl(?:s|ed|ing)?|hiss(?:es|ed|ing)?"
    r"|bark(?:s|ed|ing)?|murmur(?:s|ed|ing)?|voice[\s-]?over|narration|dialogue)\b",
    re.IGNORECASE,
)
_NON_SPEECH_QUOTE_CUE_RE = re.compile(
    r"(?:听到|听见|说到(?![ \t\u3000]*[：:])|写道|写着|写下|印着|刻着|标着|显示|字样|牌子|招牌|Phụ đề|花字|Chữ trên hình"
    r"|\b(?:biển ghi|biển hiệu|trên màn hình|hiển thị|viết|dòng chữ|phụ đề)\b"
    r"|\b(?:reads?|reading|written|display(?:s|ed|ing)?|sign|banner|caption|subtitle|overlay)\b)",
    re.IGNORECASE,
)
_QUOTE_MENTION_SUFFIX_RE = re.compile(r"^[ \t\u3000]*(?:二字|两字|三字|这(?:几|两|个)?ký tự)")


def _positive_rate(value: Any) -> Optional[float]:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    numeric = float(value)
    if not math.isfinite(numeric) or numeric < MIN_SPEECH_RATE:
        return None
    return numeric


def _declared_speech_rates(
    project_root: Optional[Path],
) -> tuple[Optional[float], Optional[float]]:
    """Return declared (spoken_characters_per_second, spoken_words_per_second)."""
    project = _load_manifest_dict(project_root)
    if project is None:
        return None, None
    formats = project.get("format")
    pacing = formats.get("pacing") if isinstance(formats, dict) else None
    if not isinstance(pacing, dict):
        return None, None
    return (
        _positive_rate(pacing.get("spoken_characters_per_second")),
        _positive_rate(pacing.get("spoken_words_per_second")),
    )


def _is_word_letter(character: str) -> bool:
    return character.isalpha() and any(
        script in unicodedata.name(character, "") for script in _WORD_SCRIPTS
    )


def _voiced_units(line: str) -> tuple[int, int]:
    """Count actually voiced (characters, words) matching duration_estimate.py."""
    text = "".join(
        ch
        for ch in unicodedata.normalize(
            "NFC", re.sub(r"（[^）]*）|\([^)]*\)", "", line)
        )
        if unicodedata.category(ch) != "Cf"
    )
    characters = 0
    words = 0
    digit_runs: list[int] = []
    position = 0
    length = len(text)
    while position < length:
        character = text[position]
        if _is_word_letter(character) or character.isdigit():
            end = position
            has_letter = False
            digits = 0
            while end < length:
                current = text[end]
                if _is_word_letter(current):
                    has_letter = True
                elif unicodedata.category(current).startswith("M"):
                    pass
                elif current.isdigit():
                    digits += 1
                elif (
                    not has_letter
                    and digits > 0
                    and current in ".,"
                    and end + 1 < length
                    and text[end + 1].isdigit()
                ):
                    pass
                elif not (
                    current in _WORD_JOINERS
                    and end + 1 < length
                    and (_is_word_letter(text[end + 1]) or text[end + 1].isdigit())
                ):
                    break
                end += 1
            if has_letter:
                words += 1
            else:
                digit_runs.append(digits)
            position = end
            continue
        if not character.isspace() and unicodedata.category(character)[0] not in "PMSC":
            characters += 1
        position += 1
    if (words and not characters) or (
        not words
        and not characters
        and digit_runs
        and _CJK_PUNCT_RE.search(text) is None
        and _ASCII_NUMERIC_TOKEN_CUE_RE.search(text) is not None
    ):
        words += len(digit_runs)
    else:
        characters += sum(digit_runs)
    return characters, words


def _extract_spoken_lines(prompt: str) -> list[str]:
    """Extract deterministic spoken dialogue spans from a copyable video prompt."""
    spoken: list[str] = []
    masked = prompt

    def _mask_d_tag(match: re.Match[str]) -> str:
        inner = _D_CONTROL_TAG_RE.sub("", _D_LANG_PREFIX_RE.sub("", match.group(1))).strip()
        if inner:
            spoken.append(inner)
        return " " * (match.end() - match.start())

    masked = _D_TAG_RE.sub(_mask_d_tag, masked)

    def _mask_brace_speech(match: re.Match[str]) -> str:
        inner = match.group(1)
        quotes = [q[1:-1].strip() for q in QUOTE_RE.findall(inner) if q[1:-1].strip()]
        if quotes:
            spoken.extend(quotes)
            return " " * (match.end() - match.start())
        unquoted = _BRACE_UNQUOTED_SPEECH_RE.search(inner)
        if unquoted is not None and unquoted.group(1).strip():
            spoken.append(unquoted.group(1).strip())
            return " " * (match.end() - match.start())
        return match.group(0)

    masked = _BRACE_SPEECH_RE.sub(_mask_brace_speech, masked)

    last_quote_end = 0
    for match in QUOTE_RE.finditer(masked):
        body = match.group(0)[1:-1].strip()
        prefix_window = masked[last_quote_end : match.start()]
        last_quote_end = match.end()
        if not body:
            continue
        if _QUOTE_MENTION_SUFFIX_RE.match(masked[match.end() :]):
            continue
        clause_breaks = list(_CLAUSE_SPLIT_RE.finditer(prefix_window))
        clause = prefix_window[clause_breaks[-1].end() :] if clause_breaks else prefix_window
        speech_matches = list(_SPEECH_CUE_RE.finditer(clause))
        if not speech_matches:
            continue
        last_speech_end = speech_matches[-1].end()
        non_speech_matches = list(_NON_SPEECH_QUOTE_CUE_RE.finditer(clause))
        if non_speech_matches and non_speech_matches[-1].end() >= last_speech_end:
            continue
        spoken.append(body)

    return spoken


def _check_motion_speech_rates(
    project_root: Optional[Path],
    *,
    motions: Mapping[str, str],
    motion_fields_by_id: Mapping[str, Mapping[str, str]],
    motion_prompts_by_id: Mapping[str, Optional[str]],
    shot_durations: Mapping[str, Optional[float]],
    warnings: list[str],
) -> None:
    """Emit soft warnings when a MOTION's spoken lines clearly overload its duration.

    Strictly arithmetic against the project's own declared format.pacing rates;
    never invents a default speaking rate and never blocks with a hard error.
    """
    char_rate, word_rate = _declared_speech_rates(project_root)
    if char_rate is None and word_rate is None:
        return
    for motion_id in motions:
        prompt = motion_prompts_by_id.get(motion_id)
        if not prompt:
            continue
        fields = motion_fields_by_id.get(motion_id, {})
        duration = _declared_seconds(_plain(fields.get("Thời lượng", "")))
        if duration is None:
            shot_id = _plain(fields.get("Phân cảnh", ""))
            duration = shot_durations.get(shot_id)
        if duration is None or duration <= 0:
            continue
        utterances = _extract_spoken_lines(prompt)
        if not utterances:
            continue
        voiced_chars = 0
        voiced_words = 0
        for line in utterances:
            chars_count, words_count = _voiced_units(line)
            voiced_chars += chars_count
            voiced_words += words_count
        implied_seconds = 0.0
        unit_parts: list[str] = []
        rate_parts: list[str] = []
        if voiced_chars > 0 and char_rate is not None:
            implied_seconds += voiced_chars / char_rate
            unit_parts.append(f"{voiced_chars} ký tự")
            rate_parts.append(f"{char_rate:g} ký tự/giây")
        if voiced_words > 0 and word_rate is not None:
            implied_seconds += voiced_words / word_rate
            unit_parts.append(f"{voiced_words} từ")
            rate_parts.append(f"{word_rate:g} từ/giây")
        if implied_seconds <= 0 or not math.isfinite(implied_seconds):
            continue
        ratio = implied_seconds / duration
        if ratio > SPEECH_RATE_WARN_RATIO:
            warnings.append(
                f"{motion_id}: Ghi lại thoại thực tế（{' + '.join(unit_parts)}）"
                f"Theo tuyên bố về tốc độ（{'、'.join(rate_parts)}） Ước tính khoảng {implied_seconds:.1f} giây,"
                f"Quá dài so với thời lượng khung hình {duration:g} giây（khoảng {ratio:.2f} lần）;"
                "Vui lòng kiểm tra xem có cần kéo dài khung hình hay không、Chia nhỏ hoặc rút gọn thoại（VID-05）"
            )


def _check_continuity_locks(
    locks: list[ContinuityLock],
    *,
    shots: Optional[dict[str, str]],
    image_prompts: Optional[dict[str, Optional[str]]],
    errors: list[str],
) -> None:
    """Validate deterministic SHOT-/IMG- cross-references on declared locks.

    Whether free prompt prose semantically preserves a lock's visual detail
    belongs to semantic review (`short-drama-review`), not substring scanning.
    """
    for lock in locks:
        lock_id = lock.lock_id
        if shots is not None and lock.shots not in (["Toàn tập"], [IN_FRAME_SCOPE]):
            for shot_id in lock.shots:
                if shot_id not in shots:
                    errors.append(f"{lock_id}: Khóa liên tục trỏ đến cú máy không tồn tại: {shot_id}")
        if image_prompts is not None:
            for image_id in lock.images:
                if image_id not in image_prompts:
                    errors.append(f"{lock_id}: Khóa liên tục trỏ đến mục IMG không tồn tại: {image_id}")


def _group_members(value: str) -> list[str]:
    """A GROUP's Thành viên field exactly as written, repeats and typos included."""
    return [item.strip() for item in re.split(r"[、,，]", _plain(value)) if item.strip()]

def _check_delivery_groups(
    groups: dict[str, str],
    *,
    video: str,
    motions: dict[str, str],
    motion_duration: dict[str, str],
    shot_order: Optional[list[str]],
    shot_scenes: dict[str, list[str]],
    errors: list[str],
    project_root: Optional[Path] = None,
    entries: Optional[EntryIndex] = None,
    motion_fields_by_id: Optional[Mapping[str, Mapping[str, str]]] = None,
    partial: bool = False,
    voices: Optional[VoiceContext] = None,
) -> dict[str, tuple[list[str], Optional[str], str]]:
    """Check the multi-shot delivery groups of Prompt video.md (VID-13, VID-15)."""
    result: dict[str, tuple[list[str], Optional[str], str]] = {}
    owner_of: dict[str, str] = {}
    titled = dict(
        re.findall(r"^##[ \t\u3000]+(GROUP-[A-Z0-9-]+) · ([^\r\n]+)\r?$", video, re.MULTILINE)
    )
    shot_of_motion = {
        motion_id: _plain(
            (
                motion_fields_by_id[motion_id]
                if motion_fields_by_id is not None and motion_id in motion_fields_by_id
                else _fields(body, owner=motion_id, errors=[])
            ).get("Phân cảnh", "")
        )
        for motion_id, body in motions.items()
    }
    for group_id, body in groups.items():
        if not titled.get(group_id, "").strip():
            errors.append(f"{group_id}: Tiêu đề nhóm “Hợp tác“ phải ghi rõ ## GROUP-... · <Tên>")
        fields = _fields(body, owner=group_id, errors=errors)
        group_input = fields.get("Ảnh tham chiếu đầu vào", "")
        if group_input:
            _references(group_input, group_id, project_root, errors, entries)
            if not partial and _has_pending_references(group_input):
                errors.append(f"{group_id}: Còn ảnh tham chiếu cần bổ sung. Chưa thể chốt prompt.")
        listed = _group_members(fields.get("Thành viên", ""))
        members = _unique(listed)
        if len(members) != len(listed):
            errors.append(f"{group_id}: thành viên bị trùng; Mỗi khung hình trong nhóm “Hợp tác“ chỉ xuất hiện một lần")
        prompt = _copyable_prompt(body)
        if prompt is None:
            errors.append(
                f"{group_id}: Cần đúng một mục Prompt có thể sao chép với nội dung đầy đủ" + _copyable_prompt_cause(body)
            )
        unknown = [item for item in members if item not in motions]
        if "Âm thanh tham chiếu" in fields and voices is not None:
            _audio_references(
                fields["Âm thanh tham chiếu"],
                group_id,
                project_root,
                errors,
                image_slots=[
                    item[3][0]
                    for item in _slot_matches(
                        PENDING_REFERENCE_SUFFIX_RE.sub("", group_input.strip())
                    )
                ],
                voices=voices,
            )
        if not members:
            errors.append(f"{group_id}: Thiếu trường thành viên")
            continue
        for item in unknown:
            errors.append(f"{group_id}: thành viên không phải mục hiện có MOTION mục: {item}")
        for item in members:
            if item in owner_of:
                errors.append(f"{group_id}: {item} đã thuộc về {owner_of[item]}, Một cảnh chỉ có thể vào một nhóm")
            owner_of.setdefault(item, group_id)
        if unknown:
            continue
        member_shots = [shot_of_motion[item] for item in members]
        result[group_id] = (member_shots, prompt, group_input)
        seconds = [_declared_seconds(motion_duration.get(shot, "")) for shot in member_shots]
        known = [value for value in seconds if value is not None]
        for shot, value in zip(member_shots, seconds):
            if value is None:
                errors.append(f"{group_id}: Thành viên {shot} không đọc được thời lượng, Không thể kiểm tra thời lượng nhóm")
        declared = _declared_seconds(_plain(fields.get("Thời lượng", "")))
        if declared is None:
            errors.append(f"{group_id}: Thiếu thời lượng có thể phân tích")
        elif len(known) == len(seconds) and abs(declared - sum(known)) > 1e-6:
            errors.append(
                f"{group_id}: Thời lượng nhóm {declared:g} giây khác tổng thời lượng các cú máy trong nhóm {sum(known):g} giây"
            )
        if shot_order is not None:
            positions = [shot_order.index(shot) for shot in member_shots if shot in shot_order]
            if len(positions) == len(member_shots) and positions != list(
                range(positions[0], positions[0] + len(positions))
            ):
                errors.append(f"{group_id}: Thành viên phải là các cảnh liên tiếp theo thứ tự trong phân cảnh")
            scenes = {scene for shot in member_shots for scene in shot_scenes.get(shot, [])}
            if len(scenes) > 1:
                errors.append(
                    f"{group_id}: một nhóm tạo chung không thể gộp nhiều cảnh: {'、'.join(sorted(scenes))}"
                )
    return result


def _storyboard_head(storyboard: str) -> str:
    """The part of Phân cảnh.md that belongs to the episode rather than to a shot."""
    match = re.search(r"^##[ \t\u3000]+SHOT-", storyboard, re.MULTILINE)
    return storyboard if match is None else storyboard[: match.start()]


def _shot_sources(
    value: str, owner: str, scenes: "Optional[frozenset[str]]", errors: list[str]
) -> list[str]:
    """Resolve one shot's Nguồn against the scene ids that exist in Kịch bản.md.

    ``scenes`` is None when Kịch bản.md is not part of a partial check; the ids are
    then taken as written.
    """
    plain = _plain(value)
    if not plain:
        errors.append(f"{owner}: thiếu trường Nguồn")
        return []
    # 《Cú máy手艺》 asks for the scene id plus a short quote of the source line,
    # and a quote contains commas of its own. So the ids are read out of the
    # field rather than by cutting it into pieces on punctuation.
    if SCENE_ID_RE.match(plain) is None:
        errors.append(
            f"{owner}: Nguồn phải là «Kịch bản.md»Cảnh ID Phần mở đầu: {_excerpt(plain, 24)}"
        )
        return []
    resolved = []
    # A quote may itself mention another scene (「…与 EP001-SC001 同一客厅…」);
    # that id is quoted text, not a scene this shot carries.
    unquoted = QUOTE_RE.sub("", plain)
    for scene_id in _unique(SCENE_ID_RE.findall(unquoted)):
        if scenes is not None and scene_id not in scenes:
            errors.append(f"{owner}: cảnh nguồn không tồn tại trong «Kịch bản.md»trong: {scene_id}")
        else:
            resolved.append(scene_id)
    return resolved


def _unfilmed_scenes(
    storyboard: str, scenes: "frozenset[str]", errors: list[str]
) -> dict[str, str]:
    """Scenes Phân cảnh.md declares it deliberately does not film, with reasons."""
    head = _storyboard_head(storyboard)
    declared: dict[str, str] = {}
    # The line belongs to the episode, not to a shot. Placed inside a SHOT
    # section it would be read as that shot's field and quietly do nothing,
    # which looks exactly like forgetting to write it.
    if len(UNFILMED_LINE_RE.findall(storyboard)) != len(
        UNFILMED_LINE_RE.findall(head)
    ):
        errors.append("Phân cảnh.md: Ghi Cảnh không quay trước mục SHOT đầu tiên")
    for value in UNFILMED_LINE_RE.findall(head):
        value = value.strip()
        entries = UNFILMED_ENTRY_RE.findall(value)
        remainder = UNFILMED_ENTRY_RE.sub("", value).strip("；;。 ")
        if not entries or remainder:
            errors.append(
                "Phân cảnh.md: Số lần quay phim chưa thực hiện phải được ghi là <Không gian cảnh ID>（Lý do: ……）, Sử dụng nhiều; phân cách"
            )
            continue
        for scene_id, reason in entries:
            if not reason.strip():
                errors.append(f"Phân cảnh.md: cảnh không quay thiếu lý do: {scene_id}")
            elif scene_id not in scenes:
                errors.append(f"Phân cảnh.md: Số lần quay phim chưa được ghi nhận «Kịch bản.md»trong: {scene_id}")
            else:
                declared[scene_id] = reason.strip()
    return declared


def missing_documents(episode: Path) -> list[str]:
    """The creator documents an episode directory does not have yet."""
    return [name for name in REQUIRED_DOCUMENTS if not (episode / name).is_file()]


class ValidationResult(NamedTuple):
    """Structured outcome of validating one episode: blocking errors + soft warnings."""

    errors: list[str]
    warnings: list[str]


def validate_episode_with_warnings(
    episode: Path, project_root: Optional[Path] = None, *, partial: bool = False
) -> ValidationResult:
    """Return blocking contract errors and soft warnings for ``episode``.

    By default all five documents are required. ``partial`` checks only the
    documents that exist: rules that need a missing document are skipped, never
    reported as passing or failing.
    """
    episode = episode.resolve()
    texts = {
        name: (episode / name).read_text(encoding="utf-8")
        for name in REQUIRED_DOCUMENTS
        if (episode / name).is_file()
    }
    return validate_documents_with_warnings(
        texts, (project_root or episode.parent.parent).resolve(), partial=partial
    )


def validate_episode(
    episode: Path, project_root: Optional[Path] = None, *, partial: bool = False
) -> list[str]:
    """Return all blocking deterministic contract errors for ``episode``."""
    return validate_episode_with_warnings(episode, project_root, partial=partial).errors


def collect_warnings(
    texts: "Mapping[str, Optional[str]]",
    project_root: Optional[Path],
    *,
    partial: bool = False,
) -> list[str]:
    """Return only the non-blocking soft warnings for ``texts``."""
    return validate_documents_with_warnings(texts, project_root, partial=partial).warnings


def validate_documents(
    texts: "Mapping[str, Optional[str]]",
    project_root: Optional[Path],
    *,
    partial: bool = False,
) -> list[str]:
    """Return only blocking deterministic contract errors for ``texts``."""
    return validate_documents_with_warnings(texts, project_root, partial=partial).errors


def validate_documents_with_warnings(
    texts: "Mapping[str, Optional[str]]",
    project_root: Optional[Path],
    *,
    partial: bool = False,
) -> ValidationResult:
    """Validate document text in hand, returning blocking errors and soft warnings.

    A missing or None entry is a missing document. ``project_root`` None skips
    only what needs the disk: whether a REF file exists, and the project's
    prompt language.
    """
    errors: list[str] = []
    warnings: list[str] = []
    missing = [name for name in REQUIRED_DOCUMENTS if texts.get(name) is None]
    if missing and not partial:
        return ValidationResult([f"Thiếu tài liệu sáng tác: {', '.join(missing)}"], [])
    present = frozenset(REQUIRED_DOCUMENTS) - frozenset(missing)
    if not present:
        # A partial check before any document exists has nothing to fail on;
        # the CLI says so instead of reporting an error the creator cannot fix.
        return ValidationResult([], [])

    def read(name: str, *, preserve_copyable: bool = False) -> str:
        raw = _normalize_text(texts.get(name) or "")
        stripped, has_unclosed = _scan_html_comments(
            raw, preserve_copyable=preserve_copyable
        )
        if name in present and has_unclosed:
            errors.append(f"{name}: Chú thích HTML chưa đóng (thiếu `-->`)")
        return stripped

    has_screenplay = "Kịch bản.md" in present
    has_visual = "Thiết kế hình ảnh.md" in present
    has_images = "Prompt ảnh.md" in present
    has_storyboard = "Phân cảnh.md" in present
    has_video = "Prompt video.md" in present
    images = read("Prompt ảnh.md", preserve_copyable=True)
    storyboard = read("Phân cảnh.md", preserve_copyable=True)
    video = read("Prompt video.md", preserve_copyable=True)
    visual = read("Thiết kế hình ảnh.md")
    screenplay = read("Kịch bản.md")
    if has_screenplay:
        for candidate_line in SCENE_LINE_CANDIDATE_RE.findall(screenplay):
            if _valid_scene_heading_id(candidate_line) is None:
                errors.append(
                    "Kịch bản.md: Tiêu đề cảnh phải được viết ## <Không gian cảnh ID> Nội|Ngoại|Nội/Ngoại · Bối cảnh · Thời gian:"
                    + _excerpt(candidate_line)
                )
    scene_headings = [
        match.group("scene")
        for match in FULL_SCENE_HEADING_RE.finditer(screenplay)
        if match.group("location").strip() and match.group("time").strip()
    ]
    scenes = frozenset(scene_headings)
    known_scenes = scenes if has_screenplay else None
    if has_screenplay and not scenes:
        errors.append(
            "Kịch bản.md: Không có tiêu đề cảnh có thể phân tích; Tiêu đề cảnh được viết ## <Không gian cảnh ID> Nội|Ngoại|Nội/Ngoại · Bối cảnh · Thời gian"
        )
    if len(scene_headings) != len(scenes):
        errors.append("Kịch bản.md: Mã cảnh bị trùng")
    if has_storyboard:
        for blocking_line in BLOCKING_LINE_RE.findall(storyboard):
            matched_blocking = BLOCKING_HEADING_RE.fullmatch(blocking_line)
            if matched_blocking is None or not matched_blocking.group(2).strip():
                errors.append(
                    "Phân cảnh.md: Tiêu đề vị trí cảnh phải được viết ## Bố trí cảnh · <Không gian cảnh ID> · <Tên địa điểm>:"
                    + _excerpt(blocking_line)
                )
            elif known_scenes is not None and matched_blocking.group(1) not in known_scenes:
                errors.append(
                    f"Phân cảnh.md: Cảnh không có vị trí «Kịch bản.md»trong: {matched_blocking.group(1)}"
                )
    unfilmed = (
        _unfilmed_scenes(storyboard, scenes, errors)
        if has_storyboard and has_screenplay
        else {}
    )
    claimed_scenes: set[str] = set()
    shot_scene_map: dict[str, list[str]] = {}
    locks = _continuity_locks(visual, errors)
    visual_entries = _visual_entries(visual, errors)
    role_voices = _role_voices(visual, errors)
    voices = VoiceContext(
        characters=frozenset(
            entry.name for entry in visual_entries if entry.category == "Nhân vật"
        ),
        records=_voice_records(visual, errors),
        dialogue=_screenplay_dialogue(screenplay),
        has_visual=has_visual,
        has_screenplay=has_screenplay,
    )
    _check_role_voices(visual_entries, role_voices, voices, errors)
    other_headings = {
        match.group(2).strip(): match.group(1).strip()
        for match in OTHER_SETTING_HEADING_RE.finditer(visual)
        if match.group(1).strip() not in VISUAL_CATEGORIES
        and not match.group(1).strip().startswith("MUSIC-")
    }
    shots = _sections(storyboard, "SHOT")
    image_pairs = re.findall(
        r"^##[ \t\u3000]+(IMG-[A-Z0-9-]+) · ([^\r\n]+)\r?$", images, re.MULTILINE
    )
    image_headings = dict(image_pairs)
    # A planned picture names the board or keyframe that already decides what it
    # depicts, so both indexes have to exist before any declaration is read.
    entries = EntryIndex(
        images=image_headings if has_images else None,
        shots=frozenset(shots) if has_storyboard else None,
    )
    all_image_headings = re.findall(
        r"^##[ \t\u3000]+(IMG-[A-Z0-9-]+)\b", images, re.MULTILINE
    )
    if len(image_pairs) != len(all_image_headings) or any(
        not label.strip() for _, label in image_pairs
    ):
        errors.append("Prompt ảnh.md: IMG Tiêu đề cần viết thành ## IMG-... · <Tên>")
    if len(image_pairs) != len(image_headings) or len(all_image_headings) != len(
        set(all_image_headings)
    ):
        errors.append("Prompt ảnh.md: IMG Tiêu đề ID bị trùng")
    image_prompts: dict[str, Optional[str]] = {}
    for image_id, body in _sections(images, "IMG").items():
        reference_value = _fields(body, owner=image_id, errors=errors).get(
            "Tham chiếu", ""
        )
        if not reference_value:
            errors.append(f"{image_id}: thiếu trường Tham chiếu")
        elif _has_pending_references(reference_value) or "Ảnh tham chiếu cần bổ sung" in reference_value:
            errors.append(f"{image_id}: Tham khảo từ ngữ hướng dẫn hình ảnh không được để trống")
        elif _contains_plan_token(reference_value):
            errors.append(
                f"{image_id}: Hướng dẫn hình ảnh chỉ có thể sử dụng hình ảnh thực tế REF Không có vị trí hoặc tham chiếu bên ngoài, không thể dùng PLAN Khe cắm"
            )
        elif _is_no_external_reference(reference_value):
            pass
        elif _contains_ref_token(reference_value):
            _references(
                reference_value, image_id, project_root, errors, entries
            )
        else:
            errors.append(
                f"{image_id}: trường Tham chiếu phải ghi Không có tham chiếu ngoài hoặc khai báo đầy đủ REF theo đúng cú pháp"
            )
        image_prompt = _copyable_prompt(body)
        image_prompts[image_id] = image_prompt
        if image_prompt is None:
            errors.append(
                f"{image_id}: Cần đúng một mục Prompt có thể sao chép với nội dung đầy đủ"
                + _copyable_prompt_cause(body)
            )

    motions = _sections(video, "MOTION")
    shot_ids = re.findall(r"^##[ \t\u3000]+(SHOT-[A-Z0-9-]+)\b", storyboard, re.MULTILINE)
    motion_ids = re.findall(r"^##[ \t\u3000]+(MOTION-[A-Z0-9-]+)\b", video, re.MULTILINE)
    if len(shot_ids) != len(set(shot_ids)):
        errors.append("Phân cảnh.md: Mã tiêu đề SHOT bị trùng")
    if len(motion_ids) != len(set(motion_ids)):
        errors.append("Prompt video.md: MOTION Tiêu đề ID bị trùng")
    group_ids = re.findall(r"^##[ \t\u3000]+(GROUP-[A-Z0-9-]+)\b", video, re.MULTILINE)
    if len(group_ids) != len(set(group_ids)):
        errors.append("Prompt video.md: GROUP Tiêu đề ID bị trùng")
    music_ids = re.findall(r"^##[ \t\u3000]+(MUSIC-[A-Z0-9-]+)\b", video, re.MULTILINE)
    if len(music_ids) != len(set(music_ids)):
        errors.append("Prompt video.md: MUSIC Tiêu đề ID bị trùng")
    named_music = re.findall(
        r"^##[ \t\u3000]+(MUSIC-[A-Z0-9-]+) · ([^\r\n]+)\r?$", video, re.MULTILINE
    )
    if len(named_music) != len(music_ids) or any(
        not label.strip() for _, label in named_music
    ):
        errors.append("Prompt video.md: MUSIC Tiêu đề cần viết thành ## MUSIC-... · <Tên>")
    for music_id, body in _sections(video, "MUSIC").items():
        _fields(body, owner=music_id, errors=errors)
        if (
            re.search(r"^###[ \t\u3000]+Prompt có thể sao chép[ \t\u3000]*\r?$", body, re.MULTILINE)
            and _copyable_prompt(body) is None
        ):
            errors.append(
                f"{music_id}: Cần đúng một mục Prompt có thể sao chép với nội dung đầy đủ"
                + _copyable_prompt_cause(body)
            )
    named_shots = re.findall(
        r"^##[ \t\u3000]+(SHOT-[A-Z0-9-]+) · ([^\r\n]+)\r?$", storyboard, re.MULTILINE
    )
    named_motions = re.findall(
        r"^##[ \t\u3000]+(MOTION-[A-Z0-9-]+) · ([^\r\n]+)\r?$", video, re.MULTILINE
    )
    if len(named_shots) != len(shot_ids) or any(
        not label.strip() for _, label in named_shots
    ):
        errors.append("Phân cảnh.md: SHOT Tiêu đề cần viết thành ## SHOT-... · <Tên>")
    if len(named_motions) != len(motion_ids) or any(
        not label.strip() for _, label in named_motions
    ):
        errors.append("Prompt video.md: MOTION Tiêu đề cần viết thành ## MOTION-... · <Tên>")
    if has_storyboard and not shots:
        errors.append("Phân cảnh.md: Không tìm thấy mục SHOT")
    if has_video and not motions:
        errors.append("Prompt video.md: Không tìm thấy MOTION mục")

    motion_by_shot: dict[str, tuple[str, str, Optional[str]]] = {}
    motion_duration: dict[str, str] = {}
    motion_fields_by_id: dict[str, dict[str, str]] = {}
    motion_prompts_by_id: dict[str, Optional[str]] = {}
    motion_prompts_list: list[Optional[str]] = []
    for motion_id, body in motions.items():
        fields = _fields(body, owner=motion_id, errors=errors)
        motion_fields_by_id[motion_id] = fields
        shot_id = _plain(fields.get("Phân cảnh", ""))
        motion_duration[shot_id] = _plain(fields.get("Thời lượng", ""))
        copyable_prompt = _copyable_prompt(body)
        motion_prompts_by_id[motion_id] = copyable_prompt
        motion_prompts_list.append(copyable_prompt)
        if not shot_id:
            errors.append(f"{motion_id}: thiếu trường Phân cảnh")
        elif shot_id in motion_by_shot:
            errors.append(f"{motion_id}: Phân cảnh {shot_id} Được tham chiếu bởi nhiều MOTION tham chiếu")
        else:
            motion_by_shot[shot_id] = (motion_id, body, copyable_prompt)
        if motion_id.removeprefix("MOTION-") != shot_id.removeprefix("SHOT-"):
            errors.append(f"{motion_id}: ID Phải tương ứng với phân cảnh {shot_id} Phải tương ứng một-một")
        if copyable_prompt is None:
            errors.append(
                f"{motion_id}: Cần đúng một mục Prompt có thể sao chép với nội dung đầy đủ"
                + _copyable_prompt_cause(body)
            )

    if has_storyboard and has_video and set(motion_by_shot) != set(shots):
        errors.append("Phân cảnh.md/Prompt video.md: SHOT và MOTION không tương ứng một-một")

    def check_motion(
        motion_id: str,
        motion_body: str,
        upstream_input: str,
    ) -> None:
        """MOTION rules evaluated against the MOTION's own Ảnh tham chiếu đầu vào."""
        motion_fields = motion_fields_by_id.get(motion_id)
        if motion_fields is None:
            motion_fields = _fields(motion_body, owner=motion_id, errors=errors)
        motion_input = motion_fields.get("Ảnh tham chiếu đầu vào", "")
        if not motion_input:
            errors.append(f"{motion_id}: thiếu trường Ảnh tham chiếu đầu vào")
        else:
            _references(motion_input, motion_id, project_root, errors, entries)
        if "Âm thanh tham chiếu" in motion_fields:
            _audio_references(
                motion_fields["Âm thanh tham chiếu"],
                motion_id,
                project_root,
                errors,
                image_slots=[
                    item[3][0]
                    for item in _slot_matches(
                        PENDING_REFERENCE_SUFFIX_RE.sub("", motion_input.strip())
                    )
                ],
                voices=voices,
            )

        governing_input = motion_input or upstream_input
        if _has_pending_references(motion_input) or _has_pending_references(upstream_input):
            errors.append(f"{motion_id}: Còn ảnh tham chiếu cần bổ sung. Chưa thể chốt prompt.")

        sends_pictures = bool(governing_input) and not _is_none(governing_input)
        expected_mode = "Ảnh thành video" if sends_pictures else "Văn bản thành video"
        if _plain(motion_fields.get("Cách tạo", "")) != expected_mode:
            errors.append(f"{motion_id}: Cách tạo phải là {expected_mode}")
        anchor = _plain(motion_fields.get("Hình ảnh mở đầu", ""))
        if not sends_pictures:
            if governing_input and not _is_explicit_text_to_video(governing_input):
                errors.append(
                    f"{motion_id}: Không có hình ảnh tham khảo thực, không được tự chuyển sang Văn bản thành video;"
                    "hãy liên kết ảnh hiện có trước、Liệt kê các hình ảnh cần bổ sung, Hoặc viết “Ảnh tham chiếu đầu vào: Không”"
                )
            if not anchor or anchor == "Không":
                errors.append(f"{motion_id}: Prompt Văn bản thành video thiếu Hình ảnh mở đầu")

    collected_keyframes: list[Optional[str]] = []
    shot_durations: dict[str, Optional[float]] = {}
    for shot_id, shot_body in shots.items():
        fields = _fields(shot_body, owner=shot_id, errors=errors)
        source_value = fields.get("Nguồn", "")
        shot_scenes = _shot_sources(source_value, shot_id, known_scenes, errors)
        claimed_scenes.update(shot_scenes)
        shot_scene_map[shot_id] = shot_scenes
        shot_seconds = _declared_seconds(_plain(fields.get("Thời lượng", "")))
        shot_durations[shot_id] = shot_seconds
        motion_seconds = _declared_seconds(motion_duration.get(shot_id, ""))
        if (
            shot_seconds is not None
            and motion_seconds is not None
            and shot_seconds != motion_seconds
        ):
            errors.append(
                f"{shot_id}: Thời lượng phân cảnh là {shot_seconds:g} giây, còn prompt video ghi "
                f"{motion_seconds:g} giây; thời lượng trong prompt video phải bằng phân cảnh"
            )
        image_value = fields.get("Mục prompt ảnh", "")
        if image_value and not _is_none(image_value):
            image_refs = IMG_RE.findall(image_value)
            image_remainder = IMG_RE.sub("", image_value).strip("；。 ")
            if (
                len(image_refs) != len(re.findall(r"\bIMG-[A-Z0-9-]+\b", image_value))
                or image_remainder
            ):
                errors.append(f"{shot_id}: cú pháp Mục prompt ảnh chưa đầy đủ")
            for image_id, label, _ in image_refs:
                if not has_images:
                    continue
                if image_id not in image_headings:
                    errors.append(f"{shot_id}: IMG Tiêu đề không tồn tại: {image_id}")
                elif label != image_headings[image_id]:
                    errors.append(f"{shot_id}: IMG Tên không khớp với tiêu đề: {image_id}")

        shot_input = fields.get("Ảnh tham chiếu đầu vào", "")
        if not shot_input:
            errors.append(f"{shot_id}: thiếu trường Ảnh tham chiếu đầu vào")
        else:
            _references(shot_input, shot_id, project_root, errors, entries)
        if "Âm thanh tham chiếu" in fields:
            errors.append(
                f"{shot_id}: Ghi chú âm thanh trong «Prompt video.md»của MOTION Trong mục, Phân cảnh không được ghi nhận"
            )

        basis_value = fields.get("Thiết kế xuất hiện", "")
        if not basis_value:
            errors.append(f"{shot_id}: thiếu trường Thiết kế xuất hiện")
        elif has_visual:
            _visual_basis(
                basis_value, shot_id, visual_entries, other_headings, errors
            )
        keyframe = _copyable_prompt(shot_body, heading=r"Prompt khung đầu")
        collected_keyframes.append(keyframe)
        if keyframe is None:
            errors.append(
                f"{shot_id}: Cần đúng một mục Prompt khung đầu với nội dung đầy đủ"
                + _copyable_prompt_cause(shot_body, heading=r"Prompt khung đầu")
            )
        if re.search(r"^###[ \t\u3000]+Prompt khung cuối[ \t\u3000]*\r?$", shot_body, re.MULTILINE):
            closing = _copyable_prompt(shot_body, heading=r"Prompt khung cuối")
            collected_keyframes.append(closing)
            if closing is None:
                errors.append(
                    f"{shot_id}: Cần đúng một mục Prompt khung cuối với nội dung đầy đủ"
                    + _copyable_prompt_cause(shot_body, heading=r"Prompt khung cuối")
                )

        motion = motion_by_shot.get(shot_id)
        if not motion:
            continue
        motion_id, motion_body, _copyable_prompt_unused = motion
        check_motion(motion_id, motion_body, shot_input)

    if not has_storyboard:
        for motion_id, motion_body in motions.items():
            own_input = motion_fields_by_id[motion_id].get("Ảnh tham chiếu đầu vào", "")
            check_motion(motion_id, motion_body, own_input)

    for scene_id in scene_headings if has_storyboard else ():
        if scene_id in claimed_scenes or scene_id in unfilmed:
            continue
        errors.append(
            f"Phân cảnh.md: Không gian cảnh {scene_id} chưa có cú máy tương ứng;"
            "Nếu muốn quay, hãy ghi vào nguồn của một khung hình cụ thể, Nếu không quay, hãy ghi vào số lần quay phim chưa thực hiện và cung cấp lý do"
        )
    for scene_id in sorted(set(unfilmed) & claimed_scenes):
        errors.append(f"Phân cảnh.md: Không gian cảnh {scene_id} Ghi cả liên kết với khung hình và ghi là chưa thực hiện")

    group_members = _check_delivery_groups(
        _sections(video, "GROUP"),
        video=video,
        motions=motions,
        motion_duration=motion_duration,
        shot_order=list(shots) if has_storyboard else None,
        shot_scenes=shot_scene_map,
        errors=errors,
        project_root=project_root,
        entries=entries,
        motion_fields_by_id=motion_fields_by_id,
        partial=partial,
        voices=voices,
    )

    image_family_prompts: list[Optional[str]] = [
        *(image_prompts.values() if has_images else ()),
        *collected_keyframes,
    ]
    video_family_prompts: list[Optional[str]] = [
        *motion_prompts_list,
        *(info[1] for info in group_members.values()),
    ]
    _check_language_designators(
        project_root,
        entries=visual_entries,
        warnings=warnings,
        has_image_family=has_images or has_storyboard,
        has_video_family=has_video,
        image_prompts=image_family_prompts,
        video_prompts=video_family_prompts,
        fallback_texts=(visual if has_visual else "", screenplay if has_screenplay else ""),
    )
    if has_video:
        _check_motion_speech_rates(
            project_root,
            motions=motions,
            motion_fields_by_id=motion_fields_by_id,
            motion_prompts_by_id=motion_prompts_by_id,
            shot_durations=shot_durations,
            warnings=warnings,
        )
    _check_continuity_locks(
        locks,
        shots=shots if has_storyboard else None,
        image_prompts=image_prompts if has_images else None,
        errors=errors,
    )
    return ValidationResult(errors, warnings)


def main() -> int:
    parser = VietnameseArgumentParser(description='Kiểm tra cấu trúc và đối chiếu các tài liệu sáng tác của một tập.')
    parser.add_argument("episode", type=Path, help='Thư mục tập chứa các tài liệu Markdown.')
    parser.add_argument("--project-root", type=Path, help='Thư mục dự án để đối chiếu đường dẫn REF.')
    parser.add_argument(
        "--partial",
        action="store_true",
        help='Chỉ kiểm tra các tài liệu đã có, ghi rõ những phần chưa thể kiểm tra.',
    )
    args = parser.parse_args()
    # 诊断与Tập phim路径都是tiếng Trung。stdout 重定向时 Windows 用 ANSI 代码页，默认的
    # strict Xử lý器会在打印这一步抛错；stderr 早就是 backslashreplace，这里让
    # stdout 用同一个Xử lý器：能编码就照常显示tiếng Trung，不能编码才退成转义。
    reconfigure = getattr(sys.stdout, "reconfigure", None)
    if reconfigure is not None:
        reconfigure(errors="backslashreplace")
    result = validate_episode_with_warnings(
        args.episode, args.project_root, partial=args.partial
    )
    for warning in result.warnings:
        print(f"WARNING: {warning}")
    if result.errors:
        for error in result.errors:
            print(f"ERROR: {error}")
        return 1
    missing = missing_documents(args.episode) if args.partial else []
    if len(missing) == len(REQUIRED_DOCUMENTS):
        print(f"OK（một phần）: {args.episode}; chưa có tài liệu sáng tác, chưa có nội dung để kiểm tra")
    elif missing:
        print(f"OK（một phần）: {args.episode}; bỏ qua các kiểm tra cần các tệp sau: {', '.join(missing)}")
    else:
        print(f"OK: {args.episode}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
