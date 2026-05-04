/**
 * Deep Reading Prompts — Three-pass analysis prompt templates.
 * Designed for scanned books that blend medicine, memoir, mysticism, and therapy.
 */
import type { ReadingMapChapter } from '../readingMap/types';

export interface DeepReadingPrompts {
  firstPass: (chapter: ReadingMapChapter, text: string) => string;
  secondPass: (chapter: ReadingMapChapter, text: string) => string;
  thirdPass: (chapter: ReadingMapChapter, text: string) => string;
  summary: (chapter: ReadingMapChapter, text: string) => string;
  claimsCheck: (chapter: ReadingMapChapter, text: string) => string;
}

export const deepReadingPrompts: DeepReadingPrompts = {
  firstPass(chapter, text) {
    return `You are analyzing "${chapter.title}" from a scanned book processed through OCR. Errors may exist.

PASS 1 — WHAT HAPPENED (Events & Facts)
Extract ONLY the factual narrative events — what actually happened.
- Who was present?
- Where were they?
- What was the date, dose, and context?
- What physical sensations or observable events occurred?
- What was the sequence?

LIST each event. NO interpretation. NO symbolism. NO meaning-making.
Mark confidence: [high] [medium] [interpretive]

Text:
${text.slice(0, 12000)}`;
  },

  secondPass(chapter, text) {
    return `You are analyzing "${chapter.title}" from a scanned book.

PASS 2 — WHAT IT MEANS TO THE AUTHOR (Interpretation & Symbolism)
Identify the AUTHOR'S interpretations, metaphors, and meaning-making.
- What symbols do they use? (Egyptian, Hindu, Christian, archetypal, etc.)
- What conclusions do they draw from the experience?
- What metaphors or mythic narratives do they employ?
- How do they frame the experience — as medical, spiritual, therapeutic, initiatory?
- What worldview assumptions are visible?

CRITICAL: Separate the author's interpretation from the raw events.
Do not treat their interpretation as fact. It is their meaning-making.

Text:
${text.slice(0, 12000)}`;
  },

  thirdPass(chapter, text) {
    return `You are analyzing "${chapter.title}" from a scanned book (1978).

PASS 3 — MODERN COMPARISON
Compare the claims and experiences to modern understanding.
- What phenomenological descriptions align with current ketamine research?
- What claims need correction or nuance?
- What risks or concerns did they understate or miss?
- What therapeutic claims have been validated or challenged since 1978?
- What safety issues (bladder, addiction, blood pressure, respiratory) should be noted?
- Where do they make an "interpretive leap" from experience to certainty?

Be specific. Cite modern research categories (dissociation, ego dissolution,
NMDA antagonism, neuroplasticity, afterglow, set/setting, integration).

Text:
${text.slice(0, 12000)}`;
  },

  summary(chapter, text) {
    return `Summarize "${chapter.title}" in plain language.
Include: key events, major themes, notable claims, and any safety considerations.
Keep it under 500 words.

Text:
${text.slice(0, 8000)}`;
  },

  claimsCheck(chapter, text) {
    return `Extract claims from "${chapter.title}" that need verification.
For each claim, note:
- The claim itself (quote if possible)
- Claim type: therapeutic / metaphysical / medical / historical / relationship
- Whether it's observation-based or interpretation-based
- What modern evidence would confirm or challenge it
- Confidence: high / medium / interpretive / unverifiable

Text:
${text.slice(0, 12000)}`;
  },
};
