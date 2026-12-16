"""IFRS news alerts and other emails in the News tab: the preview shows words, not long tracking links, so one
unbreakable link can no longer push the article wider than the panel. Python (what is stored from now on) and
web/email-text.js (what is shown for items already stored) must agree."""
import json
import shutil
import subprocess
from email.message import EmailMessage
from pathlib import Path

import pytest

from collector import email_inbox

WEB = Path(__file__).resolve().parent.parent / "web"
LINK = "https://c2vMK04.eu1.hubspotlinks.com/Ctc/l0+113/c2vMK04/VW-QhcYB12RN412x9M5n4LIW6N1X8z6lZ3kTW4NHTfS1m6QWqW6jstCC6Ct0P8W1j0TnM31D0z4W6RyGg74dn-3VW711_dp74YBTKW4KqHC91f-btvKVxJ_sd4gtTVsW5GMfTh3KMwT-W64dqZj11CDd7W1p4L4f5DHjzwW3HcK-C49S_vgW73nYRz6DFdqfN8VC5LQgK2NsW3V_-GQ41Stw-W6JzKkH2JV"
BODY = f"""View this email in your browser ({LINK})

December 2026 IASB Update and podcast, plus November IFRIC Update addendum ({LINK})
Read the full update [{LINK}] and see <{LINK}> or www.ifrs.org/news now.
"""
WORDS = "December 2026 IASB Update and podcast, plus November IFRIC Update addendum Read the full update and see or now."


def test_stored_preview_is_the_words_only():
    got = email_inbox.preview_text(BODY)
    assert got == WORDS and "http" not in got and "hubspot" not in got


def test_preview_keeps_its_600_characters_for_real_text():
    long = " ".join([f"word{i} ({LINK})" for i in range(200)])
    got = email_inbox.preview_text(long)
    assert len(got) <= 600 and "http" not in got and got.startswith("word0 word1")


def test_a_leading_view_in_browser_line_is_dropped_but_never_eats_the_story():
    assert email_inbox.preview_text("View this email in your browser\nNew IFRIC update. Read more.").startswith("New IFRIC update")
    assert email_inbox.preview_text("Read the message from our chair. Then more text.").startswith("Read the message")   # nothing to drop


def test_email_item_stores_the_clean_preview_and_the_full_text():
    m = EmailMessage()
    m["From"], m["Subject"], m["Message-ID"] = "IFRS Foundation <news@ifrs.org>", "IFRS Update", "<x1@mail.example>"
    m["Date"] = "Tue, 15 Dec 2026 10:00:00 +0800"
    m.set_content(BODY)
    items = email_inbox.parse_message(m.as_bytes(), [])
    assert items and "http" not in items[0].snippet and "IASB Update" in items[0].snippet
    assert LINK in items[0].content          # the full email still has its links (the Projects scan follows them)


JS = WEB / "email-text.js"


def node(expr):
    out = subprocess.run(["node", "-e", f"const E = require({json.dumps(str(JS))}); console.log(JSON.stringify({expr}))"],
                         capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


@pytest.mark.skipif(not shutil.which("node"), reason="Node.js not installed")
def test_browser_cleaner_matches_the_python_one():
    assert node(f"E.preview({json.dumps(BODY)})") == email_inbox.preview_text(BODY) == WORDS
    full = node(f"E.readable({json.dumps(BODY)})")
    assert "[link]" in full and "http" not in full and "\n" in full and "hubspot" not in full


@pytest.mark.skipif(not shutil.which("node"), reason="Node.js not installed")
def test_sender_shows_the_name_not_the_address():
    names = node('[E.sender("IFRS Foundation <news@ifrs.org>"), E.sender("<a@b.org>"), E.sender("plain@x.org"), E.sender(\'"CAPA, Events" <e@x.org>\'), E.sender("")]')
    assert names == ["IFRS Foundation", "a@b.org", "plain@x.org", "CAPA, Events", ""]


def test_news_tab_uses_the_cleaners_and_long_text_wraps():
    app = (WEB / "app.js").read_text(encoding="utf-8")
    css = (WEB / "style.css").read_text(encoding="utf-8")
    assert '<script src="email-text.js"></script>' in (WEB / "index.html").read_text(encoding="utf-8")
    assert "EMAIL_TEXT.preview(it.snippet)" in app and "EMAIL_TEXT.sender(it.source_name)" in app and "EMAIL_TEXT.readable(full)" in app
    assert "grid-template-columns: minmax(0, 1fr)" in css.split(".art-body {", 1)[1].split("}", 1)[0]
    assert ".art-snip { font-size: 15px; line-height: 1.6; color: var(--ink); overflow-wrap: anywhere; }" in css
