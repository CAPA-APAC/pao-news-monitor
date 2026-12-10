"""People must agree to the terms of use and the privacy page after signing in, before anything loads.
The agreement is stored per person and version (update-24.sql); changing TERMS_VERSION asks everyone again."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
APP = (WEB / "app.js").read_text()
HTML = (WEB / "index.html").read_text()
TERMS = (WEB / "terms.html").read_text()
PRIVACY = (WEB / "privacy.html").read_text()
SQL = (ROOT / "supabase" / "update-24.sql").read_text()


def version():
    return re.search(r'const TERMS_VERSION = "([^"]+)"', APP).group(1)


def test_terms_page_carries_the_version_people_agree_to():
    assert f"Version {version()}" in TERMS
    for needle in ("Who may use it", "Ask AI", "privacy notice", "asked to agree again", "not legal advice"):
        assert needle in TERMS


def test_gate_is_shown_before_the_app_loads():
    start = APP[APP.index("async function start()"):APP.index("async function launch()")]
    assert "termsOk()" in start and "showTerms()" in start and "launch()" not in start.split("showTerms()")[0]
    launch = APP[APP.index("async function launch()"):]
    assert "await reload();" in launch and launch.index("await reload();") > launch.index("loadRole")
    assert "reload()" not in APP[APP.index("function showTerms()"):APP.index("async function start()")]


def test_gate_has_a_required_box_and_a_way_out():
    gate = HTML[HTML.index('id="terms"'):HTML.index('<dialog id="pw-dialog">')]
    assert 'id="terms-agree"' in gate and 'id="terms-go"' in gate and "disabled" in gate
    assert 'href="terms.html"' in gate and 'href="privacy.html"' in gate
    assert 'id="terms-out"' in gate                           # "I don't agree - sign out"
    assert HTML.count('href="terms.html"') == 3               # sign-in card, agreement screen, account menu
    # the box has to be ticked: the button only works once it is
    assert 'terms-agree").addEventListener("change"' in APP and "disabled = !e.target.checked" in APP
    assert 'if (!$("#terms-agree").checked)' in APP


def test_agreement_is_remembered_in_the_database_with_a_fallback():
    assert 'db.rpc("my_terms_version")' in APP and 'db.rpc("accept_terms", { v: TERMS_VERSION })' in APP
    assert "localTerms(TERMS_VERSION)" in APP                 # before update-24.sql is run, and in the demo


def test_sql_is_private_and_safe_to_run_twice():
    assert "create table if not exists public.terms_acceptances" in SQL
    assert "enable row level security" in SQL and "revoke all on public.terms_acceptances from anon, authenticated" in SQL
    assert "on delete cascade" in SQL                         # leaves with the account
    for fn in ("my_terms_version()", "accept_terms(text)"):
        assert f"revoke all on function public.{fn} from anon, public" in SQL
        assert f"grant execute on function public.{fn} to authenticated" in SQL
    assert SQL.count("security definer set search_path = public") == 2
    assert "auth.uid()" in SQL and "drop " not in SQL.lower() and "delete from" not in SQL.lower()


def test_privacy_wording_is_true():
    """The tool does store personal data (staff emails, the mailing list, what staff do), so the page must not say otherwise."""
    assert "never sold" in PRIVACY and "analytics or tracking cookies" in PRIVACY
    low = (PRIVACY + HTML).lower()
    for claim in ("0 user data", "no user data", "collect no data", "collects no data", "no personal data", "zero data"):
        assert claim not in low
    assert "terms of use" in PRIVACY and 'href="terms.html"' in PRIVACY
