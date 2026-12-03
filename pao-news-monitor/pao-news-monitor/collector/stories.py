"""Stop the same story coming in again and again under different links.

An item's id is its link, so one piece of news printed by ten outlets (or found by several Google News searches) became
ten items - and removing or rating one of them did nothing about the others, or about the next ones to arrive.
Before saving, each new article is compared with what that organisation already has from the last STORY_DAYS days
(including items you removed or rated "No relevance") and with the other new articles in the same run. If it is the same
story, it is not saved. Nothing is hidden or deleted: you only stop seeing copies.
Never fails a run."""
import re
from datetime import timedelta
from difflib import SequenceMatcher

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


# Headlines in Korean, Japanese or Chinese have no Latin words, so the checks above see nothing in them. They are stored in
# the original language (the English you see is the browser's translation), so they are compared on their own words.
_HANGUL = re.compile(r"[\uac00-\ud7af]{2,}|[A-Za-z0-9]{2,}")      # Korean words (with their particles) and Latin words like "AI"
_IDEO = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]{2,}")           # Japanese / Chinese runs, which have no spaces between words
_CJK_CHAR = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]")


def has_cjk(title):
    return len(_CJK_CHAR.findall(title or "")) >= 2


def _cjk_tokens(title):
    text = title or ""
    words = {w.lower() for w in _HANGUL.findall(text)}
    for run in _IDEO.findall(text):                    # character pairs: 会計士協会 -> 会計 計士 士協 協会
        words.update(run[i:i + 2] for i in range(len(run) - 1))
    return words


def same_cjk(a, b):
    """Two headlines in Korean / Japanese / Chinese about the same story: at least half of the shorter headline's words
    (three or more) are in the other. A Korean word with a particle ("도구를") counts as the word itself ("도구").
    Japanese / Chinese headlines are compared on character pairs, and the longest run they have in common (usually the
    organisation's own name, which every headline of that organisation carries) is not counted."""
    ideo = bool(_IDEO.search(a or "")) and bool(_IDEO.search(b or ""))
    if ideo:
        m = SequenceMatcher(None, a, b, autojunk=False).find_longest_match(0, len(a), 0, len(b))
        if m.size >= 4:
            a, b = a[:m.a] + " " + a[m.a + m.size:], b[:m.b] + " " + b[m.b + m.size:]
    wa, wb = _cjk_tokens(a), _cjk_tokens(b)
    if len(wa) > len(wb):
        wa, wb = wb, wa
    if len(wa) < 4:
        return False
    close = lambda x, y: x == y or (min(len(x), len(y)) >= 2 and (x.startswith(y) or y.startswith(x)))
    hits = sum(1 for x in wa if any(close(x, y) for y in wb))
    return (hits >= 5 and hits / len(wa) >= 0.4) if ideo else (hits >= 3 and hits / len(wa) >= 0.5)


def same_news(a, b):
    """a, b: dicts with a title. True when both headlines tell the same story:
    the headline words overlap closely, or both name the same person and share two more words (IFAC, board...)."""
    if has_cjk(a.get("title")) and has_cjk(b.get("title")):
        return same_cjk(a.get("title"), b.get("title"))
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
