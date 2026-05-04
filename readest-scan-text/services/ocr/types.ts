/**
 * OCR Types — Shared type definitions for the ScanText Layer.
 */
import type { PageClassification } from './scanDetectionService';
import type { UnitKind, CropBox, OcrPageUnit } from './pdfPageImageService';
import type { OcrImageInput, OcrOptions, OcrResult, OcrEngine } from './ocrEngine';
import type { OcrTextUnit, OcrCacheIndex } from './ocrCacheService';
import type { CleanResult } from './ocrCleanService';

// Re-export all types
export type {
  PageClassification,
  UnitKind,
  CropBox,
  OcrPageUnit,
  OcrImageInput,
  OcrOptions,
  OcrResult,
  OcrEngine,
  OcrTextUnit,
  OcrCacheIndex,
  CleanResult,
};

/** OCR processing status for a book */
export type OcrBookStatus = 'idle' | 'scanning' | 'ocr_processing' | 'ready' | 'error';

/** Per-page OCR status */
export interface OcrPageStatus {
  pageIndex: number;
  classification: PageClassification;
  hasOcr: boolean;
  confidence: number;
  textLength: number;
  error?: string;
}

/** Overall OCR state for a book */
export interface OcrBookState {
  bookHash: string;
  status: OcrBookStatus;
  totalPages: number;
  pagesProcessed: number;
  pagesWithOcr: number;
  averageConfidence: number;
  lastProcessedAt: number;
  pageStatuses: OcrPageStatus[];
}
