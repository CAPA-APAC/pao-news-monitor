"""Events tab: the weekly search for the next dates of each big conference (supabase/update-26.sql).

For every conference in pao_event_series (about two dozen flagship events), this reads the organiser's own event page
(when one is listed) and a news search, and the AI lists the dates of the UPCOMING editions it states.

What goes in is checked by plain code, not trusted:
  * the dates must be real, in the future (within three years) and no more than 10 days long;
  * the words the AI says the dates came from ("evidence") must really appear in the text it was shown, and must
    contain the year and the day (or, for a month-only announcement, the month);
  * the event's name, organisation and link come from our list, never from the AI.

What it does with them:
  * a new edition is added as source = 'auto', which the Events tab shows with a dotted outline until a person
    checks it ("Looks right") or edits it. A month-only announcement is added as 'provisional' (to be confirmed);
  * an 'auto' row is kept up to date (dates moved, month-only becomes a full date);
  * a placeholder from the seed file (provisional, never checked by a person) is filled in the same way;
  * anything a person typed or confirmed, and every other seed row, is NEVER changed: different dates are saved as a
    suggestion on the row ("Use these dates" / "Ignore" in the tab);
  * nothing is ever deleted.

Run weekly (Thursday) by .github/workflows/events.yml; costs about 40 small AI requests. Never fails a run: without
update-26.sql, an AI key or any search result the step just reports and stops.
"""
import argparse
import logging
import os
import re
from datetime import date, datetime, timedelta
from types import SimpleNamespace
from urllib.parse import quote

from .ai import AIUnavailable, Chain, parse_json
from .common import clean, fetch, iso, log, now_utc
from .news_search import BING, GATE, bing_news_url, parse_bing_feed, parse_google_feed

MAX_SERIES = 40             # series searched per run
MAX_PAGE_CHARS = 6000       # of the organiser's page shown to the AI
MAX_NEWS = 10               # headlines shown to the AI
MAX_DAYS = 10               # longest event accepted
HORIZON_DAYS = 3 * 366      # how far ahead a date may be
NEAR_DAYS = 7               # an existing event this close to a found one is the same event
SEARCH_NOTE = "Found by the weekly search. Please check the dates on the organiser's page."

SYSTEM = """You read text from a conference organiser's web page and news headlines about ONE recurring conference, congress or summit, and report the dates of its UPCOMING editions - those that start on or after today's date.

Rules:
- Use only what the text states. Never guess a date from earlier years or from how the event is usually timed.
- "evidence" is the exact words copied from the text (at most 200 characters) that state the date. Without such words, leave the edition out.
- If only the month is stated, give the first day of that month as "start", leave "end" null and set "month_only" to true.
- If the dates come from the headlines, use them only when the headline states them. Give the number of the headline in "source" (for example "n3"); for the organiser's page use "page".
- Ignore workshops, webinars, side events and past editions. Ignore editions the text says are cancelled.
- At most 3 editions.

Reply with JSON only: {"editions": [{"start": "YYYY-MM-DD", "end": "YYYY-MM-DD" or null, "month_only": false, "city": "...", "country": "...", "evidence": "...", "source": "page" or "n<number>"}]}. If the text states no upcoming edition, reply {"editions": []}."""

MONTHS = {
    1: ("january", "jan", "enero", "janvier", "janeiro", "januar", "januari"),
    2: ("february", "feb", "febrero", "fevrier", "février", "fevereiro", "februar", "februari"),
    3: ("march", "mar", "marzo", "mars", "marco", "março", "märz", "maerz", "maret"),
    4: ("april", "apr", "abril", "avril"),
    5: ("may", "mayo", "mai", "maio", "mei"),
    6: ("june", "jun", "junio", "juin", "junho", "juni"),
    7: ("july", "jul", "julio", "juillet", "julho", "juli"),
    8: ("august", "aug", "agosto", "aout", "août", "ago", "agustus"),
    9: ("september", "sep", "sept", "septiembre", "septembre", "setembro", "setiembre"),
    10: ("october", "oct", "octubre", "octobre", "outubro", "oktober", "okt"),
    11: ("november", "nov", "noviembre", "novembre", "novembro"),
    12: ("december", "dec", "diciembre", "decembre", "décembre", "dezembro", "dezember", "desember"),
}
DATEISH = re.compile(r"\b20(?:2[6-9]|30)\b|" + "|".join(r"\b" + m + r"\b" for ms in MONTHS.values() for m in ms), re.I)


# ---------- reading ----------
def norm(text):
    return re.sub(r"\s+", " ", (text or "").replace("’", "'").replace("‘", "'")).strip().casefold()


def page_text(url):
    """The lines of the organiser's page that mention a year or a month (that is where dates are)."""
    if not url:
        return ""
    try:
        from .pagewatch import page_lines
        r = fetch(url)
        if r.status >= 400:
            return ""
        lines = [x for x in page_lines(r.text, keep_footer=True) if DATEISH.search(x) and len(x) < 300]
    except Exception as e:  # noqa: BLE001
        log.info("events page %s: %s", url, type(e).__name__)
        return ""
    out, seen, size = [], set(), 0
    for x in lines:
        if x in seen:
            continue
        seen.add(x)
        out.append(x)
        size += len(x) + 1
        if size > MAX_PAGE_CHARS:
            break
    return "\n".join(out)


def news_hits(series, now):
    """Headlines about the conference for this year and next (any age within a year), newest first."""
    pao = SimpleNamespace(id=series["pao_id"])
    hits = {}
    for year in (now.year, now.year + 1):
        term = f"{series['query']} {year}"
        found = None
        try:
            r = GATE.get(f"https://news.google.com/rss/search?q={quote(term)}&hl=en-US&gl=US&ceid=US:en")
            if r is not None and r.status < 400:
                found = parse_google_feed(r.content, pao, term, "en")
        except Exception as e:  # noqa: BLE001
            log.info("events google %s: %s", series["id"], type(e).__name__)
        if found is None:
            try:
                r = BING.get(bing_news_url(term, "en-US"))
                if r is not None and r.status < 400:
                    found = parse_bing_feed(r.content, pao, term, "en")
            except Exception as e:  # noqa: BLE001
                log.info("events bing %s: %s", series["id"], type(e).__name__)
        for it in found or []:
            hits.setdefault(norm(it.title), it)
    cutoff = iso(now - timedelta(days=400))
    keep = [h for h in hits.values() if not h.published_at or h.published_at >= cutoff]
    keep.sort(key=lambda h: h.published_at or "", reverse=True)
    return keep[:MAX_NEWS]


def build_prompt(series, pao, page, news, now):
    lines = [f"Today: {now.date().isoformat()}", f"Conference: {series['name']}",
             f"Organiser: {(pao or {}).get('abbr') or series['pao_id']} - {(pao or {}).get('name') or ''}".rstrip(" -")]
    if page:
        lines += ["", "ORGANISER'S PAGE (lines that mention a year or month):", page]
    if news:
        lines += ["", "NEWS HEADLINES:"] + [f"n{i}. [{(h.published_at or '')[:10]} | {clean(h.source_name, 40)}] {clean(h.title, 220)}"
                                            for i, h in enumerate(news, 1)]
    return "\n".join(lines)


# ---------- checking the answer ----------
def parse_day(s):
    try:
        return datetime.strptime(str(s or "").strip()[:10], "%Y-%m-%d").date()
    except ValueError:
        return None


def supports(evidence, start, end, month_only):
    """Do the quoted words really state this date? (year + day, or year + month for a month-only announcement)"""
    ev = norm(evidence)
    if str(start.year) not in ev:
        return False
    if month_only:
        return any(re.search(r"\b" + re.escape(m) + r"\b", ev) for m in MONTHS[start.month])
    if start.isoformat() in ev:
        return True
    days = [start.day] + ([end.day] if end else [])
    return all(re.search(r"(?<!\d)0?" + str(d) + r"(?!\d)", ev) for d in days)


def read_answer(text, corpus, news, page_url, now):
    """The AI's JSON -> editions that passed every check: [{start, end, month_only, city, country, url}]."""
    data = parse_json(text)
    items = data.get("editions") if isinstance(data, dict) else None
    today, out = now.date(), []
    for e in (items if isinstance(items, list) else [])[:3]:
        if not isinstance(e, dict):
            continue
        month_only = e.get("month_only") is True
        start, end = parse_day(e.get("start")), parse_day(e.get("end"))
        if not start or start < today or start > today + timedelta(days=HORIZON_DAYS):
            continue
        if month_only:
            start, end = start.replace(day=1), None
        elif end and (end < start or (end - start).days > MAX_DAYS):
            continue
        evidence = clean(str(e.get("evidence") or ""), 200)
        if len(evidence) < 6 or norm(evidence) not in corpus or not supports(evidence, start, end, month_only):
            log.info("events: dropped an edition, its evidence is not in the text: %r", evidence[:80])
            continue
        src, url = str(e.get("source") or "").strip().lower(), page_url
        m = re.fullmatch(r"n(\d+)", src)
        if m and 0 < int(m.group(1)) <= len(news):
            url = news[int(m.group(1)) - 1].url or page_url
        out.append({"start": start, "end": end, "month_only": month_only, "url": url,
                    "city": clean(str(e.get("city") or ""), 80) or None, "country": clean(str(e.get("country") or ""), 80) or None})
    return out


# ---------- saving ----------
def same_event(ev, series, start):
    if ev.get("pao_id") != series["pao_id"]:
        return False
    d = parse_day(ev.get("start_date"))
    if not d:
        return False
    if abs((d - start).days) <= NEAR_DAYS:
        return True
    return norm(series["match_key"]) in norm(ev.get("title")) and d.year == start.year


def dates_of(ev):
    return parse_day(ev.get("start_date")), parse_day(ev.get("end_date"))


def apply(store, series, editions, events, now):
    """Returns (added, updated, suggested)."""
    added = updated = suggested = 0
    stamp = iso(now)
    for e in editions:
        start, end = e["start"], e["end"]
        status = "provisional" if e["month_only"] else "confirmed"
        # when two rows of one organisation could be this edition (ENGAGE and ENGAGE Asia), the one with the closest start day is it
        near = [ev for ev in events if same_event(ev, series, start)]
        match = min(near, key=lambda ev: abs((parse_day(ev.get("start_date")) - start).days)) if near else None
        if match is None:
            row = {"pao_id": series["pao_id"], "title": f"{series['name']} {start.year}", "start_date": start.isoformat(),
                   "end_date": end.isoformat() if end else None, "city": e["city"], "country": e["country"], "url": e["url"],
                   "source_url": e["url"], "notes": SEARCH_NOTE, "status": status, "source": "auto",
                   "created_by": "weekly search", "checked_at": stamp}
            if store.add_pao_event(row):
                events.append({**row, "id": None})
                added += 1
            continue
        if match.get("status") == "cancelled":      # somebody cancelled it on purpose: don't bring it back
            continue
        old_start, old_end = dates_of(match)
        same = (old_start, old_end) == (start, end)
        if e["month_only"] and match.get("status") != "provisional":
            store.update_pao_event(match["id"], {"checked_at": stamp})      # a full date beats "sometime in March"
            continue
        if e["month_only"] and old_start and (old_start.year, old_start.month) == (start.year, start.month):
            store.update_pao_event(match["id"], {"checked_at": stamp})
            continue
        # a row the search may keep up to date: its own ('auto'), or a seed placeholder nobody has checked
        owned = match.get("source") == "auto" or (match.get("source") == "seed" and match.get("status") == "provisional")
        if same:
            patch = {"checked_at": stamp}
            if match.get("suggest_start"):
                patch.update(suggest_start=None, suggest_end=None, suggest_url=None)
            store.update_pao_event(match["id"], patch)
        elif owned:
            patch = {"start_date": start.isoformat(), "end_date": end.isoformat() if end else None, "status": status,
                     "source": "auto", "source_url": e["url"], "checked_at": stamp, "updated_at": stamp,
                     "suggest_start": None, "suggest_end": None, "suggest_url": None}
            if e["city"] and not match.get("city"):
                patch["city"] = e["city"]
            if e["country"] and not match.get("country"):
                patch["country"] = e["country"]
            if e["url"] and not match.get("url"):
                patch["url"] = e["url"]
            store.update_pao_event(match["id"], patch)
            match.update(patch)
            updated += 1
        else:
            key = f"{start.isoformat()}/{end.isoformat() if end else ''}"
            have = f"{match.get('suggest_start') or ''}/{match.get('suggest_end') or ''}"
            if key == (match.get("suggest_ignored") or "") or key == have:
                store.update_pao_event(match["id"], {"checked_at": stamp})
                continue
            store.update_pao_event(match["id"], {"checked_at": stamp, "suggest_start": start.isoformat(),
                                                 "suggest_end": end.isoformat() if end else None, "suggest_url": e["url"]})
            match.update(suggest_start=start.isoformat(), suggest_end=end.isoformat() if end else None)
            suggested += 1
    return added, updated, suggested


def scan(store, chain=None, now=None, only=None):
    """Search for the next dates of each tracked conference. Returns a one-line summary (never raises)."""
    now = now or now_utc()
    try:
        if not store.events_ready():
            return "Events: skipped (run supabase/update-25.sql and update-26.sql)"
        series = [s for s in store.event_series() if not only or s["id"] in only][:MAX_SERIES]
        if not series:
            return "Events: nothing to search (run supabase/seed-event-series.sql)"
        chain = chain or Chain()
        if not chain.chain("smart"):
            return "Events: skipped (no AI key available to the collector)"
        paos = {p["id"]: p for p in store.load_pao_rows()}
        events = store.pao_events()
        searched = added = updated = suggested = 0
        for s in series:
            page = page_text(s.get("url"))
            news = news_hits(s, now)
            if not page and not news:
                store.mark_event_series(s["id"], iso(now), "nothing found")
                continue
            try:
                text, _model = chain.ask("smart", SYSTEM, build_prompt(s, paos.get(s["pao_id"]), page, news, now),
                                         max_tokens=900, temperature=0.0, feature="events")
            except AIUnavailable as e:
                log.warning("Events search stopped: %s", e)
                break
            corpus = norm(page + "\n" + "\n".join(h.title for h in news))
            editions = read_answer(text, corpus, news, s.get("url"), now)
            a, u, g = apply(store, s, editions, events, now)
            added, updated, suggested, searched = added + a, updated + u, suggested + g, searched + 1
            store.mark_event_series(s["id"], iso(now), f"{len(editions)} edition(s) found" if editions else "no upcoming dates stated")
        getattr(chain, "flush_usage", lambda _s: None)(store)
        return f"Events: searched {searched} conference(s), added {added}, updated {updated}, suggested new dates for {suggested}"
    except Exception as e:  # noqa: BLE001
        log.warning("Events search skipped: %s", e)
        return f"Events: skipped ({type(e).__name__})"


def cli(argv=None):
    from .store import get_store
    ap = argparse.ArgumentParser(description="Weekly search for the next dates of the big conferences")
    ap.add_argument("--dry-run", action="store_true", help="save to data/local.json instead of Supabase")
    ap.add_argument("--only", default="", help="comma-separated series ids")
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO if a.verbose else logging.WARNING, format="%(levelname)s %(message)s")
    only = {x.strip() for x in a.only.split(",") if x.strip()} or None
    note = scan(get_store(dry_run=a.dry_run), only=only)
    print(note)
    out = os.environ.get("GITHUB_STEP_SUMMARY")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"### Events search\n\n{note}\n")


if __name__ == "__main__":
    cli()
