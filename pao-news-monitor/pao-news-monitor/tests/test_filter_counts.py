"""News tab: relevance is its own filter, so the All / To review / Reviewed tab numbers follow it and clicking a tab
keeps it (before, "High only" lived in the same list as the tabs: the numbers ignored it and a click on a tab cleared it).
Checked by hand in the demo page; these guard the wiring."""
import re
from pathlib import Path

WEB = Path(__file__).resolve().parent.parent / "web"
HTML = (WEB / "index.html").read_text(encoding="utf-8")
APP = (WEB / "app.js").read_text(encoding="utf-8")


def options(select_id):
    block = re.search(rf'<select id="{select_id}">(.*?)</select>', HTML, re.S).group(1)
    return re.findall(r'<option value="([^"]+)"', block)


def test_relevance_has_its_own_list_and_show_keeps_the_review_states():
    assert options("f-rel") == ["any", "high_med", "high", "medium", "low", "none"]
    show = options("f-status")
    assert {"hide_not", "unreviewed", "reviewed", "all", "removed"} <= set(show)
    assert not ({"high_med", "high", "medium", "low", "none"} & set(show))     # no longer mixed in with the tabs


def test_tab_numbers_follow_the_relevance_and_a_tab_click_keeps_it():
    assert 'rel: $("#f-rel").value' in APP
    assert 'const free = { ...f, status: "all" }' in APP                       # every filter but the tab, so relevance is included
    click = re.search(r'if \(seg\) \{([^}]*)\}', APP).group(1)
    assert '$("#f-status").value = seg.dataset.seg' in click and "#f-rel" not in click   # the tab sets only the review state
    assert '"#f-rel"' in APP.split('for (const el of [', 1)[1].split("]", 1)[0]          # changing it redraws and saves


def test_old_saved_filters_move_to_the_new_list_and_the_header_names_the_relevance():
    assert 'f.rel = f.status; f.status = "hide_not"' in APP
    assert "scopeLabel(f)" in APP and "High only" in APP
    assert 'f.rel && f.rel !== "any" ? 1 : 0' in APP                           # the Filters button counts it
