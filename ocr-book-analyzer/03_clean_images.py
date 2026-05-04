#!/usr/bin/env python3
"""03_clean_images.py — Crop margins, grayscale, autocontrast, enhance."""
from PIL import Image, ImageOps, ImageEnhance
from pathlib import Path
import config

def main():
    config.PAGES_CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    images = sorted(config.PAGES_SPLIT_DIR.glob("*.png"))

    if not images:
        print(f"ERROR: No page images found in {config.PAGES_SPLIT_DIR}")
        print("Run 02_split_pages.py first.")
        return

    for img_path in images:
        img = Image.open(img_path)
        w, h = img.size

        # Crop margins
        cropped = img.crop((
            int(w * config.CROP_LEFT),
            int(h * config.CROP_TOP),
            int(w * config.CROP_RIGHT),
            int(h * config.CROP_BOTTOM),
        ))

        # Light cleaning — don't over-process or serif letters get destroyed
        gray = ImageOps.grayscale(cropped)
        gray = ImageOps.autocontrast(gray)
        gray = ImageEnhance.Contrast(gray).enhance(config.CONTRAST_ENHANCE)

        out_path = config.PAGES_CLEAN_DIR / img_path.name
        gray.save(out_path)
        print(f"  Cleaned {img_path.name}")

    print(f"\nDone. {len(images)} pages cleaned in {config.PAGES_CLEAN_DIR}")

if __name__ == "__main__":
    main()
