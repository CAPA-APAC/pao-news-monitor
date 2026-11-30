"""Stop the same story coming in again and again under different links.

An item's id is its link, so one piece of news printed by ten outlets (or found by several Google News searches) became
ten items - and removing or rating one of them did nothing about the others, or about the next ones to arrive.
Before saving, each new article is compared with what that organisation already has from the last STORY_DAYS days
(including items you removed or rated "No relevance") and with the other new articles in the same run. If it is the same
story, it is not saved. Nothing is hidden or deleted: you only stop seeing copies.
Never fails a run."""
import re
from datetime import timedelta

from .brief import _STOP, same_story
from .common import iso, log, now_utc

STORY_DAYS = 30
SKIP_SOURCES = ("email", "page_watch")      # emails and page-change notices have their own handling
SKIP_KINDS = ("leadership", "contact")

# capitalised words that are not part of a person's name
_NOT_NAME = set("""Institute Institutes Chartered Accountants Accountant Accountancy Public Certified International Federation
Association Society Professional Council Board President Vice Chairman Chair Director General Annual New National Global
Standards Standard Audit Auditing Assurance Sustainability Reporting Financial Finance Congress Conference Summit Forum
Committee Government Minister Ministry Bureau Authority Commission Corporate Business Economic Times Hindu News Daily""".split())
_NAME = re.compile(r"\b([A-Z][a-z]{2,})\s+([A-Z][a-z]{2,})\b")


def _names(title):
    return {(a.lower(), b.lower()) for a, b in _NAME.findall(title or "") if a not in _NOT_NAME and b not in _NOT_NAME}


def _topic(title):
    return {w for w in re.findall(r"[a-z]{3,}", (title or "").lower()) if w not in _STOP}


def same_news(a, b):
    """a, b: dicts with a title. True when both headlines tell the same story:
    the headline words overlap closely, or both name the same person and share two more words (IFAC, board...)."""
    if same_story(a, b):
        return True
    shared_names = _names(a.get("title")) & _names(b.get("title"))
    if not shared_names:
        return False
    name_words = {w for n in shared_names for w in n}
    return len((_topic(a.get("title")) & _topic(b.get("title"))) - name_words) >= 2


def _eligible(it):
    return (it.source not in SKIP_SOURCES and it.kind not in SKIP_KINDS and bool(it.title) and not it.is_baseline)


def drop_repeats(store, results, now=None):
    """Remove from each result the items that repeat a story already known. Returns how many were dropped."""
    now = now or now_utc()
    try:
        known = store.recent_story_titles(iso(now - timedelta(days=STORY_DAYS)))
    except Exception as e:   # noqa: BLE001
        log.warning("Repeat-story check skipped: %s", e)
        return 0
    by_pao, known_ids = {}, set()
    for r in known:
        known_ids.add(r["id"])
        if not r.get("is_baseline") and r.get("kind") not in SKIP_KINDS and r.get("source") not in SKIP_SOURCES:
            by_pao.setdefault(r["pao_id"], []).append(r)
    dropped = 0
    for res in results:
        keep = []
        for it in res.items:
            if it.id in known_ids or not _eligible(it):
                keep.append(it)
                continue
            pool = by_pao.setdefault(it.pao_id, [])
            if any(same_news({"title": it.title}, p) for p in pool):
                dropped += 1
                continue
            pool.append({"id": it.id, "pao_id": it.pao_id, "title": it.title})   # later copies in this run match this one
            keep.append(it)
        if len(keep) != len(res.items):
            res.items = keep
    return dropped
