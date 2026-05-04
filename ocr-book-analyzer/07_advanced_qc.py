#!/usr/bin/env python3
"""07_advanced_qc.py — Advanced quality control with garbage detection."""
import re
import json
from pathlib import Path
import config

def analyze_text(path: Path) -> dict:
    """Analyze OCR quality for a single file."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    chars = len(text)
    lines = [line.strip() for line in text.splitlines()]
    nonempty_lines = [l for l in lines if l]

    words = re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", text)
    garbage = re.findall(r"[^A-Za-z0-9\s.,;:'\"!?—–()\[\]-]", text)
    long_words = [w for w in words if len(w) > 24]
    one_char_lines = [l for l in nonempty_lines if len(l) == 1]

    avg_line_len = sum(len(l) for l in nonempty_lines) / max(len(nonempty_lines), 1)
    avg_word_len = sum(len(w) for w in words) / max(len(words), 1)

    warnings = []
    if len(words) < config.QC_MIN_WORD_COUNT:
        warnings.append("LOW_WORD_COUNT_POSSIBLE_BAD_CROP_OR_BLANK_PAGE")
    if len(garbage) / max(chars, 1) > config.QC_MAX_GARBAGE_RATIO:
        warnings.append("HIGH_GARBAGE_RATIO_TRY_RECROP_OR_PREPROCESSING")
    if len(long_words) > config.QC_MAX_LONG_WORD_COUNT:
        warnings.append("LONG_NONSENSE_WORDS_POSSIBLE_OCR_ERRORS")
    if len(one_char_lines) > config.QC_MAX_ONE_CHAR_LINES:
        warnings.append("MANY_ONE_CHAR_LINES_LAYOUT_OR_NOISE_PROBLEM")
    if avg_word_len > config.QC_MAX_AVG_WORD_LEN:
        warnings.append("AVERAGE_WORD_TOO_LONG_POSSIBLE_WORD_MERGING")
    if avg_line_len < config.QC_MIN_AVG_LINE_LEN and len(nonempty_lines) > 10:
        warnings.append("SHORT_LINES_POSSIBLE_BAD_SEGMENTATION")

    # Header candidates (short first lines)
    header_candidates = [l for l in nonempty_lines[:5] if len(l) < 80]

    return {
        "file": path.name,
        "chars": chars,
        "word_count": len(words),
        "line_count": len(nonempty_lines),
        "garbage_count": len(garbage),
        "garbage_ratio": round(len(garbage) / max(chars, 1), 4),
        "long_word_count": len(long_words),
        "one_char_line_count": len(one_char_lines),
        "avg_word_len": round(avg_word_len, 2),
        "avg_line_len": round(avg_line_len, 1),
        "possible_headers": header_candidates,
        "warnings": warnings,
    }


def main():
    config.LOGS_DIR.mkdir(parents=True, exist_ok=True)

    # Analyze clean text
    report = []
    for path in sorted(config.CLEAN_TEXT_DIR.glob("*.txt")):
        result = analyze_text(path)
        report.append(result)
        if result["warnings"]:
            print(f"  ⚠ {result['file']}: {', '.join(result['warnings'])}")
        else:
            print(f"  ✓ {result['file']} ({result['word_count']} words)")

    # Save report
    report_path = config.LOGS_DIR / "qc_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    # Summary
    total = len(report)
    warned = sum(1 for r in report if r["warnings"])
    print(f"\nQC complete: {total} pages, {warned} with warnings")
    print(f"Report: {report_path}")

    # Also QC chapters
    chapter_report = []
    for path in sorted(config.CHAPTERS_DIR.glob("*.txt")):
        result = analyze_text(path)
        chapter_report.append(result)
        status = "⚠" if result["warnings"] else "✓"
        print(f"  {status} Chapter {path.stem}: {result['word_count']} words")

    ch_report_path = config.LOGS_DIR / "qc_chapters.json"
    ch_report_path.write_text(json.dumps(chapter_report, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
