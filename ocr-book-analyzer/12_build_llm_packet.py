#!/usr/bin/env python3
"""12_build_llm_packet.py — Build JSON evidence packets for LLM analysis."""
import json
from pathlib import Path
import config

# Chapter titles from the book
CHAPTER_TITLES = {
    "00_introduction": "Introduction",
    "01_you_have_to_die_to_be_reborn": "1: You Have to Die to be Reborn",
    "02_to_begin_again": "2: To Begin Again",
}

ANALYSIS_INSTRUCTIONS = """
You are analyzing a chapter from the book "Journeys into the Bright World"
by Marcia Moore and Howard Sunny Alltounian, M.D. (1978).

This is a scanned/image-based PDF processed through OCR. Errors may exist.

Your task: three-pass analysis.

PASS 1 — What happened:
Extract factual narrative events (who, what, when, where).
No interpretation. No symbolism. List each event with confidence (high/medium/interpretive).

PASS 2 — What it means to THEM:
Identify the authors' interpretations, metaphors, and meaning-making.
Separate their spiritual/mystical conclusions from raw events.
What symbols do they use? What claims do they make?

PASS 3 — What holds up TODAY:
Compare to modern ketamine understanding.
What aligns with current research? What needs correction?
What are the risks/caveats they don't address?

IMPORTANT: The book blends medical description, memoir, mystical interpretation,
and therapy philosophy. Separate the observed experience from the interpretation.
Do not treat vivid inner experience as established fact.
Flag interpretive leaps.
"""


def main():
    config.LLM_PACKETS_DIR.mkdir(parents=True, exist_ok=True)

    for chapter_key, title in CHAPTER_TITLES.items():
        chapter_path = config.CHAPTERS_DIR / f"{chapter_key}.txt"
        if not chapter_path.exists():
            print(f"  SKIP {chapter_key} (chapter file not built yet)")
            continue

        chapter_text = chapter_path.read_text(encoding="utf-8")

        packet = {
            "book": "Journeys into the Bright World",
            "authors": ["Marcia Moore", "Howard Sunny Alltounian, M.D."],
            "year": 1978,
            "chapter": chapter_key,
            "chapter_title": title,
            "instructions": ANALYSIS_INSTRUCTIONS.strip(),
            "text": chapter_text,
            "text_length_chars": len(chapter_text),
            "source": f"OCR from scanned PDF, processed via tesseract --psm {config.OCR_PSM}",
            "qc_note": "Review OCR quality before relying on quotes/doses/names.",
        }

        out_path = config.LLM_PACKETS_DIR / f"{chapter_key}_packet.json"
        out_path.write_text(json.dumps(packet, indent=2), encoding="utf-8")
        print(f"  Built packet: {out_path.name} ({len(chapter_text)} chars)")

    print(f"\nDone. LLM packets in {config.LLM_PACKETS_DIR}")

if __name__ == "__main__":
    main()
