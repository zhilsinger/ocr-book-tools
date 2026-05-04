/**
 * DeepReadingPanel — Main panel for the ScanText / Deep Reading feature.
 * Shows: OCR status, cleaned text, chapter passes, reading map.
 * Entry point: "Deep Reading" button in the reader toolbar.
 */
'use client';

import React, { useState } from 'react';
import { useOcrStore } from '@/store/ocrStore';
import { useDeepReadingStore } from '@/store/deepReadingStore';
import { OcrStatusCard } from './OcrStatusCard';
import { OcrTextViewer } from './OcrTextViewer';
import { ChapterPasses } from './ChapterPasses';
import type { AnalysisPass } from '@/services/readingMap/types';

interface DeepReadingPanelProps {
  bookHash: string;
  currentPage: number;
}

type PanelTab = 'ocr' | 'analysis' | 'map';

export function DeepReadingPanel({ bookHash, currentPage }: DeepReadingPanelProps) {
  const [activeTab, setActiveTab] = useState<PanelTab>('ocr');
  const panelOpen = useDeepReadingStore((s) => s.panelOpen[bookHash]);
  const togglePanel = useDeepReadingStore((s) => s.togglePanel);
  const readingMap = useDeepReadingStore((s) => s.readingMaps[bookHash]);
  const updateBookStatus = useOcrStore((s) => s.updateBookStatus);

  const handleStartOcr = () => {
    updateBookStatus(bookHash, 'scanning');
  };

  if (!panelOpen) {
    return (
      <button
        onClick={() => togglePanel(bookHash)}
        className="fixed right-4 bottom-4 bg-blue-500 text-white px-4 py-2 rounded-lg shadow-lg hover:bg-blue-600 z-50"
      >
        Deep Reading
      </button>
    );
  }

  const tabs: { id: PanelTab; label: string }[] = [
    { id: 'ocr', label: 'OCR Text' },
    { id: 'analysis', label: 'Analysis' },
    { id: 'map', label: 'Reading Map' },
  ];

  // Find current chapter from reading map
  const currentChapter = readingMap?.chapters.find(
    (ch) => currentPage >= ch.startPage && currentPage <= ch.endPage,
  );

  return (
    <div className="fixed right-0 top-0 h-full w-96 bg-white dark:bg-gray-950 border-l shadow-xl z-50 flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between p-3 border-b">
        <h2 className="font-semibold text-sm">Deep Reading</h2>
        <button
          onClick={() => togglePanel(bookHash)}
          className="text-gray-400 hover:text-gray-600 text-lg"
        >
          ✕
        </button>
      </div>

      {/* OCR Status */}
      <div className="p-3 border-b">
        <OcrStatusCard bookHash={bookHash} onStartOcr={handleStartOcr} />
      </div>

      {/* Tabs */}
      <div className="flex border-b">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex-1 py-2 text-xs font-medium ${
              activeTab === tab.id
                ? 'border-b-2 border-blue-500 text-blue-500'
                : 'text-gray-500'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Tab content */}
      <div className="flex-1 overflow-y-auto">
        {activeTab === 'ocr' && (
          <OcrTextViewer bookHash={bookHash} pageIndex={currentPage} />
        )}

        {activeTab === 'analysis' && currentChapter && (
          <ChapterPasses chapterId={currentChapter.id} />
        )}
        {activeTab === 'analysis' && !currentChapter && (
          <div className="p-4 text-sm text-gray-500">
            Generate a reading map first to see chapter analysis.
          </div>
        )}

        {activeTab === 'map' && readingMap && (
          <div className="p-3">
            <h3 className="text-sm font-medium mb-2">Chapter Map</h3>
            {readingMap.chapters.map((ch) => (
              <div
                key={ch.id}
                className={`p-2 mb-1 rounded text-xs ${
                  ch.id === currentChapter?.id
                    ? 'bg-blue-50 dark:bg-blue-900'
                    : 'bg-gray-50 dark:bg-gray-900'
                }`}
              >
                <div className="font-medium">{ch.title}</div>
                <div className="text-gray-500">
                  Pages {ch.startPage + 1}–{ch.endPage + 1} · {ch.sections.length} sections
                  {ch.confidence < 0.9 && ` · ${(ch.confidence * 100).toFixed(0)}% confidence`}
                </div>
              </div>
            ))}
          </div>
        )}
        {activeTab === 'map' && !readingMap && (
          <div className="p-4 text-sm text-gray-500">
            No reading map generated. Run OCR first, then build the reading map.
          </div>
        )}
      </div>
    </div>
  );
}
