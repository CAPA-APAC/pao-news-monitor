"""The brief is weekly: Mondays 12:00 Malaysia time, covering 7 days (supabase/update-32.sql). Collect news stays daily."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WF = ROOT.parent.parent / ".github" / "workflows" / "brief.yml"
U31 = (ROOT / "supabase" / "update-31.sql").read_text(encoding="utf-8")
U32 = (ROOT / "supabase" / "update-32.sql").read_text(encoding="utf-8")


def test_supabase_starts_the_brief_on_mondays_at_noon_malaysia_time():
    assert "cron.schedule('pao-brief', '0 4 * * 1'" in U32                      # 04:00 UTC Monday = 12:00 Malaysia (UTC+8)
    assert "cron.unschedule('pao-brief')" in U32 and "pao-collect" not in U32.replace("Collect news", "")   # collect is left alone
    assert "cron.schedule('pao-collect', '0 21 * * *'" in U31                   # still every day at 05:00


def test_workflow_covers_seven_days_by_default_and_has_no_timer_of_its_own():
    text = WF.read_text(encoding="utf-8")
    assert not re.search(r"^\s*schedule:", text, re.M)
    assert re.search(r'days:\s*\n\s*description:[^\n]*\n\s*required: false\n\s*default: "7"', text)
    assert "github.event.inputs.days || '7'" in text


def test_site_and_docs_say_weekly():
    for path, old, new in (("web/index.html", "every day at about 12 noon", "every Monday at about 12 noon"),
                           ("web/brief.js", "every day at noon", "every Monday at noon"),
                           ("README.md", "## Daily brief", "## Weekly brief")):
        text = (ROOT / path).read_text(encoding="utf-8")
        assert old not in text and new in text, path
