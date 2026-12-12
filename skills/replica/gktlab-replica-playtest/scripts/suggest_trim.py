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
import subprocess
import sys

W, H = 64, 112  # downscaled grayscale frame


def probe_duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return float(out)


def read_frames(path, fps, crop):
    vf = f"fps={fps}"
    if crop:
        vf += f",crop={crop}"
    vf += f",scale={W}:{H},format=gray"
    p = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-vf", vf, "-f", "rawvideo", "-"],
        capture_output=True, check=True,
    )
    data, size = p.stdout, W * H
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

    frames = read_frames(args.video, args.fps, args.crop)
    if len(frames) < 2:
        sys.exit("not enough frames")
    d = [diff(frames[i], frames[i + 1]) for i in range(len(frames) - 1)]
    moving = [i for i, v in enumerate(d) if v >= args.threshold]
    dur = probe_duration(args.video)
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
