#!/usr/bin/env python3
"""Deterministic Video-vs-Script QA/QC helper for short-drama-review.

Inspects generated video clips with FFprobe/FFmpeg, extracts 4-frame contact
sheets for visual review, cross-checks clips against Kịch bản.md / Phân cảnh.md
/ Prompt video.md, generates a structured V1–V7 QA checklist in Thẩm định/, and
verifies whether the episode passes the Script-to-Video QA Gate before editing.

Uses only the Python standard library plus local ffmpeg/ffprobe binaries.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

MINIMUM_PYTHON = (3, 9)
if sys.version_info < MINIMUM_PYTHON:
    raise SystemExit(
        "short-drama-review needs Python {}.{} or newer; this interpreter is {}.{}".format(
            *MINIMUM_PYTHON, sys.version_info.major, sys.version_info.minor
        )
    )

VIDEO_EXTENSIONS = frozenset({".mp4", ".mov", ".mkv", ".webm", ".m4v"})
ALLOWED_VERDICTS = frozenset(
    {"PASS", "TRIM_PASS", "WAIVED", "REGEN_PROMPT", "FIX_ASSET", "PENDING"}
)
PASSING_VERDICTS = frozenset({"PASS", "TRIM_PASS", "WAIVED"})

SHOT_HEADING_RE = re.compile(r"^##\s+(SHOT-[A-Za-z0-9_-]+)(.*)$", re.MULTILINE)
MOTION_HEADING_RE = re.compile(r"^##\s+(MOTION-[A-Za-z0-9_-]+)(.*)$", re.MULTILINE)
SCENE_HEADING_RE = re.compile(
    r"^##\s+((?:[A-Za-z0-9]+-)*?EP(?:[0-9]{3}|[1-9][0-9]{3,})-SC(?:[0-9]{3}|[1-9][0-9]{3,}))\b(.*)$",
    re.MULTILINE,
)
EPISODE_ID_RE = re.compile(r"EP(?:[0-9]{3}|[1-9][0-9]{3,})")
DURATION_FIELD_RE = re.compile(
    r"^[-*]\s*(?:Thời lượng|Duration)\s*[：:]\s*([0-9]+(?:[.,][0-9]+)?)\s*(?:s|giây|sec)?",
    re.MULTILINE | re.IGNORECASE,
)
SOURCE_FIELD_RE = re.compile(
    r"^[-*]\s*(?:Nguồn|Source)\s*[：:]\s*(.+)$",
    re.MULTILINE | re.IGNORECASE,
)
IN_FRAME_FIELD_RE = re.compile(
    r"^[-*]\s*(?:Trong khung|In[- ]frame)\s*[：:]\s*(.+)$",
    re.MULTILINE | re.IGNORECASE,
)
AUDIO_FIELD_RE = re.compile(
    r"^[-*]\s*(?:Âm thanh|Thoại|Sound|Audio)\s*[：:]\s*(.+)$",
    re.MULTILINE | re.IGNORECASE,
)
VERDICT_FIELD_RE = re.compile(
    r"^[-*]\s*(?:Kết luận|Verdict)\s*[：:]\s*([A-Z_]+)\b",
    re.MULTILINE,
)
SCENE_ID_TOKEN_RE = re.compile(
    r"\b(?:[A-Za-z0-9]+-)*?EP(?:[0-9]{3}|[1-9][0-9]{3,})-SC(?:[0-9]{3}|[1-9][0-9]{3,})\b"
)
VIDEO_PATH_TOKEN_RE = re.compile(r"[^\s`\"'()<>]+\.(?:mp4|mov|mkv|webm|m4v)", re.IGNORECASE)


def _finding(code: str, severity: str, shot_id: str, message: str) -> dict[str, str]:
    return {
        "code": code,
        "severity": severity,
        "shot_id": shot_id,
        "message": message,
    }


def _find_binary(name: str) -> str | None:
    return shutil.which(name)


def _parse_ratio(value: str | None) -> float | None:
    if not value or not isinstance(value, str):
        return None
    m = re.fullmatch(r"\s*([1-9][0-9]*)\s*[:/xX]\s*([1-9][0-9]*)\s*", value)
    if not m:
        return None
    return float(m.group(1)) / float(m.group(2))


def _format_ratio(width: int, height: int) -> str:
    if width <= 0 or height <= 0:
        return "unknown"
    divisor = math.gcd(width, height)
    return f"{width // divisor}:{height // divisor}"


def _parse_fps(rate_str: str | None) -> float | None:
    if not rate_str or rate_str in {"0/0", "N/A"}:
        return None
    if "/" in rate_str:
        num_s, den_s = rate_str.split("/", 1)
        try:
            num, den = float(num_s), float(den_s)
            return round(num / den, 3) if den > 0 else None
        except ValueError:
            return None
    try:
        return round(float(rate_str), 3)
    except ValueError:
        return None


def probe_video(path: Path, *, ffprobe_bin: str | None = None) -> dict[str, Any]:
    ffprobe = ffprobe_bin or _find_binary("ffprobe")
    if not ffprobe:
        return {"ok": False, "error": "Không tìm thấy ffprobe trên PATH."}
    if not path.is_file():
        return {"ok": False, "error": f"Không tìm thấy tệp video: {path}"}
    proc = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_format",
            "-show_streams",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if proc.returncode != 0:
        return {"ok": False, "error": proc.stderr.strip() or "ffprobe thất bại."}
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        return {"ok": False, "error": f"Không đọc được JSON từ ffprobe: {exc}"}

    streams = data.get("streams") or []
    fmt = data.get("format") or {}
    vstream = next((s for s in streams if s.get("codec_type") == "video"), None)
    astream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not vstream:
        return {"ok": False, "error": "Tệp không có luồng video hợp lệ."}

    width = int(vstream.get("width") or 0)
    height = int(vstream.get("height") or 0)
    dur_raw = fmt.get("duration") or vstream.get("duration")
    try:
        duration = round(float(dur_raw), 3) if dur_raw is not None else 0.0
    except (TypeError, ValueError):
        duration = 0.0
    if width <= 0 or height <= 0 or duration <= 0:
        return {
            "ok": False,
            "error": f"Thông số video không hợp lệ ({width}x{height}, {duration}s).",
        }

    fps = _parse_fps(vstream.get("avg_frame_rate") or vstream.get("r_frame_rate"))
    return {
        "ok": True,
        "path": str(path),
        "file": path.name,
        "duration_seconds": duration,
        "width": width,
        "height": height,
        "aspect_ratio": _format_ratio(width, height),
        "aspect_float": round(width / height, 4),
        "fps": fps,
        "video_codec": vstream.get("codec_name"),
        "has_audio": astream is not None,
        "audio_codec": astream.get("codec_name") if astream else None,
        "size_bytes": path.stat().st_size,
    }


def extract_contact_sheet(
    video_path: Path,
    out_jpg: Path,
    *,
    tile_width: int = 480,
    ffmpeg_bin: str | None = None,
    ffprobe_bin: str | None = None,
) -> dict[str, Any]:
    info = probe_video(video_path, ffprobe_bin=ffprobe_bin)
    if not info.get("ok"):
        return info
    ffmpeg = ffmpeg_bin or _find_binary("ffmpeg")
    if not ffmpeg:
        return {**info, "contact_sheet": None, "contact_sheet_error": "Không tìm thấy ffmpeg trên PATH."}

    duration = float(info["duration_seconds"])
    edge = min(0.2, duration * 0.05)
    timestamps = [
        round(edge, 3),
        round(duration * 0.35, 3),
        round(duration * 0.65, 3),
        round(max(0.0, duration - max(edge, 0.08)), 3),
    ]
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        frame_files: list[Path] = []
        for idx, ts in enumerate(timestamps):
            frame_out = Path(td) / f"f{idx}.jpg"
            proc = subprocess.run(
                [
                    ffmpeg,
                    "-y",
                    "-v",
                    "error",
                    "-ss",
                    f"{ts:.3f}",
                    "-i",
                    str(video_path),
                    "-frames:v",
                    "1",
                    "-vf",
                    f"scale={tile_width}:-2",
                    "-q:v",
                    "3",
                    str(frame_out),
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            if proc.returncode != 0 or not frame_out.is_file():
                # Retry from timestamp 0 as fallback on very short clips
                fallback = subprocess.run(
                    [
                        ffmpeg,
                        "-y",
                        "-v",
                        "error",
                        "-i",
                        str(video_path),
                        "-frames:v",
                        "1",
                        "-vf",
                        f"scale={tile_width}:-2",
                        "-q:v",
                        "3",
                        str(frame_out),
                    ],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    check=False,
                )
                if fallback.returncode != 0 or not frame_out.is_file():
                    return {
                        **info,
                        "contact_sheet": None,
                        "contact_sheet_error": proc.stderr.strip() or "Không trích được khung hình.",
                    }
            frame_files.append(frame_out)

        cmd = [ffmpeg, "-y", "-v", "error"]
        for fp in frame_files:
            cmd.extend(["-i", str(fp)])
        cmd.extend(
            [
                "-filter_complex",
                f"hstack=inputs={len(frame_files)}",
                "-q:v",
                "3",
                str(out_jpg),
            ]
        )
        merged = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", check=False)
        if merged.returncode != 0 or not out_jpg.is_file():
            return {
                **info,
                "contact_sheet": None,
                "contact_sheet_error": merged.stderr.strip() or "Không ghép được contact sheet.",
            }
    return {
        **info,
        "timestamps": timestamps,
        "contact_sheet": str(out_jpg),
    }


def _find_project_and_episode(target: Path, episode: str | None) -> tuple[Path, Path, str]:
    resolved = target.expanduser().resolve()
    if resolved.is_file():
        resolved = resolved.parent

    # Check if target is already an episode directory
    if EPISODE_ID_RE.fullmatch(resolved.name):
        ep_id = resolved.name
        project_root = resolved.parent.parent if (resolved.parent.parent / "short-drama.json").is_file() else resolved.parent
        return project_root, resolved, ep_id

    # Locate project root walking upwards
    project_root = resolved
    for candidate in (resolved, *resolved.parents):
        if (candidate / "short-drama.json").is_file():
            project_root = candidate
            break

    ep_id = (episode or "EP001").strip()
    if not EPISODE_ID_RE.fullmatch(ep_id):
        raise ValueError(f"Mã tập không hợp lệ: {ep_id} (dùng dạng EP001).")

    for ep_parent in ("Tập phim", "episodes"):
        ep_dir = project_root / ep_parent / ep_id
        if ep_dir.is_dir():
            return project_root, ep_dir, ep_id
    return project_root, project_root / "Tập phim" / ep_id, ep_id


def _split_sections(text: str, heading_re: re.Pattern[str]) -> list[tuple[str, str, str]]:
    matches = list(heading_re.finditer(text))
    sections: list[tuple[str, str, str]] = []
    for idx, m in enumerate(matches):
        sec_id = m.group(1).strip()
        title_rest = m.group(2).strip().lstrip("·-–—: ").strip()
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        sections.append((sec_id, title_rest, text[start:end].strip()))
    return sections


def _parse_scenes(screenplay_path: Path) -> dict[str, dict[str, str]]:
    if not screenplay_path.is_file():
        return {}
    text = screenplay_path.read_text(encoding="utf-8")
    scenes: dict[str, dict[str, str]] = {}
    for scene_id, title, body in _split_sections(text, SCENE_HEADING_RE):
        inner_lines = [
            line.strip()
            for line in body.splitlines()
            if re.search(r"(?:Bên trong|Bên ngoài)\s*(?:[：:]|—|--)", line, re.IGNORECASE)
        ]
        summary_lines = [
            line.strip()
            for line in body.splitlines()
            if line.strip() and not line.strip().startswith("<!--")
        ][:4]
        scenes[scene_id] = {
            "heading": title,
            "excerpt": " / ".join(summary_lines)[:260],
            "acting_cues": " | ".join(inner_lines)[:220],
        }
    return scenes


def _parse_storyboard_shots(storyboard_path: Path) -> list[dict[str, Any]]:
    if not storyboard_path.is_file():
        return []
    text = storyboard_path.read_text(encoding="utf-8")
    shots: list[dict[str, Any]] = []
    for shot_id, title, body in _split_sections(text, SHOT_HEADING_RE):
        dur_m = DURATION_FIELD_RE.search(body)
        planned_sec = float(dur_m.group(1).replace(",", ".")) if dur_m else None
        src_m = SOURCE_FIELD_RE.search(body)
        src_text = src_m.group(1).strip() if src_m else ""
        scene_ids = SCENE_ID_TOKEN_RE.findall(src_text or body)
        in_frame_m = IN_FRAME_FIELD_RE.search(body)
        audio_m = AUDIO_FIELD_RE.search(body)
        audio_text = audio_m.group(1).strip() if audio_m else ""
        shots.append(
            {
                "shot_id": shot_id,
                "title": title,
                "scene_id": scene_ids[0] if scene_ids else "",
                "planned_seconds": planned_sec,
                "in_frame": in_frame_m.group(1).strip() if in_frame_m else "",
                "audio_note": audio_text,
            }
        )
    return shots


def _parse_motion_video_hints(video_prompts_path: Path) -> dict[str, str]:
    if not video_prompts_path.is_file():
        return {}
    text = video_prompts_path.read_text(encoding="utf-8")
    hints: dict[str, str] = {}
    for motion_id, _, body in _split_sections(text, MOTION_HEADING_RE):
        shot_match = re.search(r"\b(SHOT-[A-Za-z0-9_-]+)\b", body)
        shot_key = shot_match.group(1) if shot_match else motion_id.replace("MOTION-", "SHOT-", 1)
        vid_match = VIDEO_PATH_TOKEN_RE.search(body)
        if vid_match:
            hints[shot_key] = vid_match.group(0)
    return hints


def _discover_episode_videos(episode_dir: Path) -> list[Path]:
    found: list[Path] = []
    for rel in (
        Path("Kết quả sản xuất/Video"),
        Path("Kết quả sản xuất/videos"),
        Path("Kết quả sản xuất/clips"),
        Path("production/videos"),
        Path("production/clips"),
    ):
        folder = episode_dir / rel
        if folder.is_dir():
            for path in sorted(folder.rglob("*")):
                if path.is_file() and path.suffix.lower() in VIDEO_EXTENSIONS:
                    found.append(path)
    return found


def _match_video_for_shot(
    shot_id: str,
    shot_index: int,
    project_root: Path,
    episode_dir: Path,
    motion_hints: dict[str, str],
    discovered_videos: list[Path],
) -> Path | None:
    hinted = motion_hints.get(shot_id)
    if hinted:
        for base in (episode_dir, project_root):
            candidate = (base / hinted).resolve()
            if candidate.is_file():
                return candidate
    shot_lower = shot_id.lower()
    for vid in discovered_videos:
        if shot_lower in vid.stem.lower():
            return vid
    num_m = re.search(r"(\d+)$", shot_id)
    if num_m:
        num_int = int(num_m.group(1))
        patterns = (
            f"{num_int:03d}",
            f"{num_int:02d}",
            f"shot-{num_int:03d}",
            f"shot_{num_int:03d}",
            f"shot-{num_int:02d}",
            f"shot_{num_int:02d}",
            f"canh-{num_int:02d}",
            f"clip-{num_int:02d}",
        )
        for vid in discovered_videos:
            stem = vid.stem.lower()
            if any(stem == p or stem.startswith(p + "-") or stem.startswith(p + "_") or stem.endswith("-" + p) or stem.endswith("_" + p) for p in patterns):
                return vid
    if len(discovered_videos) == 1 and shot_index == 0:
        return discovered_videos[0]
    return None


def _existing_verdicts(report_path: Path) -> dict[str, dict[str, str]]:
    if not report_path.is_file():
        return {}
    text = report_path.read_text(encoding="utf-8")
    saved: dict[str, dict[str, str]] = {}
    for shot_id, _, body in _split_sections(text, SHOT_HEADING_RE):
        vm = VERDICT_FIELD_RE.search(body)
        trim_m = re.search(r"^[-*]\s*Điểm cắt sạch gợi ý\s*[：:]\s*(.+)$", body, re.MULTILINE)
        note_m = re.search(r"^[-*]\s*Ghi chú sửa\s*[：:]\s*(.+)$", body, re.MULTILINE)
        saved[shot_id] = {
            "verdict": vm.group(1).strip() if vm else "PENDING",
            "trim": trim_m.group(1).strip() if trim_m else "",
            "note": note_m.group(1).strip() if note_m else "",
        }
    return saved


def _render_qa_report(
    *,
    episode_id: str,
    project_title: str,
    expected_aspect: str,
    dialogue_mode: str,
    rows: list[dict[str, Any]],
    existing: dict[str, dict[str, str]],
) -> str:
    lines = [
        f"# Báo cáo QC/QA Video Đối chiếu Kịch bản · {episode_id}",
        "",
        f"- Dự án: **{project_title}**",
        f"- Tỷ lệ khung chuẩn: `{expected_aspect}` · Hình thức thoại kênh: `{dialogue_mode}`",
        "- Quy tắc cổng: **Mọi cú máy phải đạt `PASS`, `TRIM_PASS` hoặc `WAIVED` thì mới được sang `short-drama-edit` dựng bản cuối.**",
        "- Giá trị `- Kết luận:` hợp lệ: `PASS` | `TRIM_PASS` | `WAIVED` | `REGEN_PROMPT` | `FIX_ASSET` | `PENDING`.",
        "",
    ]
    for row in rows:
        shot_id = row["shot_id"]
        prev = existing.get(shot_id, {})
        verdict = prev.get("verdict") or "PENDING"
        # Auto-downgrade to PENDING if a previously reviewed clip now has a technical blocker
        has_blocker = any(f["severity"] == "blocker" for f in row["findings"])
        if has_blocker and verdict in PASSING_VERDICTS:
            verdict = "PENDING"
        lines.append(f"## {shot_id} · {row['title'] or 'Cú máy'}")
        lines.append(f"- Cảnh nguồn: `{row['scene_id'] or 'chưa gắn'}`")
        if row.get("scene_excerpt"):
            lines.append(f"- Trích kịch bản: {row['scene_excerpt']}")
        if row.get("acting_cues"):
            lines.append(f"- Diễn xuất (Bên trong → Bên ngoài): {row['acting_cues']}")
        if row.get("in_frame"):
            lines.append(f"- Trong khung (Blocking): {row['in_frame']}")
        lines.append(f"- Tệp video: `{row['clip_rel'] or 'CHƯA CÓ'}`")
        if row.get("probe"):
            p = row["probe"]
            lines.append(
                f"- Thông số kỹ thuật: `{p['width']}x{p['height']}` (`{p['aspect_ratio']}`), "
                f"`{p['duration_seconds']}s` (dự kiến: `{row['planned_seconds'] or '?'}s`), "
                f"FPS `{p['fps'] or '?'}`, Audio: `{'Có' if p['has_audio'] else 'Không'}`"
            )
        if row.get("contact_sheet_rel"):
            lines.append(f"- Bảng 4 khung duyệt mắt: `{row['contact_sheet_rel']}`")
        if row["findings"]:
            codes = ", ".join(f"`{f['code']}` ({f['message']})" for f in row["findings"])
            lines.append(f"- Cảnh báo kỹ thuật tự động: {codes}")
        else:
            lines.append("- Cảnh báo kỹ thuật tự động: Không có")
        lines.append("- Kiểm tra đối chiếu kịch bản (V1–V7):")
        lines.append("  - [ ] **V1 Hành động kịch bản:** Đúng chuỗi Mở đầu → Hành động → Kết thúc của cảnh nguồn")
        lines.append("  - [ ] **V2 Diễn xuất Nội → Ngoại:** Biểu cảm, cử chỉ khớp `Bên trong / Bên ngoài`, không đơ")
        lines.append("  - [ ] **V3 Đồng nhất nhân vật & áo:** Đúng mặt, tuổi, trang phục đã khóa; không biến dạng tay/mặt")
        lines.append("  - [ ] **V4 Blocking & Trong khung:** Đúng trái/phải, trục nhìn 180°, không chèn vật/người ngoài khung")
        lines.append("  - [ ] **V5 Ánh sáng & Liên tục cảnh:** Khớp tông màu và hướng sáng với cú liền kề")
        lines.append("  - [ ] **V6 Âm thanh & Sạch chữ:** Đúng thoại/SFX nổi bật, không dính chữ lỗi/watermark rác")
        lines.append("  - [ ] **V7 Đệm cắt dựng mượt:** Có đoạn sạch dùng được sau khi cắt bỏ 0.3–0.6s đầu/đuôi bị đơ")
        lines.append(f"- Kết luận: {verdict}")
        lines.append(f"- Điểm cắt sạch gợi ý: {prev.get('trim') or '0.35 – <tự điền>'}")
        lines.append(f"- Ghi chú sửa: {prev.get('note') or 'Không'}")
        lines.append("")
    return "\n".join(lines)


def audit_episode(
    target: Path,
    *,
    episode: str | None = None,
    do_extract_frames: bool = False,
    write_report: bool = False,
    report_out: Path | None = None,
    tile_width: int = 480,
) -> dict[str, Any]:
    project_root, episode_dir, ep_id = _find_project_and_episode(target, episode)
    project_meta: dict[str, Any] = {}
    project_json = project_root / "short-drama.json"
    if project_json.is_file():
        project_meta = json.loads(project_json.read_text(encoding="utf-8"))

    expected_aspect = str((project_meta.get("format") or {}).get("aspect_ratio") or "16:9")
    expected_ratio_val = _parse_ratio(expected_aspect)
    ch_profile = project_meta.get("channel_profile") or {}
    dialogue_mode = str(ch_profile.get("dialogue_mode") or "direct_film")
    project_title = str(project_meta.get("title") or project_root.name)

    scenes = _parse_scenes(episode_dir / "Kịch bản.md")
    shots = _parse_storyboard_shots(episode_dir / "Phân cảnh.md")
    motion_hints = _parse_motion_video_hints(episode_dir / "Prompt video.md")
    discovered_videos = _discover_episode_videos(episode_dir)

    if not shots and discovered_videos:
        # Allow auditing standalone clips even before Phân cảnh.md is populated
        shots = [
            {
                "shot_id": f"SHOT-{ep_id}-{idx:03d}",
                "title": vid.stem,
                "scene_id": "",
                "planned_seconds": None,
                "in_frame": "",
                "audio_note": "",
            }
            for idx, vid in enumerate(discovered_videos, start=1)
        ]

    reviews_root = project_root / ("reviews" if (project_root / "reviews").is_dir() and not (project_root / "Thẩm định").is_dir() else "Thẩm định")
    frames_dir = reviews_root / "frames" / ep_id

    rows: list[dict[str, Any]] = []
    all_findings: list[dict[str, str]] = []
    ffprobe_bin = _find_binary("ffprobe")
    ffmpeg_bin = _find_binary("ffmpeg")

    for idx, shot in enumerate(shots):
        shot_id = shot["shot_id"]
        scene_meta = scenes.get(shot["scene_id"], {})
        clip_path = _match_video_for_shot(
            shot_id, idx, project_root, episode_dir, motion_hints, discovered_videos
        )
        findings: list[dict[str, str]] = []
        probe_info: dict[str, Any] | None = None
        contact_rel: str | None = None

        if clip_path is None:
            findings.append(
                _finding("MISSING_CLIP", "blocker", shot_id, "Chưa có tệp video cho cú máy này.")
            )
        else:
            if do_extract_frames:
                sheet_out = frames_dir / f"{shot_id}.contact.jpg"
                probe_info = extract_contact_sheet(
                    clip_path,
                    sheet_out,
                    tile_width=tile_width,
                    ffmpeg_bin=ffmpeg_bin,
                    ffprobe_bin=ffprobe_bin,
                )
                if probe_info.get("contact_sheet"):
                    contact_rel = Path(probe_info["contact_sheet"]).relative_to(project_root).as_posix()
            else:
                probe_info = probe_video(clip_path, ffprobe_bin=ffprobe_bin)

            if not probe_info.get("ok"):
                findings.append(
                    _finding(
                        "MEDIA_INVALID",
                        "blocker",
                        shot_id,
                        str(probe_info.get("error") or "Video không hợp lệ."),
                    )
                )
            else:
                actual_ratio = float(probe_info["aspect_float"])
                if expected_ratio_val and abs(actual_ratio - expected_ratio_val) / expected_ratio_val > 0.05:
                    findings.append(
                        _finding(
                            "ASPECT_RATIO_MISMATCH",
                            "blocker",
                            shot_id,
                            f"Tỷ lệ khung thực tế {probe_info['aspect_ratio']} ({probe_info['width']}x{probe_info['height']}) lệch chuẩn {expected_aspect}.",
                        )
                    )
                actual_dur = float(probe_info["duration_seconds"])
                planned = shot.get("planned_seconds")
                if planned is not None and planned > 0:
                    if actual_dur + 0.5 < planned:
                        findings.append(
                            _finding(
                                "DURATION_DRIFT",
                                "major",
                                shot_id,
                                f"Clip ngắn hơn phân cảnh ({actual_dur:.2f}s < dự kiến {planned:.2f}s).",
                            )
                        )
                    elif actual_dur > max(planned * 2.5, 12.0):
                        findings.append(
                            _finding(
                                "DURATION_DRIFT",
                                "minor",
                                shot_id,
                                f"Clip dài bất thường so với phân cảnh ({actual_dur:.2f}s vs dự kiến {planned:.2f}s).",
                            )
                        )
                    elif actual_dur < planned + 0.4:
                        findings.append(
                            _finding(
                                "TRIM_BUFFER_SHORT",
                                "minor",
                                shot_id,
                                f"Đệm cắt đầu/đuôi AI mỏng ({actual_dur:.2f}s cho cú dự kiến {planned:.2f}s).",
                            )
                        )
                audio_note = (shot.get("audio_note") or "").lower()
                wants_audio = dialogue_mode != "silent" and bool(audio_note) and not any(
                    k in audio_note for k in ("không âm", "im lặng", "silent", "mute")
                )
                if wants_audio and not probe_info.get("has_audio"):
                    findings.append(
                        _finding(
                            "AUDIO_MISSING",
                            "major",
                            shot_id,
                            "Phân cảnh yêu cầu âm thanh/thoại nhưng clip không có luồng audio.",
                        )
                    )

        all_findings.extend(findings)
        clip_rel = None
        if clip_path is not None:
            try:
                clip_rel = clip_path.resolve().relative_to(project_root.resolve()).as_posix()
            except ValueError:
                clip_rel = str(clip_path)

        rows.append(
            {
                "shot_id": shot_id,
                "title": shot["title"],
                "scene_id": shot["scene_id"],
                "scene_excerpt": scene_meta.get("excerpt", ""),
                "acting_cues": scene_meta.get("acting_cues", ""),
                "in_frame": shot["in_frame"],
                "planned_seconds": shot["planned_seconds"],
                "clip_rel": clip_rel,
                "probe": probe_info if (probe_info and probe_info.get("ok")) else None,
                "contact_sheet_rel": contact_rel,
                "findings": findings,
            }
        )

    report_path_str: str | None = None
    if write_report:
        target_report = report_out.expanduser().resolve() if report_out else (reviews_root / f"QA-video-{ep_id}.md")
        target_report.parent.mkdir(parents=True, exist_ok=True)
        existing = _existing_verdicts(target_report)
        rendered = _render_qa_report(
            episode_id=ep_id,
            project_title=project_title,
            expected_aspect=expected_aspect,
            dialogue_mode=dialogue_mode,
            rows=rows,
            existing=existing,
        )
        target_report.write_text(rendered, encoding="utf-8")
        report_path_str = str(target_report)

    blockers = [f for f in all_findings if f["severity"] == "blocker"]
    return {
        "project_root": str(project_root),
        "episode": ep_id,
        "expected_aspect_ratio": expected_aspect,
        "shot_count": len(rows),
        "matched_clips": sum(1 for r in rows if r["clip_rel"] is not None),
        "blocker_count": len(blockers),
        "finding_count": len(all_findings),
        "technical_pass": len(blockers) == 0 and len(rows) > 0,
        "report_path": report_path_str,
        "findings": all_findings,
        "shots": rows,
    }


def verify_qa_gate(report_path: Path) -> dict[str, Any]:
    path = report_path.expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Không tìm thấy báo cáo QA video: {path}")
    text = path.read_text(encoding="utf-8")
    sections = _split_sections(text, SHOT_HEADING_RE)
    counts: dict[str, int] = {k: 0 for k in sorted(ALLOWED_VERDICTS)}
    counts["INVALID"] = 0
    blockers: list[dict[str, str]] = []

    for shot_id, _, body in sections:
        vm = VERDICT_FIELD_RE.search(body)
        verdict = vm.group(1).strip() if vm else "PENDING"
        if verdict not in ALLOWED_VERDICTS:
            counts["INVALID"] += 1
            blockers.append(
                _finding("QA_FAILED", "blocker", shot_id, f"Giá trị kết luận không hợp lệ: {verdict}.")
            )
            continue
        counts[verdict] += 1
        if verdict == "PENDING":
            blockers.append(
                _finding("QA_PENDING", "blocker", shot_id, "Cú máy chưa được xem khung hình và kết luận.")
            )
        elif verdict not in PASSING_VERDICTS:
            blockers.append(
                _finding("QA_FAILED", "blocker", shot_id, f"Cú máy chưa đạt cổng QA ({verdict}).")
            )

    total = len(sections)
    gate_passed = total > 0 and len(blockers) == 0
    return {
        "report_path": str(path),
        "total_shots": total,
        "counts": counts,
        "gate_passed": gate_passed,
        "ready_for_edit": gate_passed,
        "blockers": blockers,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Công cụ QC/QA video đối chiếu kịch bản (trích 4 khung/clip, đo FFprobe, lập và xác nhận cổng QA)."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    ext = sub.add_parser(
        "extract-frames",
        help="Đo FFprobe và trích bảng contact sheet 4 khung hình/clip để duyệt mắt.",
    )
    ext.add_argument("target", type=Path, help="Tệp video hoặc thư mục chứa các clip video.")
    ext.add_argument("--out-dir", type=Path, default=None, help="Thư mục lưu ảnh contact sheet.")
    ext.add_argument("--tile-width", type=int, default=480, help="Chiều rộng mỗi khung trong dải 4 khung (mặc định 480px).")

    aud = sub.add_parser(
        "audit",
        help="Đối chiếu kỹ thuật & độ phủ cú máy giữa Kịch bản.md / Phân cảnh.md và clip đã gen.",
    )
    aud.add_argument("target", type=Path, nargs="?", default=Path("."), help="Thư mục dự án hoặc thư mục tập EP001.")
    aud.add_argument("--episode", default=None, help="Mã tập (ví dụ EP001) khi truyền thư mục gốc dự án.")
    aud.add_argument("--extract-frames", action="store_true", help="Tự động trích contact sheet 4 khung vào Thẩm định/frames/<EP>/.")
    aud.add_argument("--write-report", action="store_true", help="Ghi/cập nhật phiếu Thẩm định/QA-video-<EP>.md (bảo toàn kết luận cũ).")
    aud.add_argument("--report-out", type=Path, default=None, help="Đường dẫn tùy chọn cho báo cáo QA.")
    aud.add_argument("--tile-width", type=int, default=480, help="Chiều rộng mỗi ô khung hình (mặc định 480px).")

    gate = sub.add_parser(
        "verify-gate",
        help="Kiểm tra toàn bộ cú máy trong Thẩm định/QA-video-<EP>.md đã đạt cổng để sang bước dựng phim chưa.",
    )
    gate.add_argument("report", type=Path, help="Đường dẫn tệp QA-video-<EP>.md.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "extract-frames":
            target = args.target.expanduser().resolve()
            if target.is_file():
                videos = [target]
                out_dir = (args.out_dir or target.parent / "qa-frames").expanduser().resolve()
            elif target.is_dir():
                videos = [p for p in sorted(target.iterdir()) if p.is_file() and p.suffix.lower() in VIDEO_EXTENSIONS]
                out_dir = (args.out_dir or target / "qa-frames").expanduser().resolve()
            else:
                raise FileNotFoundError(f"Không tìm thấy đường dẫn: {target}")
            clips = [
                extract_contact_sheet(v, out_dir / f"{v.stem}.contact.jpg", tile_width=args.tile_width)
                for v in videos
            ]
            payload = {
                "count": len(clips),
                "out_dir": str(out_dir),
                "clips": clips,
            }
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0 if all(c.get("ok") and c.get("contact_sheet") for c in clips) and len(clips) > 0 else 1

        if args.command == "audit":
            result = audit_episode(
                args.target,
                episode=args.episode,
                do_extract_frames=args.extract_frames,
                write_report=args.write_report,
                report_out=args.report_out,
                tile_width=args.tile_width,
            )
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0 if result["technical_pass"] else 1

        if args.command == "verify-gate":
            result = verify_qa_gate(args.report)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0 if result["gate_passed"] else 1
    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"Lỗi: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
