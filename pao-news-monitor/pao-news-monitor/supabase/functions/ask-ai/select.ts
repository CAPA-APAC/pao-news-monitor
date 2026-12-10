// Item selection for Ask AI: shared by index.ts, kept free of Deno APIs so it can be tested with Node.

export type Item = {
  id: string; pao_id: string; title: string; snippet?: string | null; url?: string | null; published_at?: string | null;
  first_seen_at?: string | null; source: string; kind?: string | null; relevance?: string | null; category?: string | null;
  ai_relevance?: string | null; ai_summary?: string | null; ai_themes?: string[] | null;
};
export const when = (it: Item) => it.published_at || it.first_seen_at || "";
export const effective = (it: Item) => it.relevance || it.ai_relevance || null;
export const rank = (it: Item) => (effective(it) === "high" ? 0 : effective(it) === "medium" ? 1 : 2);
export const norm = (t: string) => t.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, " ").trim();

// Same story collected twice (two Google News searches, website + email...): keep one per PAO+headline,
// preferring the copy staff reviewed.
// Google News headlines end in the publisher ("Headline - Reuters"): the same story from two feeds differs only there.
// Only a short, capitalised tail counts as a publisher, so "Budget 2026 - what accountants need to know" is left whole.
export function storyKey(title: string): string {
  const t = (title || "").trim();
  const m = t.match(/^(.{12,}?)\s+[-–—|]\s+([^-–—|]{2,30})$/);
  if (m) {
    const words = m[2].trim().split(/\s+/);
    if (words.length <= 3 && words.every((w) => /^[\p{Lu}\d]/u.test(w) || /^(of|the|and|&)$/i.test(w))) return norm(m[1]);
  }
  return norm(t);
}
export function dedupe(items: Item[]): Item[] {
  const best = new Map<string, Item>();
  for (const it of items) {
    const key = `${it.pao_id}|${storyKey(it.title || "")}`;
    const had = best.get(key);
    if (!had || (!had.relevance && it.relevance)) best.set(key, it);
  }
  return [...best.values()];
}

// Whole-region item choice: match the question to the brief's themes and to words in each item,
// keep the best matches (High/Medium first), at most perPaoMax per organisation.
// A vague question that matches nothing gets the most important recent items across the region.
export const THEME_WORDS: Record<string, RegExp> = {
  ai_digital: /\b(ai|a\.i\.|artificial intelligence|genai|generative|chatgpt|llm|machine learning|automation|digital\w*|technolog\w*|cyber\w*|data)\b/i,
  sustainability: /\b(sustainab\w*|esg|climate|issb|nature|carbon|green|net zero|ifrs s[12])\b/i,
  talent: /\b(talent|students?|young|youth|recruit\w*|retention|workforce|skills?|pipeline|careers?|education|universit\w*)\b/i,
  ethics_standards: /\b(ethic\w*|iesba|iaasb|standards?|audit quality|assurance|independence|isa|isqm)\b/i,
  // "who is collaborating and where?": organisations actually doing something together. Without this the question
  // matched nothing and the model was handed the most recent items whatever they were about.
  engagement: /\b(collaborat\w*|co-?operat\w*|partner\w*|mou|memorand\w*|agreement|joint\w*|visit\w*|deleg\w*|courtesy|meeting|met with|signed|host\w*|co-?organis\w*|congress|conference|summit|forum|roundtable|wcoa|acca|ifac|workshop|seminar|exchange)\b/i,
};
// Words that say outright that organisations are working together (a headline like "VACPA strengthen international
// cooperation at IFAC, CAPA and WCOA 2026 career events in Korea"). They outrank the looser event words above, so
// a question about collaboration is not filled with every conference notice.
const STRONG_COLLAB = /\b(collaborat\w*|co-?operat\w*|partner\w*|mou|memorand\w*|joint\w*|alliance\w*|delegation\w*|courtesy|co-?organis\w*|co-?host\w*|signed|signs|signing|agreement)\b/i;
// The question is about who is working with whom (the answer must then list only real interactions)
export const isCollaborationQuestion = (q: string) =>
  /\b(collaborat\w*|co-?operat\w*|partner\w*|mou|memorand\w*|working (?:together|with)|joint\w*|alliance\w*|visit\w*|deleg\w*)\b/i.test(q);
const STOP = new Set(("the a an and or of in on to for with about across what which who how are is was were be been do does did " +
  "who where when why whom there their them they this that these those any some region regional world global asia pacific capa pao paos " +
  "member members organisation organisations organization organizations concerns concern adoption tell me us give " +
  "show find latest recent recently news happening going update updates please can could would should " +
  "best top key main biggest important highlights highlight summary summarise summarize overview " +
  "past last this today yesterday hour hours day days week weeks month months year years").split(" "));

// "past 24 hours", "this week", "last 3 months"... -> how many days back the question is about (null = no limit).
export function questionWindowDays(q: string): number | null {
  const t = q.toLowerCase();
  const n = t.match(/\b(?:past|last|previous|recent)\s+(\d+)\s*(hours?|hrs?|days?|weeks?|months?)\b/) ||
    t.match(/\b(\d+)\s*(hours?|hrs?|days?|weeks?|months?)\b/);
  if (n) {
    const k = Number(n[1]), unit = n[2];
    if (unit.startsWith("h")) return Math.max(1, Math.ceil(k / 24));
    if (unit.startsWith("d")) return k;
    if (unit.startsWith("w")) return k * 7;
    return k * 30;
  }
  if (/\b(today|past day|last day|yesterday|overnight)\b/.test(t)) return 1;
  if (/\b(this|past|last|previous)\s+(week|fortnight)\b|\bweekly\b/.test(t)) return /fortnight/.test(t) ? 14 : 7;
  if (/\b(this|past|last|previous)\s+month\b/.test(t)) return 30;
  if (/\b(this|past|last|previous)\s+(quarter)\b/.test(t)) return 90;
  if (/\b(this|past|last|previous)\s+year\b/.test(t)) return 365;
  return null;
}

// Keep items dated within the window (publish date, or the date the monitor found it).
export function withinDays(items: Item[], days: number | null, now = Date.now()): Item[] {
  if (!days) return items;
  // a day of slack: "past 24 hours" asked on Monday morning should still see Sunday's news
  const since = new Date(now - (days + 1) * 864e5).toISOString();
  return items.filter((it) => when(it) >= since || (it.first_seen_at ?? "") >= since);
}

export function pickForTopic(pool: Item[], topic: string, max: number, perPaoMax = 4): Item[] {
  const themes = Object.entries(THEME_WORDS).filter(([, rx]) => rx.test(topic)).map(([t]) => t);
  // "collaborating" should find "collaboration": compare word stems
  const stem = (w: string) => w.replace(/(ing|ions?|ors?|ed|es|s)$/, "");
  const words = [...new Set(norm(topic).split(" ").filter((w) => w.length >= 3 && !STOP.has(w)).map(stem).filter((w) => w.length >= 4))];
  const score = (it: Item) => {
    const hay = norm(`${it.title} ${it.snippet ?? ""} ${it.ai_summary ?? ""} ${it.category ?? ""}`);
    let s = 0;
    for (const t of themes) {
      if (it.ai_themes?.includes(t)) s += 3;
      else if (THEME_WORDS[t].test(hay)) s += 2;
    }
    for (const w of words) if (hay.includes(w)) s += 1;
    return s;
  };
  const collab = isCollaborationQuestion(topic);
  const scoreAll = (it: Item) => score(it) + (collab && STRONG_COLLAB.test(`${it.title} ${it.snippet ?? ""} ${it.ai_summary ?? ""}`) ? 3 : 0);
  const scored = pool.map((it) => ({ it, s: scoreAll(it) }));
  const matched = scored.some((x) => x.s > 0) ? scored.filter((x) => x.s > 0) : scored;
  matched.sort((a, b) => b.s - a.s || rank(a.it) - rank(b.it) || when(b.it).localeCompare(when(a.it)));
  const perPao = new Map<string, number>(), out: Item[] = [];
  for (const { it } of matched) {
    const n = perPao.get(it.pao_id) ?? 0;
    if (n >= perPaoMax) continue;
    perPao.set(it.pao_id, n + 1);
    out.push(it);
    if (out.length >= max) break;
  }
  return out;
}

