#!/usr/bin/env python3
"""01_render_pdf.py — Render PDF pages as high-res images."""
import fitz
from pathlib import Path
import config

def main():
    config.SPREADS_DIR.mkdir(parents=True, exist_ok=True)

    if not config.INPUT_PDF.exists():
        print(f"ERROR: PDF not found at {config.INPUT_PDF}")
        print("Place journeysbrightworld.pdf in the input/ directory.")
        return

    doc = fitz.open(config.INPUT_PDF)
    print(f"PDF: {config.INPUT_PDF.name} — {len(doc)} pages at {config.RENDER_ZOOM}x zoom")

    for i, page in enumerate(doc):
        matrix = fitz.Matrix(config.RENDER_ZOOM, config.RENDER_ZOOM)
        pix = page.get_pixmap(matrix=matrix, alpha=False)
        out_path = config.SPREADS_DIR / f"spread_{i+1:03d}.png"
        pix.save(out_path)
        print(f"  [{i+1}/{len(doc)}] {out_path.name}")

    num_pages = len(doc)
    doc.close()
    print(f"\nDone. {num_pages} spreads rendered to {config.SPREADS_DIR}")

if __name__ == "__main__":
    main()
