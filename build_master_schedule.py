import json
from datetime import datetime, timedelta
from pathlib import Path

from game_config import OFFICE_HOURS_QUESTIONS, START_DATE
from scenario import door1_log_lines, twist_text
from skin import sk


def get_public_drops(start_date, s):
    d = [(start_date + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(5)]
    arch = s["archivist"]["name"]
    words = {5: "five", 6: "six"}
    n_ids = len(s["ids"])
    q = OFFICE_HOURS_QUESTIONS
    drops = [
        {"id": "pub_d1_0930_briefing", "send_at": f"{d[0]} 09:30", "target_type": "group", "message": (
            "*<<title>> — CASE OPEN*\n\n<<cold_open>>\n\n"
            "<<venue>> is cut off by <<isolation>> from *22:00 to 01:00*. "
            "At *23:40*, *<<victim_full>>* (holder of the <<pot>> <<pot_name>>) was found poisoned in the "
            "*<<inner_full>>* via <<his>> <<drink>>, and <<cash>> cash was "
            "replaced with cut-up newspaper.\n\n"
            "*LAYOUT & LOCKS:*\n"
            "`[<<upstairs_name>>]` <-> *(Door 1: <<lock1>> — 3s auto-lock, logs every phone tap)* "
            "<-> `[<<hall_name>>]` <-> *(Door 2: <<lock2>>)* "
            "<-> `[<<inner_name>>]`\n\n"
            f"*THE ARCHIVIST:* *{arch}* holds the full file: every private log, every timeline and the true "
            "solution. They cannot simply hand you the answer, and their true allegiance is secret. "
            "Treat everything the Archivist says as *testimony, not evidence*. The Archivist does not vote.\n\n"
            "*RULES:*\n"
            f"1. Your *Smart-Lock ID (`#1`–`#{n_ids}`)* starts *PRIVATE*. {n_ids} IDs exist, including the Archivist's. Keep yours hidden, bluff, reveal, or trade it.\n"
            "2. No dossier screenshots. Everyone has secrets; nobody is told who to accuse.\n"
            f"3. *Scoring ({words[s['voters']]} investigators):* Killer ID & Name (+4) | Door 1 & Door 2 Bypass (+2) | Poison & Timeline (+2) | "
            "Keep Your Side-Crime Unexposed (+2) | Killer Escapes Majority Vote (+6).\n"
            f"4. *Archivist office hours:* 12:00–13:00 on Days 2–4. Each player may DM the Archivist up to {q} questions per day. "
            "The Archivist may lie, dodge or refuse, and a refusal still counts as a question.\n"
            "5. *Abilities:* each investigator has two private abilities (one daily, one once-per-game) listed in their dossier, usable from Day 2. "
            "DM the Archivist to use one. Results are system-true; the Archivist cannot bend them.\n\n"
            "_Door 1 logs drop tonight at 19:30._")},
        {"id": "pub_d1_1930_door1", "send_at": f"{d[0]} 19:30", "target_type": "group", "message": (
            "*EVIDENCE DROP #1 — DOOR 1 SMART-LOCK LOGS*\n\n" + "\n".join(door1_log_lines(s)) +
            "\n\n_Zero Door 1 taps logged for one ID._")},
        {"id": "pub_d2_0930_door2_router", "send_at": f"{d[1]} 09:30", "target_type": "group", "message": (
            "*EVIDENCE DROP #2 — DOOR 2 & ROUTER AUDIT*\n\n"
            "• *Door 2 Unlocks:* `23:10` (6s) and `23:14` (9s).\n"
            "• *Router:* Manual reset via physical pinhole at `23:05`.\n"
            "• *PINs:* <<pin_host>> issued to two IDs; <<pin_inner>> issued to two IDs.")},
        {"id": "pub_d2_1930_tox_scene", "send_at": f"{d[1]} 19:30", "target_type": "group", "message": (
            "*EVIDENCE DROP #3 — TOXICOLOGY & SCENE TRACE*\n\n"
            "• *Toxin:* Concentrated *<<poison>>* dropped directly into <<victim>>'s "
            "<<drink_plain>> glass at *23:14* (upstairs batch <<vessel>> from `22:58` was clean).\n"
            "• *Scene Item:* A *torn black nitrile glove finger* was recovered under the <<sofa>>.")},
        {"id": "pub_d3_0930_kitty_coaster", "send_at": f"{d[2]} 09:30", "target_type": "group", "message": (
            "*EVIDENCE DROP #4 — KITTY & DOOR 1 TRACE*\n\n"
            "• *Door 1:* A folded *black silicone coaster* with door-frame compression marks was found near Door 1.\n"
            "• *<<cash_label>>:* Stuffed with strips of *<<newspaper_full>>*.")},
        {"id": "pub_d3_1930_pin_paradox", "send_at": f"{d[2]} 19:30", "target_type": "group", "message": (
            "*EVIDENCE DROP #5 — THE 23:14 PIN PARADOX*\n\n"
            "Door 2 unlocked at `23:14` (requiring both Host and <<pin_inner>>s). "
            "Compare everyone's movements, PINs, and timelines to see how both PINs came together at `23:14`.")},
        {"id": "pub_d4_0930_mic_wifi", "send_at": f"{d[3]} 09:30", "target_type": "group", "message": (
            "*EVIDENCE DROP #6 — PHONE MIC & WI-FI LOGS*\n\n"
            "• *<<victim>>'s Phone:* Call ended at `23:12`; ambient mic captured Door 2's chime at `23:14`, "
            "one light set of footsteps, and a glass clink.\n"
            "• *Upstairs Wi-Fi:* One player's phone left the upstairs Wi-Fi between `23:01` and `23:21`.")},
        {"id": "pub_d4_1930_contradictions", "send_at": f"{d[3]} 19:30", "target_type": "group", "message": (
            "*EVIDENCE DROP #7 — FINAL CONTRADICTIONS*\n\n"
            "Before tomorrow's 20:30 lock, test:\n"
            "1. Whose phone left the upstairs Wi-Fi between `23:01` and `23:21`, and why?\n"
            "2. Whose *silicone coaster* was it, and was it placed before, during or after `23:12`?\n"
            "3. Whose gloves was the torn finger from, and are you sure who left it?\n"
            "4. Which IDs logged fewer than two Door 1 taps, and how can that happen?")},
        {"id": "pub_d5_0930_final_call", "send_at": f"{d[4]} 09:30", "target_type": "group", "message": (
            "*DAY 5 — FINAL DEDUCTION CALL*\n\n"
            "Submit your final deduction to the game master by *20:30* tonight:\n"
            "1. *THE KILLER:* (Smart-Lock ID + Player Name)\n"
            "2. *THE DOOR BYPASS:* (Door 1 & Door 2 at 23:14)\n"
            "3. *THE POISON & TIMELINE:* (How/when <<victim>> was dosed)\n"
            "4. *SIDE-CRIMES EXPOSED:* (Any weekend scandals you deduced)\n"
            "5. *EVIDENCE:* (Whose Wi-Fi gap, coaster and glove finger?) _optional bonus_\n\n"
            "_Full reveal at 21:00._")},
    ]
    for i in (1, 2, 3):
        drops.append({"id": f"pub_d{i + 1}_1200_office_open", "send_at": f"{d[i]} 12:00", "target_type": "group", "message": (
            f"*ARCHIVIST OFFICE HOURS — OPEN*\n\n{arch} will take questions in DMs until 13:00. "
            f"Limit: {q} questions each. Answers are testimony, not evidence.")})
        drops.append({"id": f"pub_d{i + 1}_1300_office_close", "send_at": f"{d[i]} 13:00", "target_type": "group", "message": (
            "*ARCHIVIST OFFICE HOURS — CLOSED*\n\nThe Archivist's door is shut until tomorrow.")})
    for i in (1, 2, 3):
        drops.append({"id": f"pub_d{i + 1}_0900_abilities", "send_at": f"{d[i]} 09:00", "target_type": "group", "message": (
            "*ABILITIES REFRESHED*\n\nDaily abilities are ready. Once-per-game abilities stay spent until the end. "
            "DM the Archivist to use them (lock: tomorrow 20:30).")})
    drops.append({"id": "pub_d3_2100_twist", "send_at": f"{d[2]} 21:00", "target_type": "group", "message": twist_text(s)})
    for dd in drops:
        dd["message"] = sk(dd["message"], s)
    return drops


def merge_schedule(start_date_str=None, scenario_path="scenario.json", packets_path="game_packets.json",
                   intel_path="private_intel_drops.json", out_path="master_schedule.json"):
    start_date = datetime.strptime(start_date_str or START_DATE, "%Y-%m-%d")
    s = json.loads(Path(scenario_path).read_text(encoding="utf-8"))
    schedule = get_public_drops(start_date, s)
    packets = [p for p in json.loads(Path(packets_path).read_text(encoding="utf-8")) if not p.get("is_archivist")]
    base = start_date.replace(hour=9, minute=32)
    for i, pkt in enumerate(packets):
        slug = pkt["player_name"].lower().replace(" ", "_")
        schedule.append({"id": f"priv_dossier_{slug}", "send_at": (base + timedelta(seconds=i * 35)).strftime("%Y-%m-%d %H:%M"),
                         "target_type": "dm", "recipient_name": pkt["player_name"], "phone": pkt["phone"],
                         "message": pkt["dossier"]})
    ip = Path(intel_path)
    if ip.exists():
        slots = [start_date + timedelta(days=1, hours=13), start_date + timedelta(days=1, hours=16, minutes=30),
                 start_date + timedelta(days=2, hours=12, minutes=30), start_date + timedelta(days=2, hours=15, minutes=45),
                 start_date + timedelta(days=2, hours=21), start_date + timedelta(days=3, hours=12, minutes=15),
                 start_date + timedelta(days=3, hours=16)]
        for i, item in enumerate(json.loads(ip.read_text(encoding="utf-8"))):
            slot = slots[i % len(slots)] + timedelta(minutes=i * 5)
            name = item.get("recipient_name", "player")
            schedule.append({"id": f"priv_intel_{i + 1}_{name.lower().replace(' ', '_')}",
                             "send_at": slot.strftime("%Y-%m-%d %H:%M"), "target_type": "dm",
                             "recipient_name": name, "phone": item.get("recipient_phone", ""),
                             "message": item["message"]})
    schedule.sort(key=lambda e: e["send_at"])
    Path(out_path).write_text(json.dumps(schedule, indent=2), encoding="utf-8")
    print(f"Merged {len(schedule)} scheduled items into {out_path}.")
    return schedule


if __name__ == "__main__":
    merge_schedule()
