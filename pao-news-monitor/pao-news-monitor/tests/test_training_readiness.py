"""Training-day safety (several people using the live site at once): edit conflicts and history, role defaults,
private Ask AI threads, locked buttons while a question runs, and the new schedule. Static checks on the shipped files;
the database behaviour itself was replayed on a scratch Postgres when update-30/31 were written."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
SQL = ROOT / "supabase"
APP = (WEB / "app.js").read_text(encoding="utf-8")
ASK = (WEB / "ask-ai.js").read_text(encoding="utf-8")
U30 = (SQL / "update-30.sql").read_text(encoding="utf-8")
U31 = (SQL / "update-31.sql").read_text(encoding="utf-8")


def test_update_30_is_safe_to_run_twice():
    low = U30.lower()
    assert "create table if not exists public.item_history" in low
    assert "add column if not exists row_version" in low
    assert "create or replace function public.items_track" in low
    assert low.count("on conflict do nothing") >= 1               # role defaults never overwrite an admin's choices
    assert "drop policy if exists" in low                         # the thread policy is replaced, not duplicated


def test_roles_default_to_team_admin_viewer_and_viewer_cannot_change_things():
    for line in ("('team','remove_items')", "('team','ask_ai')", "('viewer','ask_ai')"):
        assert line in U30.replace(" ", "")
    for forbidden in ("('team','approve_briefs')", "('team','send_briefs')", "('team','manage_members')", "('team','manage_mailing_list')",
                      "('viewer','tag_items')", "('viewer','add_items')", "('viewer','remove_items')", "('viewer','edit_briefs')"):
        assert forbidden not in U30.replace(" ", "")


def test_threads_are_private_to_their_owner_and_admins():
    assert "owner or admin reads threads" in U30
    flat = " ".join(U30.split())
    assert "lower(started_by) = lower(auth.jwt() ->> 'email')" in flat and "public.is_admin()" in flat


def test_edits_are_checked_against_the_version_and_traced():
    assert '.eq("row_version", version)' in APP and "conflict: true" in APP
    assert "data-conflict" in APP and "toggleHistory" in APP and "pollChanges" in APP
    assert "new.reviewed_by := who" in U30 and "new.row_version := old.row_version + 1" in U30   # the name comes from the login, not the browser
    assert "ai_relevance" in U30 and "old.relevance is not null" in U30                          # a re-run of the AI never overwrites a person's rating


def test_ask_ai_buttons_lock_while_a_question_runs():
    assert '$("#ai-new").disabled = !messages.length || sending' in ASK
    assert '$("#ai-pao-btn").disabled = sending' in ASK
    assert 'toggleAttribute("inert", sending || !empty)' in ASK     # the example chips
    assert "if (sending || !q) return;" in ASK                      # Enter / double click cannot send twice
    assert '$("#ai-ask").disabled = sending ||' in ASK


def test_schedule_runs_from_supabase_at_the_agreed_times():
    assert "'0 21 * * *'" in U31 and "'0 4 * * *'" in U31          # 05:00 and 12:00 Malaysia time (UTC+8)
    brief = (ROOT.parent.parent / ".github" / "workflows" / "brief.yml").read_text(encoding="utf-8")
    assert "schedule:" not in brief and "workflow_dispatch" in brief
