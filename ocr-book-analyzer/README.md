# OCR Book Analyzer

Sixteen-script pipeline for processing scanned book PDFs into clean, structured,
evidence-preserving chapter text with three-pass AI analysis support.

Drop a PDF in `input/` and run `python3 run_all.py`.

Built from the comprehensive spec in ocr1.txt — split spreads, OCR with Tesseract 5.3.4,
QC scoring, event/symbolic/therapy/dialogue extraction, claim separation,
interpretive leap detection, and master manifest with file hashes.

