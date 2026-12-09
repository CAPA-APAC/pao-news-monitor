/* Events - the big conferences, congresses and summits run by the PAOs in the member list (and the bodies CAPA works with).
 *
 * Three views of the same data (supabase/update-25.sql: pao_events, one row per event):
 *   List             upcoming events by month, soonest first (tick "Show past events" to look back)
 *   Calendar         a month grid; every event is a bar across its days, coloured by the kind of organisation
 *   By organisation  every organisation in the member list, with its events (or "none tracked yet")
 * Only the major events belong here (a flagship conference or congress). Workshops, webinars and CPD seminars don't.
 * Events are loaded from supabase/seed-events.sql or typed in by people who may "Add items". Dates that the organiser hasn't
 * confirmed are marked "dates to be confirmed" (a dashed outline on the calendar).
 * The calendar helpers are shared with the Projects tab (standards-logic.js).
 */
(() => {
  "use strict";
  const A = window.PAOApp, L = window.StdLogic;
  if (!A || !L) return;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const esc = A.esc;
  const today = () => L.ymd(new Date());
  const me = () => A.state.user?.email || "";
  const canEdit = () => A.can("add_items");
  const safeUrl = (u) => (/^https?:\/\//i.test(u || "") ? u : "");
  const MAX_PER_DAY = 3;
  const GROUPS = ["Member", "Associate", "Affiliate", "Stakeholder", "Regional network"];
  const GROUP_LABEL = { Member: "Members", Associate: "Associates", Affiliate: "Affiliates", "Regional network": "Regional networks", Stakeholder: "Stakeholders" };
  const slug = (g) => String(g || "Member").toLowerCase().replace(/[^a-z]+/g, "-");
  const STATUS = { confirmed: "Confirmed", provisional: "Dates to be confirmed", cancelled: "Cancelled" };
  // one small icon, so an event never depends on colour alone (24x24, drawn with strokes)
  const ICON = '<path d="M4 6h16v14H4zM4 10h16M8 3v4M16 3v4M12 13l1.1 2.2 2.4.35-1.75 1.7.4 2.4L12 18.5l-2.15 1.15.4-2.4-1.75-1.7 2.4-.35z"/>';
  const icon = (size = 14) => `<svg class="std-icon" viewBox="0 0 24 24" width="${size}" height="${size}" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${ICON}</svg>`;

  const now = new Date();
  const S = { events: [], error: "", loaded: false, view: "calendar", month: { y: now.getFullYear(), m: now.getMonth() },
    q: "", pao: "", group: "", past: false, demo: null, openPaos: new Set(), closedAll: false };

  // ---------- data ----------
  const missing = (e) => /does not exist|schema cache|relation|42P01|PGRST20/i.test(`${e?.code || ""} ${e?.message || ""}`);
  const NEEDS_UPDATE = "The Events tab needs a quick database update (supabase/update-25.sql) - ask your admin.";

  async function load() {
    S.error = "";
    if (A.DEMO) {
      const d = A.api.demo || {};
      if (!S.demo) {   // the sample events are written around one day; move them so the demo always looks current
        const shift = d.ev_anchor ? L.diffDays(d.ev_anchor, today()) : 0, mv = (x) => (x ? L.addDays(x, shift) : x);
        S.demo = { n: 1000, events: (d.pao_events || []).map((e) => ({ ...e, start_date: mv(e.start_date), end_date: mv(e.end_date), suggest_start: mv(e.suggest_start), suggest_end: mv(e.suggest_end) })) };
      }
      S.events = S.demo.events;
    } else {
      const { data, error } = await A.db.from("pao_events").select("*").order("start_date").limit(3000);
      if (error) { S.error = missing(error) ? NEEDS_UPDATE : `Couldn't load the events: ${error.message}`; S.events = []; }
      else S.events = data || [];
    }
    S.loaded = true;
  }

  async function write(op, row, id) {
    if (A.DEMO) {   // demo mode keeps changes in memory until the page is reloaded
      const list = S.demo.events;
      if (op === "delete") { const at = list.findIndex((r) => r.id === id); if (at >= 0) list.splice(at, 1); }
      else if (op === "update") Object.assign(list.find((r) => r.id === id) || {}, row);
      else list.push({ ...row, id: ++S.demo.n });
      return;
    }
    const q = A.db.from("pao_events");
    const { error } = op === "delete" ? await q.delete().eq("id", id) : op === "update" ? await q.update(row).eq("id", id) : await q.insert(row);
    if (error) throw error;
  }

  // ---------- the organisations ----------
  const paos = () => (A.state.paos || []).filter((p) => (p.grp || "Member") !== "Inbox").slice().sort((a, b) =>
    GROUPS.indexOf(a.grp || "Member") - GROUPS.indexOf(b.grp || "Member") || (a.sort_order || 0) - (b.sort_order || 0));
  const paoOf = (id) => (A.state.paos || []).find((p) => p.id === id);
  const abbr = (id) => paoOf(id)?.abbr || paoOf(id)?.name || id;
  const grpOf = (id) => paoOf(id)?.grp || "Member";
  const place = (e) => [e.city, e.country].filter(Boolean).join(", ");
  const byStart = (a, b) => a.start_date.localeCompare(b.start_date) || String(a.id).localeCompare(String(b.id));
  const eventOf = (id) => S.events.find((e) => String(e.id) === String(id));
  function filtered() {
    const q = S.q.trim().toLowerCase();
    return S.events.filter((e) => (!S.pao || e.pao_id === S.pao) && (!S.group || grpOf(e.pao_id) === S.group) &&
      (!q || `${abbr(e.pao_id)} ${paoOf(e.pao_id)?.name || ""} ${e.title} ${e.city || ""} ${e.country || ""}`.toLowerCase().includes(q)));
  }
  const shownList = () => filtered().filter((e) => S.past || L.endOf(e) >= today()).sort(byStart);

  // ---------- filters ----------
  function renderFilters() {
    $("#ev-groups").innerHTML = GROUPS.map((g) =>
      `<button type="button" class="std-chip" data-group="${esc(g)}" aria-pressed="${S.group === g}">${esc(GROUP_LABEL[g])}</button>`).join("");
    const inGroup = paos().filter((p) => !S.group || (p.grp || "Member") === S.group);
    if (S.pao && !inGroup.some((p) => p.id === S.pao)) S.pao = "";
    $("#ev-pao").innerHTML = `<option value="">All organisations</option>` + inGroup.map((p) => `<option value="${esc(p.id)}">${esc(p.abbr || p.name)} - ${esc(p.name)}</option>`).join("");
    $("#ev-pao").value = S.pao;
    $("#ev-q").value = S.q;
    $("#ev-past").checked = S.past;
    for (const b of $$("[data-ev-view]")) b.setAttribute("aria-pressed", String(b.dataset.evView === S.view));
    $("#ev-past-wrap").hidden = S.view === "orgs";   // the list under the calendar hides past events unless ticked
  }

  // ---------- list ----------
  // "unchecked" = added by the weekly search and nobody has clicked "Looks right" or edited it yet (dotted outline, like Projects)
  const unchecked = (ev) => ev.source === "auto";
  const dotted = (ev) => unchecked(ev) || ev.status === "provisional";
  const evLabel = (ev) => `${ev.title}, ${abbr(ev.pao_id)}${place(ev) ? `, ${place(ev)}` : ""}, ${L.fmtRange(ev.start_date, ev.end_date)}${ev.status !== "confirmed" ? `, ${STATUS[ev.status].toLowerCase()}` : ""}${unchecked(ev) ? ", found by the weekly search, not checked yet" : ""}`;
  const chips = (ev) => [
    ev.status === "provisional" ? `<span class="chip warn" title="The organiser hasn't confirmed these dates yet">Dates to be confirmed</span>` : ev.status === "cancelled" ? `<span class="chip">Cancelled</span>` : "",
    unchecked(ev) ? `<span class="chip" title="Found by the weekly search. Please check the dates on the organiser's website.">Auto-found</span>` : "",
    ev.suggest_start ? `<span class="chip warn" title="The weekly search found different dates">New dates suggested</span>` : "",
  ].filter(Boolean).join(" ");
  function row(ev, t, withOrg = true) {
    const live = ev.start_date <= t && L.endOf(ev) >= t;
    return `<li><button type="button" class="std-up ev-row${ev.status === "cancelled" ? " is-cancelled" : ""}" data-ev="${ev.id}">
      <span class="std-dot g-${slug(grpOf(ev.pao_id))}">${icon(13)}</span>
      <span class="std-up-main">${withOrg ? `<b>${esc(abbr(ev.pao_id))}</b> · ` : ""}<span class="ev-name">${esc(ev.title)}</span>${place(ev) ? `<span class="muted small"> — ${esc(place(ev))}</span>` : ""}</span>
      <span class="std-up-when small">${esc(L.fmtRange(ev.start_date, ev.end_date))}<span class="muted"> · ${live ? "on now" : esc(L.relative(ev.start_date, t))}</span> ${chips(ev)}</span></button></li>`;
  }
  function renderList() {
    const t = today(), list = shownList(), box = $("#ev-list");
    if (!list.length) {
      box.innerHTML = `<p class="muted">${S.events.length ? "No events match these filters." : "No events yet."}${S.events.length && !S.past ? " Tick “Show past events” to look back." : ""}</p>`;
      return;
    }
    const months = new Map();
    for (const e of list) { const k = e.start_date.slice(0, 7); if (!months.has(k)) months.set(k, []); months.get(k).push(e); }
    // One panel like "Coming up" on the Projects tab, with a small heading for each month
    box.innerHTML = `<div class="panel"><h3>${S.past ? "All events" : "Coming up"}</h3>` + [...months].map(([k, evs]) =>
      `<h4 class="ev-month-h">${esc(L.monthTitle(Number(k.slice(0, 4)), Number(k.slice(5, 7)) - 1))}</h4><ul class="std-upcoming">${evs.map((e) => row(e, t)).join("")}</ul>`).join("") + `</div>`;
  }

  // ---------- calendar ----------
  function chip(ev, cls, style) {
    return `<button type="button" class="std-ev g-${slug(grpOf(ev.pao_id))} ${cls}${dotted(ev) ? " auto" : ""}${ev.status === "cancelled" ? " is-cancelled" : ""}" data-ev="${ev.id}" style="${style}" title="${esc(evLabel(ev))}" aria-label="${esc(evLabel(ev))}">${icon(12)}<span class="std-ev-t">${esc(abbr(ev.pao_id))} · ${esc(ev.title)}</span></button>`;
  }
  function renderCalendar() {
    const { y, m } = S.month, t = today(), all = filtered().sort(byStart);
    $("#ev-month").textContent = L.monthTitle(y, m);
    const head = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].map((d) => `<span class="std-wd">${d}</span>`).join("");
    const weeks = L.monthWeeks(y, m).map((days) => {
      const w = L.layoutWeek(days, all);
      const rows = `auto ${"22px ".repeat(w.lanes)}minmax(44px, auto)`;
      const out = (d) => Number(d.slice(5, 7)) - 1 !== m;
      const bg = days.map((d) => `<span class="std-cell${d === t ? " today" : ""}${out(d) ? " out" : ""}"></span>`).join("");
      const nums = days.map((d, i) => {
        const n = all.filter((e) => e.start_date <= d && L.endOf(e) >= d).length;
        return `<button type="button" class="std-daynum${d === t ? " today" : ""}${out(d) ? " out" : ""}" data-day="${d}" style="grid-column:${i + 1};grid-row:1" aria-label="${esc(L.fmtDay(d))}, ${n} event${n === 1 ? "" : "s"}">${Number(d.slice(8))}${d.endsWith("-01") ? ` <span class="std-mon">${L.fmtDay(d, false).split(" ")[1]}</span>` : ""}</button>`;
      }).join("");
      const bars = w.bars.map((b) => chip(b.ev, `bar${b.fromPrev ? " from-prev" : ""}${b.toNext ? " to-next" : ""}`, `grid-column:${b.col + 1} / span ${b.span};grid-row:${2 + b.lane}`)).join("");
      const points = w.points.map((list, i) => {
        if (!list.length) return "";
        const more = list.length - MAX_PER_DAY;
        return `<div class="std-points" style="grid-column:${i + 1};grid-row:${2 + w.lanes}">${list.slice(0, MAX_PER_DAY).map((ev) => chip(ev, "pt", "")).join("")}${more > 0 ? `<button type="button" class="std-more" data-day="${days[i]}">+${more} more</button>` : ""}</div>`;
      }).join("");
      return `<div class="std-week" style="grid-template-rows:${rows}"><div class="std-week-bg" aria-hidden="true">${bg}</div>${nums}${bars}${points}</div>`;
    }).join("");
    $("#ev-cal").innerHTML = `<div class="std-cal"><div class="std-weekdays">${head}</div>${weeks}</div>`;
  }

  // ---------- by organisation ----------
  function renderByOrg() {
    const t = today(), q = S.q.trim();
    const list = paos().filter((p) => (!S.pao || p.id === S.pao) && (!S.group || (p.grp || "Member") === S.group));
    const evsOf = (p) => filtered().filter((e) => e.pao_id === p.id && (S.past || L.endOf(e) >= t)).sort(byStart);
    const shown = list.filter((p) => !q || evsOf(p).length);   // a search hides the organisations with nothing that matches
    const total = shown.reduce((n, p) => n + evsOf(p).length, 0);
    $("#ev-orgs").innerHTML = `<div class="std-bulk"><button type="button" class="btn small" data-fold-all="open">Expand all</button><button type="button" class="btn small" data-fold-all="close">Collapse all</button>
      <span class="muted small">${shown.length} organisation${shown.length === 1 ? "" : "s"}, ${total} event${total === 1 ? "" : "s"}${S.past ? "" : " from today"}. Click an organisation to fold or open it.</span></div>` +
      (shown.map((p) => {
        const evs = evsOf(p), next = evs.find((e) => L.endOf(e) >= t);
        const open = S.openPaos.has(p.id);
        return `<details class="std-pao" data-pao="${esc(p.id)}"${open ? " open" : ""}><summary><h3>${esc(p.abbr || p.name)} <span class="muted small">${esc(p.name || "")}</span></h3>
          <span class="chip">${esc(p.grp || "Member")}</span><span class="chip${evs.length ? " ok" : ""}">${evs.length} event${evs.length === 1 ? "" : "s"}</span>${next ? `<span class="muted small">Next: ${esc(L.fmtRange(next.start_date, next.end_date))}</span>` : ""}</summary>
          ${evs.length ? `<ul class="std-daylist">${evs.map((e) => row(e, t, false)).join("")}</ul>` : `<p class="muted small std-empty">No major conference tracked.</p>`}
          ${canEdit() ? `<div><button type="button" class="btn small" data-add-for="${esc(p.id)}">+ Add event</button></div>` : ""}</details>`;
      }).join("") || `<p class="muted">No organisations match.</p>`);
  }

  // The calendar comes first with the upcoming list under it; "By organisation" replaces both.
  function paint() {
    $("#ev-calendar").hidden = S.view !== "calendar";
    $("#ev-list").hidden = S.view !== "calendar";
    $("#ev-orgs").hidden = S.view !== "orgs";
    if (S.view === "calendar") { renderCalendar(); renderList(); } else renderByOrg();
  }

  function render() {
    if ($("#events-view").hidden) return;
    $("#ev-error").hidden = !S.error;
    $("#ev-error").textContent = S.error;
    for (const b of $$(".ev-edit-only")) b.hidden = !canEdit() || !!S.error;
    renderFilters();
    paint();
  }

  // ---------- dialogs ----------
  function openDialog(sel) { const d = $(sel); if (!d.open) d.showModal(); }
  function detail(id) {
    const ev = eventOf(id); if (!ev) return;
    const p = paoOf(ev.pao_id);
    $("#ev-detail").innerHTML = `
      <h2><span class="std-dot g-${slug(grpOf(ev.pao_id))}">${icon(16)}</span> ${esc(ev.title)}</h2>
      <dl class="std-dl">
        <dt>Organisation</dt><dd>${esc(p ? `${p.abbr || ""} - ${p.name}` : ev.pao_id)}</dd>
        <dt>When</dt><dd>${esc(L.fmtRange(ev.start_date, ev.end_date))}${ev.status !== "confirmed" ? ` <span class="chip ${ev.status === "provisional" ? "warn" : ""}">${esc(STATUS[ev.status])}</span>` : ""}</dd>
        ${place(ev) ? `<dt>Where</dt><dd>${esc(place(ev))}</dd>` : ""}
        ${ev.notes ? `<dt>Notes</dt><dd class="std-notes">${esc(ev.notes)}</dd>` : ""}
        ${safeUrl(ev.url) ? `<dt>Link</dt><dd><a href="${esc(ev.url)}" target="_blank" rel="noopener">${esc(ev.url.length > 70 ? ev.url.slice(0, 67) + "…" : ev.url)}</a></dd>` : ""}
        ${ev.suggest_start ? `<dt>New dates</dt><dd>The weekly search found different dates: <b>${esc(L.fmtRange(ev.suggest_start, ev.suggest_end))}</b>${safeUrl(ev.suggest_url) ? ` (<a href="${esc(ev.suggest_url)}" target="_blank" rel="noopener">where</a>)` : ""}.${canEdit() ? `<br><button class="btn small" type="button" data-use-dates="${ev.id}">Use these dates</button> <button class="btn small" type="button" data-ignore-dates="${ev.id}">Ignore</button>` : ""}</dd>` : ""}
        <dt>Source</dt><dd>${unchecked(ev) ? `Found by the weekly search. Please check the dates on the organiser's website.${safeUrl(ev.source_url) && ev.source_url !== ev.url ? ` <a href="${esc(ev.source_url)}" target="_blank" rel="noopener">Where it was found</a>` : ""}`
          : ev.source === "seed" ? "Loaded from the events list. Please check the dates with the organiser's website before travelling." : `Added by ${esc(ev.created_by || "a team member")}`}</dd>
      </dl>
      <div class="dialog-actions">${canEdit() ? `<button class="btn" type="button" data-edit="${ev.id}">Edit</button>${unchecked(ev) ? `<button class="btn" type="button" data-looks-right="${ev.id}">Looks right</button>` : ""}` : ""}<button class="btn primary" type="button" data-close>Close</button></div>`;
    openDialog("#ev-detail-dialog");
  }
  function dayList(day) {
    const list = filtered().filter((e) => e.start_date <= day && L.endOf(e) >= day).sort(byStart), t = today();
    $("#ev-detail").innerHTML = `<h2>${esc(L.fmtDay(day))}</h2>
      ${list.length ? `<ul class="std-daylist">${list.map((e) => row(e, t)).join("")}</ul>` : `<p class="muted">No events on this day.</p>`}
      <div class="dialog-actions">${canEdit() ? `<button class="btn" type="button" data-add-on="${day}">+ Add an event on this day</button>` : ""}<button class="btn primary" type="button" data-close>Close</button></div>`;
    openDialog("#ev-detail-dialog");
  }

  let editing = null;
  function formDialog({ id, pao, day } = {}) {
    editing = id ? eventOf(id) : null;
    const f = $("#ev-form");
    f.pao_id.innerHTML = GROUPS.map((g) => ({ g, list: paos().filter((p) => (p.grp || "Member") === g) })).filter((x) => x.list.length)
      .map((x) => `<optgroup label="${esc(GROUP_LABEL[x.g])}">${x.list.map((p) => `<option value="${esc(p.id)}">${esc(p.abbr || p.name)} - ${esc(p.name)}</option>`).join("")}</optgroup>`).join("");
    f.pao_id.value = editing?.pao_id || pao || S.pao || f.pao_id.options[0]?.value || "";
    f.title.value = editing?.title || ""; f.start_date.value = editing?.start_date || day || ""; f.end_date.value = editing?.end_date || "";
    f.city.value = editing?.city || ""; f.country.value = editing?.country || ""; f.url.value = editing?.url || "";
    f.status.value = editing?.status || "confirmed"; f.notes.value = editing?.notes || "";
    $("#ev-form-title").textContent = editing ? "Edit event" : "Add an event";
    $("#ev-form-delete").hidden = !editing;
    $("#ev-form-msg").textContent = "";
    openDialog("#ev-form-dialog");
  }

  async function refresh(msg) {
    try { await load(); } catch (e) { S.error = `Couldn't load the events: ${e.message}`; }
    render();
    if (msg) A.toast(msg);
  }
  const fail = (e) => A.toast(missing(e) ? NEEDS_UPDATE : (/row-level|permission|denied/i.test(e.message) ? "Your role can't change events. Ask an admin to tick 'Add items' for you." : `Couldn't save: ${e.message}`), true);

  function wireDialogs() {
    $("#ev-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = e.target, act = e.submitter?.value, dlg = $("#ev-form-dialog"), msg = $("#ev-form-msg");
      if (act === "cancel") return dlg.close();
      try {
        if (act === "delete") {
          if (!confirm(`Delete "${editing.title}"? This can't be undone.`)) return;
          await write("delete", null, editing.id); dlg.close(); return refresh("Event deleted");
        }
        const end = f.end_date.value || null;
        if (end && end < f.start_date.value) { msg.textContent = "The last day can't be before the first day."; return; }
        const v = { pao_id: f.pao_id.value, title: f.title.value.trim(), start_date: f.start_date.value, end_date: end, city: f.city.value.trim() || null,
          country: f.country.value.trim() || null, url: f.url.value.trim() || null, status: f.status.value, notes: f.notes.value.trim() || null, updated_at: new Date().toISOString() };
        // saving is a person checking it: it becomes a normal event, and any dates the weekly search suggested are dealt with
        if (editing) await write("update", { ...v, source: "manual", ...(editing.suggest_start ? { suggest_start: null, suggest_end: null, suggest_url: null } : {}) }, editing.id);
        else await write("insert", { ...v, source: "manual", created_by: me() });
        S.month = { y: Number(v.start_date.slice(0, 4)), m: Number(v.start_date.slice(5, 7)) - 1 };   // show where it landed
        dlg.close(); refresh(editing ? "Event saved" : "Event added");
      } catch (err) {
        msg.textContent = /duplicate|unique/i.test(err.message) ? "This organisation already has an event with that name starting that day." : "";
        if (!msg.textContent) fail(err);
      }
    });
    $("#ev-detail-dialog").addEventListener("click", (e) => {
      const b = e.target.closest("button"); if (!b) return;
      const dlg = $("#ev-detail-dialog");
      if (b.matches("[data-close]")) return dlg.close();
      if (b.dataset.ev) return detail(b.dataset.ev);
      if (b.dataset.edit) { dlg.close(); return formDialog({ id: b.dataset.edit }); }
      if (b.dataset.addOn) { dlg.close(); return formDialog({ day: b.dataset.addOn }); }
      const act = b.dataset.looksRight ? "ok" : b.dataset.useDates ? "use" : b.dataset.ignoreDates ? "ignore" : "";
      if (act) {
        const ev = eventOf(b.dataset.looksRight || b.dataset.useDates || b.dataset.ignoreDates), now = new Date().toISOString();
        const clear = { suggest_start: null, suggest_end: null, suggest_url: null };
        const patch = act === "ok" ? { source: "manual", updated_at: now }
          : act === "use" ? { start_date: ev.suggest_start, end_date: ev.suggest_end || null, status: "confirmed", source: "manual", updated_at: now, ...clear }
          : { suggest_ignored: `${ev.suggest_start}/${ev.suggest_end || ""}`, ...clear };
        write("update", patch, ev.id).then(() => { dlg.close(); refresh(act === "ok" ? "Marked as checked" : act === "use" ? "Dates updated" : "Suggestion ignored"); }).catch(fail);
      }
    });
  }

  // ---------- page wiring ----------
  const OTHER_VIEWS = [".filters", ".layout", "#brief-view", "#admin-view", "#status-view", "#ask-view", "#standards-view"];
  async function open() {
    for (const sel of OTHER_VIEWS) document.querySelector(sel).hidden = true;
    $("#events-view").hidden = false;
    window.scrollTo(0, 0);
    if (!S.loaded) $("#ev-list").innerHTML = `<p class="summary">Loading…</p>`;
    await refresh();
  }
  function close() {
    $("#events-view").hidden = true;
    for (const sel of [".filters", ".layout"]) document.querySelector(sel).hidden = false;
  }

  function wire() {
    $("#events-btn").addEventListener("click", open);
    $("#events-back").addEventListener("click", close);
    $("#ev-add").addEventListener("click", () => formDialog());
    $("#ev-filters").addEventListener("click", (e) => {
      const g = e.target.closest("[data-group]"), vw = e.target.closest("[data-ev-view]");
      if (g) S.group = S.group === g.dataset.group ? "" : g.dataset.group;
      else if (vw) S.view = vw.dataset.evView;
      else return;
      render();
    });
    $("#ev-pao").addEventListener("change", (e) => { S.pao = e.target.value; render(); });
    $("#ev-past").addEventListener("change", (e) => { S.past = e.target.checked; render(); });
    $("#ev-q").addEventListener("input", (e) => {
      S.q = e.target.value;
      paint();   // keep the focus in the box
    });
    const step = (n) => { const d = new Date(S.month.y, S.month.m + n, 1); S.month = { y: d.getFullYear(), m: d.getMonth() }; render(); };
    $("#ev-prev").addEventListener("click", () => step(-1));
    $("#ev-next").addEventListener("click", () => step(1));
    $("#ev-today").addEventListener("click", () => { const d = new Date(); S.month = { y: d.getFullYear(), m: d.getMonth() }; render(); });
    $("#events-view").addEventListener("click", (e) => {
      const b = e.target.closest("button"); if (!b) return;
      if (b.dataset.ev) return detail(b.dataset.ev);
      if (b.dataset.day) return dayList(b.dataset.day);
      if (b.dataset.addFor) return formDialog({ pao: b.dataset.addFor });
      if (b.dataset.foldAll) {
        S.openPaos = new Set(b.dataset.foldAll === "open" ? paos().map((p) => p.id) : []);
        return renderByOrg();
      }
    });
    // remember what was opened or folded by hand ('toggle' doesn't bubble, so listen while it travels down)
    $("#ev-orgs").addEventListener("toggle", (e) => {
      const d = e.target;
      if (d.matches?.("details.std-pao")) d.open ? S.openPaos.add(d.dataset.pao) : S.openPaos.delete(d.dataset.pao);
    }, true);
    wireDialogs();
  }
  wire();
  window.PAOEvents = { open, load: () => S, render };
})();
