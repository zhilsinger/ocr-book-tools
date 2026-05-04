#!/usr/bin/env python3
"""
Tuning Log — Record and compare OCR settings experiments.
Usage:
  python3 scripts/tune.py test --spread 10     # Test spread 10 with multiple configs
  python3 scripts/tune.py log                   # View tuning history
  python3 scripts/tune.py compare               # Compare all runs
"""
import json, subprocess, os, sys
from pathlib import Path
from datetime import datetime
from PIL import Image, ImageOps, ImageEnhance

PROJECT = Path(__file__).resolve().parent.parent
LOG_DIR = PROJECT / "output" / "logs"
TUNING_LOG = LOG_DIR / "tuning_log.jsonl"
TESS_BIN = str(PROJECT / ".tesseract" / "usr" / "bin" / "tesseract")
TESSDATA = str(PROJECT / ".tesseract" / "usr" / "share" / "tesseract-ocr" / "5" / "tessdata")
LD_PATH = str(PROJECT / ".tesseract" / "usr" / "lib" / "x86_64-linux-gnu")
ENV = {"TESSDATA_PREFIX": TESSDATA, "LD_LIBRARY_PATH": LD_PATH, **os.environ}

# Preset configs to test
PRESETS = [
    {"name": "default", "psm": 6, "left_crop": 0.04, "top_crop": 0.05, "right_crop": 0.96, "bottom_crop": 0.95, "contrast": 1.4, "note": "Standard settings — good for most book pages"},
    {"name": "sparse_text", "psm": 4, "left_crop": 0.04, "top_crop": 0.05, "right_crop": 0.96, "bottom_crop": 0.95, "contrast": 1.4, "note": "PSM 4 for pages with sparse or columnar text"},
    {"name": "auto_layout", "psm": 3, "left_crop": 0.04, "top_crop": 0.05, "right_crop": 0.96, "bottom_crop": 0.95, "contrast": 1.4, "note": "Full auto layout — good for complex page layouts"},
    {"name": "high_contrast", "psm": 6, "left_crop": 0.04, "top_crop": 0.05, "right_crop": 0.96, "bottom_crop": 0.95, "contrast": 2.0, "note": "Higher contrast — can help faded text but may destroy serif details"},
    {"name": "light_touch", "psm": 6, "left_crop": 0.04, "top_crop": 0.05, "right_crop": 0.96, "bottom_crop": 0.95, "contrast": 1.1, "note": "Minimal contrast enhancement — preserves delicate serif fonts"},
    {"name": "tight_crop", "psm": 6, "left_crop": 0.06, "top_crop": 0.07, "right_crop": 0.94, "bottom_crop": 0.93, "contrast": 1.4, "note": "Tighter crop to remove more margins and headers"},
]


def test_spread(spread_num: int, side: str = "L"):
    """Test a single spread with multiple preset configs."""
    img_path = PROJECT / "output" / "spreads" / f"spread_{spread_num:03d}.png"
    if not img_path.exists():
        print(f"ERROR: {img_path} not found. Run 01_render_pdf first.")
        return None

    img = Image.open(img_path)
    w, h = img.size
    mid = w // 2
    gutter = 40

    if side.upper() == "L":
        page_img = img.crop((0, 0, mid - gutter, h))
    else:
        page_img = img.crop((mid + gutter, 0, w, h))

    results = []
    for cfg in PRESETS:
        w2, h2 = page_img.size
        cropped = page_img.crop((
            int(w2 * cfg["left_crop"]),
            int(h2 * cfg["top_crop"]),
            int(w2 * cfg["right_crop"]),
            int(h2 * cfg["bottom_crop"]),
        ))
        gray = ImageOps.grayscale(cropped)
        gray = ImageOps.autocontrast(gray)
        gray = ImageEnhance.Contrast(gray).enhance(cfg["contrast"])

        import io
        buf = io.BytesIO()
        gray.save(buf, format="PNG")
        img_bytes = buf.getvalue()

        r = subprocess.run(
            [TESS_BIN, "stdin", "stdout", "--psm", str(cfg["psm"]), "--oem", "3", "-l", "eng"],
            input=img_bytes,
            capture_output=True, timeout=30, env=ENV,
        )
        text = r.stdout.decode("utf-8", errors="replace").strip()
        words = len(text.split())

        entry = {
            "timestamp": datetime.now().isoformat(),
            "spread": spread_num,
            "side": side.upper(),
            "config": cfg["name"],
            "psm": cfg["psm"],
            "contrast": cfg["contrast"],
            "crop": f"L{cfg['left_crop']} T{cfg['top_crop']} R{cfg['right_crop']} B{cfg['bottom_crop']}",
            "words": words,
            "chars": len(text),
            "text_preview": text[:300],
        }
        results.append(entry)

        # Append to log
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        with open(TUNING_LOG, "a") as f:
            f.write(json.dumps(entry) + "\n")

    return results


def view_log(limit: int = 20):
    """View recent tuning history."""
    if not TUNING_LOG.exists():
        print("No tuning log yet. Run 'test' first.")
        return

    entries = []
    with open(TUNING_LOG) as f:
        for line in f:
            entries.append(json.loads(line.strip()))

    entries = entries[-limit:]
    print(f"Last {len(entries)} tuning runs:\n")
    for e in entries:
        print(f"  {e['timestamp'][:19]} | spread_{e['spread']:03d}_{e['side']} | {e['config']:15s} | PSM={e['psm']} C={e['contrast']} | {e['words']:4d} words")


def compare_runs():
    """Compare all configs by spread."""
    if not TUNING_LOG.exists():
        print("No tuning log yet.")
        return

    entries = []
    with open(TUNING_LOG) as f:
        for line in f:
            entries.append(json.loads(line.strip()))

    # Group by spread+side, find best config
    from collections import defaultdict
    groups = defaultdict(list)
    for e in entries:
        key = f"spread_{e['spread']:03d}_{e['side']}"
        groups[key].append(e)

    print("Best config per spread (by word count):\n")
    for key in sorted(groups.keys()):
        best = max(groups[key], key=lambda x: x["words"])
        runners = sorted(groups[key], key=lambda x: x["words"], reverse=True)
        print(f"  {key}: {best['config']} ({best['words']} words)")
        if len(runners) > 1:
            print(f"    runner-up: {runners[1]['config']} ({runners[1]['words']} words)")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: tune.py test --spread N [--side L|R]")
        print("       tune.py log")
        print("       tune.py compare")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "test":
        spread = 1
        side = "L"
        for i, arg in enumerate(sys.argv[2:]):
            if arg == "--spread" and i + 1 < len(sys.argv) - 1:
                spread = int(sys.argv[i + 3])
            if arg == "--side" and i + 1 < len(sys.argv) - 1:
                side = sys.argv[i + 3]

        results = test_spread(spread, side)
        if results:
            print(f"\nTested spread_{spread:03d}_{side} with {len(results)} configs:\n")
            for r in sorted(results, key=lambda x: x["words"], reverse=True):
                print(f"  {r['config']:15s} | PSM={r['psm']} C={r['contrast']} | {r['words']:4d} words | {r['text_preview'][:100]}")
            best = max(results, key=lambda x: x["words"])
            print(f"\nBest: {best['config']} ({best['words']} words)")
            print(f"Results saved to {TUNING_LOG}")

    elif cmd == "log":
        view_log()

    elif cmd == "compare":
        compare_runs()
