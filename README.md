# OCR Book Tools

Three projects extracted and built from detailed technical conversation transcripts.

## Projects

### 1. OCR Book Analyzer (`ocr-book-analyzer/`)
Sixteen-step pipeline for scanned book PDFs:
- Render → split spreads → clean → OCR (Tesseract 5.3.4 local) → build chapters
- QC scoring with garbage detection, confidence tracking
- Event/symbolic/therapy/dialogue extraction
- LLM evidence packets with three-pass analysis prompts
- Claim separation, interpretive leap detection
- Master manifest with file hashes and provenance

### 2. Readest ScanText Layer (`readest-scan-text/`)
TypeScript services for the Readest ebook reader app:
- Scan detection (text_pdf / image_pdf / two_page_spread)
- Page image extraction with spread splitting and crop
- OCR engine abstraction (Tesseract.js + stub)
- Sidecar cache system (never mutates original PDF)
- Text cleaning (headers, hyphens, paragraph normalization)
- Reading map (chapter extraction, session markers)
- Three-pass AI analysis prompts (events / meaning / modern comparison)
- Zustand stores (OCR state, deep reading state)
- React UI components (DeepReadingPanel, OcrStatusCard, OcrTextViewer, ChapterPasses)

### 3. Heritage Artifact Capture (`heritage-capture/`)
Pipeline for cultural heritage artifact imaging:
- Enhancement stack (grayscale, autocontrast, CLAHE, edge detection, emboss, Sobel)
- Shadow variance mapping and raking-light difference analysis
- Candidate mark detection with contour analysis
- Confidence scoring with positive/negative evidence weights
- Field capture checklists by material type (stone, wood, leather, paper)
- Data preservation rules (RAW / MASTER / DERIVATIVE)
