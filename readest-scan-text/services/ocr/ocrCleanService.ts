/**
 * Phase 5 — OCR Text Cleaning Service
 * Strips repeated headers, page numbers, fixes hyphens, normalizes paragraphs.
 * This is where raw OCR becomes usable reading material.
 * Implements the same logic as the Python 05_clean_text.py pipeline.
 */

export interface CleanResult {
  rawText: string;
  cleanedText: string;
  headersRemoved: number;
  pageNumbersRemoved: number;
  hyphensFixed: number;
  uncertainZones: Array<{ text: string; reason: string }>;
}

// Default running headers to strip (customizable per book)
const DEFAULT_HEADERS: string[] = [];

/**
 * Clean OCR text: remove headers, page numbers, fix hyphens, normalize.
 * Never overwrites rawText — cleanedText is always derived.
 */
export function cleanOcrText(
  rawText: string,
  headers: string[] = DEFAULT_HEADERS,
): CleanResult {
  const lines = rawText.split('\n');
  const cleaned: string[] = [];
  let headersRemoved = 0;
  let pageNumbersRemoved = 0;
  const uncertainZones: CleanResult['uncertainZones'] = [];

  for (const line of lines) {
    const trimmed = line.trim();

    // Empty lines
    if (!trimmed) {
      cleaned.push('');
      continue;
    }

    // Standalone page numbers
    if (/^\d{1,4}$/.test(trimmed)) {
      pageNumbersRemoved++;
      continue;
    }

    // Running headers
    if (headers.some((h) => trimmed.toLowerCase().includes(h.toLowerCase()))) {
      headersRemoved++;
      continue;
    }

    // Short garbage lines (1-2 non-alpha chars)
    if (trimmed.length <= 2 && !/[a-zA-Z]/.test(trimmed)) {
      uncertainZones.push({ text: trimmed, reason: 'possible_garbage' });
      continue;
    }

    // Flag very long words as uncertain
    const longWords = trimmed.match(/\b[a-zA-Z]{25,}\b/g);
    if (longWords) {
      uncertainZones.push({ text: trimmed, reason: 'long_word_possible_ocr_error' });
    }

    cleaned.push(trimmed);
  }

  let cleanedText = cleaned.join('\n');

  // Fix hyphenated line breaks: "pro-\nduce" -> "produce"
  let hyphensFixed = 0;
  cleanedText = cleanedText.replace(/(\w+)-\n(\w+)/g, (_m, a, b) => {
    hyphensFixed++;
    return `${a}${b}`;
  });

  // Convert single newlines inside paragraphs to spaces
  cleanedText = cleanedText.replace(/(?<!\n)\n(?!\n)/g, ' ');

  // Normalize whitespace
  cleanedText = cleanedText.replace(/[ \t]+/g, ' ');

  // Restore paragraph breaks
  cleanedText = cleanedText.replace(/\n{3,}/g, '\n\n');

  return {
    rawText,
    cleanedText: cleanedText.trim(),
    headersRemoved,
    pageNumbersRemoved,
    hyphensFixed,
    uncertainZones,
  };
}

/**
 * Detect chapter headings from cleaned text.
 * Heuristic: short uppercase lines, numbered patterns, known title formats.
 */
export function detectChapterHeadings(text: string): Array<{
  index: number;
  line: string;
  confidence: number;
}> {
  const lines = text.split('\n');
  const headings: Array<{ index: number; line: string; confidence: number }> = [];

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i].trim();
    if (!line || line.length > 80) continue;

    let confidence = 0;

    // Chapter + number pattern
    if (/^(?:Chapter|CHAPTER)\s+\d+/i.test(line)) {
      confidence = 0.95;
    }
    // "N: Title" or "N. Title" pattern
    else if (/^\d+[.:]\s+.+/.test(line) && line.length < 60) {
      confidence = 0.8;
    }
    // Short, mostly uppercase line (title)
    else if (line === line.toUpperCase() && line.length > 5 && line.length < 60) {
      confidence = 0.5;
    }

    if (confidence > 0) {
      headings.push({ index: i, line, confidence });
    }
  }

  return headings;
}
