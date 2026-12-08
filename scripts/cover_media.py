#!/usr/bin/env python3
"""Probe media, sample video evidence, extract a frame, and verify cover ratios.

Requires FFmpeg/ffprobe on PATH, or explicit --ffmpeg / --ffprobe paths.
Only video evidence/contact sheets are rendered here; cover design and portrait
retouching belong in the image-generation tool. Existing outputs are not replaced.
"""

import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys


class MediaError(Exception):
    """An expected user-facing media or filesystem error."""


def emit(value):
    print(json.dumps(value, ensure_ascii=False, indent=2))


def executable(value, name):
    found = shutil.which(value)
    if found:
        return found
    if Path(value).is_file():
        return str(Path(value).resolve())
    raise MediaError(f"{name} not found. Install FFmpeg or pass --{name} PATH.")


def run(argv, timeout=120):
    try:
        result = subprocess.run(
            argv, capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=timeout, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise MediaError(f"Cannot run {Path(argv[0]).name}: {exc}") from exc
    if result.returncode:
        detail = "\n".join(result.stderr.strip().splitlines()[-4:])
        raise MediaError(f"{Path(argv[0]).name} failed: {detail or result.returncode}")
    return result


def input_file(value):
    path = Path(value).expanduser().resolve()
    if not path.is_file():
        raise MediaError(f"Input file not found: {path}")
    return path


def unused_output(value):
    path = Path(value).expanduser().absolute()
    if path.exists() or path.is_symlink():
        raise MediaError(f"Output already exists; choose a new path: {path}")
    path = path.resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def number(value):
    try:
        result = float(value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError):
        return None


def rate(value):
    try:
        return float(Fraction(value))
    except (ValueError, ZeroDivisionError, TypeError):
        return None


def probe(path, ffprobe):
    raw = run([
        ffprobe, "-v", "error", "-show_entries",
        "format=duration,start_time,format_name:stream=index,codec_type,width,height,"
        "avg_frame_rate,r_frame_rate,duration,start_time", "-of", "json", str(path),
    ], timeout=30)
    data = json.loads(raw.stdout)
    video = next((s for s in data.get("streams", [])
                  if s.get("codec_type") == "video" and s.get("width")), None)
    if video is None:
        raise MediaError(f"No video/image stream found: {path}")
    width, height = int(video["width"]), int(video["height"])
    divisor = math.gcd(width, height)
    info = data.get("format", {})
    return {
        "input": str(path), "width": width, "height": height,
        "aspect_ratio": f"{width // divisor}:{height // divisor}",
        "duration_seconds": number(info.get("duration", video.get("duration"))),
        "start_time_seconds": number(info.get("start_time", video.get("start_time"))),
        "fps": rate(video.get("avg_frame_rate")) or rate(video.get("r_frame_rate")),
        "format": info.get("format_name"),
    }


def extract_frame(video, timestamp, output, ffmpeg):
    result = run([
        ffmpeg, "-hide_banner", "-nostdin", "-loglevel", "info", "-copyts",
        "-ss", f"{timestamp:.6f}", "-i", str(video), "-map", "0:v:0", "-an",
        "-vf", "showinfo", "-frames:v", "1", "-fps_mode", "passthrough",
        "-q:v", "2", "-n", str(output),
    ])
    if not output.is_file() or output.stat().st_size == 0:
        raise MediaError(f"No frame was produced at {timestamp:g} seconds.")
    match = re.search(r"\bpts_time:\s*([-+\d.eE]+)", result.stderr)
    return number(match.group(1)) if match else None


def video_duration(info):
    duration = info["duration_seconds"]
    if duration is None or duration <= 0:
        raise MediaError("A positive video duration is required for this command.")
    return duration


def command(args):
    ffprobe = executable(getattr(args, "ffprobe", "ffprobe"), "ffprobe")
    source = input_file(args.input if args.action == "probe" else
                        args.image if args.action == "check" else args.video)
    info = probe(source, ffprobe)
    if args.action == "probe":
        emit(info)
        return 0
    if args.action == "check":
        horizontal, vertical = args.ratio
        matches = info["width"] * vertical == info["height"] * horizontal
        emit({**info, "expected_ratio": f"{horizontal}:{vertical}", "matches": matches})
        return 0 if matches else 1

    ffmpeg = executable(getattr(args, "ffmpeg", "ffmpeg"), "ffmpeg")
    duration = video_duration(info)
    if args.action == "frame":
        if args.timestamp >= duration:
            raise MediaError(f"Timestamp must be less than video duration ({duration:g}s).")
        output = unused_output(args.output)
        pts = extract_frame(source, args.timestamp, output, ffmpeg)
        emit({"output": str(output), "requested_timestamp_seconds": args.timestamp,
              "source_pts_seconds": pts})
        return 0

    out = Path(args.output_dir).expanduser().resolve()
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise MediaError(f"Output directory must be new or empty: {out}")
    out.mkdir(parents=True, exist_ok=True)
    frames = out / "frames"
    frames.mkdir()
    # Leave a frame-sized margin from EOF to avoid an empty final extraction.
    last = max(0.0, duration - max(0.1, 1.0 / (info["fps"] or 25)))
    records = []
    for index in range(args.count):
        timestamp = round(last * index / (args.count - 1), 6) if args.count > 1 else 0.0
        frame = frames / f"frame-{index + 1:03d}.jpg"
        pts = extract_frame(source, timestamp, frame, ffmpeg)
        records.append({
            "index": index + 1, "row": index // args.columns + 1,
            "column": index % args.columns + 1,
            "requested_timestamp_seconds": timestamp, "source_pts_seconds": pts,
            "file": frame.relative_to(out).as_posix(),
        })
    rows = math.ceil(args.count / args.columns)
    contact = out / "contact-sheet.jpg"
    run([
        ffmpeg, "-hide_banner", "-nostdin", "-loglevel", "error",
        "-framerate", "1", "-start_number", "1", "-i", str(frames / "frame-%03d.jpg"),
        "-vf", f"scale={args.thumb_width}:-2,tile={args.columns}x{rows}:"
        f"nb_frames={args.count}:padding=8:margin=8:color=black",
        "-frames:v", "1", "-q:v", "2", "-n", str(contact),
    ])
    manifest = {
        "source": info, "contact_sheet": contact.name,
        "layout": {"columns": args.columns, "rows": rows, "order": "row-major"},
        "timestamp_note": "requested_timestamp_seconds is the seek offset; "
                          "source_pts_seconds is the selected frame's original presentation timestamp.",
        "frames": records,
    }
    manifest_path = out / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    emit({"output_dir": str(out), "count": len(records),
          "contact_sheet": str(contact), "manifest": str(manifest_path)})
    return 0


def positive_integer(value):
    try:
        parsed = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be a positive integer") from exc
    if parsed < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return parsed


def timestamp_value(value):
    parsed = number(value)
    if parsed is None or parsed < 0:
        raise argparse.ArgumentTypeError("must be a finite, non-negative number of seconds")
    return parsed


def ratio_value(value):
    parts = value.split(":")
    if len(parts) != 2:
        raise argparse.ArgumentTypeError("use WIDTH:HEIGHT, for example 3:4")
    try:
        return tuple(positive_integer(p) for p in parts)
    except argparse.ArgumentTypeError as exc:
        raise argparse.ArgumentTypeError("ratio values must be positive integers") from exc


def binaries(parser):
    # SUPPRESS lets these options work before or after the subcommand.
    parser.add_argument("--ffmpeg", default=argparse.SUPPRESS, help="FFmpeg executable path")
    parser.add_argument("--ffprobe", default=argparse.SUPPRESS, help="ffprobe executable path")


def main():
    # JSON is a UTF-8 interface, including under Windows legacy code pages.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    binaries(parser)
    subs = parser.add_subparsers(dest="action", required=True)
    p = subs.add_parser("probe", help="read media dimensions, duration and frame rate")
    p.add_argument("--input", required=True)
    p = subs.add_parser("sample", help="extract evenly spaced evidence frames and a contact sheet")
    p.add_argument("--video", required=True)
    p.add_argument("--output-dir", required=True)
    p.add_argument("--count", type=positive_integer, default=12)
    p.add_argument("--columns", type=positive_integer, default=4)
    p.add_argument("--thumb-width", type=positive_integer, default=480)
    p = subs.add_parser("frame", help="extract one frame without replacing existing files")
    p.add_argument("--video", required=True)
    p.add_argument("--timestamp", type=timestamp_value, required=True, help="seconds from the start")
    p.add_argument("--output", required=True)
    p = subs.add_parser("check", help="verify an image's exact integer aspect ratio; mismatch exits 1")
    p.add_argument("--image", required=True)
    p.add_argument("--ratio", type=ratio_value, required=True, metavar="WIDTH:HEIGHT")
    for subparser in subs.choices.values():
        binaries(subparser)
    args = parser.parse_args()
    try:
        return command(args)
    except (MediaError, OSError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
