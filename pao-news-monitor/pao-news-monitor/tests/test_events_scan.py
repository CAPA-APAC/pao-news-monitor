"""The weekly Events search: adds new editions as unconfirmed ('auto'), never changes what a person owns,
and only believes dates whose quoted words are really in the text."""
import json
from datetime import datetime, timezone
from types import SimpleNamespace

from collector import events_scan
from collector.store import JsonStore

NOW = datetime(2026, 12, 10, 3, 0, tzinfo=timezone.utc)
SERIES = {"id": "wofa", "pao_id": "icai", "name": "World Forum of Accountants (WOFA)", "match_key": "wofa",
          "url": "https://wofa.example/", "query": "WOFA", "active": True}
PAGE = "WOFA 2027 will be held from 14 to 16 March 2027 in Mumbai.\nRegistration opens in October 2026."


class FakeChain:
    def __init__(self, answers):
        self.answers, self.calls = list(answers), []

    def chain(self, kind):
        return [("fake:model", "u", "k", "model")]

    def ask(self, kind, system, user, **kw):
        self.calls.append(user)
        return self.answers.pop(0), "fake:model"


def edition(**kw):
    base = {"start": "2027-03-14", "end": "2027-03-16", "month_only": False, "city": "Mumbai", "country": "India",
            "evidence": "held from 14 to 16 March 2027 in Mumbai", "source": "page"}
    base.update(kw)
    return base


def store_with(tmp_path, events=()):
    s = JsonStore(tmp_path / "s.json")
    s.data["paos"] = {"icai": {"id": "icai", "abbr": "ICAI", "name": "Institute of Chartered Accountants of India"}}
    s.data["pao_event_series"] = [dict(SERIES)]
    s.data["pao_events"] = [{"id": i + 1, "pao_id": "icai", "status": "confirmed", "source": "manual", **e} for i, e in enumerate(events)]
    return s


def run(s, answer, monkeypatch, page=PAGE, news=()):
    monkeypatch.setattr(events_scan, "page_text", lambda url: page)
    monkeypatch.setattr(events_scan, "news_hits", lambda series, now: list(news))
    return events_scan.scan(s, FakeChain([json.dumps({"editions": answer})]), NOW)


def rows(s):
    return s.data["pao_events"]


def test_a_new_edition_is_added_as_unconfirmed(tmp_path, monkeypatch):
    s = store_with(tmp_path)
    note = run(s, [edition()], monkeypatch)
    (r,) = rows(s)
    assert "added 1" in note
    assert r["source"] == "auto" and r["status"] == "confirmed" and r["title"] == "World Forum of Accountants (WOFA) 2027"
    assert (r["start_date"], r["end_date"], r["city"], r["created_by"]) == ("2027-03-14", "2027-03-16", "Mumbai", "weekly search")
    assert r["url"] == "https://wofa.example/" and r["source_url"] == r["url"]
    assert s.data["pao_event_series"][0]["last_result"] == "1 edition(s) found"


def test_a_month_only_announcement_is_provisional(tmp_path, monkeypatch):
    s = store_with(tmp_path)
    run(s, [edition(start="2027-03-20", end=None, month_only=True, evidence="held in March 2027")],
        monkeypatch, page="The next WOFA will be held in March 2027.")
    (r,) = rows(s)
    assert r["status"] == "provisional" and r["start_date"] == "2027-03-01" and r["end_date"] is None


def test_dates_whose_words_are_not_in_the_text_are_ignored(tmp_path, monkeypatch):
    s = store_with(tmp_path)
    run(s, [edition(evidence="held from 21 to 23 March 2027")], monkeypatch)            # not in the page
    run(s, [edition(evidence="Mumbai")], monkeypatch)                                     # in the page, but states no date
    run(s, [edition(start="2027-03-15", evidence="held from 14 to 16 March 2027 in Mumbai")], monkeypatch)   # day not in the words
    assert rows(s) == []


def test_impossible_dates_are_ignored(tmp_path, monkeypatch):
    s = store_with(tmp_path)
    page = "WOFA 14 to 16 March 2020. WOFA 1 to 30 March 2027. WOFA 5 to 7 June 2040. WOFA 9 to 7 March 2027."
    run(s, [edition(start="2020-03-14", end="2020-03-16", evidence="WOFA 14 to 16 March 2020"),
            edition(start="2027-03-01", end="2027-03-30", evidence="WOFA 1 to 30 March 2027"),
            edition(start="2040-06-05", end="2040-06-07", evidence="WOFA 5 to 7 June 2040"),
            edition(start="2027-03-09", end="2027-03-07", evidence="WOFA 9 to 7 March 2027")], monkeypatch, page=page)
    assert rows(s) == []


def test_news_headlines_can_be_the_source_and_give_the_link(tmp_path, monkeypatch):
    s = store_with(tmp_path)
    hit = SimpleNamespace(title="WOFA to be held 14-16 March 2027", url="https://news.example/wofa", published_at="2026-12-01T00:00:00Z", source_name="PTI")
    run(s, [edition(evidence="WOFA to be held 14-16 March 2027", source="n1")], monkeypatch, page="", news=[hit])
    assert rows(s)[0]["url"] == "https://news.example/wofa"


def test_what_a_person_typed_is_never_changed_but_new_dates_are_suggested(tmp_path, monkeypatch):
    s = store_with(tmp_path, [{"title": "WOFA 2027", "start_date": "2027-03-20", "end_date": "2027-03-22", "city": "Delhi"}])
    note = run(s, [edition()], monkeypatch)
    (r,) = rows(s)
    assert len(rows(s)) == 1 and "suggested new dates for 1" in note
    assert (r["start_date"], r["end_date"], r["city"], r["source"]) == ("2027-03-20", "2027-03-22", "Delhi", "manual")
    assert (r["suggest_start"], r["suggest_end"]) == ("2027-03-14", "2027-03-16")


def test_an_ignored_suggestion_is_not_offered_again(tmp_path, monkeypatch):
    s = store_with(tmp_path, [{"title": "WOFA 2027", "start_date": "2027-03-20", "end_date": "2027-03-22", "suggest_ignored": "2027-03-14/2027-03-16"}])
    note = run(s, [edition()], monkeypatch)
    assert "suggested new dates for 0" in note and "suggest_start" not in rows(s)[0]


def test_matching_dates_clear_an_old_suggestion_and_change_nothing_else(tmp_path, monkeypatch):
    s = store_with(tmp_path, [{"title": "WOFA 2027", "start_date": "2027-03-14", "end_date": "2027-03-16", "suggest_start": "2027-04-01", "suggest_end": None}])
    run(s, [edition()], monkeypatch)
    (r,) = rows(s)
    assert r["source"] == "manual" and r["suggest_start"] is None and r["checked_at"]


def test_the_search_keeps_its_own_rows_up_to_date(tmp_path, monkeypatch):
    s = store_with(tmp_path, [{"title": "World Forum of Accountants (WOFA) 2027", "source": "auto", "start_date": "2027-03-01", "end_date": None, "status": "provisional"}])
    note = run(s, [edition()], monkeypatch)
    (r,) = rows(s)
    assert "updated 1" in note and (r["start_date"], r["end_date"], r["status"], r["source"]) == ("2027-03-14", "2027-03-16", "confirmed", "auto")


def test_a_seed_placeholder_nobody_checked_is_filled_in(tmp_path, monkeypatch):
    s = store_with(tmp_path, [{"title": "World Forum of Accountants (WOFA) 2027", "source": "seed", "status": "provisional", "start_date": "2027-03-01", "end_date": None}])
    run(s, [edition()], monkeypatch)
    (r,) = rows(s)
    assert (r["start_date"], r["status"], r["source"]) == ("2027-03-14", "confirmed", "auto")


def test_a_vague_month_never_replaces_a_full_date(tmp_path, monkeypatch):
    s = store_with(tmp_path, [{"title": "WOFA 2027", "source": "auto", "start_date": "2027-03-14", "end_date": "2027-03-16"}])
    run(s, [edition(start="2027-03-01", end=None, month_only=True, evidence="held in March 2027")], monkeypatch, page="held in March 2027")
    (r,) = rows(s)
    assert (r["start_date"], r["end_date"], r["status"]) == ("2027-03-14", "2027-03-16", "confirmed")


def test_a_differently_named_event_on_the_same_dates_is_not_duplicated(tmp_path, monkeypatch):
    s = store_with(tmp_path, [{"title": "Big accountants forum", "start_date": "2027-03-15", "end_date": "2027-03-16"}])
    run(s, [edition()], monkeypatch)
    assert len(rows(s)) == 1


def test_nothing_found_or_no_ai_changes_nothing_and_never_raises(tmp_path, monkeypatch):
    s = store_with(tmp_path)
    monkeypatch.setattr(events_scan, "page_text", lambda url: "")
    monkeypatch.setattr(events_scan, "news_hits", lambda series, now: [])
    assert "searched 0" in events_scan.scan(s, FakeChain([]), NOW) and rows(s) == []
    assert s.data["pao_event_series"][0]["last_result"] == "nothing found"

    class NoAI(FakeChain):
        def chain(self, kind):
            return []
    assert "no AI key" in events_scan.scan(s, NoAI([]), NOW)

    class Broken(JsonStore):
        def events_ready(self):
            raise RuntimeError("boom")
    assert events_scan.scan(Broken(tmp_path / "b.json"), FakeChain([]), NOW).startswith("Events: skipped")


def test_the_prompt_names_the_conference_and_today(tmp_path, monkeypatch):
    s = store_with(tmp_path)
    chain = FakeChain([json.dumps({"editions": []})])
    monkeypatch.setattr(events_scan, "page_text", lambda url: PAGE)
    monkeypatch.setattr(events_scan, "news_hits", lambda series, now: [])
    events_scan.scan(s, chain, NOW)
    assert "Today: 2026-12-10" in chain.calls[0] and "World Forum of Accountants (WOFA)" in chain.calls[0] and "ICAI" in chain.calls[0]


def test_a_cancelled_event_is_not_added_again(tmp_path, monkeypatch):
    s = store_with(tmp_path, [{"title": "WOFA 2027", "start_date": "2027-03-14", "end_date": "2027-03-16", "status": "cancelled"}])
    note = run(s, [edition()], monkeypatch)
    assert len(rows(s)) == 1 and rows(s)[0]["status"] == "cancelled" and "added 0" in note


def test_running_the_search_twice_adds_it_once(tmp_path, monkeypatch):
    s = store_with(tmp_path)
    run(s, [edition(), edition()], monkeypatch)
    run(s, [edition()], monkeypatch)
    assert len(rows(s)) == 1


def test_the_closest_row_is_the_edition_when_two_rows_share_a_name(tmp_path, monkeypatch):
    s = store_with(tmp_path, [
        {"title": "WOFA Asia 2027", "start_date": "2027-08-01", "end_date": None, "status": "provisional", "source": "seed"},
        {"title": "WOFA 2027", "start_date": "2027-03-14", "end_date": "2027-03-16", "status": "confirmed", "source": "manual"},
    ])
    run(s, [edition()], monkeypatch)       # the same dates as the March row: nothing is suggested on the August one
    by = {r["title"]: r for r in rows(s)}
    assert len(by) == 2 and not by["WOFA Asia 2027"].get("suggest_start") and not by["WOFA 2027"].get("suggest_start")
