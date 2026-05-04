#!/usr/bin/env python3
"""13_create_layered_markdown.py — Create structured analysis templates per chapter."""
from pathlib import Path
import config

TEMPLATE = """# {chapter_title}

## 1. Clean OCR Highlights

## 2. Literal Event Layer

## 3. Physical / Sensory Layer

## 4. Emotional Layer

## 5. Symbolic / Mythic Layer

## 6. Therapeutic Layer

## 7. Author Interpretation

## 8. Modern Ketamine Comparison

## 9. Questionable Leaps

## 10. Uncertainty Notes

## 11. Clean Takeaway

"""


def main():
    config.LAYERED_MD_DIR.mkdir(parents=True, exist_ok=True)

    for chapter_path in sorted(config.CHAPTERS_DIR.glob("*.txt")):
        title = chapter_path.stem.replace("_", " ").title()
        out_path = config.LAYERED_MD_DIR / f"{chapter_path.stem}_layers.md"
        out_path.write_text(
            TEMPLATE.format(chapter_title=title),
            encoding="utf-8",
        )
        print(f"  Created {out_path.name}")

    print(f"\nDone. Layered markdown templates in {config.LAYERED_MD_DIR}")
    print("Fill in each section after pass analysis.")

if __name__ == "__main__":
    main()
