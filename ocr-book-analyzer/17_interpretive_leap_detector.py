#!/usr/bin/env python3
"""17_interpretive_leap_detector.py — Flag where authors jump from experience to certainty.
Detects: therefore, obviously, proves, confirms, must be, without doubt, etc."""
import re
import json
from pathlib import Path
import config

LEAP_SIGNALS = [
    (r"(?i)\btherefore\b", "therefore"),
    (r"(?i)\bobviously\b", "obviously"),
    (r"(?i)\bundoubtedly\b", "undoubtedly"),
    (r"(?i)\bwithout (?:a |any )?doubt\b", "without_doubt"),
    (r"(?i)\bclearly\b", "clearly"),
    (r"(?i)\b(?:this|which|that) proves\b", "proves"),
    (r"(?i)\b(?:this|which|that) confirms\b", "confirms"),
    (r"(?i)\b(?:this|which|that) demonstrates\b", "demonstrates"),
    (r"(?i)\bmust be\b", "must_be"),
    (r"(?i)\bhas to be\b", "has_to_be"),
    (r"(?i)\bcan only (?:be|mean)\b", "can_only"),
    (r"(?i)\bit is (?:certain|clear|obvious|evident) that\b", "certainty_phrase"),
    (r"(?i)\b(?:we|I) (?:now )?know (?:that|for certain)\b", "knowledge_claim"),
    (r"(?i)\bthe (?:truth|fact) is\b", "truth_claim"),
    (r"(?i)\b(?:we|I) (?:have )?discovered\b", "discovery_claim"),
    (r"(?i)\brevealed (?:that|to us)\b", "revelation_claim"),
]


def detect_leaps(text: str) -> list[dict]:
    """Find sentences where interpretive leaps occur."""
    sentences = re.split(r'(?<=[.!?])\s+', text)
    leaps = []

    for sent in sentences:
        sent = sent.strip()
        if len(sent) < 20:
            continue

        for pattern, leap_type in LEAP_SIGNALS:
            if re.search(pattern, sent):
                # Get context: preceding and following sentence
                leaps.append({
                    "type": leap_type,
                    "sentence": sent[:300],
                    "warning": "Jump from experience to certainty detected. Verify claim against evidence.",
                })
                break  # One leap type per sentence

    return leaps


def main():
    out_dir = config.LOGS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    all_leaps = {}
    total = 0

    for chapter_path in sorted(config.CHAPTERS_DIR.glob("*.txt")):
        text = chapter_path.read_text(encoding="utf-8")
        leaps = detect_leaps(text)
        all_leaps[chapter_path.stem] = {
            "count": len(leaps),
            "leaps": leaps,
        }
        total += len(leaps)
        types = set(l["type"] for l in leaps)
        print(f"  {chapter_path.stem}: {len(leaps)} leaps — {', '.join(types) if types else 'none'}")

    out_path = out_dir / "interpretive_leaps.json"
    out_path.write_text(json.dumps(all_leaps, indent=2), encoding="utf-8")
    print(f"\nTotal: {total} interpretive leaps across all chapters")
    print(f"Report: {out_path}")

if __name__ == "__main__":
    main()
