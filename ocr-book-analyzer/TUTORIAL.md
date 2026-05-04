# OCR Book Analyzer — Complete Tutorial

A step-by-step guide for anyone to process scanned book PDFs into clean, searchable, analyzable text.

---

## What This Does

Takes a scanned book PDF (like old books where pages are just images, not text) and:
- Splits two-page spreads into left and right pages
- Cleans margins, removes page numbers and running headers
- Runs OCR (optical character recognition) to extract the text
- Builds chapter files
- Checks quality (QC report)
- Extracts events, symbols, therapy terms, and dialogue
- Detects when the author jumps from facts to opinions
- Creates AI-ready analysis packets

---

## Installation

### Step 1: Get the files

```bash
git clone https://github.com/zhilsinger/ocr-book-tools.git
cd ocr-book-tools/ocr-book-analyzer
```

### Step 2: Install Python packages

```bash
pip install --break-system-packages Pillow pymupdf pytesseract
```

If you get a "externally-managed-environment" error, use a virtual environment instead:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install Pillow pymupdf pytesseract
```

> **Note:** Every time you open a new terminal to use this tool, run `source .venv/bin/activate` first.

### Step 3: Tesseract is already included

This project comes with Tesseract 5.3.4 and the English language data in the `.tesseract/` folder. No separate install needed.

### Step 4: Verify it works

```bash
python3 -c "from PIL import Image; print('Ready!')"
```

If you see `Ready!` — you're all set.

---

## Quick Start

### 1. Place your PDF

Put your scanned book PDF in the `input/` folder:

```bash
cp /path/to/your/book.pdf input/journeysbrightworld.pdf
```

### 2. Run the full pipeline

```bash
python3 run_all.py
```

This runs all 16 steps automatically. It will:
- Show progress as each step runs
- Create files in the `output/` folder
- Take 5-15 minutes depending on book size (OCR is the slow part)

### 3. Find your results

After the pipeline finishes, look in `output/`:

| Folder | What's Inside |
|--------|--------------|
| `output/chapters/` | Complete chapter text files |
| `output/clean_text/` | OCR text with headers removed, hyphens fixed |
| `output/llm_packets/` | AI-ready JSON packets with analysis instructions |
| `output/layered_markdown/` | Blank templates for filling in analysis |
| `output/logs/` | QC reports, session database, interpretive leaps, tuning log |
| `output/spreads/` | Page images (what the OCR sees) |

### 4. Read your book

Open `output/chapters/01_you_have_to_die_to_be_reborn.txt` — that's Chapter 1 as clean text.

---

## How to Run Individual Steps

You don't always need to run everything. Here's how to run specific steps:

### Just OCR the book (skip analysis)

```bash
python3 01_render_pdf.py    # Step 1: Turn PDF pages into images
python3 02_split_pages.py   # Step 2: Split spreads into left/right
python3 03_clean_images.py  # Step 3: Crop and enhance
python3 04_ocr_pages.py     # Step 4: Run OCR
python3 05_clean_text.py    # Step 5: Clean the text
python3 06_build_chapters.py # Step 6: Assemble chapters
```

### Check quality only (after OCR)

```bash
python3 07_advanced_qc.py
```

This creates `output/logs/qc_report.json` — it tells you which pages have problems.

### Extract analysis layers (after chapters are built)

```bash
python3 08_extract_event_layer.py       # Find dates, doses, sessions
python3 09_extract_symbolic_candidates.py # Find Egyptian, Hindu, Christian symbols
python3 10_extract_therapy_candidates.py  # Find healing/risk language
python3 11_extract_dialogue.py            # Extract quoted speech
```

### Generate AI analysis packets

```bash
python3 12_build_llm_packet.py       # JSON packets with chapter text + instructions
python3 13_create_layered_markdown.py # 11-section analysis templates
```

### Advanced analysis

```bash
python3 15_session_extractor.py        # Build session database (date/dose/location)
python3 16_claim_separator.py          # Tag each sentence: observed / metaphysical / therapeutic
python3 17_interpretive_leap_detector.py # Flag "therefore/proves/obviously" statements
python3 18_master_manifest.py          # Build full evidence manifest with file hashes
```

---

## Tuning OCR Quality

Sometimes the default settings don't give the best results. Here's how to test different configurations.

### Test a single spread with multiple settings

```bash
python3 scripts/tune.py test --spread 10
```

This tests spread #10 with 6 different preset configurations and shows you which gives the most words (best OCR).

Example output:
```
Tested spread_010_L with 6 configs:

  default          | PSM=6 C=1.4 |  263 words | Anesthetic drugs with actions...
  sparse_text      | PSM=4 C=1.4 |  257 words | 1: You Have to Die to be Reborn...
  auto_layout      | PSM=3 C=1.4 |  257 words | 1: You Have to Die to be Reborn...
  high_contrast    | PSM=6 C=2.0 |  262 words | Anesthetic drugs with actions...
  light_touch      | PSM=6 C=1.1 |  262 words | Anesthetic drugs with actions...
  tight_crop       | PSM=6 C=1.4 |  252 words | 1 You Have to Die to be Reborn...

Best: default (263 words)
```

### View your tuning history

```bash
python3 scripts/tune.py log
```

### Compare best settings across all tested spreads

```bash
python3 scripts/tune.py compare
```

### Understanding the settings

| Setting | What It Does | When To Change It |
|---------|-------------|-------------------|
| **PSM** (Page Segmentation Mode) | How Tesseract interprets the page layout | PSM 6 = normal book page. Try PSM 4 for sparse text, PSM 3 for complex layouts |
| **Contrast** | How much to enhance image contrast (1.0 = no change) | Increase if text is faded. Decrease if letters look broken |
| **Crop** | How much of the margins to remove | Increase if headers/page numbers keep showing up in text |

### Applying your best settings

Once you find the best config, edit `config.py`:

```python
# In config.py:
OCR_PSM = 6              # Change to your best PSM value
CONTRAST_ENHANCE = 1.4   # Change to your best contrast
CROP_LEFT = 0.04         # Adjust crop values
CROP_TOP = 0.05
```

Then re-run:
```bash
python3 03_clean_images.py
python3 04_ocr_pages.py
python3 05_clean_text.py
python3 06_build_chapters.py
python3 07_advanced_qc.py
```

### Tuning log location

All tuning results are saved to `output/logs/tuning_log.jsonl`. Each line is a JSON object with:
- Timestamp
- Which spread you tested
- Which config you used
- Word count and character count
- Text preview

---

## Figuring Out Chapter Ranges

The chapter map is in `config.py`:

```python
CHAPTER_MAP = {
    "01_you_have_to_die_to_be_reborn": [
        "spread_010_L", "spread_010_R",  # These are the pages for Chapter 1
        "spread_011_L", "spread_011_R",
        ...
    ],
}
```

To figure out which spreads contain which chapter:
1. Look at the rendered page images in `output/spreads/`
2. Find where chapter titles appear
3. Update `CHAPTER_MAP` in `config.py`
4. Re-run `python3 06_build_chapters.py`

---

## Understanding the Output Files

### QC Report (`output/logs/qc_report.json`)

Shows quality for every page:
```json
{
  "file": "spread_010_L.txt",
  "word_count": 263,
  "garbage_ratio": 0.003,
  "warnings": []   // Empty = good! Otherwise lists problems
}
```

Warnings you might see:
- `LOW_WORD_COUNT` — Page might be blank or badly cropped
- `HIGH_GARBAGE_RATIO` — OCR produced a lot of junk, try retuning
- `LONG_NONSENSE_WORDS` — OCR merged words together
- `SHORT_LINES` — Layout might confuse the OCR

### Claim Separation (`output/llm_packets/*_claims.json`)

Every sentence is tagged:
- `narrative` — plain storytelling
- `observed` — factual report of what happened
- `subjective` — what the author felt
- `metaphysical` — spiritual/religious claims
- `therapeutic` — healing/medical claims
- `interpretive_leap` — "therefore this proves that..."

### Interpretive Leaps (`output/logs/interpretive_leaps.json`)

Flags sentences where the author jumps from experience to certainty. Look for:
- `therefore`, `obviously`, `proves`, `must be`, `without doubt`
- "We have discovered that..."
- "This confirms that..."

### Master Manifest (`output/logs/master_manifest.json`)

Complete record of everything processed:
- Every file and its hash
- Pipeline settings used
- Chapter stats
- QC summary

---

## Adding More Chapters

The current `CHAPTER_MAP` in `config.py` only has Introduction, Chapter 1, and Chapter 2:

```python
CHAPTER_MAP = {
    "00_introduction": [...],
    "01_you_have_to_die_to_be_reborn": [...],
    "02_to_begin_again": [...],
}
```

To add Chapter 3 and beyond:

1. Find the spread numbers by looking at `output/spreads/`
2. Add to `config.py`:
   ```python
   "03_chapter_name": [
       "spread_024_L", "spread_024_R",
       ...
   ],
   ```
3. Update `RUNNING_HEADERS` if the chapter has a new running header
4. Re-run `python3 06_build_chapters.py`

---

## Common Problems and Fixes

| Problem | Likely Cause | Fix |
|---------|-------------|-----|
| OCR produces gibberish | Wrong PSM mode | Try `python3 scripts/tune.py test --spread N` to find best PSM |
| Headers keep appearing in text | Headers not in `RUNNING_HEADERS` list | Add them to `config.py` |
| Chapter file is empty or wrong pages | Chapter map doesn't match the PDF | Check spread images, update `CHAPTER_MAP` |
| "No module named X" error | Missing Python package | Run `pip install --break-system-packages X` |
| Tesseract not found | .tesseract folder missing | It should be in the project root. Re-clone if missing. |
| PDF not found error | Wrong filename or location | Place your PDF at `input/journeysbrightworld.pdf` or update `config.py` |

---

## Quick Reference Card

```bash
# Full pipeline
python3 run_all.py

# Tune OCR for a page
python3 scripts/tune.py test --spread 10

# View tuning history
python3 scripts/tune.py log

# Just OCR (skip analysis)
python3 01_render_pdf.py && python3 02_split_pages.py && python3 03_clean_images.py && python3 04_ocr_pages.py && python3 05_clean_text.py

# Quality check
python3 07_advanced_qc.py

# Build chapters after changing config
python3 06_build_chapters.py

# Generate AI analysis packets
python3 12_build_llm_packet.py

# Find all the analysis
ls output/logs/
```
