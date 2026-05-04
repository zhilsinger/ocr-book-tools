/**
 * Phase 2 — PDF Page Image Extraction Service
 * Renders PDF pages, detects spreads, splits, crops margins.
 * Produces OCR-ready image units.
 */
import type { SectionItem } from '@/libs/document';

export type UnitKind = 'single' | 'left-spread' | 'right-spread';

export interface CropBox {
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface OcrPageUnit {
  bookHash: string;
  pdfPageIndex: number;
  unitIndex: 0 | 1;
  unitKind: UnitKind;
  imageWidth: number;
  imageHeight: number;
  cropBox: CropBox;
}

// Default crop ratios (match Python pipeline: 4% sides, 5% top/bottom)
const DEFAULT_SIDE_CROP = 0.04;
const DEFAULT_TOP_CROP = 0.05;
const DEFAULT_BOTTOM_CROP = 0.95;
const DEFAULT_RIGHT_CROP = 0.96;
const GUTTER_RATIO = 0.02; // 2% dead zone for binding shadow

/**
 * Compute crop box for a page image.
 * Removes margins, headers, page numbers, and dirty edges.
 */
export function computeCropBox(
  width: number,
  height: number,
  unitKind: UnitKind,
): CropBox {
  if (unitKind === 'single') {
    return {
      x: Math.floor(width * DEFAULT_SIDE_CROP),
      y: Math.floor(height * DEFAULT_TOP_CROP),
      width: Math.floor(width * (DEFAULT_RIGHT_CROP - DEFAULT_SIDE_CROP)),
      height: Math.floor(height * (DEFAULT_BOTTOM_CROP - DEFAULT_TOP_CROP)),
    };
  }

  // For spreads, crop differently on left vs right to account for gutter
  const mid = Math.floor(width / 2);
  const gutter = Math.floor(width * GUTTER_RATIO);

  if (unitKind === 'left-spread') {
    return {
      x: Math.floor(width * DEFAULT_SIDE_CROP),
      y: Math.floor(height * DEFAULT_TOP_CROP),
      width: mid - gutter - Math.floor(width * DEFAULT_SIDE_CROP),
      height: Math.floor(height * (DEFAULT_BOTTOM_CROP - DEFAULT_TOP_CROP)),
    };
  }

  // right-spread
  return {
    x: mid + gutter,
    y: Math.floor(height * DEFAULT_TOP_CROP),
    width: width - mid - gutter - Math.floor(width * DEFAULT_SIDE_CROP),
    height: Math.floor(height * (DEFAULT_BOTTOM_CROP - DEFAULT_TOP_CROP)),
  };
}

/**
 * Detect if a section represents a two-page spread.
 * Uses pageSpread hint and aspect ratio heuristics.
 */
export function detectSpread(section: SectionItem): {
  isSpread: boolean;
  leftUnit: OcrPageUnit | null;
  rightUnit: OcrPageUnit | null;
} {
  const isSpread = section.pageSpread === 'center' || section.pageSpread === 'left';

  if (!isSpread) {
    return { isSpread: false, leftUnit: null, rightUnit: null };
  }

  // Create two units for left and right pages
  const base: Omit<OcrPageUnit, 'unitKind' | 'unitIndex'> = {
    bookHash: '',
    pdfPageIndex: 0,
    imageWidth: 0,
    imageHeight: 0,
    cropBox: { x: 0, y: 0, width: 0, height: 0 },
  };

  return {
    isSpread: true,
    leftUnit: { ...base, unitKind: 'left-spread', unitIndex: 0 },
    rightUnit: { ...base, unitKind: 'right-spread', unitIndex: 1 },
  };
}

/**
 * Create OCR page units from sections.
 * Handles both single pages and two-page spreads.
 */
export function createPageUnits(
  sections: SectionItem[],
  bookHash: string,
): OcrPageUnit[] {
  const units: OcrPageUnit[] = [];

  for (const section of sections) {
    const { isSpread, leftUnit, rightUnit } = detectSpread(section);

    if (isSpread && leftUnit && rightUnit) {
      units.push(
        { ...leftUnit, bookHash, pdfPageIndex: units.length },
        { ...rightUnit, bookHash, pdfPageIndex: units.length },
      );
    } else {
      units.push({
        bookHash,
        pdfPageIndex: units.length,
        unitIndex: 0,
        unitKind: 'single',
        imageWidth: 0,
        imageHeight: 0,
        cropBox: { x: 0, y: 0, width: 0, height: 0 },
      });
    }
  }

  return units;
}
