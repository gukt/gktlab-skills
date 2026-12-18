#!/usr/bin/env python3
"""Suggest trim points for a screen recording from frame-to-frame change.

Input:  a video file (any ffmpeg-readable format).
Output: JSON on stdout with the change curve summary and candidate
        start/end times. The agent must still look at frames around the
        candidates before cutting; this only narrows the search.
Needs:  ffmpeg and ffprobe on PATH. No Python dependencies.
"""

import argparse
import json
import math
import subprocess
import sys


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "format=duration:stream=width,height", "-of", "json", path],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    try:
        data = json.loads(out)
        duration = float(data["format"]["duration"])
        stream = data["streams"][0]
        w, h = int(stream["width"]), int(stream["height"])
        if not math.isfinite(duration) or duration <= 0 or min(w, h) <= 0:
            raise ValueError
    except (KeyError, IndexError, TypeError, ValueError, OverflowError):
        raise ValueError("invalid video duration or dimensions from ffprobe") from None
    return duration, ((112, 64) if w > h else (64, 112))


def read_frames(path, fps, crop, width, height):
    vf = f"fps={fps}"
    if crop:
        vf += f",crop={crop}"
    vf += f",scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,format=gray"
    p = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-vf", vf, "-f", "rawvideo", "-"],
        capture_output=True, check=True,
    )
    data, size = p.stdout, width * height
    return [data[i : i + size] for i in range(0, len(data) - size + 1, size)]


def diff(a, b):
    return sum(abs(x - y) for x, y in zip(a, b)) / len(a)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video")
    ap.add_argument("--fps", type=float, default=10, help="sampling rate")
    ap.add_argument("--threshold", type=float, default=1.5, help="mean gray diff counted as motion")
    ap.add_argument("--margin", type=float, default=0.3, help="seconds kept before/after motion")
    ap.add_argument("--crop", help="ffmpeg crop=w:h:x:y to exclude window chrome")
    args = ap.parse_args()

    for key in ("fps", "threshold", "margin"):
        value = getattr(args, key)
        if not math.isfinite(value) or value < 0 or (key == "fps" and value == 0):
            ap.error(f"invalid --{key}")
    try:
        dur, shape = probe(args.video)
        frames = read_frames(args.video, args.fps, args.crop, *shape)
    except subprocess.CalledProcessError as error:
        ap.error(f"{error.cmd[0]} failed: {str(error.stderr)[:500]}")
    except (OSError, ValueError) as error:
        ap.error(str(error))
    if len(frames) < 2:
        sys.exit("not enough frames")
    d = [diff(frames[i], frames[i + 1]) for i in range(len(frames) - 1)]
    moving = [i for i, v in enumerate(d) if v >= args.threshold]
    step = 1 / args.fps
    if moving:
        first, last = moving[0] * step, (moving[-1] + 1) * step
        start = max(0.0, first - args.margin)
        end = min(dur, last + args.margin)
    else:
        first = last = start = end = None
    note = "candidates only: review frames near start/end before cutting"
    if not moving:
        note = "no motion above threshold: clip is static or lower --threshold"
    print(json.dumps({
        "duration_s": round(dur, 3),
        "sample_fps": args.fps,
        "threshold": args.threshold,
        "motion_first_s": first and round(first, 3),
        "motion_last_s": last and round(last, 3),
        "suggested_start_s": start and round(start, 3),
        "suggested_end_s": end and round(end, 3),
        "static_head_s": first and round(first, 3),
        "static_tail_s": last and round(dur - last, 3),
        "peak_diff": round(max(d), 3),
        "note": note,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
