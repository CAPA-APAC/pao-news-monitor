/* News tab, Select mode: "Select repeats". Finds articles that tell the same story as another article of the same
 * organisation (one piece of news printed by ten outlets), so you can remove the copies in one go.
 * Same idea as collector/stories.py: the headline words overlap closely, or both name the same person and share two more words.
 * In each group the best one is left alone: the one you rated highest, else the newest. Articles you rated High or Medium,
 * emails and leadership / contact change notices are never picked. Nothing is changed here: it only ticks boxes.
 * No DOM in here, so it can be tested with plain Node. */
(() => {
  "use strict";

  const STOP = new Set(("a an and the of for to in on at by with from as is are was were be been its it this that these those new news has have had " +
    "will into over after about than more most how why what who our their his her jan feb mar apr may jun jul aug sep sept oct nov dec january february march " +
    "april june july august september october november december issue issues issued launch launches launched announce announces announced release releases " +
    "released publish publishes published appoint appoints appointed elect elects elected name names named").split(/\s+/));
  const NOT_NAME = new Set(("Institute Institutes Chartered Accountants Accountant Accountancy Public Certified International Federation Association Society " +
    "Professional Council Board President Vice Chairman Chair Director General Annual New National Global Standards Standard Audit Auditing Assurance " +
    "Sustainability Reporting Financial Finance Congress Conference Summit Forum Committee Government Minister Ministry Bureau Authority Commission " +
    "Corporate Business Economic Times Hindu News Daily").split(/\s+/));

  const words = (t) => (String(t || "").toLowerCase().match(/[a-z]{3,}/g) || []).filter((w) => !STOP.has(w));
  function names(t) {
    const out = new Set(); const re = /\b([A-Z][a-z]{2,})\s+([A-Z][a-z]{2,})\b/g; let m;
    while ((m = re.exec(String(t || "")))) if (!NOT_NAME.has(m[1]) && !NOT_NAME.has(m[2])) out.add((m[1] + " " + m[2]).toLowerCase());
    return out;
  }

  // Korean / Japanese / Chinese headlines have no Latin words, so they are compared on their own words (same rules as
  // collector/stories.py: a Korean word with a particle counts as the word; Japanese / Chinese use character pairs and
  // ignore the longest run the two have in common, usually the organisation's name).
  const HANGUL = /[\uac00-\ud7af]{2,}|[A-Za-z0-9]{2,}/g, IDEO = /[\u3040-\u30ff\u3400-\u9fff]{2,}/g, CJK_CHAR = /[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]/g;
  const hasCjk = (t) => (String(t || "").match(CJK_CHAR) || []).length >= 2;
  function cjkTokens(t) {
    const text = String(t || ""), out = new Set((text.match(HANGUL) || []).map((w) => w.toLowerCase()));
    for (const run of text.match(IDEO) || []) for (let i = 0; i < run.length - 1; i++) out.add(run.slice(i, i + 2));
    return out;
  }
  function longestCommon(a, b) {          // [start in a, start in b, length]
    let best = [0, 0, 0], prev = new Array(b.length + 1).fill(0);
    for (let i = 1; i <= a.length; i++) {
      const cur = new Array(b.length + 1).fill(0);
      for (let j = 1; j <= b.length; j++) if (a[i - 1] === b[j - 1]) { cur[j] = prev[j - 1] + 1; if (cur[j] > best[2]) best = [i - cur[j], j - cur[j], cur[j]]; }
      prev = cur;
    }
    return best;
  }
  function sameCjk(a, b) {
    a = String(a || ""); b = String(b || "");
    const ideo = /[\u3040-\u30ff\u3400-\u9fff]{2,}/.test(a) && /[\u3040-\u30ff\u3400-\u9fff]{2,}/.test(b);
    if (ideo) {
      const [i, j, n] = longestCommon(a, b);
      if (n >= 4) { a = a.slice(0, i) + " " + a.slice(i + n); b = b.slice(0, j) + " " + b.slice(j + n); }
    }
    let wa = [...cjkTokens(a)], wb = [...cjkTokens(b)];
    if (wa.length > wb.length) [wa, wb] = [wb, wa];
    if (wa.length < 4) return false;
    const close = (x, y) => x === y || (Math.min(x.length, y.length) >= 2 && (x.startsWith(y) || y.startsWith(x)));
    const hits = wa.filter((x) => wb.some((y) => close(x, y))).length;
    return ideo ? hits >= 5 && hits / wa.length >= 0.4 : hits >= 3 && hits / wa.length >= 0.5;
  }

  function same(a, b) {
    if (hasCjk(a) && hasCjk(b)) return sameCjk(a, b);
    const wa = new Set(words(a)), wb = new Set(words(b));
    const [s, l] = wa.size <= wb.size ? [wa, wb] : [wb, wa];
    const hits = [...s].filter((w) => l.has(w)).length;
    if (s.size >= 3 && hits >= 3 && hits / s.size >= 0.7) return true;
    const na = names(a), nb = names(b), shared = [...na].filter((n) => nb.has(n));
    if (!shared.length) return false;
    const nameWords = new Set(shared.flatMap((n) => n.split(" ")));
    return [...wa].filter((w) => wb.has(w) && !nameWords.has(w)).length >= 2;
  }

  const LEVEL = { high: 3, medium: 2, low: 1, none: 0 };
  const skip = (it) => it.source === "page_watch" || it.source === "email" || ["leadership", "contact"].includes(it.kind) || !it.title;
  const keepRank = (it) => [it.relevance ? 1 + (LEVEL[it.relevance] ?? 0) : 0, String(it.published_at || it.first_seen_at || "")];
  const better = (a, b) => { const x = keepRank(a), y = keepRank(b); return x[0] !== y[0] ? x[0] > y[0] : x[1] > y[1]; };

  /** items -> [{ keep: item, copies: [items] }] for every story that appears more than once in one organisation. */
  function groups(items) {
    const byPao = new Map();
    for (const it of items) if (!skip(it)) { if (!byPao.has(it.pao_id)) byPao.set(it.pao_id, []); byPao.get(it.pao_id).push(it); }
    const out = [];
    for (const list of byPao.values()) {
      const clusters = [];
      for (const it of list) {
        const hit = clusters.filter((c) => c.some((x) => same(x.title, it.title)));
        if (!hit.length) { clusters.push([it]); continue; }
        hit[0].push(it);
        for (const extra of hit.slice(1)) { hit[0].push(...extra); clusters.splice(clusters.indexOf(extra), 1); }
      }
      for (const c of clusters) {
        if (c.length < 2) continue;
        const keep = c.reduce((best, it) => (better(it, best) ? it : best));
        out.push({ keep, copies: c.filter((it) => it !== keep) });
      }
    }
    return out;
  }

  /** ids to tick: the copies, except any you rated High or Medium. */
  const repeats = (items) => groups(items).flatMap((g) => g.copies).filter((it) => !["high", "medium"].includes(it.relevance)).map((it) => it.id);

  const api = { same, groups, repeats };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else window.SameStory = api;
})();
