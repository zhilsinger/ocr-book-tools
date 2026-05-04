#!/usr/bin/env python3
"""05_clean_text.py — Strip headers, fix hyphens, normalize OCR output."""
import re
from pathlib import Path
import config

def clean_text(text: str) -> str:
    """Remove page furniture and normalize text flow."""
    lines = text.splitlines()
    cleaned = []

    for line in lines:
        line = line.strip()
        if not line:
            cleaned.append("")
            continue

        # Remove standalone page numbers
        if re.fullmatch(r"\d{1,3}", line):
            continue

        # Remove running headers
        if any(header.lower() in line.lower() for header in config.RUNNING_HEADERS):
            continue

        # Remove obvious scan garbage (1-2 char non-alpha lines)
        if len(line) <= 2 and not line.isalpha():
            continue

        cleaned.append(line)

    text = "\n".join(cleaned)

    # Fix hyphenated line breaks: "pro-\nduce" -> "produce"
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)

    # Convert single newlines inside paragraphs into spaces
    text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)

    # Normalize excessive whitespace
    text = re.sub(r"[ \t]+", " ", text)

    # Restore paragraph breaks
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def main():
    config.CLEAN_TEXT_DIR.mkdir(parents=True, exist_ok=True)
    ocr_files = sorted(config.RAW_OCR_DIR.glob("*.txt"))

    if not ocr_files:
        print(f"ERROR: No OCR files in {config.RAW_OCR_DIR}")
        print("Run 04_ocr_pages.py first.")
        return

    for path in ocr_files:
        raw = path.read_text(encoding="utf-8", errors="ignore")
        cleaned = clean_text(raw)
        out_path = config.CLEAN_TEXT_DIR / path.name
        out_path.write_text(cleaned, encoding="utf-8")
        print(f"  Cleaned {path.name} ({len(raw)} -> {len(cleaned)} chars)")

    print(f"\nDone. Clean text in {config.CLEAN_TEXT_DIR}")

if __name__ == "__main__":
    main()
