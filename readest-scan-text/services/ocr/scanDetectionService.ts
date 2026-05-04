/**
 * Phase 1 — Scanned PDF Detection Service
 * Identifies whether a PDF has selectable text or is image-only.
 * Outputs page classification: text_pdf | image_pdf | mixed_pdf | two_page_spread | unknown
 */
import type { SectionItem } from '@/libs/document';

export type PageClassification =
  | 'text_pdf'
  | 'image_pdf'
  | 'mixed_pdf'
  | 'two_page_spread'
  | 'unknown';

export interface ScannedPageResult {
  pageIndex: number;
  classification: PageClassification;
  textLength: number;
  aspectRatio: number;
  confidence: number; // 0-1
}

const MIN_TEXT_LENGTH_SCANNED = 50; // Below this = likely image-only
const SPREAD_ASPECT_RATIO_THRESHOLD = 1.6; // Wider than this = possible two-page spread

export async function detectScannedPdf(
  sections: SectionItem[],
): Promise<ScannedPageResult[]> {
  const results: ScannedPageResult[] = [];

  for (let i = 0; i < sections.length; i++) {
    const section = sections[i];
    let textLength = 0;
    let aspectRatio = 1.0;

    // Try to extract text
    try {
      if (section.loadText) {
        const text = await section.loadText();
        textLength = text?.length ?? 0;
      }
      if (section.createDocument) {
        const doc = await section.createDocument();
        textLength = Math.max(textLength, doc.body.textContent?.length ?? 0);
      }
    } catch {
      textLength = 0;
    }

    // Get page dimensions if available
    if (section.pageSpread) {
      // pageSpread hints at spread layout
      aspectRatio = SPREAD_ASPECT_RATIO_THRESHOLD + 0.1;
    }

    // Classify
    let classification: PageClassification = 'unknown';
    if (textLength < MIN_TEXT_LENGTH_SCANNED) {
      classification = aspectRatio > SPREAD_ASPECT_RATIO_THRESHOLD
        ? 'two_page_spread'
        : 'image_pdf';
    } else if (textLength < MIN_TEXT_LENGTH_SCANNED * 5) {
      classification = 'mixed_pdf';
    } else {
      classification = 'text_pdf';
    }

    const confidence = textLength > 0
      ? Math.min(textLength / (MIN_TEXT_LENGTH_SCANNED * 10), 1)
      : 0.3; // Low confidence for image-only pages

    results.push({
      pageIndex: i,
      classification,
      textLength,
      aspectRatio,
      confidence,
    });
  }

  return results;
}

/** Quick check: is this PDF mostly scanned images? */
export function isMostlyScanned(results: ScannedPageResult[]): boolean {
  const scanned = results.filter(
    (r) => r.classification === 'image_pdf' || r.classification === 'two_page_spread',
  );
  return scanned.length > results.length * 0.7; // >70% scanned pages
}

/** Count spread pages that need splitting */
export function countSpreadPages(results: ScannedPageResult[]): number {
  return results.filter((r) => r.classification === 'two_page_spread').length;
}
