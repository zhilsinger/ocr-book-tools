/**
 * OcrStatusCard — Shows OCR processing status for the current book.
 */
'use client';

import React from 'react';
import { useOcrStore } from '@/store/ocrStore';
import type { OcrBookState } from '@/services/ocr/types';

interface OcrStatusCardProps {
  bookHash: string;
  onStartOcr?: () => void;
}

export function OcrStatusCard({ bookHash, onStartOcr }: OcrStatusCardProps) {
  const bookState = useOcrStore((s) => s.bookStates[bookHash]);
  const updateBookStatus = useOcrStore((s) => s.updateBookStatus);

  if (!bookState) {
    return (
      <div className="p-4 text-sm text-gray-500">
        No OCR data for this book.
        {onStartOcr && (
          <button
            onClick={onStartOcr}
            className="ml-2 text-blue-500 underline"
          >
            Start OCR
          </button>
        )}
      </div>
    );
  }

  const statusLabels: Record<string, string> = {
    idle: 'Ready to scan',
    scanning: 'Scanning pages...',
    ocr_processing: 'Running OCR...',
    ready: 'OCR complete',
    error: 'Error',
  };

  const progress = bookState.totalPages > 0
    ? Math.round((bookState.pagesWithOcr / bookState.totalPages) * 100)
    : 0;

  return (
    <div className="p-3 border rounded-lg bg-white dark:bg-gray-800 text-sm">
      <div className="flex items-center justify-between mb-2">
        <span className="font-medium">OCR Status</span>
        <span className={`text-xs px-2 py-0.5 rounded ${
          bookState.status === 'ready' ? 'bg-green-100 text-green-700' :
          bookState.status === 'error' ? 'bg-red-100 text-red-700' :
          'bg-blue-100 text-blue-700'
        }`}>
          {statusLabels[bookState.status] ?? bookState.status}
        </span>
      </div>

      {/* Progress bar */}
      <div className="w-full bg-gray-200 rounded-full h-2 mb-2">
        <div
          className="bg-blue-500 h-2 rounded-full transition-all"
          style={{ width: `${progress}%` }}
        />
      </div>

      <div className="flex justify-between text-xs text-gray-500">
        <span>{bookState.pagesWithOcr} / {bookState.totalPages} pages</span>
        <span>{(bookState.averageConfidence * 100).toFixed(0)}% confidence</span>
      </div>

      {bookState.status === 'ready' && (
        <div className="mt-2 text-xs text-gray-600">
          Last processed: {new Date(bookState.lastProcessedAt).toLocaleString()}
        </div>
      )}
    </div>
  );
}
