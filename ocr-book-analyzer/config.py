"""
Configuration for the OCR book processing pipeline.
All tuneable parameters live here — no hardcoded values in scripts.
"""
from pathlib import Path

# Project root
PROJECT_ROOT = Path(__file__).resolve().parent

# Input
INPUT_PDF = PROJECT_ROOT / "input" / "journeysbrightworld.pdf"

# Output directories
OUTPUT_DIR = PROJECT_ROOT / "output"
SPREADS_DIR = OUTPUT_DIR / "spreads"
PAGES_SPLIT_DIR = OUTPUT_DIR / "pages_split"
PAGES_CLEAN_DIR = OUTPUT_DIR / "pages_clean"
PAGES_CLEAN_SMART_DIR = OUTPUT_DIR / "pages_clean_smart"
RAW_OCR_DIR = OUTPUT_DIR / "raw_ocr"
RAW_OCR_BEST_DIR = OUTPUT_DIR / "raw_ocr_best"
CLEAN_TEXT_DIR = OUTPUT_DIR / "clean_text"
CHAPTERS_DIR = OUTPUT_DIR / "chapters"
LAYERS_DIR = OUTPUT_DIR / "layers"
LLM_PACKETS_DIR = OUTPUT_DIR / "llm_packets"
LAYERED_MD_DIR = OUTPUT_DIR / "layered_markdown"
LOGS_DIR = OUTPUT_DIR / "logs"

# Render settings
RENDER_ZOOM = 3.0  # 3x zoom for old book scans

# Split settings
GUTTER_PIXELS = 40  # Pixels to skip for binding shadow

# Crop settings (ratio of image dimensions)
CROP_LEFT = 0.04
CROP_RIGHT = 0.96
CROP_TOP = 0.05
CROP_BOTTOM = 0.95

# Image cleaning
CONTRAST_ENHANCE = 1.4  # Don't over-clean — can destroy serif letters

# OCR settings
OCR_ENGINE = "tesseract"
OCR_OEM = 3
OCR_PSM = 6
OCR_LANG = "eng"

# Tesseract binary (local install)
TESSERACT_BIN = PROJECT_ROOT / ".tesseract" / "usr" / "bin" / "tesseract"
TESSDATA_DIR = PROJECT_ROOT / ".tesseract" / "usr" / "share" / "tesseract-ocr" / "5" / "tessdata"
LD_LIBRARY_PATH = PROJECT_ROOT / ".tesseract" / "usr" / "lib" / "x86_64-linux-gnu"

# Running headers to strip
RUNNING_HEADERS = [
    "Journeys into the Bright World",
    "You have to Die to be Reborn",
    "To Begin Again",
    "The Geography of the Bright World",
    "Samadhi Therapy",
]

# Chapter mapping (spread number -> chapter)
# From the book's table of contents, mapped to scanned spreads
CHAPTER_MAP = {
    "00_introduction": [
        "spread_006_R", "spread_007_L", "spread_007_R",
        "spread_008_L", "spread_008_R", "spread_009_L", "spread_009_R",
    ],
    "01_you_have_to_die_to_be_reborn": [
        "spread_010_L", "spread_010_R",
        "spread_011_L", "spread_011_R",
        "spread_012_L", "spread_012_R",
        "spread_013_L", "spread_013_R",
        "spread_014_L",
    ],
    "02_to_begin_again": [
        "spread_014_R",
        "spread_015_L", "spread_015_R",
        "spread_016_L", "spread_016_R",
        "spread_017_L", "spread_017_R",
        "spread_018_L", "spread_018_R",
        "spread_019_L", "spread_019_R",
        "spread_020_L", "spread_020_R",
        "spread_021_L", "spread_021_R",
        "spread_022_L", "spread_022_R",
        "spread_023_L",
    ],
}

# QC thresholds
QC_MIN_WORD_COUNT = 80
QC_MAX_GARBAGE_RATIO = 0.02
QC_MAX_LONG_WORD_COUNT = 3
QC_MAX_ONE_CHAR_LINES = 5
QC_MAX_AVG_WORD_LEN = 8.5
QC_MIN_AVG_LINE_LEN = 20

# Proper noun authority list
AUTHORITY_LIST = {
    "people": [
        "Marcia Moore", "Howard Sunny Alltounian", "Jane", "Rama", "Isabel Buell",
    ],
    "places": [
        "Big Sur", "Seattle", "Sherwood Forest", "Alderwood Manor", "Esalen",
    ],
    "terms": [
        "ketamine", "Ketalar", "samadhi", "hypersentience", "Parke-Davis",
    ],
}
