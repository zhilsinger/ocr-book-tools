/**
 * ChapterPasses — Displays the three-pass analysis for a chapter.
 */
'use client';

import React from 'react';
import { useDeepReadingStore } from '@/store/deepReadingStore';
import type { AnalysisPass } from '@/services/readingMap/types';

const PASS_LABELS: Record<AnalysisPass, string> = {
  first: '1st Pass — What Happened',
  second: '2nd Pass — What It Means',
  third: '3rd Pass — Modern View',
};

interface ChapterPassesProps {
  chapterId: string;
  onRequestAnalysis?: (pass: AnalysisPass) => void;
}

export function ChapterPasses({ chapterId, onRequestAnalysis }: ChapterPassesProps) {
  const analysis = useDeepReadingStore((s) => s.analyses[chapterId]);
  const activePass = useDeepReadingStore((s) => s.activePass[chapterId]) ?? 'first';
  const setActivePass = useDeepReadingStore((s) => s.setActivePass);

  if (!analysis) {
    return (
      <div className="p-4 text-sm text-gray-500">
        No analysis yet.
        {onRequestAnalysis && (
          <button
            onClick={() => onRequestAnalysis('first')}
            className="ml-2 text-blue-500 underline"
          >
            Analyze chapter
          </button>
        )}
      </div>
    );
  }

  const passes: AnalysisPass[] = ['first', 'second', 'third'];

  return (
    <div className="p-3">
      {/* Pass selector tabs */}
      <div className="flex gap-1 mb-3 border-b">
        {passes.map((pass) => (
          <button
            key={pass}
            onClick={() => setActivePass(chapterId, pass)}
            className={`px-3 py-1 text-xs rounded-t ${
              activePass === pass
                ? 'bg-blue-500 text-white'
                : 'bg-gray-100 dark:bg-gray-800 text-gray-600'
            }`}
          >
            {PASS_LABELS[pass]}
          </button>
        ))}
      </div>

      {/* Active pass content */}
      <div className="text-sm whitespace-pre-wrap leading-relaxed max-h-96 overflow-y-auto bg-gray-50 dark:bg-gray-900 p-3 rounded">
        {analysis.passes[activePass] || 'No content for this pass.'}
      </div>

      {/* Quotes */}
      {analysis.quotes.length > 0 && (
        <details className="mt-2 text-xs">
          <summary className="cursor-pointer text-gray-500">
            {analysis.quotes.length} extracted quotes
          </summary>
          <div className="mt-1 space-y-1">
            {analysis.quotes.map((q, i) => (
              <blockquote key={i} className="border-l-2 border-gray-300 pl-2 italic">
                {q}
              </blockquote>
            ))}
          </div>
        </details>
      )}
    </div>
  );
}
