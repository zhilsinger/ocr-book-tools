#!/usr/bin/env python3
"""run_all.py — Execute the complete OCR pipeline in order."""
import subprocess
import sys
from pathlib import Path

SCRIPTS = [
    # Core pipeline
    "01_render_pdf.py",
    "02_split_pages.py",
    "03_clean_images.py",
    "04_ocr_pages.py",
    "05_clean_text.py",
    "06_build_chapters.py",
    # Quality control
    "07_advanced_qc.py",
    # Layer extraction
    "08_extract_event_layer.py",
    "09_extract_symbolic_candidates.py",
    "10_extract_therapy_candidates.py",
    "11_extract_dialogue.py",
    # Enrichment
    "12_build_llm_packet.py",
    "13_create_layered_markdown.py",
    # Advanced analysis
    "15_session_extractor.py",
    "16_claim_separator.py",
    "17_interpretive_leap_detector.py",
    # Evidence
    "18_master_manifest.py",
]

def main():
    project_root = Path(__file__).resolve().parent
    failed = False

    for script in SCRIPTS:
        script_path = project_root / script
        if not script_path.exists():
            print(f"SKIP: {script} (not found)")
            continue

        print(f"\n{'='*60}")
        print(f"RUNNING: {script}")
        print(f"{'='*60}")

        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=str(project_root),
        )

        if result.returncode != 0:
            print(f"\nFAILED at {script}")
            failed = True
            break

    if failed:
        print("\nPipeline stopped due to error.")
        sys.exit(1)
    else:
        print(f"\n{'='*60}")
        print("ALL OCR STEPS COMPLETE")
        print(f"{'='*60}")

if __name__ == "__main__":
    main()
