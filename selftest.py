"""Run: python selftest.py
Checks 2,000 random runs (all case packs, 5 and 6 investigators), every ability, and full pipeline runs."""
import os
import random
import re
import subprocess
import sys
import tempfile
from collections import defaultdict
from datetime import datetime

import abilities
import game_config as g
from abilities import ABILITIES, use_ability
from archivist import render_archivist_file
from build_day5_reveal import render_reveal, render_scorecard
from build_master_schedule import get_public_drops
from dossiers import intel_leads, render_dossier
from scenario import HUMAN_ROLES, build_scenario, twist_text
from skin import list_cases

HERE = os.getcwd()
SIX = g.PLAYERS + [{"name": "Extra Player", "phone": ""}]
BAD = re.compile(r"<<|>>|[{}]|None")
seen = defaultdict(set)
cases = list_cases()
assert len(cases) >= 4, cases

ARG = {"id": "#1", "time": "23:10", None: None}
with tempfile.TemporaryDirectory() as tmp:
    os.chdir(tmp)
    n = 0
    for players in (g.PLAYERS, SIX):
        for case in cases:
            for seed in range(250):
                n += 1
                s = build_scenario(players, g.ARCHIVIST_NAME, random.Random(seed), case_id=case)
                v, ids = s["variants"], s["ids"]
                assert len(set(ids.values())) == len(players) == len(ids)
                assert s["voters"] == len(players) - 1 and s["majority"] == s["voters"] // 2 + 1
                assert sum([v["wifi_owner"] == "killer", v["coaster_owner"] == "killer", v["glove_by"] == "killer"]) <= 2
                assert not (v["opener2"] == "killer" and v["decoy"] == "checker")
                taps = defaultdict(int)
                for e in s["door1_log"]:
                    if e["kind"] == "tap":
                        taps[e["value"]] += 1
                assert sum(1 for r in ids if taps[ids[r]] == 0) == 1 and taps[ids["router"]] == 0
                assert [r for r in ids if taps[ids[r]] == 1] == ([] if v["decoy"] == "none" else [v["decoy"]])
                texts = [render_dossier(r, s) for r in HUMAN_ROLES if r in ids]
                texts += [render_reveal(s), render_scorecard(s), render_archivist_file(s), twist_text(s)]
                texts += [d["message"] for d in get_public_drops(datetime(2026, 12, 7), s)]
                texts += [l["text"] for l in intel_leads(s)]
                for t in texts:
                    assert not BAD.search(t), (case, seed, BAD.search(t).group(0), t[:80])
                # abilities: every one resolves, is system-true where checkable, and respects limits
                if seed < 20:
                    for role, abs_ in ABILITIES.items():
                        if role not in ids:
                            continue
                        name = s["players"][role]["name"]
                        for a in abs_:
                            arg = ARG[a["arg"]]
                            if a["key"] in ("misdirect", "trace"):
                                arg = ids["checker"] if a["key"] == "misdirect" else ids["killer"]
                            r = use_ability(s, name, a["key"], arg, day="2026-12-08", rng=random.Random(seed))
                            assert not BAD.search(r["reply"]), (case, a["key"], r["reply"])
                            if a["key"] == "trace":
                                assert ("*YES*" in r["reply"]) == (v["wifi_owner"] == "killer")
                            if a["key"] == "misdirect":
                                got = {n_ for n_, _, _ in r["tips"]}
                                assert len(got) == 2 and s["players"]["killer"]["name"] not in got and g.ARCHIVIST_NAME not in got
                            try:
                                use_ability(s, name, a["key"], arg, day="2026-12-08")
                                raise AssertionError("ability reuse allowed")
                            except ValueError:
                                pass
                            if a["limit"] == "day":  # new day refreshes
                                use_ability(s, name, a["key"], arg, day="2026-12-09", rng=random.Random(1))
                    os.remove("ability_log.json")
                for k in ("wifi_owner", "coaster_owner", "glove_by", "decoy", "opener2"):
                    seen[k].add(v[k])
                seen["twist"].add(s["twist"])
    os.chdir(HERE)
print(f"{n} runs OK across cases: {', '.join(cases)}")
for k, vals in seen.items():
    assert len(vals) >= 3 or k in ("decoy", "twist"), k
    print(f"  {k}: {sorted(vals)}")

# full pipeline per case, in a fresh folder, including the CLI tools
import shutil
for count, case in ((6, cases[0]), (7, cases[1]), (6, cases[2]), (6, cases[3])):
    with tempfile.TemporaryDirectory() as d:
        for f in os.listdir(HERE):
            if f.endswith(".py") or f.endswith(".md"):
                shutil.copy(f, d)
        shutil.copytree("cases", os.path.join(d, "cases"))
        if count == 7:
            open(os.path.join(d, "game_config.py"), "a").write('\nPLAYERS.append({"name": "Extra Player", "phone": "+447700900123"})\n')
        run = lambda *a: subprocess.run([sys.executable, *a], cwd=d, capture_output=True, text=True, check=True).stdout
        run("start_fresh_game.py", "--seed", "3", "--case", case, "--start-date", "2026-12-07")
        run("wrap_up_day5.py")
        out = run("dispatch_due_batch.py", "--cutoff", "2026-12-12 23:59", "--preview")
        humans = count - 1
        assert f"{9 + 6 + 3 + 1 + humans + 7 + 1} drop(s)" in out, out
        import json
        sc = json.load(open(os.path.join(d, "scenario.json"), encoding="utf-8"))
        who = sc["players"]["router"]["name"]
        out = run("ability.py", "use", who, "trace", sc["ids"]["killer"], "--preview")
        assert "SIGNAL TRACE" in out and "[PREVIEW" in out, out
        assert "OK" in run("case_tools.py", "check", case) or "Case OK." in run("case_tools.py", "check", case)
print("ALL CHECKS PASSED")
