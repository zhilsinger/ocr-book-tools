#!/usr/bin/env python3
"""11_extract_dialogue.py — Extract quoted speech and dialogue from chapters."""
import re
import json
from pathlib import Path
import config

# Patterns for dialogue/quotes
DIALOGUE_PATTERNS = [
    # Double-quoted speech
    re.compile(r'"([^"]{10,})"'),
    # Single-quoted speech
    re.compile(r"'([^']{10,})'"),
    # Speech attribution patterns
    re.compile(r"(?:said|says|asked|told|replied|whispered|wrote)\s+['\"](.+?)['\"]", re.IGNORECASE),
]


def extract_dialogue(text: str) -> dict:
    dialogues = []
    seen = set()

    for pattern in DIALOGUE_PATTERNS:
        for match in pattern.finditer(text):
            quote = match.group(1).strip()
            if quote not in seen and len(quote) >= 10:
                dialogues.append({
                    "text": quote,
                    "position": match.start(),
                })
                seen.add(quote)

    return {
        "count": len(dialogues),
        "dialogues": dialogues,
    }


def main():
    dialogue_dir = config.LAYERS_DIR / "dialogue"
    dialogue_dir.mkdir(parents=True, exist_ok=True)

    total = 0
    for chapter_path in sorted(config.CHAPTERS_DIR.glob("*.txt")):
        text = chapter_path.read_text(encoding="utf-8")
        result = extract_dialogue(text)

        out_path = dialogue_dir / f"{chapter_path.stem}_dialogue.json"
        out_path.write_text(json.dumps(result, indent=2), encoding="utf-8")

        total += result["count"]
        print(f"  {chapter_path.stem}: {result['count']} dialogue passages")

    print(f"\nDone. {total} total dialogue passages in {dialogue_dir}")

if __name__ == "__main__":
    main()
