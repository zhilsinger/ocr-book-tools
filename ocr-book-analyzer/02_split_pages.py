#!/usr/bin/env python3
"""02_split_pages.py — Split two-page spreads into left and right pages."""
from PIL import Image
from pathlib import Path
import config

def main():
    config.PAGES_SPLIT_DIR.mkdir(parents=True, exist_ok=True)
    spreads = sorted(config.SPREADS_DIR.glob("spread_*.png"))

    if not spreads:
        print(f"ERROR: No spreads found in {config.SPREADS_DIR}")
        print("Run 01_render_pdf.py first.")
        return

    for spread_path in spreads:
        img = Image.open(spread_path)
        w, h = img.size
        mid = w // 2

        left = img.crop((0, 0, mid - config.GUTTER_PIXELS, h))
        right = img.crop((mid + config.GUTTER_PIXELS, 0, w, h))

        spread_num = spread_path.stem.split("_")[1]
        left_path = config.PAGES_SPLIT_DIR / f"spread_{spread_num}_L.png"
        right_path = config.PAGES_SPLIT_DIR / f"spread_{spread_num}_R.png"

        left.save(left_path)
        right.save(right_path)
        print(f"  Split {spread_path.name} -> {left_path.name}, {right_path.name}")

    print(f"\nDone. {len(spreads)} spreads split into {len(spreads)*2} pages.")

if __name__ == "__main__":
    main()
