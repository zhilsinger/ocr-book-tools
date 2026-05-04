#!/usr/bin/env python3
"""
Confidence scoring for candidate marks.
Scores each mark on evidence from multiple capture methods.
"""
import json
from pathlib import Path
from dataclasses import dataclass, field, asdict


@dataclass
class MarkEvidence:
    visible_image: bool = False
    raking_left_right_difference: bool = False
    raking_top_bottom_difference: bool = False
    shadow_variance: bool = False
    rti_visible: bool = False
    photogrammetry_depth: bool = False
    matches_known_glyph: float = 0.0  # 0-1 similarity
    matches_known_tool: bool = False


@dataclass
class MarkCandidate:
    mark_id: str
    confidence: float = 0.0
    evidence: MarkEvidence = field(default_factory=MarkEvidence)
    possible_interpretation: str = "unknown"
    warnings: list[str] = field(default_factory=list)
    human_review: str = "pending"


POSITIVE_WEIGHTS = {
    "visible_image": 0.15,
    "raking_left_right_difference": 0.20,
    "raking_top_bottom_difference": 0.15,
    "shadow_variance": 0.20,
    "rti_visible": 0.15,
    "photogrammetry_depth": 0.10,
    "matches_known_glyph": 0.20,  # multiplied by similarity
    "matches_known_tool": 0.10,
}

NEGATIVE_WEIGHTS = {
    "only_visible_in_one_image": 0.30,
    "follows_natural_grain": 0.40,
    "disappears_under_opposite_light": 0.35,
    "inconsistent_with_neighbors": 0.25,
}


def score_mark(evidence: MarkEvidence, negatives: dict[str, bool] | None = None) -> float:
    """Calculate confidence score 0-1."""
    score = 0.0

    # Positive evidence
    for key, weight in POSITIVE_WEIGHTS.items():
        if key == "matches_known_glyph":
            score += evidence.matches_known_glyph * weight
        elif getattr(evidence, key, False):
            score += weight

    # Negative evidence
    if negatives:
        for key, weight in NEGATIVE_WEIGHTS.items():
            if negatives.get(key, False):
                score -= weight

    return max(0.0, min(1.0, score))


FIELD_CHECKLIST = {
    "before_capture": [
        "Assign object ID",
        "Photograph object label/slate",
        "Photograph full object",
        "Photograph scale and color checker",
        "Record material",
        "Record location",
        "Record operator",
        "Record camera/lens",
        "Record lighting setup",
    ],
    "visible_capture": [
        "Front-on image",
        "Angled context images",
        "Macro closeups",
    ],
    "raking_capture": [
        "Light left",
        "Light right",
        "Light top",
        "Light bottom",
        "Four diagonals",
    ],
    "rti_capture": [
        "Camera locked",
        "Focus locked",
        "Exposure locked",
        "White balance locked",
        "Reflective sphere visible",
        "24-48 light positions",
    ],
    "3d_capture": [
        "60-200 overlapping photos",
        "Scale bars included",
        "Enough angle coverage",
        "No moved object",
        "No changing exposure",
    ],
    "after_capture": [
        "Verify sharpness",
        "Verify no missing angles",
        "Backup raw files",
        "Generate contact sheet",
        "Log uncertainties",
    ],
    "preservation_rule": (
        "Keep three versions: RAW (untouched original), "
        "MASTER (corrected archival), DERIVATIVE (enhanced/processed). "
        "Never overwrite raw files. Enhanced images are interpretive derivatives, "
        "not replacements."
    ),
}


def main():
    print("Heritage Capture — Confidence Scoring & Field Checklist")
    print()
    print("Field Capture Checklist:")
    for section, items in FIELD_CHECKLIST.items():
        if section == "preservation_rule":
            print(f"\n  [{section}] {items}")
        else:
            print(f"\n  [{section}]:")
            for item in items:
                print(f"    [ ] {item}")

    print("\n\nPositive evidence weights:")
    for k, w in POSITIVE_WEIGHTS.items():
        print(f"  +{k}: {w:.2f}")

    print("\nNegative evidence weights:")
    for k, w in NEGATIVE_WEIGHTS.items():
        print(f"  -{k}: {w:.2f}")

    print("\nRecommended starting plan:")
    print("  1. One carved/scratched stone or wood item")
    print("  2. One faded manuscript/leather/paper item")
    print("  3. One controlled test sample you create yourselves")
    print()
    print("Do not start with lidar. Start with:")
    print("  macro photography + raking light + RTI + photogrammetry")
    print("  + reference samples + metadata discipline")


if __name__ == "__main__":
    main()
