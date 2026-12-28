"""No green or teal on anything you can click; and the News date calendar keeps its buttons in place under the mouse."""
import colorsys
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
CSS = (WEB / "style.css").read_text(encoding="utf-8")
APP = (WEB / "app.js").read_text(encoding="utf-8")


def greenish(hexcode):
    r, g, b = (int(hexcode[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, _, s = colorsys.rgb_to_hls(r, g, b)
    return 75 <= h * 360 <= 200 and s > .12


def test_the_only_greens_are_the_ok_lights():
    css = re.sub(r"--ok: #[0-9a-fA-F]{6};", "", CSS)
    assert [h for h in re.findall(r"#[0-9a-fA-F]{6}\b", css) if greenish(h)] == []
    users = [line.split("{")[0].strip() for line in CSS.splitlines() if "var(--ok)" in line]
    assert users == [".dot.ok", ".chip.ok"]


def test_pages_scripts_and_emails_have_no_green():
    for p in [*WEB.glob("*.js"), *WEB.glob("*.html"), ROOT / "collector" / "send_brief.py"]:
        assert [h for h in re.findall(r"#[0-9a-fA-F]{6}\b", p.read_text(encoding="utf-8")) if greenish(h)] == [], p.name


def test_calendar_hover_recolours_instead_of_rebuilding():
    hover = APP.split('$("#cal-months").addEventListener("mouseover"')[1].split("});")[0]
    assert "paintRange()" in hover and "renderCalendar" not in hover
    assert "press.dragging" in APP                                            # press and drag picks a range
    assert "if (needMore) { renderCalendar(); reload(); }" in APP         # the new dates show before older items arrive
