"""The leadership page watcher must not report the same people again and again.

Real case: "Leadership changed on website: + CA Prasanna Kumar D | Vice-President" showed up every day for weeks,
because a watched line also holds its neighbours on the page and any change next door looked like a change to him."""
from datetime import datetime, timedelta, timezone

from collector import pagewatch
from tests.test_update2 import COUNCIL_V1, COUNCIL_V2, CONTACT_V1, PW_HOME, site
from tests.test_collector import pao

COUNCIL = "https://www.icai.org/about-us/council"
PAGES = {COUNCIL: COUNCIL_V1, "https://www.icai.org/contact-us": CONTACT_V1, "https://www.icai.org": PW_HOME}
T0 = datetime(2026, 11, 1, 2, 0, tzinfo=timezone.utc)


def run(pages, prev, now, monkeypatch):
    monkeypatch.setattr(pagewatch, "now_utc", lambda: now)
    res = pagewatch.collect(pao(), prev, fetcher=site(pages))
    return res, {(p["pao_id"], p["url"], p["kind"]): {**prev.get((p["pao_id"], p["url"], p["kind"]), {}), **p} for p in res.pages}


def people(*pairs):
    return "<html><body>" + "".join(f"<div><h4>{n}</h4><p>{r}</p></div>" for n, r in pairs) + "<p>" + "Text. " * 60 + "</p></body></html>"


def test_reordering_the_people_or_a_banner_next_door_is_not_a_change(monkeypatch):
    a = people(("CA Ranjeet Agarwal", "President"), ("CA Prasanna Kumar D", "Vice-President"), ("CA Some Member", "Central Council Member"), ("Mr Rakesh Sehgal", "Secretary"))
    first, prev = run({**PAGES, COUNCIL: a}, {}, T0, monkeypatch)
    assert not first.items
    shuffled = people(("Mr Rakesh Sehgal", "Secretary"), ("CA Ranjeet Agarwal", "President"), ("CA Some Member", "Central Council Member"), ("CA Prasanna Kumar D", "Vice-President"))
    r, prev = run({**PAGES, COUNCIL: shuffled}, prev, T0 + timedelta(days=1), monkeypatch)
    assert not r.items
    banner = a.replace("<div><h4>CA Prasanna", "<div><h4>Join our webinar on 5 December</h4></div><div><h4>CA Prasanna")
    r, prev = run({**PAGES, COUNCIL: banner}, prev, T0 + timedelta(days=2), monkeypatch)
    assert not r.items


def test_a_real_change_is_still_reported_once(monkeypatch):
    first, prev = run(PAGES, {}, T0, monkeypatch)
    r, prev = run({**PAGES, COUNCIL: COUNCIL_V2}, prev, T0 + timedelta(days=1), monkeypatch)
    lead = [i for i in r.items if i.kind == "leadership"]
    assert len(lead) == 1 and "Prasanna" in lead[0].snippet
    same, prev = run({**PAGES, COUNCIL: COUNCIL_V2}, prev, T0 + timedelta(days=2), monkeypatch)
    assert not same.items                          # nothing new the next day


def test_a_page_that_keeps_changing_is_held_back_then_reported_once(monkeypatch):
    first, prev = run(PAGES, {}, T0, monkeypatch)
    r1, prev = run({**PAGES, COUNCIL: COUNCIL_V2}, prev, T0 + timedelta(days=1), monkeypatch)
    assert len(r1.items) == 1
    # the very next day the page changes again: wait, keep the old snapshot, say why
    v3 = COUNCIL_V2.replace("CA Some Member", "CA Another Member").replace("CA Prasanna Kumar D", "CA New Person")
    r2, prev = run({**PAGES, COUNCIL: v3}, prev, T0 + timedelta(days=2), monkeypatch)
    assert not [i for i in r2.items if i.kind == "leadership"]
    assert "held back" in next(p for p in r2.pages if p["kind"] == "leadership")["message"]
    # once the quiet period is over the change is reported, not lost
    r3, prev = run({**PAGES, COUNCIL: v3}, prev, T0 + timedelta(days=9), monkeypatch)
    assert [i for i in r3.items if i.kind == "leadership" and "New Person" in i.snippet]


def test_same_change_keeps_the_same_id_so_flip_flopping_is_stored_once(monkeypatch):
    first, prev = run(PAGES, {}, T0, monkeypatch)
    a, prev = run({**PAGES, COUNCIL: COUNCIL_V2}, prev, T0 + timedelta(days=1), monkeypatch)
    back, prev = run(PAGES, prev, T0 + timedelta(days=9), monkeypatch)             # reverts after the quiet period
    again, prev = run({**PAGES, COUNCIL: COUNCIL_V2}, prev, T0 + timedelta(days=17), monkeypatch)
    ids = lambda res: [i.id for i in res.items if i.kind == "leadership"]
    assert ids(a) and ids(a) == ids(again) and ids(a) != ids(back)


def test_contact_changes_still_use_plain_text_comparison(monkeypatch):
    first, prev = run(PAGES, {}, T0, monkeypatch)
    r, prev = run({**PAGES, "https://www.icai.org/contact-us": CONTACT_V1.replace("+91 11 3989 3989", "+91 11 3011 0444")}, prev, T0 + timedelta(days=1), monkeypatch)
    assert [i.kind for i in r.items] == ["contact"]
