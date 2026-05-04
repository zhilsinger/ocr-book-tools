/**
 * Phase 4 — OCR Cache / Sidecar Service
 * Stores OCR results alongside the book without modifying the original PDF.
 * Pattern: Books/<book-dir>/ocr/index.json + per-page unit files.
 */
import type { OcrResult } from './ocrEngine';

export interface OcrTextUnit {
  id: string;
  bookHash: string;
  pdfPageIndex: number;
  unitIndex: number;
  text: string;
  confidence: number;
  language: string;
  raw?: unknown;
  cleanedText?: string;
  createdAt: number;
  updatedAt: number;
}

export interface OcrCacheIndex {
  bookHash: string;
  totalPages: number;
  totalUnits: number;
  lastProcessedAt: number;
  ocrEngine: string;
  units: Array<{
    id: string;
    pageIndex: number;
    unitIndex: number;
    wordCount: number;
    confidence: number;
  }>;
}

/**
 * Generate a unique ID for an OCR text unit.
 */
export function unitId(bookHash: string, pageIndex: number, unitIndex: number): string {
  return `${bookHash}-p${String(pageIndex).padStart(4, '0')}-u${unitIndex}`;
}

/**
 * Create an OCR text unit from a result.
 */
export function createOcrTextUnit(
  bookHash: string,
  pageIndex: number,
  unitIndex: number,
  result: OcrResult,
): OcrTextUnit {
  const now = Date.now();
  return {
    id: unitId(bookHash, pageIndex, unitIndex),
    bookHash,
    pdfPageIndex: pageIndex,
    unitIndex,
    text: result.text,
    confidence: result.confidence,
    language: result.language,
    raw: result.raw,
    cleanedText: undefined,
    createdAt: now,
    updatedAt: now,
  };
}

/**
 * Build the cache index from a list of units.
 */
export function buildCacheIndex(
  bookHash: string,
  units: OcrTextUnit[],
  engineId: string,
): OcrCacheIndex {
  return {
    bookHash,
    totalPages: new Set(units.map((u) => u.pdfPageIndex)).size,
    totalUnits: units.length,
    lastProcessedAt: Date.now(),
    ocrEngine: engineId,
    units: units.map((u) => ({
      id: u.id,
      pageIndex: u.pdfPageIndex,
      unitIndex: u.unitIndex,
      wordCount: u.text.split(/\s+/).filter(Boolean).length,
      confidence: u.confidence,
    })),
  };
}
