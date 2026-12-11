#!/usr/bin/env python3
"""Estimate how long a screenplay runs, using the project's own declared rates.

This reports a number; it never judges one. Without declared rates it still
counts dialogue characters/words and action paragraphs honestly. Parsing runs
directly in memory without any derived JSONL index file; speakers come from
``Nhân vật：`` declarations, ``--speaker`` / ``--extra-speaker`` flags, or a
structural-only fallback when neither cast nor ``--speaker`` is supplied.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any, Iterable, Mapping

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
        "short-drama needs Python {}.{} or newer; this interpreter is {}.{}".format(
            *MINIMUM_PYTHON, sys.version_info.major, sys.version_info.minor
        )
    )

VOICED_TAGS = {"VO", "OS"}
SUPPORTED_TAGS = ("VO", "OS", "SFX", "Chữ trên hình", "Tính liên tục", "Chuyển cảnh")
VOICE_TAG_PREFIX = re.compile(r"^\[(?:VO|OS)\]\s*")
MAX_SPEAKER_LENGTH = 40
_EPISODE = r"EP(?:[0-9]{3}|[1-9][0-9]{3,})"
_SCENE = r"SC(?:[0-9]{3}|[1-9][0-9]{3,})"
_WS = r"[ \t\u3000]"

EPISODE_HEADING_RE = re.compile(
    rf"^#{_WS}+(?P<episode>{_EPISODE})(?![0-9])(?!{_WS}*(?:——|[·：:–—-])?{_WS}*SC[0-9])"
    rf"(?:{_WS}*(?:——|[·：:–—-])(?:{_WS}*.+)?|{_WS}+.+)?$"
)
SCENE_HEADING_RE = re.compile(
    rf"^##{_WS}+(?P<scene>(?:[A-Za-z0-9]+-)*?(?P<episode>{_EPISODE})-{_SCENE})"
    rf"(?:{_WS}+|{_WS}*·{_WS}*)(?P<space>Nội/Ngoại|Nội|Ngoại|内外|内|外){_WS}*·{_WS}*"
    rf"(?P<location>[^\s·](?:.*?[^\s·])?){_WS}*·{_WS}*(?P<time>[^\s·](?:.*[^\s·])?)$"
)
CAST_LINE_RE = re.compile(
    rf"^{_WS}*(?:[-*+]{_WS}+)?(?:(?:Nhân vật|人物){_WS}*[：:]|"
    rf"(?P<m>\*\*\*|___|\*\*|__|\*|_)(?:Nhân vật|人物)(?:{_WS}*(?P=m){_WS}*[：:]|{_WS}*[：:]{_WS}*(?P=m))"
    rf"){_WS}*(?P<body>.*)$"
)
CAST_PLACEHOLDERS = frozenset(
    {
        "Không", "暂无", "待定", "Cần bổ sung", "Chờ xác nhận", "待填", "填写", "未定", "略", "空", "未知",
        "tbd", "todo", "tba", "none", "null", "n/a", "na", "nil",
    }
)
_HTML_COMMENT_RE = re.compile(r"<!--[\s\S]*?-->")
_FENCE_OPEN_RE = re.compile(r"^[ \t\u3000]{0,3}(`{3,}|~{3,})([^\r\n]*)$")
CLOCK_PREFIX_RE = re.compile(r"^\d{1,2}[:：]\d{2}(?=\D|$)")
_NOT_PREFIX = (
    r"(?!\d{1,2}[:：]\d{2}(?:\D|$))"
    r"(?![A-Za-z][A-Za-z0-9+.-]*://)"
    r"(?!(?:https?|ftp|mailto|file|ws|wss):(?://|\s|$))"
)
URL_SCHEME_NON_SPEAKER_RE = re.compile(r"^(?:https?|ftp|mailto|file|ws|wss)$", re.IGNORECASE)
BARE_INTEGER_RE = re.compile(r"^(?:[0０]+|[1-9１-９]\d*)$")
DISQUALIFYING_SPEAKER_PUNCT_RE = re.compile(r"[，。！？；、,;!?”“’‘\"—…《》<>\[\]【】]")
_SPEAKER_TOKEN = r"[^\s：:（）()\[\]#，。！？；,!?;—]+"
_SPEAKER_LABEL = rf"(?=.{{1,{MAX_SPEAKER_LENGTH}}}(?:{_WS}*[（(]|：|:)){_SPEAKER_TOKEN}(?: {_SPEAKER_TOKEN})*"
_OPTIONAL_CUE = rf"(?:{_WS}*(?:（(?P<cue_fw>[^（）\r\n]+)）|\((?P<cue_hw>[^()\r\n]+)\)))?"
_OPTIONAL_CUE_UNNAMED = rf"(?:{_WS}*(?:（[^（）\r\n]+）|\([^()\r\n]+\)))?"

DIALOGUE_RE = re.compile(
    rf"^{_NOT_PREFIX}(?P<speaker>{_SPEAKER_LABEL}){_OPTIONAL_CUE}：{_WS}*(?P<text>\S[\s\S]*)$"
)
KNOWN_SPEAKER_DIALOGUE_RE = re.compile(
    rf"^{_NOT_PREFIX}(?P<speaker>{_SPEAKER_LABEL}){_OPTIONAL_CUE}[：:]{_WS}*(?P<text>\S[\s\S]*)$"
)
VOICE_TAG_BODY_RE = KNOWN_SPEAKER_DIALOGUE_RE
ASCII_DIALOGUE_RE = re.compile(rf"^{_NOT_PREFIX}{_SPEAKER_LABEL}{_OPTIONAL_CUE_UNNAMED}:{_WS}*\S")
DIALOGUE = re.compile(
    rf"^{_NOT_PREFIX}(?P<who>{_SPEAKER_LABEL})"
    rf"(?:{_WS}*(?:（[^（）\r\n]*）|\([^()\r\n]*\)))?(?P<colon>[：:]){_WS}*(?P<line>\S[\s\S]*)$"
)
TAG_RE = re.compile(r"^\[(?P<tag>VO|OS|SFX|Chữ trên hình|Tính liên tục|Chuyển cảnh|画面文字|连续性|转场)\]\s*(?P<body>\S[\s\S]*)$")
ANY_TAG_RE = re.compile(r"^\[(?P<tag>[^\]\r\n]+)\]")
FULLWIDTH_TAG_RE = re.compile(r"^【(?P<tag>[^】\r\n]+)】(?!\s*(?:（[^（）\r\n]*）|\([^()\r\n]*\))?\s*[：:])")
MALFORMED_TAG_RE = re.compile(r"^\[(?:VO|OS|SFX|Chữ trên hình|Tính liên tục|Chuyển cảnh|画面文字|连续性|转场)(?:\s|：|:)")


# ---------------------------------------------------------------------------
# In-memory screenplay parser
# ---------------------------------------------------------------------------


def _decode_lines(data: bytes) -> list[str]:
    if not data:
        return []
    data.decode("utf-8")
    lines = [raw.decode("utf-8") for raw in data.splitlines()]
    lines[0] = lines[0].removeprefix("\ufeff")
    return lines


def _clean_names(names: Iterable[str] | None) -> frozenset[str]:
    return frozenset(
        " ".join(name.split())
        for name in (names or ())
        if isinstance(name, str) and name.strip()
    )


def _extract_cue(match: re.Match[str]) -> str | None:
    return match.group("cue_fw") or match.group("cue_hw")


def _fence_open(line_text: str) -> tuple[str, int] | None:
    match = _FENCE_OPEN_RE.match(line_text)
    if match is None or (match.group(1)[0] == "`" and "`" in match.group(2)):
        return None
    return match.group(1)[0], len(match.group(1))


def _fence_close(line_text: str, fence_char: str, min_length: int) -> bool:
    return (
        re.match(
            rf"^[ \t\u3000]{{0,3}}{re.escape(fence_char)}{{{min_length},}}[ \t\u3000]*$",
            line_text,
        )
        is not None
    )


def _scan_comment_end(lines: list[str], start_index: int) -> int | None:
    chunks: list[str] = []
    for cursor in range(start_index, len(lines)):
        chunks.append(lines[cursor])
        if "<!--" not in _HTML_COMMENT_RE.sub("", "\n".join(chunks)):
            return cursor
    return None


def _is_placeholder_cast_token(token: str) -> bool:
    return (
        not token
        or token.lower() in {p.casefold() for p in CAST_PLACEHOLDERS}
        or token.startswith(("【", "[", "<", "〈", "《", "{"))
        or token.endswith(("】", "]", ">", "〉", "》", "}"))
        or (token.startswith("__") and token.endswith("__"))
        or re.fullmatch(r"[-–—.~…？?＊*＿_]+", token) is not None
    )


def _parse_cast_speakers(raw_body: str) -> set[str]:
    """Extract valid speaker names from a ``Nhân vật：`` declaration body."""
    cleaned = _HTML_COMMENT_RE.sub("", raw_body).strip()
    previous: str | None = None
    while previous != cleaned:
        previous = cleaned
        cleaned = re.sub(r"（[^（）]*）|\([^()]*\)", "", cleaned)
    cleaned = re.sub(r"[。．；;，,、\s]+$", "", re.sub(r"(?i)\bn\s*/\s*a\b", "", cleaned)).strip()
    if not cleaned or _is_placeholder_cast_token(cleaned):
        return set()
    speakers: set[str] = set()
    for raw_item in re.split(r"[、，,；;｜|/]+|(?<![A-Za-z.\-])\s+(?![A-Za-z])", cleaned):
        normalized = " ".join(re.sub(r"[。．]+$", "", raw_item.strip()).strip().split())
        if (
            not _is_placeholder_cast_token(normalized)
            and len(normalized) <= MAX_SPEAKER_LENGTH
            and DIALOGUE_RE.fullmatch(f"{normalized}：占位") is not None
        ):
            speakers.add(normalized)
    return speakers


def _issue(line_start: int, line_end: int, code: str, message: str) -> dict[str, Any]:
    return {
        "line_start": line_start,
        "line_end": line_end,
        "issue_code": code,
        "severity": "review_required",
        "message": message,
    }


def _looks_like_markdown(text: str) -> bool:
    stripped = text.lstrip()
    return bool(
        stripped.startswith(("#", "```", "~~~", ">", "- ", "* ", "+ "))
        or re.match(r"\d+[.)]\s", stripped)
        or re.fullmatch(r"[-*_]{3,}", stripped)
    )


def _scan_paragraph_end(
    lines: list[str], start_index: int, seen_scene_heading: bool
) -> tuple[int, bool]:
    end_index = start_index
    while True:
        chunk = "\n".join(lines[start_index : end_index + 1])
        if "<!--" in _HTML_COMMENT_RE.sub("", chunk):
            if end_index + 1 >= len(lines):
                return end_index, True
            end_index += 1
            continue
        if end_index + 1 >= len(lines):
            return end_index, False
        next_text = lines[end_index + 1]
        next_stripped = next_text.strip()
        if not next_stripped or next_stripped.startswith("<!--") or _fence_open(next_text) is not None:
            return end_index, False
        next_after = _HTML_COMMENT_RE.sub("", next_text)
        if next_after.strip().startswith("#") or (
            not seen_scene_heading and "<!--" not in next_after and CAST_LINE_RE.match(next_after) is not None
        ):
            return end_index, False
        end_index += 1


_Item = tuple[str, int, int, str, dict[str, Any]]


def _scan_structure(
    lines: list[str], *, cast_as_speaker: bool = False
) -> tuple[list[_Item], list[dict[str, Any]], set[str]]:
    """Scan lines once into non-paragraph blocks, pending paragraphs, structural issues, and cast."""
    items: list[_Item] = []
    issues: list[dict[str, Any]] = []
    declared_cast: set[str] = set()
    episode_id: str | None = None
    scene_id: str | None = None
    seen_scene_heading = False
    at_scene_head = False
    index = 0

    def add_item(kind: str, start: int, end: int, meta: dict[str, Any]) -> None:
        items.append((kind, start + 1, end + 1, "\n".join(lines[start : end + 1]), meta))

    while index < len(lines):
        text = lines[index]
        stripped = text.strip()
        if not stripped:
            index += 1
            continue

        if stripped.startswith("<!--"):
            end_index = _scan_comment_end(lines, index)
            if end_index is None:
                issues.append(_issue(index + 1, len(lines), "malformed_comment", "Markdown Ghi chú thiếu dấu đóng -->."))
                break
            raw_text = "\n".join(lines[index : end_index + 1])
            if _HTML_COMMENT_RE.sub("", raw_text).strip():
                at_scene_head = False
                issues.append(_issue(index + 1, end_index + 1, "mixed_comment_content", "Ghi chú và nội dung trộn lẫn trong cùng một đoạn văn, Không thể chia thành các phần một cách máy móc."))
            else:
                add_item("comment", index, end_index, {"episode_id": episode_id, "scene_id": scene_id, "production": False})
            index = end_index + 1
            continue

        fence = _fence_open(text)
        if fence is not None:
            fence_char, fence_len = fence
            end_index = index + 1
            while end_index < len(lines) and not _fence_close(lines[end_index], fence_char, fence_len):
                end_index += 1
            if end_index >= len(lines):
                issues.append(_issue(index + 1, len(lines), "unsupported_markdown", "Khối mã thiếu dấu đóng."))
                break
            add_item("code_fence", index, end_index, {"episode_id": episode_id, "scene_id": scene_id, "production": False})
            index = end_index + 1
            continue

        after_closed = _HTML_COMMENT_RE.sub("", text)
        clean_stripped = after_closed.strip()
        if not clean_stripped:
            index += 1
            continue

        if clean_stripped.startswith("#"):
            is_scene = clean_stripped.startswith("##")
            if is_scene:
                seen_scene_heading = True
            if "<!--" in after_closed:
                close_index = _scan_comment_end(lines, index)
                if close_index is None:
                    issues.append(_issue(index + 1, len(lines), "malformed_comment", "Markdown Ghi chú thiếu dấu đóng -->."))
                    break
                scene_id = None
                seen_scene_heading = True
                at_scene_head = False
                label = "Không gian cảnhTiêu đề" if is_scene else "tậpTiêu đề"
                issues.append(_issue(index + 1, close_index + 1, "mixed_comment_content", f"{label} Các ghi chú đa dòng trong phần “Trung Quốc + Hán“, Không thể chia thành các phần một cách máy móc."))
                index = close_index + 1
                continue
            if is_scene:
                match = SCENE_HEADING_RE.fullmatch(clean_stripped)
                if not match:
                    scene_id, at_scene_head = None, False
                    issues.append(_issue(index + 1, index + 1, "invalid_scene_heading", "Tiêu đề cảnh phải là ## <EP001-SC001> <Nội|Ngoại|Nội/Ngoại> · <Bối cảnh> · <Thời gian/Thời tiết>."))
                elif episode_id and episode_id != match.group("episode"):
                    scene_id, at_scene_head = None, False
                    issues.append(_issue(index + 1, index + 1, "episode_scene_mismatch", "Không gian cảnh ID Liên quan đến tiêu đề tập hiện tại ID Không nhất quán."))
                else:
                    episode_id, scene_id, at_scene_head = match.group("episode"), match.group("scene"), True
                    add_item(
                        "scene_heading",
                        index,
                        index,
                        {
                            "episode_id": episode_id,
                            "scene_id": scene_id,
                            "space": match.group("space"),
                            "location": match.group("location"),
                            "time_weather": match.group("time"),
                        },
                    )
            else:
                match = EPISODE_HEADING_RE.fullmatch(clean_stripped)
                if match:
                    episode_id, scene_id, seen_scene_heading, at_scene_head = match.group("episode"), None, False, False
                else:
                    scene_id, seen_scene_heading, at_scene_head = None, True, False
                    issues.append(_issue(index + 1, index + 1, "invalid_episode_heading", "Tiêu đề tập phải bắt đầu bằng # EP001 Phần mở đầu（EP Thêm ba chữ số, Quá EP999 Không thêm số 0 ở cuối）."))
            index += 1
            continue

        if (
            (not seen_scene_heading or (at_scene_head and scene_id is not None))
            and (scene_id is None or not cast_as_speaker)
            and "<!--" not in after_closed
        ):
            cast_match = CAST_LINE_RE.match(after_closed)
            if cast_match is not None:
                declared_cast.update(_parse_cast_speakers(cast_match.group("body")))
                index += 1
                continue

        end_index, unclosed_comment = _scan_paragraph_end(lines, index, seen_scene_heading)
        if unclosed_comment:
            issues.append(_issue(index + 1, len(lines), "malformed_comment", "Markdown Ghi chú thiếu dấu đóng -->."))
            break
        at_scene_head = False
        add_item("paragraph", index, end_index, {"episode_id": episode_id, "scene_id": scene_id})
        index = end_index + 1

    return items, issues, declared_cast


def _classify_items(
    items: list[_Item],
    structural_issues: list[dict[str, Any]],
    active_speakers: frozenset[str],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    blocks: list[dict[str, Any]] = []
    issues = list(structural_issues)

    def add_block(kind: str, raw_text: str, meta: Mapping[str, Any], **fields: Any) -> None:
        blocks.append(
            {"kind": kind, "episode_id": meta["episode_id"], "scene_id": meta["scene_id"], "_text": raw_text, **fields}
        )

    for kind, line_start, line_end, raw_text, meta in items:
        if kind != "paragraph":
            blocks.append({"kind": kind, "_text": raw_text, **meta})
            continue
        paragraph = _HTML_COMMENT_RE.sub("", raw_text).strip()
        if meta["scene_id"] is None:
            issues.append(_issue(line_start, line_end, "content_outside_scene", "Hành động、Nội dung thoại và nhãn sản xuất chỉ có thể nằm sau tiêu đề cảnh hợp lệ."))
            continue

        p_lines = [line.strip() for line in paragraph.splitlines() if line.strip()]
        if len(p_lines) > 1:
            later_fw = [m for line in p_lines[1:] if (m := DIALOGUE_RE.fullmatch(line)) is not None]
            later_any = [m for line in p_lines[1:] if (m := KNOWN_SPEAKER_DIALOGUE_RE.fullmatch(line)) is not None]
            if any(m.group("speaker") in active_speakers for m in later_any) or any(
                ASCII_DIALOGUE_RE.match(line) or TAG_RE.fullmatch(line) or ANY_TAG_RE.match(line) or MALFORMED_TAG_RE.match(line)
                for line in p_lines[1:]
            ):
                issues.append(_issue(line_start, line_end, "missing_block_separator", "Hành động、Cần có một dòng trống giữa nội dung thoại và nhãn sản xuất, Không thể kết hợp các khối ngữ pháp khác nhau thành một đoạn thoại."))
                continue
            if later_fw:
                issues.append(_issue(line_start, line_end, "ambiguous_dialogue_or_action", "Tiền tố dấu hai chấm không có trong danh sách người nói; do write owner Xác định là hành động、Văn bản trên hình ảnh hay lời thoại."))
                continue

        tag_match = TAG_RE.fullmatch(paragraph)
        if tag_match:
            tag, body = tag_match.group("tag"), tag_match.group("body")
            fields: dict[str, Any] = {"tag": tag, "production": True}
            if tag in VOICED_TAGS:
                voice_match = VOICE_TAG_BODY_RE.fullmatch(body)
                if not voice_match:
                    issues.append(_issue(line_start, line_end, "invalid_voice_tag_syntax", f"[{tag}] Viết thành “[{tag}] Vai diễn（Gợi ý (tùy chọn)）: Lời thoại”: Phải có người nói và dấu hai chấm, Dấu ngoặc đơn có thể sử dụng cả dấu đậm và dấu nhẹ."))
                    continue
                fields["speaker"] = voice_match.group("speaker")
                cue = _extract_cue(voice_match)
                if cue:
                    fields["performance_cue"] = cue
            add_block("production_tag", raw_text, meta, **fields)
            continue

        any_tag = ANY_TAG_RE.match(paragraph)
        if any_tag:
            issues.append(_issue(line_start, line_end, "unsupported_production_tag", f"Không hỗ trợ nhãn sản xuất [{any_tag.group('tag')}]; Chỉ hỗ trợ {', '.join(SUPPORTED_TAGS)}."))
            continue
        if MALFORMED_TAG_RE.match(paragraph):
            issues.append(_issue(line_start, line_end, "malformed_production_tag", "Nhãn sản xuất thiếu dấu đóng ]."))
            continue

        known_dialogue = KNOWN_SPEAKER_DIALOGUE_RE.fullmatch(paragraph)
        if known_dialogue and known_dialogue.group("speaker") in active_speakers:
            add_block("dialogue", raw_text, meta, speaker=known_dialogue.group("speaker"), performance_cue=_extract_cue(known_dialogue), production=False)
            continue
        if DIALOGUE_RE.fullmatch(paragraph):
            issues.append(_issue(line_start, line_end, "ambiguous_dialogue_or_action", "Tiền tố dấu hai chấm không có trong danh sách người nói; do write owner Xác định là hành động、Văn bản trên hình ảnh hay lời thoại."))
            continue
        if ASCII_DIALOGUE_RE.match(paragraph):
            issues.append(_issue(line_start, line_end, "invalid_dialogue_syntax", "Không được sử dụng dấu cách nửa (:) sau người nói không xác định :; Vui lòng sử dụng dấu cách đầy (:) :  Hoặc khai báo người nói."))
            continue
        if _looks_like_markdown(paragraph):
            issues.append(_issue(line_start, line_end, "unsupported_markdown", "mục này Markdown Cấu trúc không thuộc về khối kịch bản được hỗ trợ."))
            continue

        fullwidth_tag = FULLWIDTH_TAG_RE.match(paragraph)
        if fullwidth_tag:
            issues.append(_issue(line_start, line_end, "unsupported_production_tag", f"【{fullwidth_tag.group('tag')}】 Là cách viết địa phương của nhà sản xuất, Không phải là nhãn sản xuất của bộ này; Nhãn được hỗ trợ là dấu cách [ ] thêm {', '.join(SUPPORTED_TAGS)}."))
        add_block("action", raw_text, meta, production=False)

    return blocks, issues


def parse_screenplay(
    data: bytes, speaker_names: Iterable[str] | None = None
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Parse UTF-8 screenplay bytes into classified blocks and structural issues."""
    explicit = _clean_names(speaker_names)
    cast_as_speaker = "Nhân vật" in explicit
    items, issues, cast_speakers = _scan_structure(_decode_lines(data), cast_as_speaker=cast_as_speaker)
    active = explicit if cast_as_speaker else (explicit | frozenset(cast_speakers))
    return _classify_items(items, issues, active)


def _is_latin_speaker_phrase(name: str) -> bool:
    tokens = name.split()
    if not (tokens and len(name) <= MAX_SPEAKER_LENGTH):
        return False
    has_latin = False
    for ch in name:
        if ch.isspace() or ch in ".-'’" or (ch.isascii() and ch.isdigit()):
            continue
        if ch.isalpha() and "LATIN" in unicodedata.name(ch, ""):
            has_latin = True
            continue
        return False
    return has_latin


def _is_plausible_auto_speaker(candidate: str, occurrences: int) -> bool:
    """Structural-only speaker filter when neither ``Nhân vật：`` nor ``--speaker`` is set."""
    name = " ".join(candidate.split())
    if (
        not name
        or len(name) > MAX_SPEAKER_LENGTH
        or name.startswith(("[", "【"))
        or CLOCK_PREFIX_RE.match(name) is not None
        or URL_SCHEME_NON_SPEAKER_RE.fullmatch(name) is not None
        or BARE_INTEGER_RE.fullmatch(name) is not None
        or DISQUALIFYING_SPEAKER_PUNCT_RE.search(name) is not None
    ):
        return False
    if occurrences >= 2 or _is_latin_speaker_phrase(name):
        return True
    return 1 <= len(re.sub(r"[\s.\-·・]", "", name)) <= 6


def _discover_script_speakers(items: list[_Item]) -> frozenset[str]:
    counts: dict[str, int] = {}
    strong: dict[str, int] = {}

    def record(raw: str, is_strong: bool) -> None:
        name = " ".join(raw.split())
        counts[name] = counts.get(name, 0) + 1
        if is_strong:
            strong[name] = strong.get(name, 0) + 1

    for kind, _start, _end, raw_text, meta in items:
        if kind != "paragraph" or meta["scene_id"] is None:
            continue
        paragraph = _HTML_COMMENT_RE.sub("", raw_text).strip()
        p_lines = [line.strip() for line in paragraph.splitlines() if line.strip()]
        if len(p_lines) > 1 and any(
            KNOWN_SPEAKER_DIALOGUE_RE.fullmatch(line) or ASCII_DIALOGUE_RE.match(line)
            or TAG_RE.fullmatch(line) or ANY_TAG_RE.match(line) or MALFORMED_TAG_RE.match(line)
            for line in p_lines[1:]
        ):
            continue
        tag_match = TAG_RE.fullmatch(paragraph)
        if tag_match and tag_match.group("tag") in VOICED_TAGS:
            voice_match = VOICE_TAG_BODY_RE.fullmatch(tag_match.group("body"))
            if voice_match:
                record(voice_match.group("speaker"), True)
        elif not (tag_match or ANY_TAG_RE.match(paragraph) or MALFORMED_TAG_RE.match(paragraph)):
            if (m := DIALOGUE_RE.fullmatch(paragraph)) is not None:
                record(m.group("speaker"), True)
            elif (m := KNOWN_SPEAKER_DIALOGUE_RE.fullmatch(paragraph)) is not None:
                record(m.group("speaker"), False)

    return frozenset(
        name
        for name, count in counts.items()
        if (strong.get(name, 0) >= 1 or count >= 2) and _is_plausible_auto_speaker(name, count)
    )


def parse_script_blocks(
    screenplay: bytes,
    speakers: Iterable[str] | None = None,
    extra_speakers: Iterable[str] | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Parse ``screenplay`` directly in memory and return blocks plus review info."""
    explicit, extra = _clean_names(speakers), _clean_names(extra_speakers)
    items, structural_issues, cast_speakers = _scan_structure(
        _decode_lines(screenplay), cast_as_speaker="Nhân vật" in (explicit | extra)
    )
    base = frozenset(cast_speakers | explicit) if (speakers is not None or cast_speakers) else _discover_script_speakers(items)
    blocks, issues = _classify_items(items, structural_issues, base | extra)
    review = {
        "review_status": "review_required" if issues else "clean",
        "source_issue_count": len(issues),
        "needs_human_review": bool(issues),
        "issue_codes": sorted({str(issue["issue_code"]) for issue in issues if "issue_code" in issue}),
    }
    return blocks, review


# ---------------------------------------------------------------------------
# Speech counting and duration estimation
# ---------------------------------------------------------------------------

ON_SCREEN_TEXT_TAG = "Chữ trên hình"
UNTIMED_TAGS = (ON_SCREEN_TEXT_TAG, "SFX", "Chuyển cảnh")
TAG_PREFIX = re.compile(r"^\[[^\]]+\]\s*")
MIN_RATE = 1e-3
_CJK_PUNCT_RE = re.compile(r"[，。！？、；：「」『』《》【】￥…]")
_ASCII_NUMERIC_TOKEN_CUE_RE = re.compile(r"[$€£¢%/!?.]")
WORD_SCRIPTS = ("LATIN", "CYRILLIC", "GREEK")
WORD_JOINERS = frozenset("'’-")


def _strip_comments_and_format_chars(text: str) -> str:
    return "".join(ch for ch in _HTML_COMMENT_RE.sub("", text) if unicodedata.category(ch) != "Cf")


def _spoken_characters(line: str) -> int:
    """Count what is actually voiced: no whitespace, comments, Cf, or directions."""
    return len(re.sub(r"\s", "", re.sub(r"（[^）]*）|\([^)]*\)", "", _strip_comments_and_format_chars(line))))


def _is_word_letter(character: str) -> bool:
    return character.isalpha() and any(script in unicodedata.name(character, "") for script in WORD_SCRIPTS)


def _voiced_units(line: str, *, prefer_words: bool = False) -> tuple[int, int]:
    """What a speaker actually pronounces, as (characters, words)."""
    cleaned = _strip_comments_and_format_chars(line)
    text = "".join(
        ch for ch in unicodedata.normalize("NFC", re.sub(r"（[^）]*）|\([^)]*\)", "", cleaned))
        if unicodedata.category(ch) != "Cf"
    )
    characters = words = 0
    digit_runs: list[int] = []
    position, length = 0, len(text)
    while position < length:
        character = text[position]
        if _is_word_letter(character) or character.isdigit():
            end, has_letter, digits = position, False, 0
            while end < length:
                current = text[end]
                if _is_word_letter(current):
                    has_letter = True
                elif unicodedata.category(current).startswith("M"):
                    pass
                elif current.isdigit():
                    digits += 1
                elif not has_letter and digits > 0 and current in ".," and end + 1 < length and text[end + 1].isdigit():
                    pass
                elif not (current in WORD_JOINERS and end + 1 < length and (_is_word_letter(text[end + 1]) or text[end + 1].isdigit())):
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
        not words and not characters and digit_runs
        and _CJK_PUNCT_RE.search(text) is None
        and (prefer_words or _ASCII_NUMERIC_TOKEN_CUE_RE.search(text) is not None)
    ):
        words += len(digit_runs)
    else:
        characters += sum(digit_runs)
    return characters, words


def _readable_characters(body: str) -> int:
    return sum(1 for ch in re.sub(r"\s", "", _strip_comments_and_format_chars(body)) if unicodedata.category(ch)[0] not in "PC")


def _is_voiced(block: Mapping[str, Any]) -> bool:
    kind = block.get("kind")
    return kind == "dialogue" or (kind == "production_tag" and block.get("tag") in VOICED_TAGS)


def _block_text(screenplay: bytes, block: Mapping[str, Any]) -> str | None:
    """Return the block's text directly, or slice legacy byte spans when present."""
    if "byte_start" in block or "byte_end" in block:
        start, end = block.get("byte_start"), block.get("byte_end")
        if (
            isinstance(start, bool) or isinstance(end, bool)
            or not isinstance(start, int) or not isinstance(end, int)
            or not 0 <= start < end <= len(screenplay)
        ):
            return None
        try:
            return screenplay[start:end].decode("utf-8").removeprefix("\ufeff").strip()
        except UnicodeDecodeError:
            return None
    raw = block.get("_text") if isinstance(block.get("_text"), str) else block.get("text")
    return raw.removeprefix("\ufeff").strip() if isinstance(raw, str) else None


def measure(screenplay: bytes, blocks: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """Count the timed material from classified screenplay blocks."""
    dialogue_lines = dialogue_characters = voiced_characters = voiced_words = 0
    voiceover_characters = action_paragraphs = tag_lines = on_screen_text_characters = 0
    untimed_lines = dict.fromkeys(UNTIMED_TAGS, 0)
    unreadable_blocks: list[str] = []

    for block in blocks:
        if "record_type" in block and block.get("record_type") != "block":
            continue
        kind = block.get("kind")
        if kind == "action":
            action_paragraphs += 1
            continue
        if not _is_voiced(block):
            if kind == "production_tag":
                tag_lines += 1
                tag = block.get("tag")
                if tag in untimed_lines:
                    untimed_lines[tag] += 1
                if tag == ON_SCREEN_TEXT_TAG:
                    text = _block_text(screenplay, block)
                    if text is None:
                        unreadable_blocks.append(str(block.get("block_id")))
                    else:
                        on_screen_text_characters += _readable_characters(TAG_PREFIX.sub("", _strip_comments_and_format_chars(text).strip()))
            continue

        text = _block_text(screenplay, block)
        if text is None:
            unreadable_blocks.append(str(block.get("block_id")))
            continue
        spoken = DIALOGUE.match(VOICE_TAG_PREFIX.sub("", _strip_comments_and_format_chars(text).strip()))
        if spoken is None:
            unreadable_blocks.append(str(block.get("block_id")))
            continue
        spoken_line, speaker_label = spoken.group("line"), spoken.group("who")
        prefer_words = spoken.group("colon") == ":" or any(_is_word_letter(ch) for ch in speaker_label)
        dialogue_lines += 1
        characters = _spoken_characters(spoken_line)
        dialogue_characters += characters
        chars_v, words_v = _voiced_units(spoken_line, prefer_words=prefer_words)
        voiced_characters += chars_v
        voiced_words += words_v
        if block.get("tag") == "VO":
            voiceover_characters += characters

    counts: dict[str, Any] = {
        "dialogue_lines": dialogue_lines,
        "dialogue_characters": dialogue_characters,
        "voiced_characters": voiced_characters,
        "voiced_words": voiced_words,
        "voiceover_characters": voiceover_characters,
        "action_paragraphs": action_paragraphs,
        "production_tag_lines": tag_lines,
    }
    if any(untimed_lines.values()):
        counts["untimed_tag_lines"] = {tag: num for tag, num in untimed_lines.items() if num}
    if untimed_lines[ON_SCREEN_TEXT_TAG]:
        counts["on_screen_text_characters"] = on_screen_text_characters
    if unreadable_blocks:
        counts["unreadable_blocks"] = sorted(unreadable_blocks)
    return counts


def _rate(value: Any, allow_zero: bool = False) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    numeric = float(value)
    if not math.isfinite(numeric):
        return None
    return 0.0 if (allow_zero and numeric == 0.0) else (numeric if numeric >= MIN_RATE else None)


def declared_rates(project: Mapping[str, Any] | None) -> dict[str, Any]:
    fmt = project.get("format") if isinstance(project, Mapping) else None
    raw_pacing = fmt.get("pacing") if isinstance(fmt, Mapping) else None
    pacing: Mapping[str, Any] = raw_pacing if isinstance(raw_pacing, Mapping) else {}
    per_char = _rate(pacing.get("spoken_characters_per_second"))
    per_word = _rate(pacing.get("spoken_words_per_second"))
    per_action = _rate(pacing.get("seconds_per_action_paragraph"), allow_zero=True)
    usable = (per_char is not None or per_word is not None) and per_action is not None
    return {
        "declared": usable,
        "spoken_characters_per_second": per_char if usable else None,
        "spoken_words_per_second": per_word if usable else None,
        "seconds_per_action_paragraph": per_action if usable else None,
        "on_screen_text_characters_per_second": _rate(pacing.get("on_screen_text_characters_per_second")),
    }


def accepted_vo_share(counts: Mapping[str, Any], project: Mapping[str, Any] | None) -> dict[str, Any] | None:
    authority = project.get("creator_authority") if isinstance(project, Mapping) else None
    profile = authority.get("rhythm_profile") if isinstance(authority, Mapping) else None
    if not isinstance(profile, Mapping) or profile.get("status") != "accepted":
        return None
    ceiling = profile.get("vo_share_max")
    if isinstance(ceiling, bool) or not isinstance(ceiling, (int, float)):
        return None
    ceiling_val = float(ceiling)
    if not (math.isfinite(ceiling_val) and 0.0 <= ceiling_val <= 1.0) or not counts["dialogue_characters"]:
        return None
    share = counts["voiceover_characters"] / counts["dialogue_characters"]
    return {"share": round(share, 3), "vo_share_max": ceiling_val, "over_max": share > ceiling_val} if math.isfinite(share) else None


def estimate(
    screenplay: bytes,
    blocks: Iterable[Mapping[str, Any]],
    project: Mapping[str, Any] | None = None,
    review: Mapping[str, Any] | None = None,
    target_seconds: float | None = None,
) -> dict[str, Any]:
    counts = measure(screenplay, blocks)
    rates = declared_rates(project)
    target: Any = target_seconds
    if target is None and isinstance(project, Mapping) and isinstance(project.get("format"), Mapping):
        target = project["format"].get("target_seconds_per_episode")

    result: dict[str, Any] = {"counts": counts, "rates": rates, "seconds": None, "target_seconds": _rate(target)}
    if (vo_share := accepted_vo_share(counts, project)) is not None:
        result["vo_share"] = vo_share

    issues = (review or {}).get("source_issue_count")
    has_issues = not isinstance(issues, bool) and isinstance(issues, int) and issues > 0
    unreadable = counts.get("unreadable_blocks") or []
    if has_issues or unreadable:
        entry: dict[str, Any] = {
            "index_review_status": (review or {}).get("review_status"),
            "source_issue_count": issues,
            "needs_human_review": True,
            "unreadable_blocks": unreadable,
            "note": "some of this screenplay could not be classified cleanly, so the counts below cover less than the whole text; resolve the parser issues before reading these seconds as the episode's length",
        }
        if (review or {}).get("issue_codes"):
            entry["issue_codes"] = (review or {})["issue_codes"]
        result["incomplete"] = entry

    untimed = dict(counts.get("untimed_tag_lines") or {})
    if rates["declared"] and rates["on_screen_text_characters_per_second"] is not None:
        untimed.pop(ON_SCREEN_TEXT_TAG, None)
        if untimed:
            counts["untimed_tag_lines"] = dict(untimed)
        else:
            counts.pop("untimed_tag_lines", None)
    if untimed:
        untimed_note = (
            "these production tags take screen time that is not in the seconds; declare format.pacing.on_screen_text_characters_per_second to time on-screen text by its readable characters"
            if ON_SCREEN_TEXT_TAG in untimed
            else "these production tags take screen time that is not in the seconds"
        )
        result["untimed"] = {
            "tag_lines": untimed,
            "note": untimed_note,
        }

    if not rates["declared"]:
        suffix = "the counts above are exact for the classified blocks, which is not all of this screenplay" if "incomplete" in result else "the counts above are still exact"
        result["note"] = f"the project declares no format.pacing rates, so seconds cannot be derived; {suffix}"
        return result

    seconds = counts["action_paragraphs"] * rates["seconds_per_action_paragraph"]
    speech = 0.0
    unpriced: dict[str, int] = {}
    for unit, rate_name in (("voiced_characters", "spoken_characters_per_second"), ("voiced_words", "spoken_words_per_second")):
        if not counts[unit]:
            continue
        if rates[rate_name] is None:
            unpriced[unit] = counts[unit]
        else:
            speech += counts[unit] / rates[rate_name]
    seconds += speech
    if unpriced:
        speech_note = (
            "the project declares no rate for this speech, so seconds, speech_seconds and speech_share cover only the priced speech (speech_partial); declare format.pacing.spoken_words_per_second for words and spoken_characters_per_second for characters"
            if speech > 0
            else "the project declares no rate for this speech, so the seconds leave it out; declare format.pacing.spoken_words_per_second for words and spoken_characters_per_second for characters"
        )
        result["untimed_speech"] = {
            "counts": unpriced,
            "note": speech_note,
        }
    reading = rates["on_screen_text_characters_per_second"]
    reading_seconds = counts["on_screen_text_characters"] / reading if (reading is not None and counts.get("on_screen_text_characters")) else None
    if reading_seconds is not None:
        seconds += reading_seconds

    if not math.isfinite(seconds) or not math.isfinite(speech) or (reading_seconds is not None and not math.isfinite(reading_seconds)):
        result["note"] = "declared format.pacing rates overflowed finite duration calculation; check the project's pacing numbers"
        return result

    if reading_seconds is not None:
        result["on_screen_text_seconds"] = round(reading_seconds, 1)
    result["seconds"] = round(seconds, 1)
    if seconds > 0 and (not unpriced or speech > 0) and math.isfinite(share_ratio := speech / seconds):
        result["speech_seconds"] = round(speech, 1)
        result["speech_share"] = round(share_ratio, 2)
        if unpriced:
            result["speech_partial"] = True
    target_val = result["target_seconds"]
    if target_val:
        delta, delta_ratio = seconds - target_val, (seconds - target_val) / target_val
        if math.isfinite(delta) and math.isfinite(delta_ratio):
            result["delta_seconds"] = round(delta, 1)
            result["delta_ratio"] = round(delta_ratio, 3)
            result["note"] = "informational only: the suite sets no tolerance band, because the right spread depends on the project's own scenes"
        else:
            result["note"] = "declared target_seconds overflowed finite delta calculation; check the episode target length"
    else:
        result["note"] = "no format.target_seconds_per_episode is declared, so there is nothing to compare the estimate against; pass --target-seconds for an episode the episode map gives its own length"
    return result


ACT_MARKER_RE = re.compile(
    r"<!--\s*(?:HỒI|Hồi|hồi|ACT|Act|act)\s*([123])(?:\b[^>-]*)?-->",
    re.IGNORECASE,
)
PERSONALIZATION_HINT_RE = re.compile(r"\[GỢI Ý CHỈNH\]", re.IGNORECASE)


def _split_acts(raw_text: str) -> dict[str, str]:
    matches = list(ACT_MARKER_RE.finditer(raw_text))
    if not matches:
        return {}
    acts: dict[str, str] = {}
    for idx, m in enumerate(matches):
        act_key = f"hoi_{m.group(1)}"
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(raw_text)
        chunk = raw_text[start:end].strip()
        acts[act_key] = (acts.get(act_key, "") + "\n" + chunk).strip()
    return acts


def three_act_qc_report(
    screenplay: bytes,
    blocks: list[dict[str, Any]],
    project: dict[str, Any] | None,
    review: dict[str, Any],
    target_seconds: float | None,
    *,
    words_per_second: float = 2.25,
    seconds_per_action: float = 3.5,
    speakers: list[str] | None = None,
    extra_speakers: list[str] | None = None,
) -> dict[str, Any]:
    """Deterministic Gate 2 (S2) & Gate 3 (C1/C2) metrics for three-act-script-writer."""
    raw_text = screenplay.decode("utf-8")
    effective_project = json.loads(json.dumps(project)) if isinstance(project, dict) else {}
    fmt = effective_project.setdefault("format", {})
    pacing = fmt.setdefault("pacing", {})
    if not pacing.get("spoken_words_per_second"):
        pacing["spoken_words_per_second"] = words_per_second
    if not pacing.get("seconds_per_action_paragraph"):
        pacing["seconds_per_action_paragraph"] = seconds_per_action

    base = estimate(screenplay, blocks, effective_project, review, target_seconds)
    total_sec = float(base.get("seconds") or 0.0)
    target_val = base.get("target_seconds")
    counts = base.get("counts", {})
    voiced_words = int(counts.get("voiced_words") or 0)
    vo_words = 0
    for b in blocks:
        if not _is_voiced(b) or b.get("tag") != "VO":
            continue
        raw_text_b = _block_text(screenplay, b)
        if not raw_text_b:
            continue
        spoken_b = DIALOGUE.match(VOICE_TAG_PREFIX.sub("", _strip_comments_and_format_chars(raw_text_b).strip()))
        if spoken_b is None:
            continue
        spoken_line_b, speaker_label_b = spoken_b.group("line"), spoken_b.group("who")
        prefer_words_b = spoken_b.group("colon") == ":" or any(_is_word_letter(ch) for ch in speaker_label_b)
        _, words_vb = _voiced_units(spoken_line_b, prefer_words=prefer_words_b)
        vo_words += words_vb
    direct_words = max(0, voiced_words - vo_words)

    act_chunks = _split_acts(raw_text)
    first_act_match = ACT_MARKER_RE.search(raw_text)
    preamble = raw_text[: first_act_match.start()] if first_act_match else ""
    cast_header_lines = [
        line.strip()
        for line in preamble.splitlines()
        if CAST_LINE_RE.match(line) is not None
    ]
    cast_prefix = ("\n".join(cast_header_lines) + "\n\n") if cast_header_lines else ""
    acts_summary: dict[str, Any] = {}
    for act_num in ("1", "2", "3"):
        key = f"hoi_{act_num}"
        if key not in act_chunks:
            continue
        act_bytes = ("# EP001 · Act\n\n" + cast_prefix + act_chunks[key] + "\n").encode("utf-8")
        a_blocks, a_review = parse_script_blocks(act_bytes, speakers=speakers, extra_speakers=extra_speakers)
        a_est = estimate(act_bytes, a_blocks, effective_project, a_review, None)
        a_sec = float(a_est.get("seconds") or 0.0)
        a_counts = a_est.get("counts", {})
        acts_summary[key] = {
            "scenes": len({b.get("scene_id") for b in a_blocks if b.get("scene_id")}),
            "voiced_words": int(a_counts.get("voiced_words") or 0),
            "action_paragraphs": int(a_counts.get("action_paragraphs") or 0),
            "seconds": round(a_sec, 1),
            "share_pct": round((a_sec / total_sec) * 100, 1) if total_sec > 0 else 0.0,
        }

    has_three_acts = all(f"hoi_{n}" in acts_summary for n in ("1", "2", "3"))
    s2_act2_longest: bool | None = None
    if has_three_acts:
        s1 = acts_summary["hoi_1"]["seconds"]
        s2 = acts_summary["hoi_2"]["seconds"]
        s3 = acts_summary["hoi_3"]["seconds"]
        s2_act2_longest = s2 > 0 and s2 >= s1 and s2 >= s3

    c1_within_10pct: bool | None = None
    if target_val and base.get("delta_ratio") is not None:
        c1_within_10pct = abs(float(base["delta_ratio"])) <= 0.10

    channel_profile = project.get("channel_profile") if isinstance(project, dict) else None
    channel_locked = isinstance(channel_profile, dict) and channel_profile.get("locked") is True
    c1_channel_band: str = "NO_CHANNEL_LOCK"
    c3_dialogue_gate: str = "NO_CHANNEL_LOCK"
    if channel_locked:
        dur_pol = channel_profile.get("episode_duration_policy") or {}
        min_s = float(dur_pol.get("min_seconds", 600.0))
        max_s = float(dur_pol.get("max_seconds", 1800.0))
        c1_channel_band = "PASS" if (min_s <= total_sec <= max_s) else f"FAIL ({total_sec:.1f}s outside {int(min_s)}-{int(max_s)}s)"
        d_mode = str(channel_profile.get("dialogue_mode") or "direct_film")
        vo_max = float(channel_profile.get("vo_share_max", 0.15))
        vo_ratio = (vo_words / voiced_words) if voiced_words > 0 else 0.0
        if d_mode == "silent":
            c3_dialogue_gate = "PASS" if voiced_words == 0 else f"FAIL (silent mode has {voiced_words} spoken words)"
        else:
            c3_dialogue_gate = "PASS" if (voiced_words > 0 and vo_ratio <= vo_max) else f"FAIL (vo_share {vo_ratio:.2%} > {vo_max:.0%})"

    hint_count = len(PERSONALIZATION_HINT_RE.findall(raw_text))
    base["three_act_qc"] = {
        "has_three_act_markers": has_three_acts,
        "acts": acts_summary,
        "channel_locked": channel_locked,
        "gates": {
            "S2_act2_longest": "PASS" if s2_act2_longest is True else ("FAIL" if s2_act2_longest is False else "MISSING_ACT_MARKERS"),
            "C1_duration_within_10pct": "PASS" if c1_within_10pct is True else ("FAIL" if c1_within_10pct is False else "NO_TARGET_SECONDS"),
            "C1_channel_duration_band": c1_channel_band,
            "C3_dialogue_mode": c3_dialogue_gate,
        },
        "speech_profile": {
            "voiced_words": voiced_words,
            "direct_dialogue_words": direct_words,
            "vo_words": vo_words,
            "direct_dialogue_share_pct": round((direct_words / voiced_words) * 100, 1) if voiced_words > 0 else 0.0,
            "assumed_words_per_second": pacing["spoken_words_per_second"],
            "assumed_seconds_per_action": pacing["seconds_per_action_paragraph"],
        },
        "personalization_hints_count": hint_count,
    }
    return base


def main(argv: list[str] | None = None) -> int:
    parser = VietnameseArgumentParser(description="Ước tính thời lượng kịch bản từ các tốc độ khai báo trong dự án.")
    parser.add_argument("screenplay", nargs="?", type=Path, default=None, help="Đường dẫn tới kịch bản Markdown, có thể dùng thay cho --script.")
    parser.add_argument("--script", type=Path, default=None, help="Đường dẫn tới kịch bản Markdown cần đọc để ước tính trực tiếp.")
    parser.add_argument("--speaker", action="append", default=None, help="Chỉ dùng tên người nói được chỉ định (có thể lặp lại).")
    parser.add_argument("--extra-speaker", action="append", default=None, help="Thêm tên vào danh sách người nói đã khai báo hoặc tìm được (có thể lặp lại).")
    parser.add_argument("--project", type=Path, default=None, help="Tệp short-drama.json chứa format.pacing, target_seconds_per_episode và giới hạn lời dẫn creator_authority.rhythm_profile.vo_share_max nếu đã duyệt.")
    parser.add_argument("--target-seconds", type=float, default=None, help="Thời lượng riêng của tập trong bảng chia tập, được ưu tiên trước format.target_seconds_per_episode.")
    parser.add_argument("--three-act-qc", action="store_true", help="Bật đo kiểm Cổng 2/3 chuẩn three-act-script-writer (tỷ lệ 3 hồi, lệch thời lượng ±10%%, số từ thoại tiếng Việt).")
    parser.add_argument("--words-per-second", type=float, default=2.25, help="Tốc độ đọc tiếng Việt mặc định cho --three-act-qc (mặc định 2.25 từ/giây ~ 135 từ/phút).")
    parser.add_argument("--seconds-per-action", type=float, default=3.5, help="Số giây mặc định mỗi đoạn hành động cho --three-act-qc (mặc định 3.5s).")
    args = parser.parse_args(argv)
    if args.target_seconds is not None and _rate(args.target_seconds) is None:
        raise SystemExit("--target-seconds must be a finite number >= 0.001")
    if args.script is not None and args.screenplay is not None:
        parser.error("pass either --script or positional screenplay, not both")
    source_path = args.script if args.script is not None else args.screenplay
    if source_path is None:
        parser.error("pass --script <Kịch bản.md> or a positional screenplay path")
    if not source_path.is_file():
        raise SystemExit(vi_message(f"screenplay not found: {source_path}"))

    project: dict[str, Any] | None = None
    if args.project is not None:
        if not args.project.is_file():
            raise SystemExit(vi_message(f"project file not found: {args.project}"))
        try:
            loaded_project = json.loads(args.project.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, ValueError) as error:
            raise SystemExit(f"{args.project}: {vi_message(error)}") from error
        if not isinstance(loaded_project, dict):
            raise SystemExit(vi_message(f"{args.project}: project file must be a JSON object"))
        project = loaded_project

    try:
        screenplay = source_path.read_bytes()
        blocks, review = parse_script_blocks(screenplay, speakers=args.speaker, extra_speakers=args.extra_speaker)
    except (OSError, UnicodeDecodeError) as error:
        raise SystemExit(f"{source_path}: {vi_message(error)}") from error

    if args.three_act_qc:
        report = three_act_qc_report(
            screenplay,
            blocks,
            project,
            review,
            args.target_seconds,
            words_per_second=args.words_per_second,
            seconds_per_action=args.seconds_per_action,
            speakers=args.speaker,
            extra_speakers=args.extra_speaker,
        )
    else:
        report = estimate(screenplay, blocks, project, review, args.target_seconds)
    print(json.dumps(report, ensure_ascii=True, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
