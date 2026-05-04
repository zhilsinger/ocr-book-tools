#!/usr/bin/env python3
"""16_claim_separator.py — Separate observed events from author interpretations.
Tags each sentence as: observed, subjective, interpretive, metaphysical, therapeutic."""
import re
import json
from pathlib import Path
import config

# Signals that a sentence is making a claim vs reporting an observation
INTERPRETIVE_SIGNALS = [
    r"(?i)\b(?:therefore|thus|hence|clearly|obviously|undoubtedly|"
    r"proves|confirms|demonstrates|establishes|reveals that)\b",
]
METAPHYSICAL_SIGNALS = [
    r"(?i)\b(?:immortal|eternal|divine|cosmic|Self\b|soul|spirit|"
    r"God|goddess|higher.realm|astral|Venus(?! flytrap)|beyond.death)\b",
]
THERAPEUTIC_SIGNALS = [
    r"(?i)\b(?:heal\w*|therap\w*|treat\w*|cure|recover\w*|"
    r"antidepressant|depress\w*|trauma|integrat\w*)\b",
]
SUBJECTIVE_SIGNALS = [
    r"(?i)\b(?:I felt|I saw|I heard|I experienced|it felt|"
    r"it seemed|appeared to|looked like|I sensed)\b",
]
OBSERVED_SIGNALS = [
    r"(?i)\b(?:they gave|they injected|she arrived|we went|"
    r"he said|she wrote|the room had|the dose was)\b",
]


def classify_sentence(sentence: str) -> str:
    """Classify a sentence by claim type."""
    sentence = sentence.strip()
    if not sentence or len(sentence) < 10:
        return "fragment"

    types = []
    if any(re.search(sig, sentence) for sig in METAPHYSICAL_SIGNALS):
        types.append("metaphysical")
    if any(re.search(sig, sentence) for sig in INTERPRETIVE_SIGNALS):
        types.append("interpretive_leap")
    if any(re.search(sig, sentence) for sig in THERAPEUTIC_SIGNALS):
        types.append("therapeutic")
    if any(re.search(sig, sentence) for sig in SUBJECTIVE_SIGNALS):
        types.append("subjective")
    if any(re.search(sig, sentence) for sig in OBSERVED_SIGNALS):
        types.append("observed")

    if not types:
        return "narrative"
    return ",".join(types)


def main():
    out_dir = config.LLM_PACKETS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    for chapter_path in sorted(config.CHAPTERS_DIR.glob("*.txt")):
        text = chapter_path.read_text(encoding="utf-8")
        sentences = re.split(r'(?<=[.!?])\s+', text)

        claims = []
        stats = {}
        for sent in sentences:
            sent = sent.strip()
            if not sent:
                continue
            ctype = classify_sentence(sent)
            claims.append({"text": sent[:300], "type": ctype})
            stats[ctype] = stats.get(ctype, 0) + 1

        out_path = out_dir / f"{chapter_path.stem}_claims.json"
        out_path.write_text(json.dumps({
            "chapter": chapter_path.stem,
            "total_sentences": len(claims),
            "type_distribution": stats,
            "claims": claims,
        }, indent=2), encoding="utf-8")

        dist = ", ".join(f"{k}:{v}" for k, v in sorted(stats.items()))
        print(f"  {chapter_path.stem}: {len(claims)} sentences — {dist}")

    print(f"\nDone. Claim separation in {out_dir}")

if __name__ == "__main__":
    main()
