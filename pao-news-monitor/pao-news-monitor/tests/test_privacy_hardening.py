"""Privacy and security basics: no addresses in public logs, an opt-out in every recap, headers, privacy page, permissions."""
import re
from pathlib import Path

from collector import send_brief

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent.parent


def test_addresses_are_removed_from_printed_errors():
    msg = "SMTPRecipientsRefused: {'jane.doe+x@member-body.org': (550, b'No such user'), 'bob@cpa.org': (550, b'x')}"
    out = send_brief.redact(msg)
    assert "@" not in out and out.count("<email>") == 2 and "550" in out


def test_every_recap_has_an_opt_out_and_a_list_unsubscribe_header():
    brief = {"id": 1, "content": "# Weekly brief\n\nSomething happened.", "send_requested_by": "admin@capa-apac.org",
             "period_start": "2026-11-27T00:00:00Z", "period_end": "2026-12-04T00:00:00Z"}
    (msg, bcc), = send_brief.build_messages(brief, ["a@x.org", "b@y.org"], "bot@gmail.com")
    assert msg["List-Unsubscribe"] == "<mailto:admin@capa-apac.org?subject=unsubscribe>"
    assert "unsubscribe" in msg.get_body(("plain",)).get_content().lower()
    assert "a@x.org" not in str(msg["To"]) and "a@x.org" not in str(msg["Cc"])          # recipients stay in BCC only
    assert "unsubscribe" in send_brief.RECAP_FOOTER and "unsubscribe" in send_brief.FOOTER


def test_website_sends_safe_headers():
    h = (ROOT / "web" / "_headers").read_text()
    for needle in ("X-Content-Type-Options: nosniff", "Referrer-Policy:", "frame-ancestors 'none'", "object-src 'none'"):
        assert needle in h
    rules = "\n".join(l for l in h.splitlines() if not l.lstrip().startswith("#"))
    assert "script-src" not in rules        # a script policy must be tested on the live site before it is added


def test_privacy_page_exists_and_is_linked_from_the_app():
    page = (ROOT / "web" / "privacy.html").read_text()
    for needle in ("Supabase", "Cloudflare", "GitHub", "unsubscribe", "30 days", "12 months", "5 years"):
        assert needle in page
    assert page.count("privacy.html") == 0
    html = (ROOT / "web" / "index.html").read_text()
    assert html.count('href="privacy.html"') == 3    # sign-in card, agreement screen, account menu


def test_licence_file_and_workflow_permissions():
    assert (REPO / "LICENSE").read_text().startswith("Copyright (c) 2026 CAPA")
    for wf in ("collect.yml", "brief.yml", "send.yml"):
        text = (REPO / ".github" / "workflows" / wf).read_text()
        assert re.search(r"^permissions:\s*\n\s+contents: read", text, re.M), wf


def test_no_real_looking_secrets_are_committed():
    pat = re.compile(r"(AIza[0-9A-Za-z_-]{30,}|gsk_[A-Za-z0-9]{20,}|nvapi-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})")
    for f in list(ROOT.rglob("*.py")) + list(ROOT.rglob("*.js")) + list(ROOT.rglob("*.ts")) + list(ROOT.rglob("*.yml")) + list(REPO.glob(".github/**/*.yml")):
        if "node_modules" in f.parts:
            continue
        assert not pat.search(f.read_text(errors="ignore")), f
