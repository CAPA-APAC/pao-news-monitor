"""The privacy notice names who is responsible, tells the truth about retention and AI, and has a Malay twin;
Submit feedback is wired up and private; the recap footer carries the privacy link."""
import re
from pathlib import Path

from collector import send_brief

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
EN = (WEB / "privacy.html").read_text()
MS = (WEB / "privacy-ms.html").read_text()
TERMS = (WEB / "terms.html").read_text()
HTML = (WEB / "index.html").read_text()
SQL = (ROOT / "supabase" / "update-28.sql").read_text()
README = (ROOT / "README.md").read_text()
FB_JS = (WEB / "feedback.js").read_text()


def test_notice_names_the_organisation_and_the_contact():
    for page in (EN, MS):
        for needle in ("The Confederation of Asian and Pacific Accountants", "Hong Kong", "Kuala Lumpur",
                       "mailto:events@capa-apac.org", "capa-apac.org/privacy-statement", "robots.txt"):
            assert needle in page, needle
    assert 'href="privacy-ms.html"' in EN and 'href="privacy.html"' in MS
    assert '<html lang="ms">' in MS
    assert EN.count("privacy.html") == 0 or "privacy.html" not in EN.replace("privacy-ms.html", "")    # no link to itself


def test_notice_lists_every_ai_provider_and_what_is_sent():
    for page in (EN, MS):
        for name in ("Google Gemini", "Groq", "Cloudflare Workers AI", "OpenRouter"):
            assert name in page, name
    for needle in ("newsletters", "PDF", "leadership", "background notes", "Ask AI"):
        assert needle in EN, needle
    assert "Anthropic" not in EN        # add it the day Claude is wired in (see README)


def test_retention_in_the_notice_matches_the_database_rules():
    # one interval per row, same numbers in the SQL, the notice (both languages) and the README
    want = {"removed items": ("30 days", "30 days"), "none": ("6 months", "6 months"), "low": ("12 months", "12 months"),
            "medium": ("24 months", "24 months"), "high": ("60 months", "5 years")}
    for key, (sql_interval, shown) in want.items():
        assert f"interval '{sql_interval}'" in SQL, key
    for interval in ("60 months", "12 months", "24 months"):
        assert f"interval '{interval}'" in SQL
    for page in (EN, README):
        for shown in ("30 days", "6 months", "12 months", "24 months", "5 years"):
            assert shown in page, shown
    for shown in ("30 hari", "6 bulan", "12 bulan", "24 bulan", "5 tahun"):
        assert shown in MS, shown
    assert "briefs where created_at < now() - interval '60 months'" in SQL      # briefs go first, then the items they cited


def test_terms_name_the_organisation_and_governing_law():
    assert "Confederation of Asian and Pacific Accountants" in TERMS and "laws of Hong Kong" in TERMS
    assert "events@capa-apac.org" in TERMS


def test_feedback_sql_is_private_checked_and_safe_to_run_twice():
    assert "create table if not exists public.feedback" in SQL
    assert "enable row level security" in SQL and "revoke all on public.feedback from anon, authenticated" in SQL
    for fn in ("submit_feedback(text, text)", "list_feedback()", "set_feedback_status(bigint, text)"):
        assert f"revoke all on function public.{fn} from anon, public" in SQL
        assert f"grant execute on function public.{fn} to authenticated" in SQL
    assert SQL.count("security definer set search_path = public") >= 4          # three feedback functions + the purge
    assert "auth.uid() is null" in SQL and "interval '1 day') >= 10" in SQL     # sign-in required, ten a day at most
    # reading and closing messages is for admins only
    assert SQL.count("public.is_admin()") == 2
    assert "grant execute on function public.purge_old_items() to service_role" in SQL
    assert "drop table if exists public" not in SQL.lower()


def test_feedback_is_wired_into_the_page():
    assert 'id="feedback-btn"' in HTML and ">Submit feedback<" in HTML
    assert 'id="fb-dialog"' in HTML and 'id="panel-feedback"' in HTML and '<script src="feedback.js"></script>' in HTML
    for kind in ("feedback", "problem", "privacy", "pao"):
        assert f'<option value="{kind}">' in HTML
    for rpc in ("submit_feedback", "list_feedback", "set_feedback_status"):
        assert f'rpc("{rpc}"' in FB_JS
    assert "esc(r.message)" in FB_JS and "innerHTML" in FB_JS and "${r.message}" not in FB_JS      # messages are escaped
    assert "isAdmin()" in FB_JS


def test_recap_footer_points_to_the_privacy_notice_and_contact():
    assert "events@capa-apac.org" in send_brief.OPT_OUT and "unsubscribe" in send_brief.OPT_OUT
    assert "events@capa-apac.org" in send_brief.FOOTER and "events@capa-apac.org" in send_brief.RECAP_FOOTER


def test_footer_link_is_clickable_and_escaped_when_the_site_address_is_known(monkeypatch):
    monkeypatch.setattr(send_brief, "PRIVACY_URL", "https://tracker.example.org/privacy.html")
    text = "See https://tracker.example.org/privacy.html for details & more <b>"
    out = send_brief.footer_html(text)
    assert '<a href="https://tracker.example.org/privacy.html"' in out and "&amp;" in out and "<b>" not in out


def test_notice_gives_the_opt_out_and_says_nothing_untrue_about_the_reader():
    assert "within 7 days" in EN and "dalam tempoh 7 hari" in MS
    for page in (EN, MS):
        low = page.lower()
        assert "about-reader" not in low and "capa-pao-news-monitor" not in low
        assert "pretend" not in low and "names itself" not in low and "says who it is" not in low
    assert not (WEB / "about-reader.html").exists()
