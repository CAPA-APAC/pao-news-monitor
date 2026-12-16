// Spreading simultaneous Ask AI questions across the AI providers, and recognising repeats.
// Pure functions (no network), so they can be tested on their own (tests/test_ask_ai_balance.py).

export type Step = { url: string; key: string; model: string; extra?: Record<string, unknown>; perMin: number };

// Rough tokens one question will use: the prompt (about 3.5 characters a token) plus the room reserved for the answer.
export function estimateTokens(messages: unknown[], maxOut: number): number {
  return Math.ceil(JSON.stringify(messages).length / 3.5) + maxOut;
}

// Keep the usual order of quality (best first), but a provider that this question would push past its per-minute
// allowance (counting what was started in the last minute) moves behind the ones that still have room.
// Providers without room go last, least busy first, so that nothing is ever skipped completely.
export function orderSteps<T extends { model: string; perMin: number }>(steps: T[], recent: Record<string, number>, est: number): T[] {
  const room = steps.filter((s) => (recent[s.model] ?? 0) + est <= s.perMin);
  const full = steps.filter((s) => !room.includes(s))
    .sort((a, b) => (recent[a.model] ?? 0) / a.perMin - (recent[b.model] ?? 0) / b.perMin);
  return [...room, ...full];
}

export const normalizeQuestion = (q: string): string =>
  q.toLowerCase().replace(/[^\p{L}\p{N}\s]/gu, " ").replace(/\s+/g, " ").trim();

export async function sha256(text: string): Promise<string> {
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

export const CACHE_MINUTES = 10;
