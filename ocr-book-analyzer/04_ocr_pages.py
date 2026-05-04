#!/usr/bin/env python3
"""04_ocr_pages.py — OCR each cleaned page with Tesseract."""
import subprocess
import os
from pathlib import Path
import config

def main():
    config.RAW_OCR_DIR.mkdir(parents=True, exist_ok=True)
    images = sorted(config.PAGES_CLEAN_DIR.glob("*.png"))

    if not images:
        print(f"ERROR: No cleaned images in {config.PAGES_CLEAN_DIR}")
        print("Run 03_clean_images.py first.")
        return

    tess_bin = str(config.TESSERACT_BIN)
    env = {
        "TESSDATA_PREFIX": str(config.TESSDATA_DIR),
        "LD_LIBRARY_PATH": str(config.LD_LIBRARY_PATH),
        **os.environ,
    }

    for img_path in images:
        out_base = config.RAW_OCR_DIR / img_path.stem

        cmd = [
            tess_bin,
            str(img_path),
            str(out_base),
            "--oem", str(config.OCR_OEM),
            "--psm", str(config.OCR_PSM),
            "-l", config.OCR_LANG,
        ]

        result = subprocess.run(cmd, capture_output=True, timeout=60, env=env)
        if result.returncode != 0:
            print(f"  ERROR on {img_path.name}: {result.stderr.decode()[:200]}")
        else:
            print(f"  OCR'd {img_path.name} -> {out_base.name}.txt")

    print(f"\nDone. OCR output in {config.RAW_OCR_DIR}")

if __name__ == "__main__":
    main()
