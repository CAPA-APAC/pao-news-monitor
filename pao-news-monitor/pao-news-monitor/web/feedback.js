/* Submit feedback (everyone signed in) and the Feedback panel in the Admin tab (admins).
 * The database does the real checks (update-28.sql); hiding things here is only for tidiness.
 */
(() => {
  "use strict";
  const A = window.PAOApp;
  if (!A) return;
  const $ = (s, el = document) => el.querySelector(s);
  const esc = A.esc;
  const KINDS = { feedback: "Feedback", problem: "Problem", privacy: "Privacy request", pao: "Member objection" };
  const isAdmin = () => A.state.role === "admin";
  const friendly = (e) => {
    const m = e?.message || String(e);
    if (/function .* does not exist|schema cache|relation .* does not exist/i.test(m))
      return "The database needs updating: paste supabase/update-28.sql into Supabase > SQL Editor and Run.";
    return m;
  };

  // ---- the form ----
  $("#feedback-btn").addEventListener("click", () => {
    $("#fb-form").reset();
    $("#fb-msg").textContent = "";
    $("#fb-send").disabled = false;
    $("#fb-dialog").showModal();
  });
  $("#fb-form").addEventListener("submit", async (e) => {
    if (e.submitter?.value !== "send") return;          // Cancel closes the dialog as usual
    e.preventDefault();
    const f = e.target, kind = f.elements.kind.value, message = f.elements.message.value.trim();
    if (message.length < 3) { $("#fb-msg").textContent = "Write a few words first."; return; }
    $("#fb-send").disabled = true;
    $("#fb-msg").textContent = "Sending…";
    try {
      if (A.DEMO) { demoRows.unshift({ id: Date.now(), created_at: new Date().toISOString(), email: A.state.user?.email || "demo@example.org", kind, message, status: "new" }); }
      else {
        const { error } = await A.db.rpc("submit_feedback", { k: kind, m: message });
        if (error) throw error;
      }
      $("#fb-dialog").close();
      A.toast("Thank you - your message has been sent to the admins.");
    } catch (err) {
      $("#fb-send").disabled = false;
      $("#fb-msg").textContent = "Couldn't send: " + friendly(err);
    }
  });

  // ---- the admin list ----
  let rows = [];
  const demoRows = [];
  async function load() {
    if (A.DEMO) { rows = demoRows.slice(); return; }
    const { data, error } = await A.db.rpc("list_feedback");
    if (error) throw error;
    rows = data || [];
  }
  const when = (iso) => new Date(iso).toLocaleString("en-GB", { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" });
  // did the copy to events@ go out? (supabase/update-29.sql; older databases have no such column)
  function mailLine(r) {
    if (!("emailed_at" in r)) return "";
    const t = r.emailed_at ? `Emailed to events@ ${esc(when(r.emailed_at))}` : r.email_error ? "Email failed - retrying" : "Email pending";
    return `<br><span class="muted small" ${r.email_error && !r.emailed_at ? `title="${esc(r.email_error)}"` : ""}>${t}</span>`;
  }
  async function show() {
    const panel = $("#panel-feedback");
    panel.hidden = !isAdmin();
    if (!isAdmin()) return;
    $("#fb-table").innerHTML = "<tbody><tr><td>Loading…</td></tr></tbody>";
    try {
      await load();
      const open = rows.filter((r) => r.status === "new").length;
      $("#fb-count").textContent = rows.length ? `${open} new, ${rows.length - open} done` : "";
      $("#fb-table").innerHTML = rows.length
        ? `<thead><tr><th>Received</th><th>From</th><th>About</th><th>Message</th><th>Status</th><th><span class="sr-only">Actions</span></th></tr></thead><tbody>${rows.map((r) => `
          <tr class="${r.status === "done" ? "inactive" : ""}"><td>${esc(when(r.created_at))}</td><td>${esc(r.email || "")}</td>
          <td>${esc(KINDS[r.kind] || r.kind)}</td><td style="white-space:pre-wrap;max-width:36rem">${esc(r.message)}</td>
          <td>${r.status === "done" ? "Done" + (r.handled_by ? " by " + esc(r.handled_by) : "") : "New"}${mailLine(r)}</td>
          <td class="row-tools"><button class="link small" data-fb-toggle="${esc(String(r.id))}" type="button">${r.status === "done" ? "Reopen" : "Mark done"}</button></td></tr>`).join("")}</tbody>`
        : "<tbody><tr><td class='muted'>No messages yet.</td></tr></tbody>";
    } catch (e) { $("#fb-table").innerHTML = `<tbody><tr><td class="error-box">${esc(friendly(e))}</td></tr></tbody>`; }
  }
  $("#fb-table").addEventListener("click", async (e) => {
    const b = e.target.closest("[data-fb-toggle]");
    if (!b) return;
    const row = rows.find((r) => String(r.id) === b.dataset.fbToggle);
    if (!row) return;
    const next = row.status === "done" ? "new" : "done";
    try {
      if (A.DEMO) { row.status = next; }
      else { const { error } = await A.db.rpc("set_feedback_status", { fid: row.id, s: next }); if (error) throw error; }
      show();
    } catch (err) { A.toast("Couldn't update: " + friendly(err), true); }
  });
  $("#admin-btn").addEventListener("click", show);
})();
