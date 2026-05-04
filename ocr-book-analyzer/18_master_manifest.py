#!/usr/bin/env python3
"""18_master_manifest.py — Build a complete evidence-provenance manifest.
Tracks every file, its source, processing steps, confidence, and lineage."""
import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone
import config


def file_hash(path: Path) -> str:
    """SHA-256 hash of file contents."""
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def build_manifest() -> dict:
    """Scan output directories and build the master manifest."""
    manifest = {
        "book": "Journeys into the Bright World",
        "authors": ["Marcia Moore", "Howard Sunny Alltounian, M.D."],
        "processing_date": datetime.now(timezone.utc).isoformat(),
        "pipeline": {
            "tesseract_version": "5.3.4",
            "ocr_psm": config.OCR_PSM,
            "ocr_oem": config.OCR_OEM,
            "render_zoom": config.RENDER_ZOOM,
            "gutter_pixels": config.GUTTER_PIXELS,
        },
        "stages": {},
        "chapters": {},
    }

    # Track each stage
    stages = {
        "01_render_pdf": config.SPREADS_DIR,
        "02_split_pages": config.PAGES_SPLIT_DIR,
        "03_clean_images": config.PAGES_CLEAN_DIR,
        "04_ocr_pages": config.RAW_OCR_DIR,
        "05_clean_text": config.CLEAN_TEXT_DIR,
        "06_build_chapters": config.CHAPTERS_DIR,
    }

    for stage_name, stage_dir in stages.items():
        if not stage_dir.exists():
            continue
        files = sorted(stage_dir.glob("*"))
        manifest["stages"][stage_name] = {
            "directory": str(stage_dir),
            "file_count": len(files),
            "files": [
                {"name": f.name, "size": f.stat().st_size, "hash": file_hash(f)}
                for f in files if f.is_file()
            ],
        }

    # Chapter details
    for chapter_path in sorted(config.CHAPTERS_DIR.glob("*.txt")):
        if not chapter_path.exists():
            continue
        text = chapter_path.read_text(encoding="utf-8")
        manifest["chapters"][chapter_path.stem] = {
            "path": str(chapter_path),
            "chars": len(text),
            "words": len(text.split()),
            "hash": file_hash(chapter_path),
        }

    # QC report inclusion
    qc_path = config.LOGS_DIR / "qc_report.json"
    if qc_path.exists():
        qc = json.loads(qc_path.read_text())
        manifest["qc"] = {
            "total_pages": len(qc),
            "pages_with_warnings": sum(1 for p in qc if p["warnings"]),
            "report_path": str(qc_path),
        }

    return manifest


def main():
    config.LOGS_DIR.mkdir(parents=True, exist_ok=True)

    manifest = build_manifest()

    out_path = config.LOGS_DIR / "master_manifest.json"
    out_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(f"Master manifest built:")
    print(f"  Stages: {len(manifest['stages'])}")
    for stage, info in manifest["stages"].items():
        print(f"    {stage}: {info['file_count']} files")
    print(f"  Chapters: {len(manifest['chapters'])}")
    if "qc" in manifest:
        print(f"  QC: {manifest['qc']['total_pages']} pages, "
              f"{manifest['qc']['pages_with_warnings']} with warnings")
    print(f"\nManifest: {out_path}")

if __name__ == "__main__":
    main()
