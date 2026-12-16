"""Admin tab, AI usage: "What it was for" and "Model" are collapsible (closed to start with), each says how many rows
are inside, and redrawing for another period keeps them as the admin left them."""
import re
from pathlib import Path

WEB = Path(__file__).resolve().parent.parent / "web"
HTML = (WEB / "index.html").read_text(encoding="utf-8")
APP = (WEB / "app.js").read_text(encoding="utf-8")


def test_both_tables_sit_in_closed_folds():
    for table, title in (("us-feature", "What it was for"), ("us-model", "Model")):
        m = re.search(rf'<details class="status-fold usage-fold">\s*<summary><h3>{title}</h3><span class="muted small" id="{table}-n"></span></summary>\s*'
                      rf'<div class="table-wrap"><table class="grid" id="{table}"></table></div>\s*</details>', HTML)
        assert m, title                          # no "open" attribute: closed to start with


def test_redraw_only_touches_the_tables_so_open_folds_stay_open():
    assert '$(n).textContent = `${$(t).querySelectorAll("tbody tr").length} listed`' in APP
    assert APP.count('"#us-feature-n", "#us-model-n"]) $(id).innerHTML = ""') == 2      # cleared along with the tables when there is no data
    assert "usage-fold" in HTML.split('id="us-model"')[1].split("</details>")[1]          # the price note folds the same way
