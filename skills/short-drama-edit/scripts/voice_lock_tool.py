#!/usr/bin/env python3
"""Công cụ Khóa Giọng Nhân Vật Tầng 2 (Speech-to-Speech qua Seed-VC local).

Giữ nguyên 100% khẩu hình khớp miệng, nhịp thở và cảm xúc diễn xuất từ clip video AI
(Veo 3 / Omni), đồng thời khóa cứng âm sắc nhân vật theo một tệp giọng mẫu gốc
duy nhất (Master Voice) cho toàn bộ tập 10–30 phút và nhiều tập trong cùng kênh.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

MINIMUM_PYTHON = (3, 9)


def default_seed_vc_dir() -> Path:
    env_dir = os.environ.get("SEED_VC_DIR", "").strip()
    if env_dir:
        return Path(env_dir).expanduser()
    return Path.home() / ".local" / "share" / "seed-vc"


def resolve_seed_vc_python(seed_vc_dir: Path) -> Path | None:
    candidates = [
        seed_vc_dir / ".venv" / "bin" / "python",
        seed_vc_dir / ".venv" / "Scripts" / "python.exe",
        seed_vc_dir / "venv" / "bin" / "python",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def probe_duration(path: Path) -> float | None:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe or not path.is_file():
        return None
    result = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "csv=p=0",
            str(path),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if result.returncode != 0:
        return None
    try:
        return round(float(result.stdout.strip()), 3)
    except ValueError:
        return None


def inspect_environment(seed_vc_dir: Path) -> dict[str, Any]:
    ffmpeg_path = shutil.which("ffmpeg")
    ffprobe_path = shutil.which("ffprobe")
    inference_py = seed_vc_dir / "inference.py"
    venv_python = resolve_seed_vc_python(seed_vc_dir)
    missing: list[str] = []
    if not ffmpeg_path:
        missing.append("ffmpeg")
    if not ffprobe_path:
        missing.append("ffprobe")
    if not inference_py.is_file():
        missing.append(f"seed-vc (chưa có {inference_py})")
    if venv_python is None:
        missing.append(f"seed-vc .venv (chưa có môi trường Python trong {seed_vc_dir})")

    return {
        "ready": not missing,
        "ffmpeg": ffmpeg_path,
        "ffprobe": ffprobe_path,
        "seed_vc_dir": str(seed_vc_dir),
        "inference_script": str(inference_py) if inference_py.is_file() else None,
        "seed_vc_python": str(venv_python) if venv_python else None,
        "missing": missing,
        "setup_hint": (
            "Cài repo Plachtaa/seed-vc vào ~/.local/share/seed-vc (hoặc đặt biến SEED_VC_DIR), "
            "tạo .venv Python 3.11 với torch/torchaudio/librosa/soundfile/transformers/descript-audio-codec."
            if missing
            else "Môi trường khóa giọng Speech-to-Speech đã sẵn sàng."
        ),
    }


def extract_wav_segment(
    src: Path,
    dst: Path,
    *,
    start: float | None = None,
    end: float | None = None,
    sample_rate: int = 24000,
    channels: int = 1,
) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("Không tìm thấy ffmpeg trong PATH.")
    if not src.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp nguồn: {src}")
    if start is not None and start < 0:
        raise ValueError("Điểm vào (--start) phải >= 0.")
    if end is not None and start is not None and end <= start:
        raise ValueError("Điểm ra (--end) phải lớn hơn điểm vào (--start).")

    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd = [ffmpeg, "-y", "-v", "error"]
    if start is not None and start > 0:
        cmd += ["-ss", f"{start:.3f}"]
    cmd += ["-i", str(src)]
    if end is not None:
        duration = end - (start or 0.0)
        cmd += ["-t", f"{duration:.3f}"]
    cmd += ["-vn", "-ar", str(sample_rate), "-ac", str(channels), str(dst)]
    subprocess.run(cmd, check=True)


def apply_onset_gate_and_polish(
    src_wav: Path,
    dst_wav: Path,
    *,
    onset_gate: float = 0.0,
    sample_rate: int = 48000,
    channels: int = 2,
) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("Không tìm thấy ffmpeg trong PATH.")
    dur = probe_duration(src_wav) or 0.0
    filters: list[str] = []
    if onset_gate > 0.0:
        filters.append(f"volume='if(lt(t,{onset_gate:.3f}),0,1)':eval=frame")
        filters.append(f"afade=t=in:st={onset_gate:.3f}:d=0.06")
    else:
        filters.append("afade=t=in:st=0:d=0.04")
    filters.append("highpass=f=85")
    if dur > 0.25:
        filters.append(f"afade=t=out:st={max(0.0, dur - 0.12):.3f}:d=0.12")

    dst_wav.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-v",
            "error",
            "-i",
            str(src_wav),
            "-af",
            ",".join(filters),
            "-ar",
            str(sample_rate),
            "-ac",
            str(channels),
            str(dst_wav),
        ],
        check=True,
    )


def build_seed_vc_command(
    seed_vc_python: Path,
    seed_vc_dir: Path,
    source_wav: Path,
    master_wav: Path,
    out_dir: Path,
    *,
    diffusion_steps: int = 35,
    length_adjust: float = 1.0,
    cfg_rate: float = 0.7,
    fp16: bool = False,
) -> list[str]:
    return [
        str(seed_vc_python),
        str(seed_vc_dir / "inference.py"),
        "--source",
        str(source_wav),
        "--target",
        str(master_wav),
        "--output",
        str(out_dir),
        "--diffusion-steps",
        str(diffusion_steps),
        "--length-adjust",
        f"{length_adjust:.3f}",
        "--inference-cfg-rate",
        f"{cfg_rate:.3f}",
        "--fp16",
        "True" if fp16 else "False",
    ]


def cmd_check_env(args: argparse.Namespace) -> int:
    seed_vc_dir = Path(args.seed_vc_dir).expanduser() if args.seed_vc_dir else default_seed_vc_dir()
    report = inspect_environment(seed_vc_dir)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ready"] else 1


def cmd_extract_master(args: argparse.Namespace) -> int:
    clip = Path(args.clip).expanduser().resolve()
    output = Path(args.output).expanduser().resolve()
    extract_wav_segment(
        clip,
        output,
        start=args.start,
        end=args.end,
        sample_rate=args.sample_rate,
        channels=1,
    )
    duration = probe_duration(output)
    payload = {
        "action": "extract-master",
        "character": args.character or output.stem,
        "source_clip": str(clip),
        "master_voice": str(output),
        "start_seconds": args.start or 0.0,
        "end_seconds": args.end,
        "duration_seconds": duration,
        "sample_rate": args.sample_rate,
        "channels": 1,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def cmd_lock(args: argparse.Namespace) -> int:
    source = Path(args.source).expanduser().resolve()
    master = Path(args.master).expanduser().resolve()
    output = Path(args.output).expanduser().resolve()
    seed_vc_dir = Path(args.seed_vc_dir).expanduser() if args.seed_vc_dir else default_seed_vc_dir()

    if not source.is_file():
        print(f"Không tìm thấy tệp nguồn cần khóa giọng: {source}", file=sys.stderr)
        return 2
    if not master.is_file():
        print(f"Không tìm thấy tệp giọng mẫu gốc (Master Voice): {master}", file=sys.stderr)
        return 2
    if args.diffusion_steps < 5 or args.diffusion_steps > 100:
        print("--diffusion-steps phải nằm trong khoảng 5..100.", file=sys.stderr)
        return 2
    if args.onset_gate < 0:
        print("--onset-gate phải >= 0.", file=sys.stderr)
        return 2

    env_report = inspect_environment(seed_vc_dir)
    if args.dry_run:
        plan = {
            "action": "lock",
            "dry_run": True,
            "environment_ready": env_report["ready"],
            "source": str(source),
            "master_voice": str(master),
            "output": str(output),
            "trim": {"start": args.start, "end": args.end},
            "onset_gate_seconds": args.onset_gate,
            "diffusion_steps": args.diffusion_steps,
            "cfg_rate": args.cfg_rate,
            "length_adjust": args.length_adjust,
            "lip_sync_preserved": abs(args.length_adjust - 1.0) < 1e-6,
            "seed_vc_dir": str(seed_vc_dir),
        }
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return 0

    if not env_report["ready"]:
        print(
            "Môi trường Seed-VC chưa sẵn sàng: " + ", ".join(env_report["missing"]),
            file=sys.stderr,
        )
        return 2

    seed_vc_python = Path(env_report["seed_vc_python"])
    with tempfile.TemporaryDirectory(prefix="voice-lock-") as tmp_dir:
        tmp_path = Path(tmp_dir)
        prepared_src = tmp_path / "source_24k.wav"
        vc_out_dir = tmp_path / "vc_out"
        vc_out_dir.mkdir(parents=True, exist_ok=True)

        extract_wav_segment(
            source,
            prepared_src,
            start=args.start,
            end=args.end,
            sample_rate=24000,
            channels=1,
        )
        src_dur = probe_duration(prepared_src)

        cmd = build_seed_vc_command(
            seed_vc_python,
            seed_vc_dir,
            prepared_src,
            master,
            vc_out_dir,
            diffusion_steps=args.diffusion_steps,
            length_adjust=args.length_adjust,
            cfg_rate=args.cfg_rate,
            fp16=args.fp16,
        )
        run_env = {
            **os.environ,
            "HF_HUB_DISABLE_XET": "1",
            "PYTORCH_ENABLE_MPS_FALLBACK": "1",
        }
        subprocess.run(cmd, cwd=str(seed_vc_dir), env=run_env, check=True)

        wav_candidates = sorted(vc_out_dir.glob("*.wav"))
        if not wav_candidates:
            raise RuntimeError("Seed-VC chạy xong nhưng không sinh tệp WAV đầu ra.")
        raw_vc = wav_candidates[-1]

        apply_onset_gate_and_polish(
            raw_vc,
            output,
            onset_gate=args.onset_gate,
            sample_rate=args.output_sample_rate,
            channels=args.output_channels,
        )
        out_dur = probe_duration(output)

    payload = {
        "action": "lock",
        "dry_run": False,
        "source": str(source),
        "master_voice": str(master),
        "output": str(output),
        "source_duration_seconds": src_dur,
        "output_duration_seconds": out_dur,
        "onset_gate_seconds": args.onset_gate,
        "diffusion_steps": args.diffusion_steps,
        "cfg_rate": args.cfg_rate,
        "length_adjust": args.length_adjust,
        "lip_sync_preserved": abs(args.length_adjust - 1.0) < 1e-6,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="voice_lock_tool.py",
        description=(
            "Công cụ Khóa Giọng Nhân Vật Tầng 2 (Speech-to-Speech qua Seed-VC local) — "
            "giữ nguyên 100% khẩu hình khớp miệng từ video Veo 3 và đồng nhất chất giọng toàn tập."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_env = sub.add_parser("check-env", help="Kiểm tra FFmpeg và môi trường Seed-VC cục bộ.")
    p_env.add_argument("--seed-vc-dir", help="Thư mục cài Seed-VC (mặc định ~/.local/share/seed-vc).")
    p_env.set_defaults(func=cmd_check_env)

    p_master = sub.add_parser(
        "extract-master",
        help="Trích tệp giọng mẫu gốc (Master Voice WAV 24kHz mono) từ một clip đã duyệt.",
    )
    p_master.add_argument("--clip", required=True, help="Đường dẫn clip video hoặc âm thanh gốc.")
    p_master.add_argument("--output", required=True, help="Đường dẫn tệp WAV giọng mẫu gốc đích.")
    p_master.add_argument("--character", help="Tên nhân vật để ghi vào báo cáo JSON.")
    p_master.add_argument("--start", type=float, default=None, help="Điểm vào cắt đoạn sạch (giây).")
    p_master.add_argument("--end", type=float, default=None, help="Điểm ra cắt đoạn sạch (giây).")
    p_master.add_argument("--sample-rate", type=int, default=24000, help="Tần số mẫu WAV (mặc định 24000).")
    p_master.set_defaults(func=cmd_extract_master)

    p_lock = sub.add_parser(
        "lock",
        help="Chuyển đổi màu giọng (Speech-to-Speech) của một clip theo Master Voice mà giữ khớp miệng.",
    )
    p_lock.add_argument("--source", required=True, help="Tệp clip video hoặc âm thanh cần khóa giọng.")
    p_lock.add_argument("--master", required=True, help="Tệp WAV giọng mẫu gốc (Master Voice) của nhân vật.")
    p_lock.add_argument("--output", required=True, help="Tệp WAV đầu ra đã khóa giọng.")
    p_lock.add_argument("--start", type=float, default=None, help="Điểm vào khớp điểm cắt dựng (giây).")
    p_lock.add_argument("--end", type=float, default=None, help="Điểm ra khớp điểm cắt dựng (giây).")
    p_lock.add_argument(
        "--onset-gate",
        type=float,
        default=0.0,
        help="Tắt tiếng nhiễu đầu đoạn trước giây mở miệng đầu tiên (giây, mặc định 0.0).",
    )
    p_lock.add_argument(
        "--diffusion-steps",
        type=int,
        default=35,
        help="Số bước khuếch tán Seed-VC (mặc định 35, cân bằng tốc độ và độ tự nhiên).",
    )
    p_lock.add_argument(
        "--cfg-rate",
        type=float,
        default=0.7,
        help="Mức độ bám sát màu giọng Master Voice (mặc định 0.7).",
    )
    p_lock.add_argument(
        "--length-adjust",
        type=float,
        default=1.0,
        help="Hệ số co giãn thời lượng (giữ nguyên 1.0 để khớp miệng 100%).",
    )
    p_lock.add_argument("--fp16", action="store_true", help="Bật FP16 (trên Apple Silicon MPS nên giữ tắt).")
    p_lock.add_argument("--seed-vc-dir", help="Thư mục cài Seed-VC (mặc định ~/.local/share/seed-vc).")
    p_lock.add_argument("--output-sample-rate", type=int, default=48000, help="Tần số mẫu đầu ra (mặc định 48000).")
    p_lock.add_argument("--output-channels", type=int, default=2, help="Số kênh âm thanh đầu ra (mặc định 2).")
    p_lock.add_argument("--dry-run", action="store_true", help="Chỉ kiểm tra tham số và in kế hoạch JSON, không chạy model.")
    p_lock.set_defaults(func=cmd_lock)

    return parser


def main(argv: list[str] | None = None) -> int:
    if sys.version_info < MINIMUM_PYTHON:
        print(
            f"Cần Python {MINIMUM_PYTHON[0]}.{MINIMUM_PYTHON[1]}+ để chạy voice_lock_tool.py.",
            file=sys.stderr,
        )
        return 2
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except (FileNotFoundError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"Lỗi khóa giọng: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
