/* Ask AI - a view inside the tracker (index.html#ask): real-time Q&A about one PAO or the whole region,
   via the ask-ai Supabase Edge Function (see supabase/functions/ask-ai).
   It reuses the tracker's sign-in, database connection, PAO list and permissions, so switching tabs
   doesn't reload anything, and a conversation is still there when you come back to the tab. */
(() => {
  "use strict";
  const A = window.PAOApp;
  const $ = (s, el = document) => el.querySelector(s);
  const esc = A.esc;

  const REGION = "_region";
  const reduceMotion = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
  let ready = false, threadId = null, messages = [], sending = false;
  let paoId = REGION, saved = true, shown = 0, paoOptions = [];

  const ICON = {
    trend: '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
    people: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.6 2.9-6 6.5-6s6.5 2.4 6.5 6"/><path d="M16 4.6a3.5 3.5 0 0 1 0 6.8M18 14.3c2.2.7 3.5 2.6 3.5 5.7"/>',
    chip: '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
  };
  const svg = (inner) => `<svg aria-hidden="true" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">${inner}</svg>`;

  const paoName = (id) => paoOptions.find((o) => o.id === id)?.label || "Whole region";
  // three starting points; they change with the PAO picked so they always make sense
  function suggestions() {
    if (paoId === REGION) return [
      ["trend", "What are the main themes across PAOs this month?"],
      ["chip", "Which PAOs are talking about AI, and what concerns are they raising?"],
      ["people", "Where are there routes of collaboration across the region?"],
    ];
    const n = paoName(paoId);
    return [
      ["trend", `What has changed recently at ${n}?`],
      ["people", `What are possible routes of collaboration with ${n}?`],
      ["chip", `What has ${n} said about AI and technology?`],
    ];
  }

  function show(id) {
    for (const x of ["#ai-demo", "#ai-no-perm", "#ai-main"]) $(x).hidden = x !== id;
    $(".ask-actions").hidden = id !== "#ai-main";
  }

  // Runs each time the tab opens; builds the PAO list the first time.
  function setup() {
    if (A.DEMO) return show("#ai-demo");
    if (!A.can("ask_ai")) return show("#ai-no-perm");
    if (!ready) {
      const paos = A.state.paos.filter((p) => p.id !== "_unmatched_email" && p.active !== false);
      paoOptions = [{ id: REGION, label: "Whole region", sub: "All PAOs" },
        ...paos.map((p) => ({ id: p.id, label: p.abbr || p.name, sub: [p.abbr && p.abbr !== p.name ? p.name : "", p.jurisdiction].filter(Boolean).join(" · ") }))];
      paoId = REGION;
      renderPao(); renderSuggest(); render(true);
      ready = true;
    }
    show("#ai-main");
    if (!messages.length) $("#ai-question").focus({ preventScroll: true });
  }

  function open() {
    for (const sel of [".filters", ".layout", "#brief-view", "#admin-view", "#status-view", "#standards-view", "#events-view"]) document.querySelector(sel).hidden = true;
    $("#ask-view").hidden = false;
    setup();
    window.scrollTo(0, 0);
  }
  function close() {
    $("#ask-view").hidden = true;
    for (const sel of [".filters", ".layout"]) document.querySelector(sel).hidden = false;
  }

  // ---- the input bar ----
  const input = () => $("#ai-question");
  function fit() {
    const t = input();
    t.style.height = "auto";
    t.style.height = Math.min(t.scrollHeight, 200) + "px";
    $("#ai-ask").disabled = sending || !t.value.trim();
  }
  input().addEventListener("input", fit);
  input().addEventListener("keydown", (e) => {
    // Enter sends, Shift+Enter makes a new line (and never while an input method is composing)
    if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); $("#ai-form").requestSubmit(); }
  });
  $("#ai-form").addEventListener("submit", (e) => { e.preventDefault(); ask(input().value.trim()); });

  function renderSuggest() {
    $("#ai-suggest").innerHTML = suggestions().map(([icon, q]) =>
      `<button type="button" class="ai-sug" data-q="${esc(q)}">${svg(ICON[icon])}<span>${esc(q)}</span>` +
      `<svg class="ai-chev" aria-hidden="true" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg></button>`).join("");
  }
  // a suggestion fills the box (so it can be edited) rather than sending straight away
  $("#ai-suggest").addEventListener("click", (e) => {
    const b = e.target.closest("[data-q]");
    if (!b) return;
    input().value = b.dataset.q; fit();
    input().focus(); input().setSelectionRange(input().value.length, input().value.length);
  });

  // ---- PAO picker (a small searchable list) ----
  const pop = () => $("#ai-pao-pop");
  function renderPao() {
    $("#ai-pao-label").textContent = paoName(paoId);
    $("#ai-pao-btn").title = "Ask about: " + paoName(paoId);
    drawPaoList("");
  }
  function drawPaoList(q) {
    const n = q.trim().toLowerCase();
    const rows = paoOptions.filter((o) => !n || `${o.label} ${o.sub}`.toLowerCase().includes(n));
    $("#ai-pao-list").innerHTML = rows.map((o, i) =>
      `<button type="button" role="option" class="ai-opt" data-id="${esc(o.id)}" aria-selected="${o.id === paoId}">` +
      `<span class="ai-opt-main">${esc(o.label)}</span>${o.sub ? `<span class="ai-opt-sub">${esc(o.sub)}</span>` : ""}</button>` +
      (o.id === REGION && rows.length > 1 ? '<div class="ai-opt-line" role="separator"></div>' : "")).join("") ||
      '<p class="ai-opt-none muted small">No PAO matches</p>';
  }
  function setPop(on, focus = true) {
    const p = pop();
    if (on === p.classList.contains("open")) return;
    p.classList.toggle("open", on);
    $("#ai-pao-btn").setAttribute("aria-expanded", String(on));
    if (on) {
      $("#ai-pao-search").value = ""; drawPaoList("");
      if (focus) setTimeout(() => $("#ai-pao-search").focus({ preventScroll: true }), 0);
    } else if (focus) $("#ai-pao-btn").focus();
  }
  $("#ai-pao-btn").addEventListener("click", () => setPop(!pop().classList.contains("open")));
  $("#ai-pao-search").addEventListener("input", (e) => drawPaoList(e.target.value));
  pop().addEventListener("keydown", (e) => {
    const opts = [...pop().querySelectorAll(".ai-opt")];
    const at = opts.indexOf(document.activeElement);
    if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); setPop(false); }
    else if (e.key === "ArrowDown") { e.preventDefault(); opts[Math.min(opts.length - 1, at + 1)]?.focus(); }
    else if (e.key === "ArrowUp") { e.preventDefault(); if (at <= 0) $("#ai-pao-search").focus(); else opts[at - 1].focus(); }
    else if (e.key === "Enter" && document.activeElement === $("#ai-pao-search")) { e.preventDefault(); opts[0]?.click(); }
  });
  $("#ai-pao-btn").addEventListener("keydown", (e) => { if (e.key === "ArrowDown") { e.preventDefault(); setPop(true); } });
  pop().addEventListener("click", (e) => {
    const o = e.target.closest(".ai-opt");
    if (!o) return;
    choosePao(o.dataset.id);
    setPop(false, false);
    input().focus();
  });
  document.addEventListener("click", (e) => { if (!e.target.closest("#ai-pao-wrap")) setPop(false, false); });

  function choosePao(id) {
    if (id === paoId) return;
    paoId = id;
    // an ongoing chat stays on screen; the next question simply starts a fresh thread about the new PAO
    if (messages.length) { threadId = null; messages.push({ role: "note", content: `Now asking about ${paoName(id)}` }); render(); }
    renderPao(); renderSuggest();
    input().placeholder = placeholderFor();
  }
  const placeholderFor = () => (paoId === REGION ? "Ask anything about the accountancy profession" : `Ask anything about ${paoName(paoId)}`);

  // ---- asking ----
  async function ask(q) {
    if (sending || !q) return;
    sending = true;
    messages.push({ role: "user", content: q, pao: paoName(paoId), at: new Date().toISOString() });
    saved = false;
    input().value = ""; fit();
    render();
    try {
      // never spin forever: give up after 2 minutes with a clear message
      const timeout = new Promise((_, fail) => setTimeout(() => fail(new Error("No answer after 2 minutes - the AI services may be busy. Please try again.")), 120_000));
      const { data, error } = await Promise.race([
        A.db.functions.invoke("ask-ai", { body: { pao_id: paoId, thread_id: threadId, question: q } }),
        timeout,
      ]);
      if (error) {
        // The function sends back a readable reason (e.g. "AI providers all failed"); show that, not the generic wrapper.
        let detail = "";
        try { detail = (await error.context.json()).error || ""; } catch { /* no readable body */ }
        throw new Error(detail || error.message);
      }
      if (data?.error) throw new Error(data.error);
      threadId = data.thread_id;
      messages.push({ role: "assistant", content: data.answer, cited_item_ids: data.cited_item_ids, sources: data.sources || [], model: data.model, pao: paoName(paoId), at: new Date().toISOString() });
    } catch (err) {
      messages.push({ role: "error", content: err.message || "Something went wrong." });
    }
    sending = false;
    fit();
    render();
    input().focus({ preventScroll: true });
  }

  // ---- the conversation ----
  // The model numbers its sources by their place in the list it was given (4, 5, 9, 12 ...). People read 1, 2, 3 in
  // the order the answer mentions them, so renumber: first mention gets 1. Numbers the answer uses that are not one of
  // the sources are shown as "?" (the model made them up, or pointed at something it was not given).
  const CITE_GROUP = /\[(\d+(?:\s*[,\/‑–-]\s*\d+)*)\]/g;
  const citeNumbers = (inner) => inner.match(/\d+/g).map(Number);
  function renumber(text, sources) {
    const byOld = new Map((sources || []).map((x) => [Number(x.n), x]));
    const map = new Map();
    let k = 0;
    for (const g of String(text ?? "").matchAll(CITE_GROUP)) {
      const nums = citeNumbers(g[1]);
      if (nums.some((n) => n > 200)) continue;              // "[2026-12]" is not a citation
      for (const n of nums) if (byOld.has(n) && !map.has(n)) map.set(n, ++k);
    }
    for (const n of byOld.keys()) if (!map.has(n)) map.set(n, ++k);
    const list = [...byOld].map(([n, x]) => ({ ...x, n: map.get(n) })).sort((a, b) => a.n - b.n);
    return { map, list };
  }
  const plainNumbers = (text, map) => String(text ?? "").replace(CITE_GROUP, (all, inner) =>
    citeNumbers(inner).some((n) => n > 200) ? all : all.replace(/\d+/g, (d) => map.has(Number(d)) ? map.get(Number(d)) : "?"));
  function sourceChips(m) {
    const ok = renumber(m.content, m.sources).list.filter((x) => safeUrl(x.url));
    if (!ok.length) return "";
    return `<details class="ai-srcs"><summary>Sources <span class="ai-src-count">${ok.length}</span></summary><div class="ai-sources">${ok.map((x) =>
      `<a class="ai-src" href="${esc(safeUrl(x.url))}" target="_blank" rel="noopener" title="${esc([x.title, x.pao, x.source, x.date].filter(Boolean).join(" · "))}"><b>${Number(x.n)}</b><span>${esc(x.title || x.url)}</span></a>`).join("")}</div></details>`;
  }
  function msgHtml(m, fresh) {
    const cls = fresh ? " ai-fresh" : "";
    if (m.role === "user") return `<div class="ai-msg ai-user${cls}">${esc(m.content)}</div>`;
    if (m.role === "error") return `<div class="ai-msg ai-error${cls}" role="alert">${esc(m.content)}</div>`;
    if (m.role === "note") return `<div class="ai-note-line${cls}"><span>${esc(m.content)}</span></div>`;
    const n = m.cited_item_ids?.length || 0;
    const meta = [n ? `Cited ${n} collected item${n === 1 ? "" : "s"}` : "", m.model ? `answered by ${m.model}` : ""].filter(Boolean).join(" · ");
    return `<div class="ai-msg ai-assistant${cls}">${escMd(m.content, m.sources)}${sourceChips(m)}${meta ? `<p class="ai-meta">${esc(meta)}</p>` : ""}</div>`;
  }

  // The first message moves the input bar from the middle of the page to the bottom: measure it before and after, then
  // let it glide (opacity and position only). Reduced-motion readers get the end state at once.
  function render(initial) {
    const main = $("#ai-main"), dock = $(".ai-dock");
    const was = main.dataset.state, now = messages.length ? "chat" : "empty";
    const before = dock.getBoundingClientRect().top;
    main.dataset.state = now;
    const thread = $("#ai-thread");
    thread.innerHTML = messages.map((m, i) => msgHtml(m, i >= shown)).join("")
      + (sending ? '<div class="ai-msg ai-assistant ai-fresh ai-thinking" aria-label="Thinking"><span></span><span></span><span></span></div>' : "");
    shown = messages.length;
    const empty = now === "empty";
    thread.hidden = empty;
    $("#ai-intro").toggleAttribute("inert", !empty);
    $("#ai-download").disabled = !messages.some((m) => m.role === "assistant");
    $("#ai-new").disabled = !messages.length || sending;      // while a question is running: no new question, no other PAO
    $("#ai-pao-btn").disabled = sending;
    $("#ai-suggest").toggleAttribute("inert", sending || !empty);
    $("#ai-note").textContent = threadId ? "Follow-up questions keep the context of this conversation." : "";
    input().placeholder = placeholderFor();
    if (!initial && was && was !== now && !reduceMotion()) {
      const delta = before - dock.getBoundingClientRect().top;
      if (Math.abs(delta) > 1 && dock.animate) dock.animate([{ transform: `translateY(${delta}px)` }, { transform: "none" }], { duration: 260, easing: "cubic-bezier(.23,1,.32,1)" });
    }
    // bring the newest message into view from its top, so a long answer is read from the start
    const last = thread.querySelector(".ai-msg:last-child:not(.ai-thinking)") || thread.lastElementChild;
    if (last && messages.length && !initial) last.scrollIntoView({ behavior: reduceMotion() ? "auto" : "smooth", block: "start" });
  }

  // ---- header actions ----
  function clearChat() {
    threadId = null; messages = []; shown = 0; saved = true;
    input().value = ""; fit(); render(); input().focus({ preventScroll: true });
  }
  $("#ai-new").addEventListener("click", () => {
    if (!messages.length) return;
    if (saved) return clearChat();
    const d = $("#ai-confirm");
    if (d.showModal) d.showModal(); else if (window.confirm("Start a new question? This chat isn't saved.")) clearChat();
  });
  $("#ai-confirm").addEventListener("close", () => { if ($("#ai-confirm").returnValue === "new") clearChat(); });
  $("#ai-confirm-save").addEventListener("click", () => { setTimeout(chooseSave, 0); });
  $("#ask-back").addEventListener("click", close);
  $("#ai-download").addEventListener("click", chooseSave);

  // ---- saving the chat ----
  // The saved copy looks like the answers on screen: questions in shaded boxes, the answers with their real tables,
  // and each answer's sources listed in full underneath (on screen they are folded away). "Save as PDF" prints this
  // copy (the browser's print dialog offers "Save as PDF"); "Word" downloads the same page as a .doc.
  const EXPORT_CSS = `
    @page { margin: 16mm 14mm; }
    body { font: 11pt/1.55 Calibri, "Segoe UI", Arial, sans-serif; color: #1d1d1f; max-width: 780px; margin: 0 auto; }
    h1 { font-size: 20pt; margin: 0 0 2pt; } h1 span { color: #d1204e; }
    .meta { color: #515154; font-size: 9.5pt; margin: 0 0 16pt; padding-bottom: 8pt; border-bottom: 2px solid #d1204e; }
    .q { background: #ececf0; border-radius: 8pt; padding: 8pt 12pt; margin: 18pt 0 8pt; page-break-inside: avoid; }
    .q small { display: block; color: #515154; font-size: 8.5pt; text-transform: uppercase; letter-spacing: .04em; }
    .a h3, .a h4 { font-size: 12pt; margin: 12pt 0 4pt; color: #1d1d1f; } .a h4 { font-size: 11pt; }
    .a p { margin: 0 0 6pt; } .a ul, .a ol { margin: 0 0 6pt; padding-left: 20pt; } .a li { margin: 2pt 0; }
    .a hr { border: 0; border-top: 1px solid #d2d2d7; margin: 10pt 0; }
    table { border-collapse: collapse; width: 100%; margin: 6pt 0 10pt; font-size: 10pt; }
    th, td { border: 1px solid #b9b9c0; padding: 4pt 6pt; text-align: left; vertical-align: top; }
    th { background: #ececf0; } tr { page-break-inside: avoid; }
    a { color: #d1204e; text-decoration: none; } .a a.ai-cite { font-size: 8.5pt; vertical-align: super; font-weight: 600; }
    .ai-cite-x { color: #8a5a0b; font-size: 8.5pt; vertical-align: super; }
    .src { margin-top: 8pt; padding-top: 6pt; border-top: 1px solid #d2d2d7; font-size: 9.5pt; }
    .src b { display: block; margin-bottom: 2pt; font-size: 9pt; text-transform: uppercase; letter-spacing: .04em; color: #515154; }
    .src ol { margin: 0; padding-left: 18pt; } .src li { margin: 2pt 0; } .src .u { color: #515154; word-break: break-all; font-size: 8.5pt; }
    .foot { margin-top: 6pt; color: #515154; font-size: 9pt; }
    .note { margin-top: 22pt; color: #515154; font-size: 9pt; border-top: 1px solid #d2d2d7; padding-top: 6pt; }`;
  function exportHtml(list = messages) {
    const when = new Date().toLocaleString("en-GB", { timeZone: "Asia/Kuala_Lumpur", dateStyle: "long", timeStyle: "short" });
    const body = list.map((m) => {
      if (m.role === "user") return `<div class="q"><small>Question${m.pao ? ` · ${esc(m.pao)}` : ""}</small>${esc(m.content).replace(/\n/g, "<br>")}</div>`;
      if (m.role !== "assistant") return "";
      const src = renumber(m.content, m.sources).list.filter((x) => safeUrl(x.url));
      const srcHtml = src.length ? `<div class="src"><b>Sources</b><ol>${src.map((x) =>
        `<li value="${Number(x.n)}">${esc(x.title || x.url)}${[x.pao, x.source, x.date].filter(Boolean).length ? ` <span class="u">(${esc([x.pao, x.source, x.date].filter(Boolean).join(" · "))})</span>` : ""}<br><a class="u" href="${esc(safeUrl(x.url))}">${esc(x.url)}</a></li>`).join("")}</ol></div>` : "";
      return `<div class="a">${escMd(m.content, m.sources)}${srcHtml}${m.model ? `<p class="foot">Answered by ${esc(m.model)}</p>` : ""}</div>`;
    }).join("");
    return `<!doctype html><html xmlns:o="urn:schemas-microsoft-com:office:office" xmlns:w="urn:schemas-microsoft-com:office:word"><head><meta charset="utf-8"><title>CAPA Ask AI</title><style>${EXPORT_CSS}</style></head><body>`
      + `<h1><span>CAPA</span> Ask AI</h1><p class="meta">Saved ${esc(when)} (MYT)</p>${body}`
      + `<p class="note">Answers are based on collected items and background on file. Check the sources before you use anything.</p></body></html>`;
  }
  function savePdf() {
    const f = document.createElement("iframe");
    f.setAttribute("aria-hidden", "true");
    f.style.cssText = "position:fixed;right:0;bottom:0;width:0;height:0;border:0";
    f.srcdoc = exportHtml();
    f.onload = () => {
      try { f.contentWindow.focus(); f.contentWindow.print(); } catch { A.toast("Printing was blocked - use Download Word instead"); }
      setTimeout(() => f.remove(), 60000);
    };
    document.body.appendChild(f);
    saved = true;
  }
  function saveWord() {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob(["\ufeff" + exportHtml()], { type: "application/msword" }));
    a.download = `CAPA-Ask-AI-${new Date().toISOString().slice(0, 10)}.doc`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    saved = true;
  }
  function chooseSave() {
    const d = $("#ai-save");
    if (d.showModal) d.showModal(); else savePdf();
  }
  $("#ai-save-pdf").addEventListener("click", () => { $("#ai-save").close(); savePdf(); });
  $("#ai-save-word").addEventListener("click", () => { $("#ai-save").close(); saveWord(); });
  $("#ai-save-cancel").addEventListener("click", () => $("#ai-save").close());
  A.askAiExport = exportHtml;                       // for the test page: exportHtml(messages)
  A.askAiSources = (m) => sourceChips(m);

  $("#ask-nav").addEventListener("click", open);

  // Only ever link to http(s) addresses - never javascript: or other schemes.
  const safeUrl = (u) => (/^https?:\/\//i.test(u || "") ? u : "");

  // Light markdown for AI answers: headings (#..####), bullets (* / -), numbered lists, tables,
  // --- dividers, **bold**, *italic*, and [n] citations turned into links to the article.
  // Everything is HTML-escaped first, so nothing in an answer can inject markup.
  function escMd(s, sources) {
    const byN = new Map((sources || []).map((x) => [Number(x.n), x]));
    const { map } = renumber(s, sources);
    const cite = (n) => {
      const x = byN.get(Number(n)), url = x && safeUrl(x.url), shown = map.get(Number(n));
      if (!x) return `<span class="ai-cite-x" title="Not one of the listed sources - check this claim yourself">?</span>`;
      return url ? `<a class="ai-cite" href="${esc(url)}" target="_blank" rel="noopener" title="${esc(x.title || "")}">${shown}</a>` : String(shown);
    };
    const inline = (t) => t
      .replace(/\*\*(.+?)\*\*/g, "<b>$1</b>")
      .replace(/(^|[\s(])\*(?!\s)(.+?)\*(?=[\s).,;:!?]|$)/g, "$1<i>$2</i>")
      .replace(CITE_GROUP, (all, inner) => citeNumbers(inner).some((n) => n > 200) ? all : `[${inner.replace(/\d+/g, cite)}]`);
    const cells = (row) => row.replace(/^\|/, "").replace(/\|$/, "").split("|").map((c) => c.trim());
    const out = [];
    let list = null, para = [], table = [];
    const flushPara = () => { if (para.length) { out.push(`<p>${para.map(inline).join("<br>")}</p>`); para = []; } };
    const closeList = () => { if (list) { out.push(`</${list}>`); list = null; } };
    const flushTable = () => {
      if (!table.length) return;
      const rows = table.filter((r) => !/^\|?\s*:?-{2,}/.test(r));   // drop the |---|---| separator line
      const [head, ...all] = rows;
      const cols = cells(head).length;
      // a row with a single filled cell under a wider header is a remark the model squeezed into the table ("repeated 3 times")
      const isNote = (r) => cols > 1 && cells(r).filter(Boolean).length === 1;
      const body = all.filter((r) => !isNote(r)), notes = all.filter(isNote).map((r) => cells(r).find(Boolean));
      out.push(`<div class="ai-table"><table><thead><tr>${cells(head).map((c) => `<th>${inline(c)}</th>`).join("")}</tr></thead><tbody>${
        body.map((r) => `<tr>${cells(r).map((c) => `<td>${inline(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`);
      for (const n of notes) out.push(`<p class="ai-tnote">${inline(n)}</p>`);
      table = [];
    };
    // models sometimes write HTML line breaks: turn them into real breaks (a space inside table rows)
    const fixed = String(s ?? "").split("\n").map((l) => l.replace(/[ \t]*<br\s*\/?>[ \t]*/gi, l.trimStart().startsWith("|") ? " " : "\n")).join("\n");
    const lines = esc(fixed).split("\n");
    const LIST_ITEM = /^([*\-•]|\d+[.)])\s+/;
    for (let i = 0; i < lines.length; i++) {
      const line = lines[i].trim();
      let m;
      if (line.startsWith("|")) { flushPara(); closeList(); table.push(line); continue; }
      flushTable();
      if (!line) {
        flushPara();
        // a blank line between two items of the same list does not end it (this is what made every item say "1.")
        const next = lines.slice(i + 1).map((l) => l.trim()).find(Boolean);
        if (!(list && next && LIST_ITEM.test(next) && (/^\d/.test(next) === (list === "ol")))) closeList();
        continue;
      }
      if (/^(-{3,}|\*{3,}|_{3,})$/.test(line)) { flushPara(); closeList(); out.push("<hr>"); continue; }
      if ((m = line.match(/^(#{1,4})\s+(.*)$/))) { flushPara(); closeList(); const h = m[1].length <= 3 ? "h3" : "h4"; out.push(`<${h}>${inline(m[2])}</${h}>`); continue; }
      const bullet = line.match(/^[*\-•]\s+(.*)$/), numbered = line.match(/^(\d+)[.)]\s+(.*)$/);
      if (bullet || numbered) {
        flushPara();
        const kind = bullet ? "ul" : "ol";
        if (list !== kind) { closeList(); out.push(`<${kind}>`); list = kind; }
        // an ordered item keeps the number the model wrote, so a list broken up by blank lines still counts 1, 2, 3 ...
        out.push(numbered ? `<li value="${Number(numbered[1])}">${inline(numbered[2])}</li>` : `<li>${inline(bullet[1])}</li>`);
        continue;
      }
      closeList();
      para.push(line);
    }
    flushTable(); flushPara(); closeList();
    return out.join("");
  }

  // exposed for the test page only (renders an answer without calling the AI)
  A.askAiRender = escMd;
})();
