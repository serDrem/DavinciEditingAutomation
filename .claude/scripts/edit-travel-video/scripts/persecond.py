#!/usr/bin/env python3
"""One labelled frame per second from a range of each clip, tiled into readable sheets.

Usage:
    python3 persecond.py spec.json OUT_DIR

spec.json maps a short clip label to its file and the source range to sample:
    {
      "001": {"path": "/path/to/media/clip-001.mp4", "start_s": 0.5, "end_s": 11.4},
      "002": {"path": "/path/to/media/clip-002.mp4"}
    }
start_s / end_s are optional (default: whole file). Frames are taken at whole
file-seconds 1, 2, 3 ... inside the range and labelled "<label>  <N>s", where N is
the second counted from the start of the FILE, so labels line up with source frames
(second N  ->  source frames (N-0.5)*fps .. (N+0.5)*fps).

Sheets are 4 frames wide, at most 6 rows (24 s) each: OUT_DIR/<label>_<k>.jpg.
Needs ffmpeg/ffprobe and Pillow (the system python3 on this Mac has Pillow).
"""
import glob, json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

COLS, W, ROWS = 4, 400, 6


def duration(path):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).decode())


def main(spec_path, out_dir):
    spec = json.load(open(spec_path))
    os.makedirs(out_dir, exist_ok=True)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 26)
    except OSError:
        font = ImageFont.load_default()
    for label, c in spec.items():
        path = c["path"]
        start = max(1, int(round(c.get("start_s", 0) + 0.5)))      # first whole second inside the range
        end_s = c.get("end_s") or duration(path)
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(start), "-i", path,
                            "-t", f"{end_s - start:.3f}", "-vf", f"fps=1,scale={W}:-2",
                            f"{td}/%04d.jpg"], check=True)
            imgs = [Image.open(p).convert("RGB") for p in sorted(glob.glob(f"{td}/*.jpg"))]
        if not imgs:
            print(label, "no frames"); continue
        h, per = imgs[0].height, COLS * ROWS
        for s in range(0, len(imgs), per):
            chunk = imgs[s:s + per]
            r = (len(chunk) + COLS - 1) // COLS
            sheet = Image.new("RGB", (COLS * W + (COLS - 1) * 4, r * h + (r - 1) * 4), "white")
            d = ImageDraw.Draw(sheet)
            for i, im in enumerate(chunk):
                x, y = (i % COLS) * (W + 4), (i // COLS) * (h + 4)
                sheet.paste(im, (x, y))
                d.rectangle([x, y, x + 130, y + 32], fill="black")
                d.text((x + 6, y + 2), f"{label}  {start + s + i}s", fill="yellow", font=font)
            sheet.save(f"{out_dir}/{label}_{s // per + 1}.jpg", quality=85)
        print(label, len(imgs), "frames", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
