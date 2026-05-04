# OCR Book Analyzer — Beginner's Guide

> **No experience needed.** This guide assumes you've never used a terminal before.
> Every single step is spelled out. If something goes wrong, check the Troubleshooting section at the bottom.

---

## What This Tool Does

You have a scanned book PDF — like an old book where each page is just a picture (no searchable text). This tool:

1. Turns each page into a readable image
2. Splits two-page spreads into left and right pages
3. Removes margins, headers, and page numbers
4. Runs OCR (converts the image of text into actual text you can copy and search)
5. Builds chapter files
6. Checks for errors
7. Finds events, symbols, therapy terms, and dialogue in the text

When you're done, you have a folder of clean text files you can read, search, copy, and analyze.

---

## Before You Start — Do You Have These?

- A computer running Windows, Mac, or Linux
- About 15 minutes to set up
- Your scanned book PDF file

That's it. You don't need to know programming.

---

## Step 1: Download the Tool

Open a terminal (Command Prompt on Windows, Terminal on Mac, or any terminal on Linux) and type:

```bash
git clone https://github.com/zhilsinger/ocr-book-tools.git
```

> **What is git clone?** It downloads the project files from the internet to your computer. It's like downloading a ZIP file, but easier to update later.

If you see "command not found: git", you need to install Git first. Go to https://git-scm.com/downloads and download the installer for your computer. Run it, click "Next" through all the screens, then try the command again.

After the download finishes, move into the project folder:

```bash
cd ocr-book-tools/ocr-book-analyzer
```

> **What does `cd` mean?** "Change directory" — it's how you move between folders in the terminal. Think of it like double-clicking a folder.

---

## Step 2: Install Python

### Do you already have Python?

Type this in your terminal:

```bash
python3 --version
```

If you see something like `Python 3.10.0` or higher — you're good, skip to Step 3.

If you see "command not found" or a version below 3.9 — install Python:

1. Go to https://www.python.org/downloads/
2. Click the big yellow "Download Python" button
3. Run the installer
4. **IMPORTANT**: Check the box that says "Add Python to PATH" (it's at the bottom of the installer window)
5. Click "Install Now"
6. Close and reopen your terminal
7. Type `python3 --version` again to verify

---

## Step 3: Install the Required Tools

Copy and paste this entire line into your terminal and press Enter:

```bash
pip install --break-system-packages Pillow pymupdf pytesseract
```

> **What is pip?** It's Python's app store. This command downloads the tools our project needs.

If you see an error about "externally-managed-environment", use this instead:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install Pillow pymupdf pytesseract
```

> **What is a virtual environment?** It's a safe sandbox for Python tools. When you open a new terminal later, type `source .venv/bin/activate` first to re-enter the sandbox.

---

## Step 4: Verify Everything Works

Type this:

```bash
python3 -c "from PIL import Image; print('Ready!')"
```

If you see `Ready!` — everything is set up correctly. ✅

---

## Step 5: Place Your Book PDF

Find your scanned book PDF file. Move it into the `input/` folder inside the project:

**On Windows (File Explorer):**
1. Open File Explorer
2. Navigate to `ocr-book-tools/ocr-book-analyzer/input/`
3. Drag your PDF file into that folder
4. Rename it to `journeysbrightworld.pdf` (or update the filename in `config.py`)

**On Mac (Finder):**
1. Open Finder
2. Navigate to `ocr-book-tools/ocr-book-analyzer/input/`
3. Drag your PDF into the folder

---

## Step 6: Run the Pipeline

In your terminal (make sure you're in the `ocr-book-analyzer` folder), type:

```bash
python3 run_all.py
```

You'll see text scrolling by as each step runs. It looks like this:

```
============================================================
RUNNING: 01_render_pdf.py
============================================================
PDF: journeysbrightworld.pdf — 98 pages at 3.0x zoom
  [1/98] spread_001.png
  [2/98] spread_002.png
  ...
```

**How long does it take?** About 5-15 minutes for a full book. The OCR step (step 4) is the slowest part — it's reading every page image character by character.

When it finishes, you'll see:

```
============================================================
ALL OCR STEPS COMPLETE
============================================================
```

---

## Step 7: Read Your Results

Open the `output/` folder. Here's what you'll find:

| Folder | What's In It | Open When You Want To... |
|--------|-------------|--------------------------|
| `output/chapters/` | Complete chapter text files | Read your book as clean text |
| `output/logs/qc_report.json` | Quality report — which pages have problems | Check if OCR worked well |
| `output/logs/interpretive_leaps.json` | Sentences where the author jumps to conclusions | Find questionable claims |
| `output/llm_packets/` | AI-ready analysis packets | Send chapters to ChatGPT or other AI for deeper analysis |
| `output/layered_markdown/` | Blank templates for note-taking | Fill in your own analysis |
| `output/spreads/` | Page images | See what the OCR saw |

To read Chapter 1, open `output/chapters/01_you_have_to_die_to_be_reborn.txt` in any text editor (Notepad, TextEdit, VS Code, etc.).

---

## Understanding Your Results

### The QC Report

Open `output/logs/qc_report.json`. Each page gets scored. Look for pages with "warnings":

- `LOW_WORD_COUNT` — Page might be blank or badly cropped
- `HIGH_GARBAGE_RATIO` — OCR produced too much junk
- `LONG_NONSENSE_WORDS` — OCR merged words together

If a page has warnings, the text might have errors. The page number tells you which page to check.

### Interpretive Leaps

Open `output/logs/interpretive_leaps.json`. This flags sentences where the author uses words like "therefore," "obviously," "proves," or "must be" — places where they jump from describing an experience to claiming it as fact.

This is useful for separating what happened from what the author believes about what happened.

---

## How to Improve OCR Quality

Sometimes the default settings don't give the best results. Here's how to test different settings:

### Step 1: Test one page with different settings

```bash
python3 scripts/tune.py test --spread 10
```

This tests page 10 with 6 different configurations and shows you which works best. Example output:

```
Tested spread_010_L with 6 configs:

  default         | PSM=6 C=1.4 |  263 words | Anesthetic drugs...
  sparse_text     | PSM=4 C=1.4 |  257 words | 1: You Have to Die...
  auto_layout     | PSM=3 C=1.4 |  257 words | 1: You Have to Die...

Best: default (263 words)
```

### Step 2: See all your test results

```bash
python3 scripts/tune.py log
```

### Step 3: Apply the best settings

Open `config.py` in any text editor and change these lines:

```python
OCR_PSM = 6              # Change to best PSM from tests
CONTRAST_ENHANCE = 1.4   # Change to best contrast
```

Then re-run the steps that changed:

```bash
python3 03_clean_images.py
python3 04_ocr_pages.py
python3 05_clean_text.py
python3 06_build_chapters.py
```

---

## Running Individual Steps

You don't have to run everything every time. Here's what each numbered script does:

| Script | What It Does | When To Run It |
|--------|-------------|----------------|
| `01_render_pdf.py` | Turns PDF into images | Only if you changed the PDF |
| `02_split_pages.py` | Splits two-page spreads | Only after step 1 |
| `03_clean_images.py` | Crops and enhances images | After changing crop/contrast settings |
| `04_ocr_pages.py` | Runs OCR on images | After changing PSM or language |
| `05_clean_text.py` | Removes headers, fixes hyphens | After OCR |
| `06_build_chapters.py` | Assembles chapter files | After changing chapter map |
| `07_advanced_qc.py` | Quality check | After any OCR run |
| `08-11` | Extracts events, symbols, therapy, dialogue | After chapters are built |
| `12-13` | Creates AI packets and templates | After chapters are built |
| `15-17` | Finds sessions, separates claims, detects leaps | After chapters are built |
| `18` | Builds master manifest | After everything else |

Example — re-run just the OCR after changing settings:

```bash
python3 04_ocr_pages.py
python3 05_clean_text.py
python3 06_build_chapters.py
python3 07_advanced_qc.py
```

---

## Adding More Chapters

The config file (`config.py`) has a `CHAPTER_MAP` that tells the tool which pages belong to which chapter. Currently it only has Introduction, Chapter 1, and Chapter 2.

To add Chapter 3 and beyond:

1. Look at the page images in `output/spreads/` to find where Chapter 3 starts
2. Open `config.py`
3. Add a new entry:

```python
"03_chapter_name": [
    "spread_024_L", "spread_024_R",
    "spread_025_L", "spread_025_R",
    # ... more pages ...
],
```

4. Re-run: `python3 06_build_chapters.py`

---

## Troubleshooting

### "python3: command not found"
Python isn't installed or not in your PATH. Go back to Step 2.

### "No module named 'PIL'"
The tools didn't install correctly. Re-run Step 3.

### "PDF not found"
Your PDF isn't in the `input/` folder, or it's named differently. Check:
- Is the file in `ocr-book-analyzer/input/`?
- Is it named exactly `journeysbrightworld.pdf`?
- If it has a different name, change `INPUT_PDF` in `config.py`

### "Permission denied"
On Mac/Linux, you might need to make scripts executable:
```bash
chmod +x *.py
```

### OCR produces gibberish
The page image quality or settings need adjustment. Try:
1. `python3 scripts/tune.py test --spread N` (replace N with a page number)
2. Find which config gives the most words
3. Apply that config in `config.py`

### The terminal says "Killed" or freezes
The book might be too large for your computer's memory. Try processing fewer pages by running individual steps with specific page ranges.

### A step failed — what now?
Look at the last thing printed before the error. It usually tells you which file had the problem. Common fixes:
- If `01_render_pdf.py` fails: Your PDF might be corrupted. Try opening it in a normal PDF reader first.
- If `04_ocr_pages.py` fails: Re-run it. OCR is the most memory-intensive step.
- If nothing works: Delete the `output/` folder and try `python3 run_all.py` again from scratch.

### I closed the terminal — where am I?
When you open a new terminal, you start in your home folder. Type:
```bash
cd ocr-book-tools/ocr-book-analyzer
```
to get back to the project. If you used a virtual environment, also type:
```bash
source .venv/bin/activate
```

---

## Quick Reference — Common Commands

```bash
# Full pipeline
python3 run_all.py

# Test OCR settings on one page
python3 scripts/tune.py test --spread 10

# View tuning history
python3 scripts/tune.py log

# Just OCR (skip analysis)
python3 01_render_pdf.py && python3 02_split_pages.py && python3 03_clean_images.py && python3 04_ocr_pages.py && python3 05_clean_text.py

# Quality check
python3 07_advanced_qc.py

# Build chapters after changing config
python3 06_build_chapters.py
```

---

## Need Help?

If something doesn't work: take a screenshot of your terminal showing the error, and the exact steps you followed. This makes it much easier to figure out what went wrong.
