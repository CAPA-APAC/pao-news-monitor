"""Ask AI item selection for "who is collaborating?": real interactions (visits, MoUs, congresses) must be picked
ahead of unrelated recent items, and the answer rules must forbid one empty row per item. Runs select.ts with Node."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

FN = Path(__file__).resolve().parent.parent / "supabase" / "functions" / "ask-ai"
INDEX = (FN / "index.ts").read_text()

SCRIPT = """
import { pickForTopic, isCollaborationQuestion } from "%s";
const mk = (id, title, pao = "x") => ({ id, pao_id: pao, title, source: "s", published_at: "2026-11-01", relevance: "medium" });
const pool = [mk("1", "Webinar on poor practices"), mk("2", "Ethics playbook released"), mk("3", "ACCA delegation visits ICAN in Kathmandu", "ican"),
  mk("4", "WCOA 2026 co-hosted by PICPA and IFAC", "picpa"), mk("5", "Budget submission lodged", "cpa"), mk("6", "MoU signed between ICAI and CA Sri Lanka", "icai")];
console.log(JSON.stringify({ picked: pickForTopic(pool, "who is collaborating and where?", 3).map((i) => i.id).sort(),
  yes: isCollaborationQuestion("who is collaborating and where?"), also: isCollaborationQuestion("Any MoU signed lately?"), no: isCollaborationQuestion("what is new on AI?") }));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_collaboration_question_picks_real_interactions():
    r = subprocess.run(["node", "--experimental-strip-types", "--no-warnings", "--input-type=module", "-e", SCRIPT % (FN / "select.ts")],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert out["picked"] == ["3", "4", "6"]
    assert out["yes"] and out["also"] and not out["no"]


def test_collaboration_rules_are_in_both_prompts():
    assert INDEX.count("COLLABORATION_QUESTION_RULES") == 3          # defined once, used for region and one PAO
    assert 'never write "no external partner named"' in INDEX
