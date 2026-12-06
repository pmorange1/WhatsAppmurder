import json
from datetime import datetime, timedelta
from pathlib import Path


def infer_day5_date(schedule: list[dict]) -> str:
    """
    Infers Day 5's YYYY-MM-DD date from the earliest scheduled date in master_schedule.json,
    falling back to today + 4 days if the schedule is empty.
    """
    dates = sorted({entry["send_at"][:10] for entry in schedule if entry.get("send_at")})
    if dates:
        day1_dt = datetime.strptime(dates[0], "%Y-%m-%d")
        return (day1_dt + timedelta(days=4)).strftime("%Y-%m-%d")
    return (datetime.now() + timedelta(days=4)).strftime("%Y-%m-%d")


def build_day5_reveal(
    key_path: str = "day5_solution_key.json",
    out_path: str = "day5_reveal_message.txt",
    schedule_path: str = "master_schedule.json",
    append_to_schedule: bool = True,
    day5_date_str: str | None = None,
) -> str:
    Path(key_path).read_text(encoding="utf-8")

    packets_path = Path("game_packets.json")
    role_map: dict[str, dict] = {}
    if packets_path.exists():
        for pkt in json.loads(packets_path.read_text(encoding="utf-8")):
            role_map[pkt["role_key"]] = pkt

    def fmt_holder(role_key: str) -> str:
        pkt = role_map.get(role_key)
        if not pkt:
            return "Unmapped ID"
        return f"*{pkt['smart_lock_id']}* ({pkt['player_name']})"

    killer_holder = fmt_holder("role_a")
    kitty_holder = fmt_holder("role_b")
    pin_donor_holder = fmt_holder("role_c")
    checker_holder = fmt_holder("role_d")
    skimmer_holder = fmt_holder("role_e")
    router_holder = fmt_holder("role_f")

    reveal_text = (
        "*THE COTSWOLDS WEEKEND AUDIT — FINAL CASE REVEAL*\n\n"
        "Submissions are locked. Here is the complete reconstruction of what happened at Meadowbrook Farmhouse.\n\n"
        "*1. THE KILLER & MOTIVE*\n"
        f"• *Killer:* {killer_holder}\n"
        "• *Motive:* Callum had uncovered £18,000 in faked invoices on a joint freelance contract and planned to "
        "expose this holder over brunch on Sunday.\n\n"
        "*2. THE DOOR 1 & DOOR 2 BYPASS*\n"
        f"• *Door 1:* After {checker_holder} tapped out at `23:12`, {killer_holder} wedged the heavy oak door "
        "with a *folded black silicone coaster*—entering the basement with zero Door 1 tap and staying off "
        "upstairs Wi-Fi from `23:01` to `23:21` before exiting behind {kitty_holder} at `23:20`.\n"
        f"• *Door 2:* {killer_holder} already held *Cellar PIN (882)* and obtained *Host PIN (419)* from "
        f"{pin_donor_holder} at `23:03` in the utility hall, allowing a solo unlock at `23:14`.\n\n"
        "*3. POISON & EXACT TIMELINE*\n"
        "• Callum poured his espresso martini from a clean shaker upstairs at `22:58` and stayed on a call until `23:12`.\n"
        f"• During the `23:05–23:17` camera blackout, {killer_holder} entered at `23:14` (captured on Callum's phone mic: "
        "Door 2 chime, single light footsteps, glass clink) and dropped concentrated *foxglove / aconite extract* "
        "directly into Callum's glass.\n"
        "• Death followed within 3–4 minutes; Callum was found at `23:40`.\n\n"
        "*4. THE SIDE-CRIMES EXPOSED*\n"
        f"• {kitty_holder}: Hid behind the laundry rack during the blackout and swapped the *£4,500 cash kitty* for "
        "strips of *today's Guardian* when Door 2 opened at `23:10` (while Callum was still on his call).\n"
        f"• {pin_donor_holder}: Traded *Host PIN (419)* to {killer_holder} at `23:03` in exchange for deleting a private "
        "screenshot criticizing the group.\n"
        f"• {checker_holder}: Went downstairs at `23:07` during the blackout to check the offline camera and helped "
        f"unlock Door 2 at `23:10` after {skimmer_holder} reported a damp/burning smell.\n"
        f"• {skimmer_holder}: Went down at `23:06` during the blackout to retrieve *£1,200 of skimmed Airbnb deposit cash* "
        "from the fuse cupboard, then used a banging-pipe excuse to open Door 2 at `23:10` with {checker_holder}.\n"
        f"• {router_holder}: Manually pressed the hallway router reset pinhole with a paperclip at `23:05` to drop the "
        "Ring camera during a file transfer from Callum's laptop.\n\n"
        "_Final points tally and winner announcement follow right now._"
    )

    Path(out_path).write_text(reveal_text, encoding="utf-8")

    if append_to_schedule:
        sched_file = Path(schedule_path)
        schedule = json.loads(sched_file.read_text(encoding="utf-8")) if sched_file.exists() else []
        target_day5 = day5_date_str or infer_day5_date(schedule)
        reveal_entry = {
            "id": "pub_d5_2100_final_reveal",
            "send_at": f"{target_day5} 21:00",
            "target_type": "group",
            "message": reveal_text,
        }
        schedule = [e for e in schedule if e.get("id") != "pub_d5_2100_final_reveal"]
        schedule.append(reveal_entry)
        schedule.sort(key=lambda e: e.get("send_at", ""))
        sched_file.write_text(json.dumps(schedule, indent=2), encoding="utf-8")

    print("Day 5 reveal generated and schedule updated without spoilers.")
    return reveal_text


if __name__ == "__main__":
    build_day5_reveal()
