"""Google News re-dates old stories ("Humayun becomes SAFA president", 2 Jan 2026, arrived dated 15 Dec 2026).
The collector now reads the date the article itself declares; unreadable pages keep Google's date."""
import base64
import json
from datetime import datetime, timedelta, timezone

from collector import article_dates as ad
from collector import news_search
from collector.common import Item, SourceResult

NOW = datetime(2026, 12, 17, 21, 0, tzinfo=timezone.utc)
GOOGLE = "2026-12-15T17:41:00+00:00"


def item(id_="a", pao="icab", published=GOOGLE, url="https://news.google.com/rss/articles/CBMickAU_yqLabc?oc=5"):
    return Item(id=id_, pao_id=pao, source="google_news", title="Humayun becomes SAFA president", url=url, published_at=published)


class Store:
    def __init__(self, known=()):
        self.known = set(known)

    def existing_ids(self, ids):
        return {i for i in ids if i in self.known}


class Net:
    """Pretends to be Google and the publisher."""
    def __init__(self, page_html, real="https://www.newagebd.net/post/1", google_ok=True):
        self.page_html, self.real, self.google_ok = page_html, real, google_ok
        self.calls = []

    def google_page(self, url):
        self.calls.append("google_page")
        return '<c-wiz><div data-n-a-sg="SIG-1_x" data-n-a-ts="1766000000"></div></c-wiz>' if self.google_ok else None

    def google_post(self, body):
        self.calls.append("google_post")
        inner = json.dumps(["garturlres", self.real, 1])
        return ")]}'\n\n" + json.dumps([["wrb.fr", "Fbv4je", inner, None, None, None, "generic"]]) + "\n\n25\n"

    def page(self, url):
        self.calls.append("page")
        return self.page_html


def run(items, net, known=(), **kw):
    res = SourceResult("icab", "google_news")
    res.items = items
    return ad.check(Store(known), [res], now=NOW, net=net, **kw)


def page(published="2026-01-02T08:00:00+06:00", modified="2026-12-15T10:00:00+06:00"):
    return (f'<html><head><meta property="article:published_time" content="{published}">'
            f'<meta property="article:modified_time" content="{modified}"></head><body>x</body></html>')


def test_an_old_story_dated_new_by_google_gets_its_real_date_and_is_saved_as_removed():
    a, b = item("a", "icab"), item("b", "safa")           # the same story for two PAOs
    net = Net(page())
    line, old = run([a, b], net)
    assert old == {"a", "b"}
    assert a.published_at.startswith("2026-01-02") and b.published_at.startswith("2026-01-02")
    assert net.calls.count("page") == 1                   # one Google link is read once
    assert "2 older than 30 days" in line and "1 checked" in line


def test_a_recent_story_with_the_same_date_is_left_alone():
    a = item(published="2026-12-16T03:00:00+00:00")
    line, old = run([a], Net(page(published="2026-12-16T10:30:00+08:00")))
    assert old == set() and a.published_at == "2026-12-16T03:00:00+00:00"
    assert "0 corrected" in line


def test_a_story_a_few_weeks_old_is_corrected_but_stays_visible():
    a = item(published="2026-12-16T03:00:00+00:00")
    line, old = run([a], Net(page(published="2026-12-01T09:00:00+00:00")))
    assert old == set() and a.published_at.startswith("2026-12-01") and "1 corrected" in line


def test_an_item_without_a_google_date_gets_the_pages_date():
    a = item(published=None)
    run([a], Net(page(published="2026-12-10T00:00:00Z")))
    assert a.published_at.startswith("2026-12-10")


def test_unreadable_pages_and_google_refusing_keep_googles_date():
    a = item()
    line, old = run([a], Net("<html>no date here</html>"))
    assert a.published_at == GOOGLE and old == set() and "1 unreadable" in line
    b = item("b")
    line, old = run([b], Net(page(), google_ok=False))
    assert b.published_at == GOOGLE and old == set()
    c = item("c")

    class Boom(Net):
        def page(self, url):
            raise OSError("down")
    line, old = run([c], Boom(page()))
    assert c.published_at == GOOGLE and old == set()


def test_known_items_are_not_checked_again_and_nothing_to_check_is_silent():
    a = item("a")
    net = Net(page())
    assert run([a], net, known={"a"}) == (None, set()) and net.calls == []
    assert ad.check(Store(), [SourceResult("icab", "website")], now=NOW, net=net) == (None, set())


def test_the_limits_stop_the_checking():
    items = [item(str(i), url=f"https://news.google.com/rss/articles/CBMickAU_yqL{i}") for i in range(5)]
    line, old = run(items, Net(page()), max_checks=2)
    assert len(old) == 2 and "3 not checked" in line
    ticks = iter(range(0, 1000, 100))
    items = [item(str(i), url=f"https://news.google.com/rss/articles/CBMickAU_yqL{i}") for i in range(3)]
    line, old = run(items, Net(page()), max_seconds=250, clock=lambda: next(ticks))
    assert len(old) == 2 and "1 not checked" in line


def test_page_date_reading_prefers_published_over_modified_and_handles_common_tags():
    p = ad.published_in
    assert p(page("2026-01-02T08:00:00+06:00", "2026-12-15T00:00:00Z"), NOW) == datetime(2026, 1, 2, 2, 0, tzinfo=timezone.utc)
    assert p('<meta content="2026-03-04" name="date">', NOW) == datetime(2026, 3, 4, tzinfo=timezone.utc)
    assert p('<script type="application/ld+json">{"@type":"NewsArticle","datePublished":"2026-02-05T10:00:00Z",'
             '"dateModified":"2026-12-01T00:00:00Z"}</script>', NOW) == datetime(2026, 2, 5, 10, tzinfo=timezone.utc)
    assert p('<time itemprop="datePublished" datetime="2026-06-07T01:02:03Z">7 June</time>', NOW) == datetime(2026, 6, 7, 1, 2, 3, tzinfo=timezone.utc)
    assert p('<time datetime="2026-06-07">related story</time>', NOW) is None         # not marked as the publish date
    assert p('<meta property="article:published_time" content="Fri, 02 Jan 2026 08:00:00 +0600">', NOW) == datetime(2026, 1, 2, 2, 0, tzinfo=timezone.utc)
    assert p('<meta property="article:published_time" content="2099-01-01T00:00:00Z">', NOW) is None   # future: nonsense
    assert p('<meta property="article:published_time" content="soon">', NOW) is None
    assert p("", NOW) is None and p(None, NOW) is None


def test_old_style_google_links_carry_the_address_inside():
    url = b"https://example.com/story"
    raw = b"\x08\x13\x22" + bytes([len(url)]) + url + b"\xd2\x01\x00"
    aid = base64.urlsafe_b64encode(raw).decode().rstrip("=")
    assert ad.embedded_url(aid) == "https://example.com/story"
    assert ad.real_url(f"https://news.google.com/rss/articles/{aid}?oc=5", Net(None)) == "https://example.com/story"
    assert ad.embedded_url("CBMickAU_yqLabc") is None                    # encrypted style
    assert ad.article_id("https://example.com/articles/xyz") is None and ad.article_id("") is None


def test_the_lookback_matches_the_news_search_window():
    assert news_search.LOOKBACK_DAYS == 30 and ad.REMOVED_BY == "Old article check"
    assert ad.SLACK == timedelta(days=2)


def test_full_run_saves_the_old_story_as_removed_with_its_real_date(monkeypatch, tmp_path):
    """Wiring: the check runs inside the collection, before the items are saved."""
    import json
    from collector import main, pagewatch, websites
    from collector import store as store_mod
    from tests.test_collector import GOOGLE_RSS, HOME, NEWS, fake_fetch, pao

    monkeypatch.setattr(store_mod, "ROOT", tmp_path)
    monkeypatch.setattr(main, "load_paos", lambda: [pao()])
    monkeypatch.delenv("GMAIL_ADDRESS", raising=False)
    monkeypatch.delenv("NEWSAPI_KEY", raising=False)
    pages = {"https://www.icai.org/news": NEWS, "https://www.icai.org": HOME, "https://news.google.com": GOOGLE_RSS}
    monkeypatch.setattr(websites, "fetch", fake_fetch(pages))
    monkeypatch.setattr(news_search, "fetch", fake_fetch(pages))
    monkeypatch.setattr(pagewatch, "fetch", fake_fetch(pages))
    monkeypatch.setattr(ad, "Net", lambda: Net(page()))
    monkeypatch.setattr(news_search.GATE, "tripped", False)

    summary = main.run(sources=["google_news"])
    data = json.loads((tmp_path / "data" / "local.json").read_text())
    gn = [i for i in data["items"].values() if i["source"] == "google_news"]
    assert gn and all(i["removed_by"] == ad.REMOVED_BY and i["removed_at"] for i in gn)
    assert all(i["published_at"].startswith("2026-01-02") for i in gn)
    assert "older than 30 days saved as Removed" in summary["article_dates"]


def test_rows_saved_together_all_have_the_same_fields(monkeypatch, tmp_path):
    """Supabase refuses a batch whose rows differ in fields ("All object keys must match", Collect failed 20 Dec)."""
    from collector import main, pagewatch, websites
    from collector import store as store_mod
    from tests.test_collector import GOOGLE_RSS, HOME, NEWS, fake_fetch, pao

    monkeypatch.setattr(store_mod, "ROOT", tmp_path)
    monkeypatch.setattr(main, "load_paos", lambda: [pao()])
    monkeypatch.delenv("GMAIL_ADDRESS", raising=False)
    monkeypatch.delenv("NEWSAPI_KEY", raising=False)
    pages = {"https://www.icai.org/news": NEWS, "https://www.icai.org": HOME, "https://news.google.com": GOOGLE_RSS}
    monkeypatch.setattr(websites, "fetch", fake_fetch(pages))
    monkeypatch.setattr(news_search, "fetch", fake_fetch(pages))
    monkeypatch.setattr(pagewatch, "fetch", fake_fetch(pages))
    monkeypatch.setattr(news_search.GATE, "tripped", False)

    class Mixed(Net):                     # the first article is from January, the second is recent
        def page(self, url):
            self.calls.append("page")
            return page() if self.calls.count("page") == 1 else page(published="2026-12-16T03:00:00+00:00")
    monkeypatch.setattr(ad, "Net", lambda: Mixed(None))

    saved = []
    real_insert = store_mod.JsonStore.insert_items
    monkeypatch.setattr(store_mod.JsonStore, "insert_items", lambda self, rows: (saved.extend(rows), real_insert(self, rows))[1])
    main.run(sources=["google_news", "website"])
    google = [r for r in saved if r["source"] == "google_news"]
    assert len(google) == 2 and sum(1 for r in google if r["removed_by"]) == 1      # one old, one recent
    assert len({frozenset(r) for r in saved}) == 1                                    # every row has the same fields
    assert any(r["source"] == "website" for r in saved)
