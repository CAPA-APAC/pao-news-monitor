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


DEDUPE = """
import { dedupe, storyKey } from "%s";
const mk = (id, title, pao = "x") => ({ id, pao_id: pao, title, source: "s" });
const kept = dedupe([mk("1", "IPA warns of scams"), mk("2", "IPA warns of scams - Accountants Daily"), mk("3", "IPA warns of scams | The Australian"),
  mk("4", "Budget 2026 - what accountants need to know"), mk("5", "Budget 2026 - what members should do"), mk("6", "IPA warns of scams", "other")]);
console.log(JSON.stringify({ kept: kept.map((i) => i.id).sort(), key: storyKey("Breach hits HKICPA - Reuters") }));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_same_headline_from_two_feeds_counts_once():
    r = subprocess.run(["node", "--experimental-strip-types", "--no-warnings", "--input-type=module", "-e", DEDUPE % (FN / "select.ts")],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout.strip().splitlines()[-1])
    # ids 1-3 are one story; 4 and 5 are different stories that only share a start; 6 is another organisation
    assert len(out["kept"]) == 4 and "4" in out["kept"] and "5" in out["kept"] and "6" in out["kept"]
    assert out["key"] == "breach hits hkicpa"


def test_prompt_forbids_notes_about_repeats_and_one_cell_rows():
    assert "Never add a row, line or note about repeats or duplicates" in INDEX
    assert "never in a one-cell row" in INDEX
    assert "ai-tnote" in (FN.parent.parent.parent / "web" / "ask-ai.js").read_text()


VACPA = """
import { pickForTopic } from "%s";
const mk = (id, title, rel, day, pao = "x") => ({ id, pao_id: pao, title, source: "s", published_at: `2026-12-${day}`, relevance: rel });
const pool = [mk("v", "VACPA STRENGTHEN INTERNATIONAL COOPERATION AT IFAC, CAPA AND WCOA 2026 CAREER EVENTS IN KOREA", "medium", "01", "vacpa")];
for (let i = 0; i < 12; i++) pool.push(mk("c" + i, `Annual conference notice ${i}`, "high", "1" + (i %% 9), "p" + i));
console.log(JSON.stringify(pickForTopic(pool, "who is collaborating and where?", 3).map((i) => i.id)));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_a_plain_cooperation_headline_beats_conference_notices():
    r = subprocess.run(["node", "--experimental-strip-types", "--no-warnings", "--input-type=module", "-e", VACPA % (FN / "select.ts")],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    assert "v" in json.loads(r.stdout.strip().splitlines()[-1])


# ---- simultaneous questions: spread over the providers, recognise repeats (balance.ts) ----
BALANCE = """
import { orderSteps, normalizeQuestion, estimateTokens, sha256 } from "%s";
const steps = [{ model: "gptoss", perMin: 8000 }, { model: "llama", perMin: 12000 }, { model: "gemini", perMin: 15000 }, { model: "cf", perMin: 15000 }, { model: "or", perMin: 15000 }];
const est = 7000, recent = {}, first = [];
for (let q = 0; q < 7; q++) {            // seven questions started in the same minute
  const order = orderSteps(steps, recent, est);
  first.push(order[0].model);
  recent[order[0].model] = (recent[order[0].model] ?? 0) + est;
}
const idle = orderSteps(steps, {}, est).map((s) => s.model);
const allFull = orderSteps(steps, { gptoss: 9000, llama: 20000, gemini: 15000, cf: 30000, or: 15000 }, est).map((s) => s.model);
console.log(JSON.stringify({ first, idle, allFull, n1: normalizeQuestion("  Who is Collaborating?? "), n2: normalizeQuestion("who is collaborating"),
  tok: estimateTokens([{ content: "x".repeat(3500) }], 1000) > 2000, same: (await sha256("a")) === (await sha256("a")), diff: (await sha256("a")) !== (await sha256("b")) }));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_simultaneous_questions_go_to_different_providers():
    r = subprocess.run(["node", "--experimental-strip-types", "--no-warnings", "--input-type=module", "-e", BALANCE % (FN / "balance.ts")],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert out["idle"][0] == "gptoss"                                   # normally the best one first
    assert out["first"][:3] == ["gptoss", "llama", "gemini"]            # the next ones do not queue behind it
    assert len(set(out["first"])) >= 4                                  # seven at once reach at least four different providers
    assert sorted(out["allFull"]) == ["cf", "gemini", "gptoss", "llama", "or"]   # nothing is ever dropped; least busy first
    assert out["allFull"][0] in ("or", "gemini")
    assert out["n1"] == out["n2"] == "who is collaborating" and out["tok"] and out["same"] and out["diff"]


def test_ask_ai_function_guards_repeats_and_other_peoples_threads():
    assert '"ask_ai_calls"' in INDEX and "You already have this question running" in INDEX
    assert "belongs to someone else" in INDEX and 'rpc("is_admin")' in INDEX
    assert '"ask_ai_cache"' in INDEX and "if (!thread && !cached)" in INDEX          # only a first question is shared, never a follow-up
    assert "orderSteps(chain(env)" in INDEX
