"""Check the real publish date of new Google News articles.

Google News dates an article by when Google last saw or updated it, so a January story can arrive dated mid-December
(it did: "Humayun becomes SAFA president", 2 Jan 2026, came in as 15 Dec 2026, and the AI rated it High as fresh news).

For each article that is new this run, this opens the story the Google link points to, reads the date the publisher
put on it (the page's own "published" tag), and:
  - if the page says it is clearly older than Google's date, saves the page's date instead;
  - if it is older than the 30-day window, saves it as Removed ("Old article") so it never reaches the AI or the brief
    (Filters > Show: Removed, then Restore, brings one back).
Anything that can't be read - Google refusing, a paywall, a page with no date tag - keeps Google's date, exactly as
before. Never fails the run.
"""
import base64
import json
import re
import time
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import quote, urlsplit

from . import news_search
from .common import fetch, iso, log, now_utc, session

REMOVED_BY = "Old article check"
SLACK = timedelta(days=2)        # Google's date may be a day or two off without it mattering
MAX_CHECKS = 60                  # articles per run; the rest keep Google's date
MAX_SECONDS = 360                # stop checking after this long, the run has other work to do
PAGE_CHARS = 400_000

_BATCH = "https://news.google.com/_/DotsSplashUi/data/batchexecute"


# ---------- finding the real address behind a Google News link ----------

def article_id(url):
    p = urlsplit(url or "")
    parts = [x for x in p.path.split("/") if x]
    if p.hostname == "news.google.com" and len(parts) >= 2 and parts[-2] in ("articles", "read"):
        return parts[-1]
    return None


def embedded_url(aid):
    """Older Google links carry the real address inside the id itself. Newer ones are encrypted (return None)."""
    try:
        s = base64.urlsafe_b64decode(aid + "=" * (-len(aid) % 4)).decode("latin1")
    except Exception:   # noqa: BLE001
        return None
    if s.startswith("\x08\x13\x22"):
        s = s[3:]
    if s.endswith("\xd2\x01\x00"):
        s = s[:-3]
    if not s:
        return None
    n = ord(s[0])
    s = s[2:n + 1] if n >= 0x80 else s[1:n + 1]
    return s if s.startswith(("http://", "https://")) else None


def _params(html):
    sg = re.search(r'data-n-a-sg="([\w-]+)"', html)
    ts = re.search(r'data-n-a-ts="(\d+)"', html)
    return (sg.group(1), ts.group(1)) if sg and ts else None


def _decode_answer(text):
    """The batchexecute answer is a few JSON lines; the real address is inside the second block."""
    block = text.split("\n\n", 1)[1]
    outer, _ = json.JSONDecoder().raw_decode(block[block.index("["):])   # tolerates a length line before it and more after
    inner = json.loads(outer[0][2])
    url = inner[1]
    return url if isinstance(url, str) and url.startswith(("http://", "https://")) else None


class Net:
    """The three web requests this needs. Tests replace this."""

    def google_page(self, url):
        r = news_search.GATE.get(url)
        return r.text if r is not None and r.status < 400 else None

    def google_post(self, body):
        news_search.GATE.wait()
        r = session().post(_BATCH, data=body, timeout=20,
                           headers={"Content-Type": "application/x-www-form-urlencoded;charset=UTF-8"})
        return r.text if r.status_code < 400 else None

    def page(self, url):
        r = fetch(url)    # asks robots.txt first and spaces out requests to the same site
        return r.text[:PAGE_CHARS] if r.status < 400 else None


def real_url(gurl, net):
    aid = article_id(gurl)
    if not aid:
        return None
    direct = embedded_url(aid)
    if direct:
        return direct
    html = net.google_page(f"https://news.google.com/rss/articles/{aid}?hl=en-US&gl=US&ceid=US:en")
    got = _params(html) if html else None
    if not got:
        return None
    sig, ts = got
    inner = ('["garturlreq",[["X","X",["X","X"],null,null,1,1,"US:en",null,1,null,null,null,null,null,0,1],'
             '"X","X",1,[1,1,1],1,1,null,0,0,null,0],' + json.dumps(aid) + "," + ts + "," + json.dumps(sig) + "]")
    body = "f.req=" + quote(json.dumps([[["Fbv4je", inner]]]))
    answer = net.google_post(body)
    return _decode_answer(answer) if answer else None


# ---------- reading the date a page says it was published ----------

_META_NAMES = ("article:published_time", "og:article:published_time", "datepublished", "pubdate", "publishdate",
               "parsely-pub-date", "dc.date.issued", "dc.date", "date")
_META = re.compile(r"<meta\b[^>]*>", re.I)
_ATTR = re.compile(r'([\w:.-]+)\s*=\s*(?:"([^"]*)"|\'([^\']*)\')')
_LD = re.compile(r'"datePublished"\s*:\s*"([^"]{6,40})"')
_TIME = re.compile(r"<time\b[^>]*>", re.I)


def parse_stamp(value, now):
    v = (value or "").strip()
    if not v:
        return None
    dt = None
    try:
        dt = datetime.fromisoformat(v.replace("Z", "+00:00"))
    except ValueError:
        try:
            dt = parsedate_to_datetime(v)
        except (TypeError, ValueError):
            dt = None
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    dt = dt.astimezone(timezone.utc)
    return dt if datetime(2000, 1, 1, tzinfo=timezone.utc) < dt <= now + timedelta(days=1) else None


def published_in(html, now=None):
    """The publish date the page itself declares (never the 'modified' date), or None."""
    now = now or now_utc()
    if not html:
        return None
    found = {}
    for tag in _META.findall(html):
        attrs = {k.lower(): (a or b) for k, a, b in _ATTR.findall(tag)}
        key = (attrs.get("property") or attrs.get("name") or attrs.get("itemprop") or "").lower()
        if key in _META_NAMES and attrs.get("content"):
            found.setdefault(key, attrs["content"])
    for key in _META_NAMES:
        dt = parse_stamp(found.get(key), now)
        if dt:
            return dt
    m = _LD.search(html)
    dt = parse_stamp(m.group(1), now) if m else None
    if dt:
        return dt
    for tag in _TIME.findall(html):
        attrs = {k.lower(): (a or b) for k, a, b in _ATTR.findall(tag)}
        if "datepublished" in (attrs.get("itemprop") or "").lower() or "pubdate" in tag.lower():
            dt = parse_stamp(attrs.get("datetime"), now)
            if dt:
                return dt
    return None


# ---------- the check ----------

def judge(it, real, now):
    """What to do with one item given the page's own date: ('keep'|'fix'|'old', date or None)."""
    if real is None:
        return "keep", None
    if real < now - timedelta(days=news_search.LOOKBACK_DAYS):
        return "old", real
    google = None
    if it.published_at:
        try:
            google = datetime.fromisoformat(it.published_at.replace("Z", "+00:00"))
        except ValueError:
            google = None
    if google is None or real < google - SLACK:
        return "fix", real
    return "keep", None


def check(store, results, now=None, net=None, max_checks=MAX_CHECKS, max_seconds=MAX_SECONDS, clock=time.monotonic):
    """Look at this run's new Google News items. Returns (summary line or None, ids of items to save as Removed)."""
    now = now or now_utc()
    net = net or Net()
    items = [it for res in results if res.source == "google_news" for it in res.items]
    if not items:
        return None, set()
    known = store.existing_ids([it.id for it in items])
    new = [it for it in items if it.id not in known]
    if not new:
        return None, set()
    start = clock()
    by_url, old_ids = {}, set()
    stats = {"checked": 0, "fixed": 0, "old": 0, "unread": 0, "skipped": 0}
    for it in new:
        if stats["checked"] >= max_checks or clock() - start > max_seconds or news_search.GATE.tripped:
            stats["skipped"] += 1
            continue
        if it.url not in by_url:
            stats["checked"] += 1
            try:
                url = real_url(it.url, net)
                real = published_in(net.page(url), now) if url and not url.lower().split("?")[0].endswith(".pdf") else None
            except Exception as e:   # noqa: BLE001
                log.info("Article date check skipped for one item: %s", type(e).__name__)
                real = None
            by_url[it.url] = real
            if real is None:
                stats["unread"] += 1
        action, dt = judge(it, by_url[it.url], now)
        if action == "old":
            it.published_at = iso(dt)
            old_ids.add(it.id)
            stats["old"] += 1
        elif action == "fix":
            it.published_at = iso(dt)
            stats["fixed"] += 1
    line = (f"Article dates: {stats['checked']} checked, {stats['fixed']} corrected, {stats['old']} older than "
            f"{news_search.LOOKBACK_DAYS} days saved as Removed, {stats['unread']} unreadable (kept Google's date)"
            + (f", {stats['skipped']} not checked (time limit)" if stats["skipped"] else ""))
    return line, old_ids
