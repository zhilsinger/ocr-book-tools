#!/usr/bin/env python3
"""06_build_chapters.py — Assemble clean text pages into chapter files."""
from pathlib import Path
import config

def main():
    config.CHAPTERS_DIR.mkdir(parents=True, exist_ok=True)

    for chapter_name, page_stems in config.CHAPTER_MAP.items():
        parts = []
        missing = []

        for stem in page_stems:
            path = config.CLEAN_TEXT_DIR / f"{stem}.txt"
            if path.exists():
                parts.append(path.read_text(encoding="utf-8"))
            else:
                missing.append(stem)
                parts.append(f"\n[Missing OCR: {stem}]\n")

        chapter_text = "\n\n".join(parts)
        out_path = config.CHAPTERS_DIR / f"{chapter_name}.txt"
        out_path.write_text(chapter_text, encoding="utf-8")

        status = f"  {chapter_name}: {len(page_stems)} pages -> {len(chapter_text)} chars"
        if missing:
            status += f"  (MISSING: {', '.join(missing)})"
        print(status)

    print(f"\nDone. Chapter files in {config.CHAPTERS_DIR}")

if __name__ == "__main__":
    main()
