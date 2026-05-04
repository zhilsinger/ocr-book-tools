#!/usr/bin/env python3
"""09_extract_symbolic_candidates.py — Find symbolic/mythic language patterns.
Detects: Egyptian, Hindu, Christian imagery, archetypes, mystical terms."""
import re
import json
from pathlib import Path
import config

SYMBOL_PATTERNS = {
    "egyptian": [r"(?i)(?:temple|priestess|sarcophagus|pyramid|Egypt|initiation|mystery.school|Osiris|Isis|Thoth|pharaoh)"],
    "hindu_yogic": [r"(?i)(?:samadhi|Krishna|yoga|chakra|karma|reincarnation|mandala|Brahman|atman|Vedanta)"],
    "christian": [r"(?i)(?:Christ|resurrection|crucifix|Eden|paradise|heaven|salvation)"],
    "archetypes": [r"(?i)(?:rebirth|death.and.rebirth|hero.s.journey|union|sacred.marriage|anima|animus)"],
    "mystical": [r"(?i)(?:bright.world|vision|cosmic|divine|eternal|immortal|transcend|Self|higher.self)"],
    "venusian": [r"(?i)(?:Venus|venusian|goddess|feminine.principle)"],
    "altered_state": [r"(?i)(?:ego.death|ego.dissolution|body.disappear|loss.of.self|dissociat|out.of.body|OBE)"],
}


def extract_symbols(text: str) -> dict:
    """Find symbolic language by category."""
    results = {}
    for category, patterns in SYMBOL_PATTERNS.items():
        matches = []
        for pat in patterns:
            found = re.findall(pat, text)
            matches.extend(found)
        if matches:
            results[category] = list(set(matches))
    return results


def main():
    sym_dir = config.LAYERS_DIR / "symbolic_candidates"
    sym_dir.mkdir(parents=True, exist_ok=True)

    for chapter_path in sorted(config.CHAPTERS_DIR.glob("*.txt")):
        text = chapter_path.read_text(encoding="utf-8")
        symbols = extract_symbols(text)

        out_path = sym_dir / f"{chapter_path.stem}_symbols.json"
        out_path.write_text(json.dumps(symbols, indent=2), encoding="utf-8")

        total = sum(len(v) for v in symbols.values())
        cats = ", ".join(f"{k}({len(v)})" for k, v in sorted(symbols.items()))
        print(f"  {chapter_path.stem}: {total} symbols — {cats}" if cats else f"  {chapter_path.stem}: no symbols detected")

    print(f"\nDone. Symbolic candidates in {sym_dir}")

if __name__ == "__main__":
    main()
