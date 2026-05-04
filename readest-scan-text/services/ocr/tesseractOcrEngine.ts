/**
 * Tesseract.js OCR Engine implementation.
 * First engine: cross-platform, works on web + desktop + mobile.
 * Later: native Tauri OCR plugin for speed.
 */
import type { OcrEngine, OcrImageInput, OcrOptions, OcrResult } from './ocrEngine';

// Dynamic import to avoid bundling tesseract.js for non-OCR users
let tesseractModule: any = null;

async function getTesseract() {
  if (!tesseractModule) {
    tesseractModule = await import('tesseract.js');
  }
  return tesseractModule;
}

export const tesseractJsEngine: OcrEngine = {
  id: 'tesseract.js',
  label: 'Tesseract.js (Web)',
  supportsOffline: true,

  async recognize(input: OcrImageInput, options: OcrOptions): Promise<OcrResult> {
    const Tesseract = await getTesseract();
    const worker = await Tesseract.createWorker(options.language ?? 'eng', options.oem ?? 3);

    // Convert ImageData to something Tesseract can read
    let imageSource: any = input.imageData;
    if (input.imageData instanceof ImageData) {
      // Create a canvas to convert ImageData to a data URL or blob
      const canvas = document.createElement('canvas');
      canvas.width = input.imageData.width;
      canvas.height = input.imageData.height;
      const ctx = canvas.getContext('2d');
      if (ctx) {
        ctx.putImageData(input.imageData, 0, 0);
        imageSource = canvas;
      }
    }

    const result = await worker.recognize(imageSource);
    await worker.terminate();

    return {
      text: result.data.text,
      confidence: result.data.confidence / 100,
      language: options.language ?? 'eng',
      raw: result.data,
    };
  },
};

/** Stub engine for testing/fallback — returns empty result */
export const stubOcrEngine: OcrEngine = {
  id: 'stub',
  label: 'Stub (No OCR)',
  supportsOffline: true,

  async recognize(_input: OcrImageInput, _options: OcrOptions): Promise<OcrResult> {
    return {
      text: '',
      confidence: 0,
      language: 'eng',
      raw: null,
    };
  },
};

/** Get the best available OCR engine for the current platform */
export function getBestOcrEngine(): OcrEngine {
  // In a browser/desktop context, Tesseract.js is preferred
  // Later: check for native Tauri plugin availability
  return tesseractJsEngine;
}
