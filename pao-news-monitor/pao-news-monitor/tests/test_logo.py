"""The header logo (CAPA 70th anniversary) comes in two files: black lettering for light mode, white lettering for dark mode."""
import struct
from pathlib import Path

WEB = Path(__file__).resolve().parent.parent / "web"


def png_size(path):
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    return struct.unpack(">II", data[16:24])


def test_both_logo_files_exist_and_match_in_size():
    light, dark = WEB / "capa-logo.png", WEB / "capa-logo-dark.png"
    assert png_size(light) == png_size(dark) == (800, 155)
    assert light.stat().st_size < 60_000 and dark.stat().st_size < 60_000       # a header image loaded on every visit


def test_pages_pick_the_logo_by_colour_scheme_and_no_white_plate_is_left():
    for page in ("index.html", "ocr.html"):
        html = (WEB / page).read_text(encoding="utf-8")
        assert '<source media="(prefers-color-scheme: dark)" srcset="capa-logo-dark.png">' in html, page
        assert 'src="capa-logo.png"' in html and 'width="206" height="40"' in html, page
    css = (WEB / "style.css").read_text(encoding="utf-8")
    assert "background: #fff; padding: 4px 8px" not in css                          # the old plate behind black lettering on dark
