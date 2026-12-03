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


# one press release (KICPA gives exam takers free AI tools) printed by many Korean outlets, stored in Korean
KOREAN = [
    "한국공인회계사회, 예비 회계사·수험생에 AI 도구 무료 제공",
    "공인회계사회 회계·세무 AI 교육 확대…수험생에 AI 도구 무료 지원",
    "한국공인회계사회, 회계·세무 자격시험 응시자에 AI 도구 무료 제공",
    "한공회, 자체 개발 AI 서비스 이용 범위 확대",
    "한국공인회계사회 수험생 AI 도구 무료 제공 시작",
]


def test_korean_copies_of_one_story_are_kept_once(tmp_path):
    res = result([item(i, t, pao="kicpa") for i, t in enumerate(KOREAN)], "kicpa")
    assert stories.drop_repeats(JsonStore(tmp_path / "s.json"), [res]) == 3
    assert [i.id for i in res.items] == ["kicpa-0", "kicpa-3"]     # the shorter AI-services headline is a different angle


def test_different_korean_stories_are_all_kept(tmp_path):
    res = result([item(0, KOREAN[0], pao="kicpa"), item(1, "한국공인회계사회, 신임 회장 선출…임기 3년 시작", pao="kicpa"),
                  item(2, "한국공인회계사회 회계감사기준 개정안 공청회 개최", pao="kicpa"),
                  item(3, "한국공인회계사회, 지속가능성 공시 기준 세미나 개최", pao="kicpa")], "kicpa")
    assert stories.drop_repeats(JsonStore(tmp_path / "s.json"), [res]) == 0


def test_japanese_copies_are_kept_once(tmp_path):
    res = result([item(0, "日本公認会計士協会、会計士試験の受験者にAIツールを無料提供", pao="jicpa"),
                  item(1, "公認会計士協会が試験受験者へAIツール無料提供を開始", pao="jicpa"),
                  item(2, "日本公認会計士協会 新会長に就任 任期3年", pao="jicpa")], "jicpa")
    assert stories.drop_repeats(JsonStore(tmp_path / "s.json"), [res]) == 1
