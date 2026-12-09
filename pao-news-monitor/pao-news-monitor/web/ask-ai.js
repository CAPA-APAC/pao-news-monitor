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
  function sourceChips(sources) {
    const ok = (sources || []).filter((x) => safeUrl(x.url));
    if (!ok.length) return "";
    return `<div class="ai-sources"><span class="ai-src-label">Sources</span>${ok.map((x) =>
      `<a class="ai-src" href="${esc(safeUrl(x.url))}" target="_blank" rel="noopener" title="${esc([x.title, x.pao, x.source, x.date].filter(Boolean).join(" · "))}"><b>${Number(x.n)}</b><span>${esc(x.title || x.url)}</span></a>`).join("")}</div>`;
  }
  function msgHtml(m, fresh) {
    const cls = fresh ? " ai-fresh" : "";
    if (m.role === "user") return `<div class="ai-msg ai-user${cls}">${esc(m.content)}</div>`;
    if (m.role === "error") return `<div class="ai-msg ai-error${cls}" role="alert">${esc(m.content)}</div>`;
    if (m.role === "note") return `<div class="ai-note-line${cls}"><span>${esc(m.content)}</span></div>`;
    const n = m.cited_item_ids?.length || 0;
    const meta = [n ? `Cited ${n} collected item${n === 1 ? "" : "s"}` : "", m.model ? `answered by ${m.model}` : ""].filter(Boolean).join(" · ");
    return `<div class="ai-msg ai-assistant${cls}">${escMd(m.content, m.sources)}${sourceChips(m.sources)}${meta ? `<p class="ai-meta">${esc(meta)}</p>` : ""}</div>`;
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
    for (const el of [$("#ai-intro"), $("#ai-suggest")]) el.toggleAttribute("inert", !empty);
    $("#ai-download").disabled = !messages.some((m) => m.role === "assistant");
    $("#ai-new").disabled = !messages.length;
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
  $("#ai-confirm-save").addEventListener("click", () => { download(); });
  $("#ask-back").addEventListener("click", close);
  $("#ai-download").addEventListener("click", download);

  // Save the conversation as a text file, with each answer's sources listed under it.
  // Plain text opens in Word, so no Word-specific file is needed.
  function download() {
    const lines = ["CAPA Ask AI", `Saved ${new Date().toLocaleString("en-GB", { timeZone: "Asia/Kuala_Lumpur" })} (MYT)`,
      "Answers are based on collected items and background on file. Check sources before use.", ""];
    for (const m of messages) {
      if (m.role === "user") lines.push(`YOU${m.pao ? ` (${m.pao})` : ""}:`, m.content, "");
      else if (m.role === "assistant") {
        lines.push("ANSWER" + (m.model ? ` (${m.model})` : "") + ":", m.content, "");
        (m.sources || []).forEach((src, i) => lines.push(`  [${src.n || i + 1}] ${src.title || ""} - ${src.url || ""}`.trimEnd()));
        if ((m.sources || []).length) lines.push("");
      }
    }
    const blob = new Blob(["﻿" + lines.join("\r\n")], { type: "text/plain;charset=utf-8" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `capa-ask-ai-${new Date().toISOString().slice(0, 10)}.txt`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    saved = true;
  }

  $("#ask-nav").addEventListener("click", open);

  // Only ever link to http(s) addresses - never javascript: or other schemes.
  const safeUrl = (u) => (/^https?:\/\//i.test(u || "") ? u : "");

  // Light markdown for AI answers: headings (#..####), bullets (* / -), numbered lists, tables,
  // --- dividers, **bold**, *italic*, and [n] citations turned into links to the article.
  // Everything is HTML-escaped first, so nothing in an answer can inject markup.
  function escMd(s, sources) {
    const byN = new Map((sources || []).map((x) => [Number(x.n), x]));
    const cite = (n) => {
      const x = byN.get(Number(n)), url = x && safeUrl(x.url);
      return url ? `<a class="ai-cite" href="${esc(url)}" target="_blank" rel="noopener" title="${esc(x.title || "")}">${n}</a>` : n;
    };
    const inline = (t) => t
      .replace(/\*\*(.+?)\*\*/g, "<b>$1</b>")
      .replace(/(^|[\s(])\*(?!\s)(.+?)\*(?=[\s).,;:!?]|$)/g, "$1<i>$2</i>")
      .replace(/\[(\d+(?:\s*[,/]\s*\d+)*)\]/g, (_, inner) => `[${inner.replace(/\d+/g, cite)}]`);
    const cells = (row) => row.replace(/^\|/, "").replace(/\|$/, "").split("|").map((c) => c.trim());
    const out = [];
    let list = null, para = [], table = [];
    const flushPara = () => { if (para.length) { out.push(`<p>${para.map(inline).join("<br>")}</p>`); para = []; } };
    const closeList = () => { if (list) { out.push(`</${list}>`); list = null; } };
    const flushTable = () => {
      if (!table.length) return;
      const rows = table.filter((r) => !/^\|?\s*:?-{2,}/.test(r));   // drop the |---|---| separator line
      const [head, ...body] = rows;
      out.push(`<div class="ai-table"><table><thead><tr>${cells(head).map((c) => `<th>${inline(c)}</th>`).join("")}</tr></thead><tbody>${
        body.map((r) => `<tr>${cells(r).map((c) => `<td>${inline(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`);
      table = [];
    };
    // models sometimes write HTML line breaks: turn them into real breaks (a space inside table rows)
    const fixed = String(s ?? "").split("\n").map((l) => l.replace(/[ \t]*<br\s*\/?>[ \t]*/gi, l.trimStart().startsWith("|") ? " " : "\n")).join("\n");
    for (const raw of esc(fixed).split("\n")) {
      const line = raw.trim();
      let m;
      if (line.startsWith("|")) { flushPara(); closeList(); table.push(line); continue; }
      flushTable();
      if (!line) { flushPara(); closeList(); continue; }
      if (/^(-{3,}|\*{3,}|_{3,})$/.test(line)) { flushPara(); closeList(); out.push("<hr>"); continue; }
      if ((m = line.match(/^(#{1,4})\s+(.*)$/))) { flushPara(); closeList(); const h = m[1].length <= 3 ? "h3" : "h4"; out.push(`<${h}>${inline(m[2])}</${h}>`); continue; }
      const bullet = line.match(/^[*\-•]\s+(.*)$/), numbered = line.match(/^\d+[.)]\s+(.*)$/);
      if (bullet || numbered) {
        flushPara();
        const kind = bullet ? "ul" : "ol";
        if (list !== kind) { closeList(); out.push(`<${kind}>`); list = kind; }
        out.push(`<li>${inline((bullet || numbered)[1])}</li>`);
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
