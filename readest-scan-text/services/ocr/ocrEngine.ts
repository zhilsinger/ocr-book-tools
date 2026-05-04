/**
 * Phase 3 — OCR Engine Abstraction
 * Interface for OCR engines (Tesseract.js, native, cloud).
 * First engine: Tesseract.js. Later: native Tauri OCR plugin.
 */
import type { OcrPageUnit } from './pdfPageImageService';

export interface OcrImageInput {
  imageData: ImageData | ArrayBuffer;
  width: number;
  height: number;
}

export interface OcrOptions {
  language?: string;
  psm?: number; // Page Segmentation Mode
  oem?: number; // OCR Engine Mode
}

export interface OcrResult {
  text: string;
  confidence: number;
  language: string;
  raw?: unknown;
}

export interface OcrEngine {
  id: string;
  label: string;
  supportsOffline: boolean;
  recognize(input: OcrImageInput, options: OcrOptions): Promise<OcrResult>;
}

// Default OCR settings (matching Python pipeline: --psm 6 --oem 3)
export const DEFAULT_OCR_OPTIONS: OcrOptions = {
  language: 'eng',
  psm: 6, // Single uniform block of text
  oem: 3, // Default engine
};

// Alternative page types for different layouts
export const OCR_OPTIONS_BY_PAGE_TYPE: Record<string, OcrOptions> = {
  default: { language: 'eng', psm: 6, oem: 3 },
  sparse: { language: 'eng', psm: 4, oem: 3 },   // Sparse text
  column: { language: 'eng', psm: 6, oem: 3 },    // Single column
  singleLine: { language: 'eng', psm: 7, oem: 3 }, // Single line/quote
};
