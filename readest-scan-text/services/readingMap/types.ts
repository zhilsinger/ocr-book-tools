/**
 * Reading Map Types — Chapter/section structure for scanned books.
 */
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

/** Three-pass analysis result for a chapter */
export type AnalysisPass = 'first' | 'second' | 'third';

export interface ChapterAnalysis {
  chapterId: string;
  chapterTitle: string;
  generatedAt: number;
  passes: Record<AnalysisPass, string>;
  quotes: string[];
  timeline: string[];
  keySymbols: string[];
  claimsNeedingVerification: string[];
  uncertainOcrZones: string[];
}
