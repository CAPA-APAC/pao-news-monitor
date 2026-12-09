"""The AI repeat check: hides extra copies of one story, never what you rated, remembers what you dismissed."""
from collector import ai_repeats
from collector.common import iso, now_utc
from collector.store import JsonStore

NOW = now_utc()


class FakeChain:
    def __init__(self, answers):
        self.answers, self.calls = list(answers), []

    def chain(self, kind):
        return [("fake:model", "u", "k", "model")]

    def ask(self, kind, system, user, **kw):
        self.calls.append(user)
        return self.answers.pop(0), "fake:model"


def row(i, title, pao="kicpa", **kw):
    base = dict(id=f"{pao}-{i}", pao_id=pao, source="google_news", source_name=f"outlet{i}", title=title, kind="news",
                first_seen_at=iso(NOW), published_at=iso(NOW), is_baseline=False)
    base.update(kw)
    return base


def store_with(tmp_path, rows):
    s = JsonStore(tmp_path / "s.json")
    s.data["items"] = {r["id"]: r for r in rows}
    return s


def removed(s):
    return sorted(i for i, r in s.data["items"].items() if r.get("removed_at"))


# ---- which copies go (no AI) ----
def test_the_best_copy_stays_the_rest_are_hidden():
    a, b, c = row(1, "x", ai_relevance="medium"), row(2, "x", ai_relevance="high"), row(3, "x", ai_relevance="low")
    assert sorted(ai_repeats.plan([a, b, c])) == ["kicpa-1", "kicpa-3"]


def test_what_you_rated_is_never_hidden():
    a, b, c = row(1, "x", relevance="high"), row(2, "x", ai_relevance="high"), row(3, "x", relevance="low")
    assert ai_repeats.plan([a, b, c]) == ["kicpa-2"]


def test_a_story_you_removed_takes_every_other_copy_with_it():
    gone = row(1, "x", removed_at=iso(NOW), removed_by="me@capa.org")
    assert sorted(ai_repeats.plan([gone, row(2, "x"), row(3, "x", ai_relevance="high")])) == ["kicpa-2", "kicpa-3"]


def test_a_story_rated_no_relevance_takes_the_other_copies_with_it():
    assert ai_repeats.plan([row(1, "x", relevance="none"), row(2, "x"), row(3, "x", relevance="high")]) == ["kicpa-2"]


def test_a_copy_the_ai_hid_before_does_not_count_as_dealt_with():
    hidden = row(1, "x", removed_at=iso(NOW), removed_by=ai_repeats.REMOVED_BY)
    assert ai_repeats.plan([hidden, row(2, "x")]) == []


def test_an_unreadable_or_silly_answer_is_ignored():
    assert ai_repeats.parse_groups("I cannot help with that", 5) is None
    assert ai_repeats.parse_groups("[[1,2],[2,3],[9,10],[4],\"x\"]", 5) == [[0, 1]]      # reused / out-of-range numbers dropped
    assert ai_repeats.parse_groups("```json\n[[1, 3, 4]]\n```", 5) == [[0, 2, 3]]


# ---- the whole step ----
def test_sweep_hides_the_copies_the_ai_finds(tmp_path):
    s = store_with(tmp_path, [row(1, "KICPA gives exam takers free AI tools"), row(2, "Free AI tools for CPA test takers: KICPA"),
                              row(3, "KICPA elects new president"), row(4, "한공회, 수험생에 AI 도구 무료 제공")])
    chain = FakeChain(["[[1,2,4]]"])
    note = ai_repeats.sweep(s, chain, NOW)
    assert len(removed(s)) == 2 and "hid 2" in note
    assert "kicpa-3" not in removed(s)
    assert all(s.data["items"][i]["removed_by"] == ai_repeats.REMOVED_BY for i in removed(s))
    assert "KICPA elects new president" in chain.calls[0]


def test_sweep_leaves_organisations_without_anything_new_alone(tmp_path):
    old = iso(NOW.replace(year=NOW.year - 1))
    s = store_with(tmp_path, [row(1, "a", first_seen_at=old), row(2, "b", first_seen_at=old)])
    assert ai_repeats.sweep(s, FakeChain([]), NOW) == "AI repeat check: nothing new to check"


def test_sweep_ignores_emails_and_leadership_notices(tmp_path):
    s = store_with(tmp_path, [row(1, "same", source="email"), row(2, "same", kind="leadership"), row(3, "same", is_baseline=True)])
    assert ai_repeats.sweep(s, FakeChain([]), NOW) == "AI repeat check: nothing new to check"


def test_no_ai_key_or_no_answer_changes_nothing(tmp_path):
    s = store_with(tmp_path, [row(1, "a"), row(2, "a")])

    class NoKey(FakeChain):
        def chain(self, kind):
            return []

    assert "no AI key" in ai_repeats.sweep(s, NoKey([]), NOW) and removed(s) == []

    class Down(FakeChain):
        def ask(self, *a, **k):
            raise ai_repeats.AIUnavailable("quota")

    note = ai_repeats.sweep(s, Down([]), NOW)
    assert removed(s) == [] and "stopped early" in note


def test_a_broken_store_never_fails_the_run(tmp_path):
    class Broken(JsonStore):
        def items_for_story_check(self, since):
            raise RuntimeError("boom")

    assert ai_repeats.sweep(Broken(tmp_path / "s.json"), FakeChain([]), NOW).startswith("AI repeat check: skipped")


def test_the_ai_compares_summaries_when_there_are_some_and_headlines_otherwise(tmp_path):
    s = store_with(tmp_path, [row(1, "Headline A", ai_summary="KICPA offers exam takers free AI study tools."),
                              row(2, "한공회, 수험생에 AI 도구 무료 제공", ai_summary="KICPA offers exam takers free AI study tools."),
                              row(3, "Old headline without a summary")])
    chain = FakeChain(["[[1,2]]"])
    ai_repeats.sweep(s, chain, NOW)
    user = chain.calls[0]
    assert user.count("KICPA offers exam takers free AI study tools.") == 2
    assert "Old headline without a summary" in user and "Headline A" not in user
    assert len(removed(s)) == 1


def test_only_the_last_two_weeks_and_sixty_items_are_shown():
    assert ai_repeats.CONTEXT_DAYS == 14 and ai_repeats.MAX_ITEMS == 60
