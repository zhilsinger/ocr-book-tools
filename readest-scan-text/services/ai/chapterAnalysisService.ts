/**
 * Chapter Analysis Service — Orchestrates three-pass AI analysis.
 * Uses the existing AI provider layer and deep reading prompts.
 */
import type { ReadingMapChapter } from '../readingMap/types';
import type { ChapterAnalysis, AnalysisPass } from '../readingMap/types';
import { deepReadingPrompts } from './deepReadingPrompts';

export type AiProvider = {
  generateText: (prompt: string) => Promise<string>;
};

let aiProvider: AiProvider | null = null;

export function setAiProvider(provider: AiProvider) {
  aiProvider = provider;
}

export function getAiProvider(): AiProvider | null {
  return aiProvider;
}

/** Run a single analysis pass on a chapter */
export async function runAnalysisPass(
  chapter: ReadingMapChapter,
  text: string,
  pass: AnalysisPass,
): Promise<string> {
  if (!aiProvider) {
    throw new Error('No AI provider configured. Call setAiProvider() first.');
  }

  const prompts: Record<AnalysisPass, (ch: ReadingMapChapter, t: string) => string> = {
    first: deepReadingPrompts.firstPass,
    second: deepReadingPrompts.secondPass,
    third: deepReadingPrompts.thirdPass,
  };

  const prompt = prompts[pass](chapter, text);
  return aiProvider.generateText(prompt);
}

/** Run all three passes on a chapter */
export async function analyzeChapter(
  chapter: ReadingMapChapter,
  text: string,
): Promise<ChapterAnalysis> {
  const [first, second, third] = await Promise.all([
    runAnalysisPass(chapter, text, 'first').catch((e) => `Error: ${e.message}`),
    runAnalysisPass(chapter, text, 'second').catch((e) => `Error: ${e.message}`),
    runAnalysisPass(chapter, text, 'third').catch((e) => `Error: ${e.message}`),
  ]);

  // Extract quotes
  const quotes = text.match(/"([^"]{20,200})"/g)?.map((q) => q.slice(1, -1)) ?? [];

  return {
    chapterId: chapter.id,
    chapterTitle: chapter.title,
    generatedAt: Date.now(),
    passes: { first, second, third },
    quotes: quotes.slice(0, 10),
    timeline: [],
    keySymbols: [],
    claimsNeedingVerification: [],
    uncertainOcrZones: [],
  };
}

/** Generate a summary for a chapter */
export async function summarizeChapter(
  chapter: ReadingMapChapter,
  text: string,
): Promise<string> {
  if (!aiProvider) throw new Error('No AI provider configured.');
  return aiProvider.generateText(deepReadingPrompts.summary(chapter, text));
}

/** Extract claims that need verification */
export async function extractClaims(
  chapter: ReadingMapChapter,
  text: string,
): Promise<string> {
  if (!aiProvider) throw new Error('No AI provider configured.');
  return aiProvider.generateText(deepReadingPrompts.claimsCheck(chapter, text));
}
