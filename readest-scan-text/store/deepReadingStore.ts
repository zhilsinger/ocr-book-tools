/**
 * Deep Reading Store — Analysis state for the three-pass reading system.
 */
import { create } from 'zustand';
import type { ReadingMap } from '@/services/readingMap/types';
import type { ChapterAnalysis, AnalysisPass } from '@/services/readingMap/types';

interface DeepReadingState {
  /** Per-book reading maps */
  readingMaps: Record<string, ReadingMap>;
  /** Per-chapter analyses (keyed by chapterId) */
  analyses: Record<string, ChapterAnalysis>;
  /** Which pass is currently active */
  activePass: Record<string, AnalysisPass>; // keyed by chapterId
  /** Panel visibility per book */
  panelOpen: Record<string, boolean>;

  // Actions
  setReadingMap: (bookHash: string, map: ReadingMap) => void;
  setChapterAnalysis: (chapterId: string, analysis: ChapterAnalysis) => void;
  setActivePass: (chapterId: string, pass: AnalysisPass) => void;
  togglePanel: (bookHash: string) => void;
  openPanel: (bookHash: string) => void;
  closePanel: (bookHash: string) => void;
  clearBookAnalysis: (bookHash: string) => void;
}

export const useDeepReadingStore = create<DeepReadingState>((set) => ({
  readingMaps: {},
  analyses: {},
  activePass: {},
  panelOpen: {},

  setReadingMap(bookHash, map) {
    set((state) => ({
      readingMaps: { ...state.readingMaps, [bookHash]: map },
    }));
  },

  setChapterAnalysis(chapterId, analysis) {
    set((state) => ({
      analyses: { ...state.analyses, [chapterId]: analysis },
    }));
  },

  setActivePass(chapterId, pass) {
    set((state) => ({
      activePass: { ...state.activePass, [chapterId]: pass },
    }));
  },

  togglePanel(bookHash) {
    set((state) => ({
      panelOpen: {
        ...state.panelOpen,
        [bookHash]: !state.panelOpen[bookHash],
      },
    }));
  },

  openPanel(bookHash) {
    set((state) => ({
      panelOpen: { ...state.panelOpen, [bookHash]: true },
    }));
  },

  closePanel(bookHash) {
    set((state) => ({
      panelOpen: { ...state.panelOpen, [bookHash]: false },
    }));
  },

  clearBookAnalysis(bookHash) {
    set((state) => {
      const { [bookHash]: _, ...restMaps } = state.readingMaps;
      return { readingMaps: restMaps };
    });
  },
}));
