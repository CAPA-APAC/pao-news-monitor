"""The privacy notice and terms of use open in a popup (web/legal.js). The links stay real links, so Ctrl-click, a new tab
and a browser without JavaScript still get the plain page. No frame is used: the security headers forbid framing."""
from pathlib import Path

WEB = Path(__file__).resolve().parent.parent / "web"
HTML = (WEB / "index.html").read_text(encoding="utf-8")
JS = (WEB / "legal.js").read_text(encoding="utf-8")
CSS = (WEB / "style.css").read_text(encoding="utf-8")


def test_popup_markup_and_script_are_loaded():
    assert '<dialog id="legal-dialog" class="legal" aria-labelledby="legal-title">' in HTML
    assert "data-legal-close" in HTML and 'id="legal-title"' in HTML
    assert '<script src="legal.js"></script>' in HTML


def test_links_still_work_without_the_popup():
    for page in ("privacy.html", "terms.html"):
        assert HTML.count(f'href="{page}" target="_blank" rel="noopener"') == 3        # sign-in card, agreement screen, account menu
    assert "e.metaKey || e.ctrlKey || e.shiftKey" in JS and "e.button !== 0" in JS      # open-in-new-tab gestures are left alone
    assert 'window.open(link.href, "_blank", "noopener")' in JS                         # offline: fall back to a tab


def test_popup_reads_the_same_page_and_never_frames_it():
    assert "<iframe" not in JS.replace('"script, style, iframe', "")                    # only mentioned in the remove-list
    assert "frame-ancestors 'none'" in (WEB / "_headers").read_text(encoding="utf-8")
    assert 'u.origin === location.origin' in JS                                         # this site's own pages only
    assert 'main.querySelectorAll("script, style, iframe, object, embed, link, form, input, button").forEach((n) => n.remove())' in JS
    assert "/^on/i.test(at.name)" in JS                                                 # inline handlers dropped


def test_popup_is_a_sheet_on_phones_and_has_three_ways_out():
    assert "dialog.legal[open] { display: flex; flex-direction: column; }" in CSS
    assert "border-radius: 16px 16px 0 0" in CSS.split("dialog.legal { width: 100%")[1].split("}")[0]
    assert "e.target === dlg" in JS and "[data-legal-close]" in JS                      # backdrop and Close button; Esc comes with <dialog>
