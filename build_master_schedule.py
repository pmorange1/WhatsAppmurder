import json
from datetime import datetime, timedelta
from pathlib import Path


def get_public_drops(start_date: datetime) -> list[dict]:
    """
    Builds the timed public drops starting on `start_date` (e.g. 2026-12-07).
    """
    d1 = start_date.strftime("%Y-%m-%d")
    d2 = (start_date + timedelta(days=1)).strftime("%Y-%m-%d")
    d3 = (start_date + timedelta(days=2)).strftime("%Y-%m-%d")
    d4 = (start_date + timedelta(days=3)).strftime("%Y-%m-%d")
    d5 = (start_date + timedelta(days=4)).strftime("%Y-%m-%d")

    return [
        {
            "id": "pub_d1_0930_briefing",
            "send_at": f"{d1} 09:30",
            "target_type": "group",
            "message": (
                "*THE COTSWOLDS WEEKEND AUDIT — CASE OPEN*\n\n"
                "Meadowbrook Farmhouse is cut off by snow and a fallen tree from *22:00 to 01:00*. "
                "At *23:40*, *Callum Reid* (holder of the £6,000 group kitty) was found poisoned in the "
                "*Basement Cinema & Whisky Cellar* via his iced espresso martini, and £4,500 cash was "
                "replaced with cut-up newspaper.\n\n"
                "*LAYOUT & LOCKS:*\n"
                "`[Kitchen & Main Lounge]` <-> *(Door 1: Yale Smart-Lock — 3s auto-lock, logs every phone tap)* "
                "<-> `[Basement Utility Hall]` <-> *(Door 2: Dual-PIN Keypad — Host PIN + Cellar PIN)* "
                "<-> `[Cinema & Whisky Cellar]`\n\n"
                "*RULES:*\n"
                "1. Your *Smart-Lock ID (`#1`–`#6`)* starts *PRIVATE*. Keep it hidden, bluff, reveal, or trade it.\n"
                "2. No dossier screenshots. Everyone has secrets; nobody is told who to accuse.\n"
                "3. *Scoring:* Killer ID & Name (+4) | Door 1 & Door 2 Bypass (+2) | Poison & Timeline (+2) | "
                "Keep Your Side-Crime Unexposed (+2) | Killer Escapes Majority Vote (+6).\n\n"
                "_Door 1 logs drop tonight at 19:30._"
            ),
        },
        {
            "id": "pub_d1_1930_door1",
            "send_at": f"{d1} 19:30",
            "target_type": "group",
            "message": (
                "*EVIDENCE DROP #1 — DOOR 1 SMART-LOCK LOGS*\n\n"
                "`22:50` — *ID #1*\n"
                "`23:01` — *ID #4*\n"
                "`23:02` — *ID #2*\n"
                "`23:04` — *ID #2*\n"
                "`23:04` — *ID #4*\n"
                "`23:05` — _[ROUTER REBOOT — INDOOR RING CAM OFFLINE]_\n"
                "`23:06` — *ID #5*\n"
                "`23:07` — *ID #3*\n"
                "`23:12` — *ID #3*\n"
                "`23:13` — *ID #5*\n"
                "`23:17` — _[RING CAM BACK ONLINE]_\n"
                "`23:20` — *ID #1*\n\n"
                "_Zero Door 1 taps logged for one ID._"
            ),
        },
        {
            "id": "pub_d2_0930_door2_router",
            "send_at": f"{d2} 09:30",
            "target_type": "group",
            "message": (
                "*EVIDENCE DROP #2 — DOOR 2 & ROUTER AUDIT*\n\n"
                "• *Door 2 Unlocks:* `23:10` (6s) and `23:14` (9s).\n"
                "• *Router:* Manual reset via physical pinhole at `23:05`.\n"
                "• *PINs:* Host PIN issued to two IDs; Cellar PIN issued to two IDs."
            ),
        },
        {
            "id": "pub_d2_1930_tox_scene",
            "send_at": f"{d2} 19:30",
            "target_type": "group",
            "message": (
                "*EVIDENCE DROP #3 — TOXICOLOGY & SCENE TRACE*\n\n"
                "• *Toxin:* Concentrated *foxglove / aconite extract* dropped directly into Callum's "
                "espresso martini glass at *23:14* (upstairs batch shaker from `22:58` was clean).\n"
                "• *Scene Item:* A *torn black nitrile glove finger* was recovered under the cinema sofa."
            ),
        },
        {
            "id": "pub_d3_0930_kitty_coaster",
            "send_at": f"{d3} 09:30",
            "target_type": "group",
            "message": (
                "*EVIDENCE DROP #4 — KITTY & DOOR 1 TRACE*\n\n"
                "• *Door 1:* A folded *black silicone coaster* with door-frame compression marks was found near Door 1.\n"
                "• *Kitty Envelope:* Stuffed with strips of *today's Guardian newspaper*."
            ),
        },
        {
            "id": "pub_d3_1930_pin_paradox",
            "send_at": f"{d3} 19:30",
            "target_type": "group",
            "message": (
                "*EVIDENCE DROP #5 — THE 23:14 PIN PARADOX*\n\n"
                "Door 2 unlocked at `23:14` (requiring both Host and Cellar PINs). "
                "Compare everyone's movements, PINs, and timelines to see how both PINs came together at `23:14`."
            ),
        },
        {
            "id": "pub_d4_0930_mic_wifi",
            "send_at": f"{d4} 09:30",
            "target_type": "group",
            "message": (
                "*EVIDENCE DROP #6 — PHONE MIC & WI-FI LOGS*\n\n"
                "• *Callum's Phone:* Call ended at `23:12`; ambient mic captured Door 2's chime at `23:14`, "
                "one light set of footsteps, and a glass clink.\n"
                "• *Upstairs Wi-Fi:* One player's phone was off upstairs Wi-Fi from `23:01 to 23:21`."
            ),
        },
        {
            "id": "pub_d4_1930_contradictions",
            "send_at": f"{d4} 19:30",
            "target_type": "group",
            "message": (
                "*EVIDENCE DROP #7 — FINAL CONTRADICTIONS*\n\n"
                "Before tomorrow's 20:30 lock, test:\n"
                "1. Whose phone left upstairs Wi-Fi from `23:01` to `23:21`, and why?\n"
                "2. Who wedged the *silicone coaster* after `23:12`, and who else was in the utility hall?\n"
                "3. How did the *Host PIN* reach a Cellar PIN holder?"
            ),
        },
        {
            "id": "pub_d5_0930_final_call",
            "send_at": f"{d5} 09:30",
            "target_type": "group",
            "message": (
                "*DAY 5 — FINAL DEDUCTION CALL*\n\n"
                "Submit your final deduction by *20:30* tonight:\n"
                "1. *THE KILLER:* (Smart-Lock ID + Player Name)\n"
                "2. *THE DOOR BYPASS:* (Door 1 & Door 2 at 23:14)\n"
                "3. *THE POISON & TIMELINE:* (How/when Callum was dosed)\n"
                "4. *SIDE-CRIMES EXPOSED:* (Any weekend scandals you deduced)\n\n"
                "_Full reveal at 21:00._"
            ),
        },
    ]


def merge_schedule(
    start_date_str: str = "2026-12-07",
    packets_path: str = "game_packets.json",
    intel_path: str = "private_intel_drops.json",
    out_path: str = "master_schedule.json",
) -> list[dict]:
    start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
    schedule: list[dict] = []

    schedule.extend(get_public_drops(start_date))

    packets = json.loads(Path(packets_path).read_text(encoding="utf-8"))
    dossier_base = start_date.replace(hour=9, minute=32)
    for idx, pkt in enumerate(packets):
        dt = dossier_base + timedelta(seconds=idx * 35)
        slug = pkt["player_name"].lower().replace(" ", "_")
        schedule.append({
            "id": f"priv_dossier_{slug}",
            "send_at": dt.strftime("%Y-%m-%d %H:%M"),
            "target_type": "dm",
            "recipient_name": pkt["player_name"],
            "phone": pkt["phone"],
            "message": pkt["dossier"],
        })

    intel_path_obj = Path(intel_path)
    if intel_path_obj.exists():
        intel_drops = json.loads(intel_path_obj.read_text(encoding="utf-8"))
        candidate_slots = [
            start_date + timedelta(days=1, hours=13, minutes=0),
            start_date + timedelta(days=1, hours=16, minutes=30),
            start_date + timedelta(days=2, hours=12, minutes=30),
            start_date + timedelta(days=2, hours=15, minutes=45),
            start_date + timedelta(days=2, hours=21, minutes=0),
            start_date + timedelta(days=3, hours=12, minutes=15),
            start_date + timedelta(days=3, hours=16, minutes=0),
        ]
        for idx, item in enumerate(intel_drops):
            slot = candidate_slots[idx % len(candidate_slots)] + timedelta(minutes=idx * 5)
            r_name = item.get("recipient_name", "player")
            slug = r_name.lower().replace(" ", "_")
            schedule.append({
                "id": f"priv_intel_{idx + 1}_{slug}",
                "send_at": slot.strftime("%Y-%m-%d %H:%M"),
                "target_type": "dm",
                "recipient_name": r_name,
                "phone": item.get("recipient_phone", ""),
                "message": item["message"],
            })

    schedule.sort(key=lambda entry: entry["send_at"])

    Path(out_path).write_text(json.dumps(schedule, indent=2), encoding="utf-8")
    print(f"Merged {len(schedule)} scheduled items into {out_path}.")
    return schedule


if __name__ == "__main__":
    merge_schedule()
