"""Select mode -> "Select repeats" (web/same-story.js). Runs the real JavaScript with Node."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

JS = Path(__file__).resolve().parent.parent / "web" / "same-story.js"
pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="Node.js not installed")

TITLES = [
    "ICAI's CA Prasanna Kumar D elected to IFAC Board",
    "CA Prasanna Kumar D Joins IFAC Board as Member",
    "ICAI Vice-President Prasanna Kumar D nominated to the IFAC Board - The Economic Times",
    "Prasanna Kumar D becomes IFAC board member",
    "Prasanna Kumar D appointed to IFAC Board: ICAI celebrates",
    "CA Prasanna Kumar D to represent India on IFAC Board",
]


def repeats(items):
    script = f"const S = require({json.dumps(str(JS))}); console.log(JSON.stringify(S.repeats({json.dumps(items)})))"
    out = subprocess.run(["node", "-e", script], capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


def it(i, title, pao="icai", **kw):
    return {"id": f"{pao}{i}", "pao_id": pao, "title": title, "source": "google_news", "published_at": f"2026-11-{10 + i:02d}T00:00:00Z", **kw}


def test_copies_are_ticked_and_the_newest_is_kept():
    ids = repeats([it(i, t) for i, t in enumerate(TITLES)])
    assert sorted(ids) == sorted(f"icai{i}" for i in range(len(TITLES) - 1))      # icai5 is the newest


def test_the_one_you_rated_is_kept_and_other_ratings_are_respected():
    items = [it(i, t) for i, t in enumerate(TITLES)]
    items[1]["relevance"] = "high"            # your pick
    items[3]["relevance"] = "medium"          # also rated: never ticked
    assert sorted(repeats(items)) == ["icai0", "icai2", "icai4", "icai5"]


def test_other_stories_organisations_and_notices_are_left_alone():
    items = [it(0, TITLES[0]), it(1, "IFAC announces new CEO"), it(2, TITLES[1], pao="ifac"),
             it(3, TITLES[2], kind="leadership"), it(4, "Leadership changed on website: + CA Prasanna Kumar D | Vice-President", source="page_watch")]
    assert repeats(items) == []
