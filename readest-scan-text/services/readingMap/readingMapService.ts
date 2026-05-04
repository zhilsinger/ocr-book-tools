/**
 * Phase 6 — Reading Map / Chapter Extraction Service
 * Builds a structured reading map from OCR'd book text.
 * Maps: chapters, sections, session markers, narrative types.
 */
import type { OcrTextUnit } from './ocr/ocrCacheService';

export type SectionKind =
  | 'chapter-title'
  | 'quote'
  | 'narrative'
  | 'session'
  | 'medical-description'
  | 'reflection'
  | 'unknown';

export interface ReadingMapSection {
  id: string;
  label: string;
  startPage: number;
  endPage: number;
  kind: SectionKind;
  summary?: string;
}

export interface ReadingMapChapter {
  id: string;
  title: string;
  startPage: number;
  endPage: number;
  confidence: number;
  sections: ReadingMapSection[];
}

export interface ReadingMap {
  bookHash: string;
  chapters: ReadingMapChapter[];
  generatedAt: number;
}

/**
 * Build a reading map from OCR text units.
 * Uses heading detection and content analysis to identify chapter boundaries.
 */
export function buildReadingMap(
  bookHash: string,
  units: OcrTextUnit[],
): ReadingMap {
  const chapters: ReadingMapChapter[] = [];
  let currentChapter: ReadingMapChapter | null = null;

  for (const unit of units) {
    const text = unit.cleanedText ?? unit.text;
    const lines = text.split('\n');

    for (let i = 0; i < lines.length; i++) {
      const line = lines[i].trim();

      // Detect chapter title
      const chapterMatch = line.match(/^(?:Chapter|CHAPTER)\s+(\d+)[:.]?\s*(.*)/i);
      if (chapterMatch) {
        if (currentChapter) {
          chapters.push(currentChapter);
        }
        currentChapter = {
          id: `ch-${chapterMatch[1]}`,
          title: chapterMatch[2] || `Chapter ${chapterMatch[1]}`,
          startPage: unit.pdfPageIndex,
          endPage: unit.pdfPageIndex,
          confidence: 0.95,
          sections: [],
        };
        continue;
      }

      // Detect session markers within chapter
      if (currentChapter) {
        const sessionMatch = line.match(/^(?:Session|SESSION)\s+(\d+)/i);
        if (sessionMatch) {
          currentChapter.sections.push({
            id: `sec-${currentChapter.id}-s${sessionMatch[1]}`,
            label: `Session ${sessionMatch[1]}`,
            startPage: unit.pdfPageIndex,
            endPage: unit.pdfPageIndex,
            kind: 'session',
          });
        }
        currentChapter.endPage = unit.pdfPageIndex;
      }
    }
  }

  if (currentChapter) {
    chapters.push(currentChapter);
  }

  return {
    bookHash,
    chapters,
    generatedAt: Date.now(),
  };
}

/**
 * Generate a three-pass analysis prompt for a chapter.
 * Matches the methodology from the Python pipeline.
 */
export function generateAnalysisPrompt(
  chapter: ReadingMapChapter,
  chapterText: string,
): string {
  return `You are analyzing "${chapter.title}" from a scanned book.

PASS 1 — What happened:
Extract factual narrative events (who, what, when, where).
No interpretation. No symbolism.

PASS 2 — What it means to the author:
Identify the author's interpretations, metaphors, and meaning-making.
Separate spiritual/mystical conclusions from raw events.

PASS 3 — Modern comparison:
Compare claims to modern understanding. What holds up? What needs caution?

IMPORTANT: The book blends medicine, memoir, mysticism, and therapy philosophy.
Separate observed experience from interpretation.
Flag interpretive leaps (therefore, obviously, proves, must be).

Text:
${chapterText.slice(0, 15000)}`;
}
