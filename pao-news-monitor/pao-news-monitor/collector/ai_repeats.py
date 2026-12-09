"""AI check for the same story told by several outlets (any language, however it is worded).

stories.py catches repeats by comparing headline words. That misses a lot: outlets reword headlines, translate them,
add a quote. After each collection this step shows the AI one organisation's recent items (last 14 days, with the AI's one-sentence summary of each, including
the ones you removed) and asks which of them report the same story. The extra copies are hidden - saved as Removed,
"by AI repeat check" - so you can bring any of them back from Filters > Show: Removed, and the same link is never
asked about again.

Never touched: anything you rated (High, Medium, Low or No relevance) or reviewed. Never removed: the best copy of a
story (highest AI relevance, then the newest), unless you already dealt with that story - removed it or rated it
"No relevance" - in which case every other copy goes too. Emails, leadership / contact notices and baseline items are
ignored. Only organisations with something new in the last few days are checked (STORY_AI_DAYS, default 2).
Never fails a run: without an AI key, or when no model answers, nothing happens."""
import os
from datetime import timedelta

from .ai import AIUnavailable, Chain, parse_json
from .common import clean, iso, log, now_utc

REMOVED_BY = "AI repeat check"
CONTEXT_DAYS = 14
MAX_ITEMS = 60           # summaries (or headlines) shown to the AI per organisation (the newest)
MAX_ORGS = 60            # organisations checked per run (those with the most new items first)
SKIP_SOURCES = ("email", "page_watch")
SKIP_KINDS = ("leadership", "contact")
LEVEL = {"high": 3, "medium": 2, "low": 1, "none": 0}

SYSTEM = """You find news items that report the SAME story. The items are collected for one organisation, from many outlets, in any language. Each line is a short summary of what happened (older items: just the headline).

Two items are the same story only when they report the same specific event, announcement, appointment, publication, statement or result - even if the headline is worded differently, translated, or from another outlet.
They are NOT the same story when they are just about the same organisation or topic, or are different developments of one ongoing matter (for example a consultation opening and, later, its results), or are different people or events of the same kind.
When unsure, do not group them.

Reply with JSON only: a list of groups, each group a list of the item numbers that are the same story, for example [[1,4,7],[3,9]].
Only groups of two or more. Each number appears in at most one group. If there are no repeats, reply []."""


def _eligible(r):
    return (r.get("source") not in SKIP_SOURCES and r.get("kind") not in SKIP_KINDS and not r.get("is_baseline")
            and bool((r.get("title") or "").strip()))


def _live(r):
    return not r.get("removed_at")


def _protected(r):
    """You rated or reviewed it: never hidden by the AI."""
    return bool(r.get("reviewed_by")) or bool(r.get("relevance"))


def _dismissed(r):
    """You already dealt with this story: you removed a copy, or rated it No relevance."""
    return (bool(r.get("removed_at")) and r.get("removed_by") != REMOVED_BY) or r.get("relevance") == "none"


def _rank(r):
    return (LEVEL.get(r.get("ai_relevance") or "", 0), str(r.get("published_at") or r.get("first_seen_at") or ""))


def plan(members):
    """members: the items the AI says are one story -> ids to hide."""
    live = [m for m in members if _live(m)]
    if not live:
        return []
    if any(_dismissed(m) for m in members):
        return [m["id"] for m in live if not _protected(m)]
    kept = [m for m in live if _protected(m)]
    if not kept:
        kept = [max(live, key=_rank)]
    keep_ids = {m["id"] for m in kept}
    return [m["id"] for m in live if m["id"] not in keep_ids]


def _line(n, r):
    date = (r.get("published_at") or r.get("first_seen_at") or "")[:10]
    # the AI's one-sentence "what happened" (written when the item was labelled) says more than a headline;
    # older items without one fall back to the headline
    text = clean(r.get("ai_summary"), 300) or clean(r.get("title"), 220)
    return f"{n}. [{date} | {clean(r.get('source_name') or r.get('source') or '', 40)}] {text}"


def parse_groups(text, size):
    """The AI's answer -> list of lists of 0-based positions (valid, unique, 2 or more)."""
    data = parse_json(text)
    if not isinstance(data, list):
        return None
    seen, out = set(), []
    for g in data:
        if not isinstance(g, list):
            continue
        idx = []
        for n in g:
            try:
                i = int(n) - 1
            except (TypeError, ValueError):
                continue
            if 0 <= i < size and i not in seen:
                idx.append(i)
        if len(idx) >= 2:
            seen.update(idx)
            out.append(idx)
    return out


def sweep(store, chain=None, now=None, days=None):
    """Hide repeats found by the AI. Returns a one-line summary (never raises)."""
    try:
        return _sweep(store, chain, now, days)
    except Exception as e:   # noqa: BLE001
        log.warning("AI repeat check skipped: %s", e)
        return f"AI repeat check: skipped ({type(e).__name__})"


def _sweep(store, chain, now, days):
    now = now or now_utc()
    try:
        days = int(days if days is not None else os.environ.get("STORY_AI_DAYS") or 2)
    except ValueError:
        days = 2
    chain = chain or Chain()
    if not chain.chain("fast"):
        return "AI repeat check: skipped (no AI key available to the collector)"
    rows = [r for r in store.items_for_story_check(iso(now - timedelta(days=CONTEXT_DAYS))) if _eligible(r)]
    fresh_from = iso(now - timedelta(days=days))
    by_pao = {}
    for r in rows:
        by_pao.setdefault(r["pao_id"], []).append(r)
    todo = []
    for pao, items in by_pao.items():
        news = sum(1 for r in items if _live(r) and (r.get("first_seen_at") or "") >= fresh_from)
        if news and len(items) >= 2:
            todo.append((news, pao, sorted(items, key=lambda r: r.get("first_seen_at") or "", reverse=True)[:MAX_ITEMS]))
    if not todo:
        return "AI repeat check: nothing new to check"
    todo.sort(key=lambda t: -t[0])
    hide, checked, stopped = [], 0, False
    for _news, pao, items in todo[:MAX_ORGS]:
        user = "\n".join(_line(n, r) for n, r in enumerate(items, 1))
        try:
            text, _model = chain.ask("fast", SYSTEM, user, max_tokens=2000, temperature=0.0, feature="repeats")
        except AIUnavailable as e:
            log.warning("AI repeat check stopped: %s", e)
            stopped = True
            break
        groups = parse_groups(text, len(items))
        checked += 1
        if groups is None:
            log.info("AI repeat check: unreadable answer for %s", pao)
            continue
        for g in groups:
            hide += plan([items[i] for i in g])
    getattr(chain, "flush_usage", lambda _s: None)(store)
    hide = list(dict.fromkeys(hide))
    if hide:
        store.remove_items(hide, REMOVED_BY, iso(now))
    note = f"AI repeat check: looked at {checked} organisation(s), hid {len(hide)} repeat(s)"
    if stopped:
        note += " (stopped early: no AI model answered)"
    if len(todo) > MAX_ORGS:
        note += f"; {len(todo) - MAX_ORGS} organisation(s) left for next run"
    return note
