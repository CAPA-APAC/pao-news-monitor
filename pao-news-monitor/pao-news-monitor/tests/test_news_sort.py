"""News tab sort: By PAO (A-Z) is the default, Newest and Oldest still work, and the choice is remembered."""
from pathlib import Path

APP = (Path(__file__).resolve().parent.parent / "web" / "app.js").read_text()


def test_sort_choices_and_default():
    assert 'sort: "pao"' in APP
    assert '["pao", "By PAO (A-Z)"], ["new", "Newest"], ["old", "Oldest"]' in APP


def test_groups_are_alphabetical_by_pao_when_sorted_by_pao():
    assert 'if (state.sort === "pao") groups.sort(' in APP and "localeCompare" in APP[APP.index('state.sort === "pao") groups.sort('):][:260]


def test_choice_is_remembered_and_validated():
    assert "sortOk(el.value) ? el.value" in APP and "if (sortOk(v)) state.sort = v" in APP


def test_expand_all_and_collapse_all_is_one_toggle_button():
    app = (Path(__file__).resolve().parent.parent / "web" / "app.js").read_text(encoding="utf-8")
    assert "data-grp-toggle" in app and "syncGrpToggle" in app
    assert 'data-grp-all="open"' not in app    # the two old buttons are gone
    assert "closedGrps.add(d.dataset.grp)" in app and "closedGrps.delete(d.dataset.grp)" in app
