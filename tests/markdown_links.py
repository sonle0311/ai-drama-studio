"""Đọc liên kết Markdown thực, kể cả đường dẫn tiếng Việt có khoảng trắng."""
import re
from pathlib import Path
from urllib.parse import unquote

LINK = re.compile(r"\[[^\]\n]*\]\((?:<([^>\n]+)>|([^()\n]+))\)")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
INLINE_CODE = re.compile(r"(?P<ticks>`+).*?(?P=ticks)")


def local_links(document: Path) -> list[tuple[str, str]]:
    links = []
    fence = ""
    for line in document.read_text(encoding="utf-8").splitlines():
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and not line[marker.end():].strip():
                fence = ""
            continue
        if marker:
            fence = marker[1]
            continue
        for match in LINK.finditer(INLINE_CODE.sub("code", line)):
            url = (match[1] or match[2]).strip()
            if not url or "://" in url or url.startswith(("mailto:", "#")):
                continue
            target, _, anchor = url.partition("#")
            links.append((unquote(target), unquote(anchor)))
    return links
