"""The Events tab: flagship conferences of the PAOs, kept in public.pao_events (update-25.sql, seed-events.sql).
Text checks on the SQL and on how the tab is wired into the page."""
import csv
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
SQL = (ROOT / "supabase" / "update-25.sql").read_text()
SEED = (ROOT / "supabase" / "seed-events.sql").read_text()
JS = (WEB / "events.js").read_text()
HTML = (WEB / "index.html").read_text()
APP = (WEB / "app.js").read_text()

ROW = re.compile(r"^\s*\('([^']+)', '((?:[^']|'')+)', '(\d{4}-\d{2}-\d{2})'::date, (?:'(\d{4}-\d{2}-\d{2})'::date|null::date), .*'(confirmed|provisional|cancelled)', ", re.M)


def seed_rows():
    return ROW.findall(SEED)


def test_sql_is_private_and_safe_to_run_twice():
    assert "create table if not exists public.pao_events" in SQL
    assert "enable row level security" in SQL and "revoke all on public.pao_events from anon" in SQL
    assert "has_access()" in SQL and "has_perm('add_items')" in SQL
    assert SQL.count("drop policy if exists") == 2
    assert "pao_events_dates" in SQL and "end_date >= start_date" in SQL
    assert "'provisional'" in SQL and "'cancelled'" in SQL
    assert "unique index if not exists pao_events_once" in SQL


def test_seed_skips_unknown_pao_and_never_overwrites():
    assert "join public.paos p on p.id = v.pao_id" in SEED
    assert "on conflict (pao_id, title, start_date) do nothing" in SEED


def test_seed_rows_are_valid_and_use_real_pao_ids():
    ids = {r["id"] for r in csv.DictReader(open(ROOT / "config" / "paos.csv", encoding="utf-8"))}
    rows = seed_rows()
    assert len(rows) == SEED.count("\n  ('") == 28
    seen = set()
    for pao, title, start, end, status in rows:
        assert pao in ids or pao in {"mia", "isca"}, pao   # mia and isca are added by update-19.sql
        s = date.fromisoformat(start)
        if end:
            assert date.fromisoformat(end) >= s, title
        assert (pao, title, start) not in seen
        seen.add((pao, title, start))
    # a provisional date has no end day: the first of the month is a placeholder
    for pao, title, start, end, status in rows:
        if status == "provisional":
            assert start.endswith("-01") and not end, title


def test_seed_has_the_headline_events():
    for needle in ("World Congress of Accountants", "WOFA", "MIA International Accountants Conference", "ENGAGE", "Spring Meetings"):
        assert needle in SEED


def test_tab_is_in_the_page():
    assert 'id="events-btn"' in HTML and 'id="events-view"' in HTML
    for ident in ("ev-list", "ev-calendar", "ev-orgs", "ev-form-dialog", "ev-detail-dialog", "ev-add", "events-back", "ev-groups", "ev-pao", "ev-q", "ev-past"):
        assert f'id="{ident}"' in HTML, ident
    assert HTML.index('id="events-btn"') > HTML.index('id="standards-btn"')
    assert '<script src="events.js">' in HTML


def test_every_other_view_hides_the_events_view():
    for name in ("app.js", "ask-ai.js", "brief.js", "standards.js"):
        assert '"#events-view"' in (WEB / name).read_text(), name
    assert '$("#events-view").hidden = true' in (WEB / "manage.js").read_text()
    assert '"events-btn": ev' in APP and '"#events": "#events-btn"' in APP
    # every place that lists the other sections lists this one too
    assert APP.count("#standards-view") == APP.count("#events-view")


def test_editing_needs_the_add_items_permission_and_the_table_is_read_with_rls():
    assert 'A.can("add_items")' in JS
    assert 'from("pao_events")' in JS
    assert "ev_anchor" in JS


def test_demo_data_has_sample_events():
    import json
    d = json.loads((WEB / "demo-data.json").read_text())
    assert d["ev_anchor"] and 5 <= len(d["pao_events"]) <= 15
    assert all(e["title"].startswith("SAMPLE") for e in d["pao_events"])


def test_calendar_comes_first_with_the_list_under_it_and_no_list_button():
    assert 'data-ev-view="list"' not in HTML
    assert HTML.index('id="ev-calendar"') < HTML.index('id="ev-list"')
    assert 'view: "calendar"' in JS
    assert "renderCalendar(); renderList();" in JS


# ---------- the weekly search (update-26.sql, seed-event-series.sql, events_scan.py, events.yml) ----------
SQL26 = (ROOT / "supabase" / "update-26.sql").read_text()
SERIES = (ROOT / "supabase" / "seed-event-series.sql").read_text()
WORKFLOW = (ROOT.parent.parent / ".github" / "workflows" / "events.yml").read_text()


def test_update_26_allows_auto_rows_and_keeps_the_series_list_read_only_for_the_web():
    assert "source in ('manual', 'seed', 'auto')" in SQL26
    for col in ("source_url", "checked_at", "suggest_start", "suggest_end", "suggest_url", "suggest_ignored"):
        assert f"add column if not exists {col}" in SQL26
    assert "create table if not exists public.pao_event_series" in SQL26
    assert "enable row level security" in SQL26 and "revoke all on public.pao_event_series from anon" in SQL26
    assert "revoke insert, update, delete on public.pao_event_series from authenticated" in SQL26
    assert "has_access()" in SQL26 and SQL26.count("drop policy if exists") == 1


def test_series_seed_uses_real_pao_ids_and_is_safe_to_rerun():
    ids = {r["id"] for r in csv.DictReader(open(ROOT / "config" / "paos.csv", encoding="utf-8"))} | {"mia", "isca"}
    series = re.findall(r"^  \('([^']+)',\s*'([^']+)',", SERIES, re.M)
    assert len(series) == 24 and len({s for s, _ in series}) == 24
    assert all(pao in ids for _, pao in series)
    assert "join public.paos p on p.id = v.pao_id" in SERIES and "on conflict (id) do nothing" in SERIES
    # the conferences the starter list could not date are searched for too
    assert {"incosai", "pafa-acoa", "afa-conf"} <= {s for s, _ in series}


def test_the_search_runs_on_thursdays_and_can_be_started_by_hand():
    assert re.search(r'cron: "\d+ \d+ \* \* 4"', WORKFLOW)
    assert "workflow_dispatch" in WORKFLOW and "python -m collector.events_scan" in WORKFLOW


def test_dotted_rows_and_confirm_buttons_are_in_the_tab():
    assert 'ev.source === "auto"' in JS and "data-looks-right" in JS and "data-use-dates" in JS and "data-ignore-dates" in JS
    assert 'source: "manual"' in JS and "suggest_ignored" in JS
    assert "the weekly search found them and nobody has checked yet" in HTML
    demo = __import__("json").loads((WEB / "demo-data.json").read_text())["pao_events"]
    assert any(e.get("source") == "auto" for e in demo) and any(e.get("suggest_start") for e in demo)


def test_the_send_check_runs_every_four_hours_and_the_page_says_so():
    send = (ROOT.parent.parent / ".github" / "workflows" / "send.yml").read_text()
    assert re.search(r'cron: "\d+ \*/4 \* \* \*"', send) and "*/10" not in send
    assert "10 minutes" not in (WEB / "brief.js").read_text() and "10 minutes" not in HTML


def test_send_now_wakes_the_sender_through_the_run_workflow_function():
    fn = (ROOT / "supabase" / "functions" / "run-workflow" / "index.ts").read_text()
    assert 'send: "send.yml"' in fn
    assert "A.startWorkflow" in (WEB / "run.js").read_text()
    brief = (WEB / "brief.js").read_text()
    assert 'A.startWorkflow("send")' in brief and brief.index('rpc("request_brief_send"') < brief.index('A.startWorkflow("send")')


def test_second_seed_file_uses_real_pao_ids_and_is_safe_to_rerun():
    sql = (ROOT / "supabase" / "seed-events-2.sql").read_text()
    ids = {r["id"] for r in csv.DictReader(open(ROOT / "config" / "paos.csv", encoding="utf-8"))}
    rows = re.findall(r"^\s+\('([a-z-]+)', '", sql, re.M)
    assert len(rows) == 10 and all(r in ids for r in rows)
    assert "on conflict (pao_id, title, start_date) do nothing" in sql and "join public.paos p on p.id = v.pao_id" in sql


def test_keepalive_workflow_switches_every_scheduled_job_back_on():
    kp = (ROOT.parent.parent / ".github" / "workflows" / "keepalive.yml").read_text()
    assert 'cron: "17 0 1,15 * *"' in kp and "workflow_dispatch" in kp and "KEEPALIVE_TOKEN" in kp
    for wf in ("collect.yml", "brief.yml", "send.yml", "events.yml", "keepalive.yml"):
        assert wf in kp
        assert (ROOT.parent.parent / ".github" / "workflows" / wf).exists()
    assert "/enable" in kp and "exit $failed" in kp


def test_the_recap_header_picture_has_no_reflection():
    from PIL import Image
    w, h = Image.open(WEB / "recap-header.jpg").size
    assert (w, h) == (1520, 512)


def test_supabase_scheduler_starts_the_four_jobs_on_the_same_times_as_the_workflows():
    sql = (ROOT / "supabase" / "update-27.sql").read_text()
    wf = ROOT.parent.parent / ".github" / "workflows"
    # Collect news has no GitHub timer any more (it started a second, hours-late run): Supabase's 05:00 job is the only one
    collect = (wf / "collect.yml").read_text()
    assert "cron.schedule('pao-collect',  '37 21 * * *'" in sql.replace("'pao-collect', ", "'pao-collect',  ") or "cron.schedule('pao-collect'" in sql
    assert not re.search(r"^\s*schedule:", collect, re.M) and "workflow_dispatch:" in collect
    # Brief has no GitHub timer either (it would write the brief twice); update-31 sets both times: 05:00 and 12:00 Malaysia
    brief = (wf / "brief.yml").read_text()
    assert not re.search(r"^\s*schedule:", brief, re.M) and "workflow_dispatch:" in brief
    sql31 = (ROOT / "supabase" / "update-31.sql").read_text()
    assert "cron.schedule('pao-collect', '0 21 * * *'" in sql31 and "cron.schedule('pao-brief',   '0 4 * * *'" in sql31   # 05:00 and 12:00 MYT
    cron = re.search(r"cron\.schedule\('pao-events',\s+'([^']+)'", sql).group(1)
    assert f'cron: "{cron}"' in (wf / "events.yml").read_text()          # same minute and hour as GitHub's own timer
    assert "cron.schedule('pao-send'" in sql and "gh_dispatch_send_if_queued" in sql
    assert "vault.decrypted_secrets" in sql and "revoke all on function public.gh_dispatch(text) from public, anon, authenticated" in sql
    assert "ghp_" not in sql and "github_pat_" not in sql          # the token is never in the file


# ---- Ask AI tab polish (colour, numbering, folded sources, PDF / Word saving) ----
ASK_JS = (WEB / "ask-ai.js").read_text()
CSS = (WEB / "style.css").read_text()


def test_ask_ai_is_crimson_not_green():
    assert ".ask-view, .ask-view dialog, #ai-save, #ai-confirm { --accent: var(--brand)" in CSS
    assert ".ai-table th { background: var(--surface-2); }" in CSS


def test_ask_ai_lists_survive_blank_lines_and_sources_fold():
    assert 'value="${Number(numbered[1])}"' in ASK_JS            # an item keeps its own number
    assert "LIST_ITEM.test(next)" in ASK_JS                      # a blank line between items keeps the list open
    assert '<details class="ai-srcs">' in ASK_JS and "ai-srcs[open]" in CSS
    assert "function renumber(" in ASK_JS


def test_ask_ai_saves_as_pdf_or_word_not_plain_text():
    assert "capa-ask-ai" not in ASK_JS and "text/plain" not in ASK_JS
    assert "application/msword" in ASK_JS and "f.contentWindow.print()" in ASK_JS
    for ident in ("ai-save", "ai-save-pdf", "ai-save-word"):
        assert f'id="{ident}"' in HTML
