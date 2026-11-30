"""The same story printed by many outlets is saved once per organisation, and a story you removed does not come back."""
from collector import stories
from collector.common import Item, SourceResult, iso, now_utc
from collector.store import JsonStore

TITLES = [
    "ICAI's CA Prasanna Kumar D elected to IFAC Board",
    "CA Prasanna Kumar D Joins IFAC Board as Member",
    "ICAI Vice-President Prasanna Kumar D nominated to the IFAC Board - The Economic Times",
    "Prasanna Kumar D becomes IFAC board member",
    "Prasanna Kumar D appointed to IFAC Board: ICAI celebrates",
    "IFAC Board welcomes new members including Prasanna Kumar D",
    "CA Prasanna Kumar D to represent India on IFAC Board",
]


def item(i, title, pao="ifac", source="google_news", **kw):
    return Item(id=f"{pao}-{i}", pao_id=pao, source=source, title=title, url=f"https://x.test/{pao}/{i}", **kw)


def result(items, pao="ifac"):
    return SourceResult(pao_id=pao, source="google_news", items=items)


def test_one_story_from_many_outlets_is_kept_once(tmp_path):
    res = result([item(i, t) for i, t in enumerate(TITLES)])
    assert stories.drop_repeats(JsonStore(tmp_path / "s.json"), [res]) == len(TITLES) - 1
    assert [i.id for i in res.items] == ["ifac-0"]


def test_different_stories_are_all_kept(tmp_path):
    res = result([item(0, TITLES[0]), item(1, "IFAC announces new CEO"), item(2, "IFAC Board approves new strategy for 2027"),
                  item(3, "Prasanna Kumar D speaks at ICAI conference in Chennai")])
    assert stories.drop_repeats(JsonStore(tmp_path / "s.json"), [res]) == 0
    assert len(res.items) == 4


def test_a_story_you_removed_does_not_come_back(tmp_path):
    st = JsonStore(tmp_path / "s.json")
    st.data["items"]["old"] = dict(id="old", pao_id="ifac", source="google_news", title=TITLES[0], kind="news",
                                   first_seen_at=iso(now_utc()), removed_at=iso(now_utc()))
    res = result([item(1, TITLES[3]), item(2, TITLES[4])])
    assert stories.drop_repeats(st, [res]) == 2 and res.items == []


def test_each_organisation_keeps_its_own_copy(tmp_path):
    a, b = result([item(0, TITLES[0])], "ifac"), result([item(0, TITLES[1], "icai")], "icai")
    assert stories.drop_repeats(JsonStore(tmp_path / "s.json"), [a, b]) == 0


def test_old_stories_and_other_kinds_are_not_matched(tmp_path):
    st = JsonStore(tmp_path / "s.json")
    st.data["items"]["old"] = dict(id="old", pao_id="ifac", source="google_news", title=TITLES[0], kind="news",
                                   first_seen_at="2026-01-01T00:00:00+00:00")
    st.data["items"]["hidden"] = dict(id="hidden", pao_id="ifac", source="website", title=TITLES[1], kind="news",
                                      first_seen_at=iso(now_utc()), is_baseline=True)
    res = result([item(1, TITLES[3])])
    assert stories.drop_repeats(st, [res]) == 0          # too old, or only a hidden first-scan link
    email = SourceResult(pao_id="ifac", source="email", items=[item(5, TITLES[0], source="email"), item(6, TITLES[1], source="email")])
    assert stories.drop_repeats(st, [email]) == 0         # emails are never folded this way


def test_the_same_link_found_again_is_left_alone(tmp_path):
    st = JsonStore(tmp_path / "s.json")
    st.data["items"]["ifac-0"] = dict(id="ifac-0", pao_id="ifac", source="google_news", title=TITLES[0], kind="news",
                                      first_seen_at=iso(now_utc()))
    res = result([item(0, TITLES[0])])
    assert stories.drop_repeats(st, [res]) == 0 and len(res.items) == 1


def test_a_failing_database_never_stops_the_run():
    class Broken:
        def recent_story_titles(self, since):
            raise RuntimeError("boom")
    res = result([item(0, TITLES[0]), item(1, TITLES[1])])
    assert stories.drop_repeats(Broken(), [res]) == 0 and len(res.items) == 2
