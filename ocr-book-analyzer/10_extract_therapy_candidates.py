#!/usr/bin/env python3
"""10_extract_therapy_candidates.py — Find therapeutic/healing language patterns."""
import re
import json
from pathlib import Path
import config

THERAPY_PATTERNS = {
    "healing": [r"(?i)(?:heal\w*|therap\w*|treat\w*|cure|cured|recover\w*|restor\w*)"],
    "transformation": [r"(?i)(?:transform\w*|growth|develop\w*|evolv\w*|regenerat\w*|renew\w*)"],
    "psychological": [r"(?i)(?:depress\w*|anxiety|trauma|PTSD|fear|grief|emotional.release|integrat\w*)"],
    "consciousness": [r"(?i)(?:consciousness|awareness|mind.expand\w*|higher.state|expanded.state)"],
    "afterglow": [r"(?i)(?:afterglow|after.effect|next.morning|cleans\w*|refresh\w*|renew\w*|purif\w*)"],
    "safety_risk": [r"(?i)(?:warn\w*|caution|risk|danger\w*|harmful|side.effect|complication|bladder|cystitis)"],
    "integration": [r"(?i)(?:integrat\w*|process\w*|insight|realiz\w*|understand\w*|work.through)"],
}


def extract_therapy(text: str) -> dict:
    results = {}
    for category, patterns in THERAPY_PATTERNS.items():
        matches = []
        for pat in patterns:
            found = re.findall(pat, text)
            matches.extend(found)
        if matches:
            results[category] = list(set(matches))
    return results


def main():
    therapy_dir = config.LAYERS_DIR / "therapy_candidates"
    therapy_dir.mkdir(parents=True, exist_ok=True)

    for chapter_path in sorted(config.CHAPTERS_DIR.glob("*.txt")):
        text = chapter_path.read_text(encoding="utf-8")
        therapy = extract_therapy(text)

        out_path = therapy_dir / f"{chapter_path.stem}_therapy.json"
        out_path.write_text(json.dumps(therapy, indent=2), encoding="utf-8")

        total = sum(len(v) for v in therapy.values())
        cats = ", ".join(f"{k}({len(v)})" for k, v in sorted(therapy.items()))
        print(f"  {chapter_path.stem}: {total} therapy terms — {cats}" if cats else f"  {chapter_path.stem}: no therapy terms")

    print(f"\nDone. Therapy candidates in {therapy_dir}")

if __name__ == "__main__":
    main()
