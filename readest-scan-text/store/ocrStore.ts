/**
 * OCR Store — Zustand store for OCR processing state.
 * Tracks scan detection, OCR progress, and results per book.
 */
import { create } from 'zustand';
import type { OcrBookState, OcrBookStatus, OcrPageStatus } from '@/services/ocr/types';
import type { OcrTextUnit, OcrCacheIndex } from '@/services/ocr/ocrCacheService';

interface OcrStoreState {
  /** Per-book OCR state */
  bookStates: Record<string, OcrBookState>;
  /** Per-book OCR text units */
  textUnits: Record<string, OcrTextUnit[]>;
  /** Per-book cache indexes */
  cacheIndexes: Record<string, OcrCacheIndex>;

  // Actions
  initBookOcr: (bookHash: string, totalPages: number) => void;
  setPageStatus: (bookHash: string, pageStatus: OcrPageStatus) => void;
  updateBookStatus: (bookHash: string, status: OcrBookStatus) => void;
  setTextUnits: (bookHash: string, units: OcrTextUnit[]) => void;
  setCacheIndex: (bookHash: string, index: OcrCacheIndex) => void;
  getPageText: (bookHash: string, pageIndex: number) => OcrTextUnit | undefined;
  isBookReady: (bookHash: string) => boolean;
  clearBookOcr: (bookHash: string) => void;
}

export const useOcrStore = create<OcrStoreState>((set, get) => ({
  bookStates: {},
  textUnits: {},
  cacheIndexes: {},

  initBookOcr(bookHash, totalPages) {
    set((state) => ({
      bookStates: {
        ...state.bookStates,
        [bookHash]: {
          bookHash,
          status: 'idle',
          totalPages,
          pagesProcessed: 0,
          pagesWithOcr: 0,
          averageConfidence: 0,
          lastProcessedAt: 0,
          pageStatuses: [],
        },
      },
    }));
  },

  setPageStatus(bookHash, pageStatus) {
    set((state) => {
      const bookState = state.bookStates[bookHash];
      if (!bookState) return state;

      const existing = bookState.pageStatuses.findIndex(
        (p) => p.pageIndex === pageStatus.pageIndex,
      );
      const pageStatuses = existing >= 0
        ? bookState.pageStatuses.map((p, i) => i === existing ? pageStatus : p)
        : [...bookState.pageStatuses, pageStatus];

      const pagesWithOcr = pageStatuses.filter((p) => p.hasOcr).length;
      const avgConf = pagesWithOcr > 0
        ? pageStatuses.filter((p) => p.hasOcr).reduce((s, p) => s + p.confidence, 0) / pagesWithOcr
        : 0;

      return {
        bookStates: {
          ...state.bookStates,
          [bookHash]: {
            ...bookState,
            pagesProcessed: pageStatuses.length,
            pagesWithOcr,
            averageConfidence: avgConf,
            lastProcessedAt: Date.now(),
            pageStatuses,
          },
        },
      };
    });
  },

  updateBookStatus(bookHash, status) {
    set((state) => ({
      bookStates: {
        ...state.bookStates,
        [bookHash]: {
          ...(state.bookStates[bookHash] ?? { bookHash, totalPages: 0, pagesProcessed: 0, pagesWithOcr: 0, averageConfidence: 0, lastProcessedAt: 0, pageStatuses: [] }),
          status,
        },
      },
    }));
  },

  setTextUnits(bookHash, units) {
    set((state) => ({
      textUnits: { ...state.textUnits, [bookHash]: units },
    }));
  },

  setCacheIndex(bookHash, index) {
    set((state) => ({
      cacheIndexes: { ...state.cacheIndexes, [bookHash]: index },
    }));
  },

  getPageText(bookHash, pageIndex) {
    const units = get().textUnits[bookHash] ?? [];
    return units.find((u) => u.pdfPageIndex === pageIndex);
  },

  isBookReady(bookHash) {
    return get().bookStates[bookHash]?.status === 'ready';
  },

  clearBookOcr(bookHash) {
    set((state) => {
      const { [bookHash]: _, ...restStates } = state.bookStates;
      const { [bookHash]: __, ...restUnits } = state.textUnits;
      const { [bookHash]: ___, ...restIndexes } = state.cacheIndexes;
      return { bookStates: restStates, textUnits: restUnits, cacheIndexes: restIndexes };
    });
  },
}));
