/* The privacy notice (English and Malay) and the terms of use open in a popup over the page, not in a new tab.
 * The links stay ordinary links: Ctrl/Cmd-click, middle-click, "open in new tab" and a browser without JavaScript still
 * open the plain page. The popup shows the text of that same page, so the two can never disagree, and the page is
 * fetched from this site only. If it cannot be fetched (offline) the link opens as a normal tab instead. */
(() => {
  "use strict";

  const LEGAL = /(?:^|\/)(privacy|privacy-ms|terms)\.html$/;
  const cache = new Map();          // page -> { title, lang, nodes } so a second open is instant
  let dlg = null;

  const pageOf = (a) => {
    let u;
    try { u = new URL(a.getAttribute("href") || "", location.href); } catch { return null; }
    return u.origin === location.origin && LEGAL.test(u.pathname) ? u.pathname.split("/").pop() : null;
  };

  // keep only what a notice needs: headings, text, lists, tables, links. Nothing from the page can run in the popup.
  function parse(html, page) {
    const doc = new DOMParser().parseFromString(html, "text/html");
    const main = doc.querySelector("main");
    if (!main) throw new Error("no text");
    main.querySelectorAll("script, style, iframe, object, embed, link, form, input, button").forEach((n) => n.remove());
    for (const el of main.querySelectorAll("*")) for (const at of [...el.attributes]) if (/^on/i.test(at.name)) el.removeAttribute(at.name);
    const title = main.querySelector("h1")?.textContent.trim() || "Privacy and terms";
    main.querySelector("h1")?.remove();
    // the top line of each page is "Back to the tool | other language": the popup needs only the language link
    const lead = main.firstElementChild;
    const other = lead && lead.tagName === "P" ? lead.querySelector("a[hreflang]") : null;
    if (lead && lead.tagName === "P" && lead.querySelector('a[href="./"]')) lead.remove();
    const frag = document.createDocumentFragment();
    if (other) {
      const p = document.createElement("p"); p.className = "legal-lang";
      const a = document.createElement("a"); a.href = other.getAttribute("href"); a.textContent = other.textContent; a.lang = other.getAttribute("lang") || "";
      p.append(a); frag.append(p);
    }
    frag.append(...[...main.childNodes].map((n) => document.importNode(n, true)));
    // links away from the notices leave the popup in a new tab, so nobody loses their place in the tool
    frag.querySelectorAll("a[href]").forEach((a) => {
      if (pageOf(a)) return;
      a.target = "_blank"; a.rel = "noopener";
    });
    frag.querySelectorAll("table").forEach((t) => {                       // wide tables scroll sideways on a phone
      const wrap = document.createElement("div"); wrap.className = "legal-scroll"; t.replaceWith(wrap); wrap.append(t);
    });
    return { title, lang: doc.documentElement.lang || "en", frag };
  }

  async function load(page) {
    if (cache.has(page)) return cache.get(page);
    const res = await fetch(page, { credentials: "same-origin" });
    if (!res.ok) throw new Error(String(res.status));
    const got = parse(await res.text(), page);
    cache.set(page, got);
    return got;
  }

  function show(got) {
    dlg.querySelector("#legal-title").textContent = got.title;
    const body = dlg.querySelector(".legal-body");
    body.lang = got.lang;
    body.replaceChildren(got.frag.cloneNode(true));
    body.scrollTop = 0;
  }

  async function open(page, link) {
    dlg ||= document.getElementById("legal-dialog");
    if (!dlg) return false;
    const body = dlg.querySelector(".legal-body");
    if (!dlg.open) { body.textContent = "Loading…"; dlg.showModal(); }
    try { show(await load(page)); }
    catch {
      // could not fetch it: close the popup and let the link work as an ordinary tab
      if (dlg.open) dlg.close();
      window.open(link.href, "_blank", "noopener");
    }
    return true;
  }

  document.addEventListener("click", (e) => {
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    const a = e.target.closest && e.target.closest("a[href]");
    const page = a && pageOf(a);
    if (!page || !document.getElementById("legal-dialog")) return;
    e.preventDefault();
    open(page, a);
  });

  document.addEventListener("click", (e) => {
    dlg ||= document.getElementById("legal-dialog");
    if (!dlg || !dlg.open) return;
    if (e.target === dlg || e.target.closest("[data-legal-close]")) dlg.close();   // the close button, or the dimmed area around
  });
})();
