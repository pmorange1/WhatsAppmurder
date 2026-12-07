import json
from datetime import datetime, timedelta
from pathlib import Path

from dossiers import WIFI_REASON, wifi_window
from skin import sk
from archivist import win_check


def infer_day5_date(schedule):
    dates = sorted({e["send_at"][:10] for e in schedule if e.get("send_at")})
    base = datetime.strptime(dates[0], "%Y-%m-%d") if dates else datetime.now()
    return (base + timedelta(days=4)).strftime("%Y-%m-%d")


def _h(s, role):
    return f"*{s['ids'][role]}* ({s['players'][role]['name']})"


def render_reveal(s):
    v, h = s["variants"], lambda r: _h(s, r)
    K, T, D, C, S, R = (h(r) for r in ("killer", "kitty", "donor", "checker", "skimmer", "router"))
    wa, wb = wifi_window(s)
    scout = v["opener2"] == "killer"
    when = v["entry_time"]
    cue = f"{C} tapped {'in' if scout else 'out'} at `{when}`"
    if v["entry_method"] == "coaster":
        door1 = f"After {cue}, {K} wedged the heavy oak door with a *folded black silicone coaster*, entering with zero Door 1 tap, then left behind {T} at `23:20`."
    else:
        door1 = f"After {cue}, {K} caught the door by hand before its 3s auto-lock, entering with zero Door 1 tap and no tool, then left behind {T} at `23:20`."
    pair = {"kitty": T, "skimmer": S, "killer": K}[v["opener2"]]
    co = {"killer": f"{K}'s, wedged under Door 1 after `23:12`.",
          "kitty": f"{T}'s, planted at `23:20` as misdirection.",
          "checker": f"{C}'s, used at `23:08` to prop Door 1 and forgotten.",
          "skimmer": f"{S}'s, used at `23:06` to prop Door 1 and forgotten."}[v["coaster_owner"]]
    gl = {"kitty": f"{T}'s own glove, torn at the swap.",
          "killer": f"planted by {K} using gloves lifted from {T}'s coat.",
          "router": f"planted by {R} at `21:40` using a glove lifted from {T}'s coat."}[v["glove_by"]]
    wowner = v["wifi_owner"]
    taps = f"{R} never used Door 1."
    if v["decoy"] == "donor":
        taps += f" {D} has one tap because they left on {K}'s `23:04` tap."
    elif v["decoy"] == "checker":
        taps += f" {C} has one tap because they followed {S} through at `23:06`."
    text = (
        "*<<title>> — FINAL CASE REVEAL*\n\n"
        "Submissions are locked. Here is the complete reconstruction of what happened at <<venue>>.\n\n"
        "*1. THE KILLER & MOTIVE*\n"
        f"• *Killer:* {K}\n"
        "• *Motive:* <<victim>> had uncovered <<fraud_amount>> in <<fraud_long>> and planned to expose the killer <<expose_long>>.\n\n"
        "*2. THE DOOR 1 & DOOR 2 BYPASS*\n"
        f"• *Door 1:* {door1}\n"
        f"• *Door 2:* {K} already held *<<pin_inner>> (882)* and obtained *<<pin_host>> (419)* from {D} at `23:03` in the <<hall_short>>, allowing a solo unlock at `23:14`." + (f" {K} had also typed the <<pin_inner>> beside {C} at `23:10` to scout, then stayed hidden." if scout else "") + "\n\n"
        "*3. POISON & EXACT TIMELINE*\n"
        "• <<victim>> poured <<his>> <<drink_plain>> from a clean <<vessel>> upstairs at `22:58` and stayed on a call until `23:12`.\n"
        f"• During the `23:05–23:17` camera blackout, {K} entered at `23:14` (Door 2 chime, single light footsteps, glass clink on <<victim>>'s phone mic) and dropped concentrated *<<poison>>* directly into <<victim>>'s glass.\n"
        "• Death followed within 3–4 minutes; <<victim>> was found at `23:40`.\n\n"
        "*4. THE EVIDENCE, EXPLAINED*\n"
        f"• *Wi-Fi gap:* {h(wowner)}, `{wa}`–`{wb}`: {WIFI_REASON[wowner]}.\n"
        f"• *Silicone coaster:* {co}\n"
        f"• *Glove finger:* {gl}\n"
        f"• *Door 1 taps:* {taps}\n"
        f"• *Door 2 at `23:10`:* {C} (<<pin_host>>) and {pair} (<<pin_inner>>), two slow typists.\n\n"
        "*5. THE SIDE-CRIMES EXPOSED*\n"
        f"• {T}: Swapped the *<<cash>> <<cash_name>>* for strips of *<<newspaper>>* when Door 2 opened at `23:10`.\n"
        f"• {D}: Traded *<<pin_host>> (419)* to {K} at `23:03` in exchange for deleting a <<leverage>>.\n"
        f"• {C}: Went downstairs during the blackout and helped unlock Door 2 at `23:10`.\n"
        f"• {S} (the Archivist): Skimmed *<<skim>> of <<skim_source>>* and retrieved it from the <<stash>> during the blackout.\n"
        f"• {R}: Pressed the hallway router reset pinhole with a paperclip at `23:05` to drop the <<camera>> during a file transfer.\n"
        + (f"• {h('bystander')}: Took a bottle of <<victim>>'s <<spirit>> from the <<hall_adj>> rack at `22:35`.\n" if "bystander" in s["ids"] else "")
        + "\n"
        f"_The Archivist's allegiance was: *{s['archivist']['variant'].replace('_', '-').upper()}*. Final points tally and winner announcement follow right now._")
    return sk(text, s)


def render_scorecard(s):
    v, I = s["variants"], s["ids"]
    L = ["# Day 5 scorecard (this run)", "",
         f"- Killer: {I['killer']} / {s['players']['killer']['name']}",
         f"- Door 1: {'silicone coaster wedge' if v['entry_method']=='coaster' else 'hand-catch of the door (no tool)'} at {v['entry_time']}",
         "- Door 2: <<pin_host_short>> 419 + <<pin_inner_short>> 882; solo unlock 23:14" + ("; killer also typed beside the checker at 23:10 (scouting)" if v["opener2"] == "killer" else ""),
         "- Poison: <<poison>> into the glass at 23:14",
         f"- Voters: the {s['voters']} players. Majority = {s['majority']} or more naming the killer.", "",
         "## Evidence provenance (optional +1 each)",
         f"- Wi-Fi gap: {I[v['wifi_owner']]} ({v['wifi_owner']})",
         f"- Coaster: {I[v['coaster_owner']]} ({v['coaster_owner']})",
         f"- Glove finger left by: {I[v['glove_by']]} ({v['glove_by']}); gloves belong to {I['kitty']}", "",
         "## Archivist win check", f"- {s['archivist']['variant']}: {win_check(s['archivist']['variant'], s)}"]
    return sk("\n".join(L), s)


def build_day5_reveal(key_path="day5_solution_key.json", out_path="day5_reveal_message.txt",
                      schedule_path="master_schedule.json", append_to_schedule=True, day5_date_str=None,
                      scenario_path="scenario.json", scorecard_path="day5_scorecard.md"):
    Path(key_path).read_text(encoding="utf-8")
    s = json.loads(Path(scenario_path).read_text(encoding="utf-8"))
    text = render_reveal(s)
    Path(out_path).write_text(text, encoding="utf-8")
    Path(scorecard_path).write_text(render_scorecard(s), encoding="utf-8")
    if append_to_schedule:
        f = Path(schedule_path)
        schedule = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
        day5 = day5_date_str or infer_day5_date(schedule)
        schedule = [e for e in schedule if e.get("id") != "pub_d5_2100_final_reveal"]
        schedule.append({"id": "pub_d5_2100_final_reveal", "send_at": f"{day5} 21:00", "target_type": "group", "message": text})
        schedule.sort(key=lambda e: e.get("send_at", ""))
        f.write_text(json.dumps(schedule, indent=2), encoding="utf-8")
    print("Day 5 reveal and scorecard generated; schedule updated.")
    return text


if __name__ == "__main__":
    build_day5_reveal()
