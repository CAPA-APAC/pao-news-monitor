/* News tab: tidy the text of email alerts (IFRS news alerts, standard setters' mailings, ...).
 * Marketing emails put a long tracking link after almost every line, e.g. "(https://c2vMK04.eu1.hubspotlinks.com/Ctc/...)".
 * Those links are one unbreakable string: they pushed the article wider than the panel and used up the preview.
 *   preview(text)    - the short preview under the headline: the words only, on one line, links left out
 *   readable(text)   - the "Show full email" view: line breaks kept, each link shown as [link]
 *   sender(name)     - "IFRS Foundation <news@ifrs.org>" -> "IFRS Foundation" (a bare address stays as it is)
 * Nothing is changed in the database, and the item's own link is not affected. No DOM in here, so it runs in plain Node. */
(() => {
  "use strict";

  const BRACKETED = /[(\[<]\s*https?:\/\/[^\s)\]>]*\s*[)\]>]/gi;     // (https://...)  [https://...]  <https://...>
  const BARE = /\b(?:https?:\/\/|www\.)[^\s<>()\[\]]+/gi;
  const BOILERPLATE = /^\s*(?:view|read) (?:this|the) (?:email|message|newsletter) (?:online|in (?:your |a )?(?:web )?browser)[ \t.:|-]*(?:\n|$)/i;   // a line by itself, first line only

  const strip = (text, mark) => String(text ?? "").replace(BRACKETED, mark).replace(BARE, mark)
    .replace(/\(\s*\)|\[\s*\]|<\s*>/g, "");

  const preview = (text, limit = 600) => {
    const t = strip(text, "").trimStart().replace(BOILERPLATE, "").replace(/\s+/g, " ").replace(/\s+([.,;:!?])/g, "$1").trim();
    return t.length > limit ? t.slice(0, limit).trimEnd() : t;
  };

  const readable = (text) => strip(text, "[link]").replace(/[ \t]+/g, " ").replace(/ *\n */g, "\n").replace(/\n{3,}/g, "\n\n").trim();

  const sender = (name) => {
    const s = String(name ?? "").trim();
    const m = /^"?([^"<]*?)"?\s*<([^>]*)>$/.exec(s);
    if (!m) return s;
    return m[1].trim() || m[2].trim();
  };

  const api = { preview, readable, sender };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else window.EmailText = api;
})();
