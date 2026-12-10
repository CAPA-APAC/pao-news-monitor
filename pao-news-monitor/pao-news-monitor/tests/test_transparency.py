"""The reader asks robots.txt first and goes gently. It reads like a normal browser, and a site that refuses a plain download is retried in a real browser (switch: BROWSER_AFTER_BLOCK)."""
import http.server
import threading
import time

import pytest

from collector import common, websites, pagewatch
from tests.test_collector import FakeResp, pao


ROBOTS = {"body": "", "status": 200}


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/robots.txt":
            self.send_response(ROBOTS["status"]); self.end_headers(); self.wfile.write(ROBOTS["body"].encode()); return
        self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers()
        self.wfile.write(b"<html><body><a href='/news/2026/some-long-headline-about-things'>Some long headline about things</a></body></html>")

    def log_message(self, *a):
        pass


@pytest.fixture()
def site():
    common._robots.clear()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}"
    srv.shutdown()
    common._robots.clear()


def test_the_reader_looks_like_a_normal_browser_and_gives_nothing_away():
    assert common.USER_AGENT.startswith("Mozilla/5.0") and "Chrome/" in common.USER_AGENT
    assert "CAPA" not in common.USER_AGENT and "capa-apac" not in common.USER_AGENT
    assert "From" not in common.BROWSER_HEADERS
    src = open(common.__file__.replace("common.py", "browser.py")).read()
    assert "AutomationControlled" in src and "extra_http_headers" not in src


def test_robots_disallow_is_respected(site):
    ROBOTS.update(status=200, body="User-agent: *\nDisallow: /private/\n")
    assert common.robots_allows(site + "/news/") and not common.robots_allows(site + "/private/x")
    with pytest.raises(common.RobotsDisallowed):
        common.fetch(site + "/private/x")


def test_robots_rules_for_everyone_apply(site):
    ROBOTS.update(status=200, body="User-agent: Googlebot\nDisallow: /\n\nUser-agent: *\nAllow: /\nDisallow: /members/\n")
    assert common.robots_allows(site + "/news/") and not common.robots_allows(site + "/members/list")


def test_robots_missing_means_allowed_and_server_error_means_stay_away(site):
    ROBOTS.update(status=404, body="")
    assert common.robots_allows(site + "/x")
    common._robots.clear()
    ROBOTS.update(status=503, body="")
    assert not common.robots_allows(site + "/x")


def test_feeds_are_read_without_asking_robots(site):
    ROBOTS.update(status=200, body="User-agent: *\nDisallow: /\n")
    assert common.fetch(site + "/feed", robots=False).status == 200


def test_a_whole_site_that_disallows_everyone_is_skipped_with_a_clear_message(site):
    ROBOTS.update(status=200, body="User-agent: *\nDisallow: /\n")
    res = websites.collect(pao(website=site))
    assert not res.ok and not res.needs_browser and "robots.txt" in res.message and "respected" in res.message


def test_a_refused_download_is_retried_in_a_real_browser_by_default(monkeypatch):
    refused = lambda url, **kw: common.FetchResult(FakeResp(url, "denied", 403))
    monkeypatch.setattr(websites, "fetch", refused)
    assert common.BROWSER_AFTER_BLOCK is True                     # on unless BROWSER_AFTER_BLOCK=0
    res = websites.collect(pao())
    assert not res.ok and res.needs_browser and res.message == "Blocks crawlers (error 403)"
    monkeypatch.setattr(websites, "BROWSER_AFTER_BLOCK", False)   # the off switch
    assert not websites.collect(pao()).needs_browser


def test_pause_between_requests_to_the_same_site(monkeypatch):
    common._gate.clear()
    monkeypatch.setattr(common, "robots_delay", lambda url: 0.0)
    monkeypatch.setattr(common, "MIN_GAP", 0.3)
    t = time.monotonic()
    common.wait_turn("https://example.org/a")
    common.wait_turn("https://example.org/b")
    assert time.monotonic() - t >= 0.29
    t = time.monotonic()
    common.wait_turn("https://another.example/a")            # a different site is not held up
    assert time.monotonic() - t < 0.2
    common._gate.clear()
