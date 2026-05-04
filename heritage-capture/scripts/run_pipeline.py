#!/usr/bin/env python3
"""
Heritage Artifact Capture Pipeline
Capture, enhance, and analyze ancient marks on stone, wood, leather, and paper.

Pipeline:
  01_ingest -> 02_metadata -> 03_align_images -> 04_generate_enhancement_layers
  -> 05_detect_candidate_marks -> 06_segment_glyphs
  -> 07_compare_to_reference_library -> 08_generate_human_review_packet
  -> 09_export_archive
"""
import json
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parent


def main():
    print("Heritage Capture Pipeline — Project Structure Ready")
    print(f"Root: {PROJECT_ROOT}")
    print()
    print("Capture protocols by material:")
    print("  Stone: raking light + RTI + photogrammetry + structured light")
    print("  Wood: raking light + cross-polarized + RTI + photogrammetry + macro")
    print("  Leather: visible + polarized + IR + UV + multispectral + raking (if incised)")
    print("  Paper: flatbed scan + copy stand + visible + IR + OCR")
    print()
    print("Pipeline scripts:")
    for i, name in enumerate([
        "01_ingest", "02_metadata", "03_align_images",
        "04_generate_enhancement_layers", "05_detect_candidate_marks",
        "06_segment_glyphs", "07_compare_to_reference_library",
        "08_generate_human_review_packet", "09_export_archive",
    ], 1):
        print(f"  {name}.py")
    print()
    print("Reference libraries:")
    print("  known_glyphs/  known_scripts/  tool_mark_samples/  material_baselines/")


if __name__ == "__main__":
    main()
