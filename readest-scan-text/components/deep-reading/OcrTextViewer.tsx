/**
 * OcrTextViewer — Shows raw and cleaned OCR text for a page.
 */
'use client';

import React, { useState } from 'react';
import { useOcrStore } from '@/store/ocrStore';

interface OcrTextViewerProps {
  bookHash: string;
  pageIndex: number;
}

export function OcrTextViewer({ bookHash, pageIndex }: OcrTextViewerProps) {
  const [showCleaned, setShowCleaned] = useState(true);
  const unit = useOcrStore((s) => s.getPageText(bookHash, pageIndex));

  if (!unit) {
    return (
      <div className="p-4 text-sm text-gray-500">
        No OCR text available for page {pageIndex + 1}.
      </div>
    );
  }

  const displayText = showCleaned && unit.cleanedText
    ? unit.cleanedText
    : unit.text;

  return (
    <div className="p-3">
      <div className="flex items-center justify-between mb-2">
        <span className="text-xs text-gray-500">
          Page {pageIndex + 1} — {unit.confidence > 0 ? `${(unit.confidence * 100).toFixed(0)}% confidence` : 'unknown confidence'}
        </span>
        <button
          onClick={() => setShowCleaned(!showCleaned)}
          className="text-xs text-blue-500 underline"
        >
          {showCleaned ? 'Show raw' : 'Show cleaned'}
        </button>
      </div>
      <div className="text-sm whitespace-pre-wrap font-serif leading-relaxed max-h-96 overflow-y-auto bg-gray-50 dark:bg-gray-900 p-3 rounded">
        {displayText || '(empty)'}
      </div>
    </div>
  );
}
