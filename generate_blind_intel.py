import json
import random
import re
from pathlib import Path


def extract_clue_bullets(dossier_text: str) -> list[tuple[str, str]]:
    """
    Pulls timeline and secret/side-crime bullet points from a dossier without
    exposing the role header or killer status.
    """
    bullets: list[tuple[str, str]] = []
    active_section = ""

    for raw_line in dossier_text.splitlines():
        line = raw_line.strip()
        if line.startswith("*YOUR REAL TIMELINE:*"):
            active_section = "TIMELINE TRACE"
            continue
        if line.startswith("*YOUR SECRET:*"):
            active_section = "SIDE-CRIME LEAD"
            continue
        if line.startswith("*YOUR FACTUAL CLUES:*") or line.startswith("*YOUR OBJECTIVE:*"):
            active_section = ""
            continue

        if active_section and line.startswith("•"):
            cleaned = re.sub(r"\*+", "", line.lstrip("•").strip())
            bullets.append((active_section, cleaned))

    return bullets


def build_blind_intel_drops(
    packets_path: str = "game_packets.json",
    out_path: str = "private_intel_drops.json",
    id_leaks_count: int = 3,
    clue_drops_count: int = 4,
    allow_self_recipient: bool = False,
) -> list[dict]:
    packets = json.loads(Path(packets_path).read_text(encoding="utf-8"))
    if len(packets) < 2:
        raise ValueError("Need at least 2 player packets in game_packets.json.")

    rng = random.SystemRandom()

    id_pool = [
        {
            "subject_name": p["player_name"],
            "subject_id": p["smart_lock_id"],
        }
        for p in packets
    ]
    rng.shuffle(id_pool)

    clue_pool = []
    for p in packets:
        for category, detail in extract_clue_bullets(p["dossier"]):
            clue_pool.append({
                "category": category,
                "source_id": p["smart_lock_id"],
                "source_player": p["player_name"],
                "detail": detail,
            })
    rng.shuffle(clue_pool)

    def choose_recipient(avoid_player: str | None = None) -> dict:
        if allow_self_recipient or not avoid_player:
            return rng.choice(packets)
        others = [p for p in packets if p["player_name"] != avoid_player]
        return rng.choice(others or packets)

    drops: list[dict] = []

    for entry in id_pool[: min(id_leaks_count, len(id_pool))]:
        recipient = choose_recipient(avoid_player=entry["subject_name"])
        message = (
            "*PRIVATE INTEL DROP — ACCESS LOG MATCH*\n\n"
            f"Recovered device telemetry links *{entry['subject_id']}* to "
            f"*{entry['subject_name']}*.\n\n"
            "_Use this privately to test alibis, bluff, or trade in DMs._"
        )
        drops.append({
            "drop_type": "id_to_name",
            "recipient_name": recipient["player_name"],
            "recipient_phone": recipient["phone"],
            "message": message,
        })

    for clue in clue_pool[: min(clue_drops_count, len(clue_pool))]:
        recipient = choose_recipient(avoid_player=clue["source_player"])
        message = (
            f"*PRIVATE INTEL DROP — {clue['category']}*\n\n"
            f"A recovered note tied to *{clue['source_id']}* shows:\n"
            f"• {clue['detail']}\n\n"
            "_Cross-check this against logs and testimony before voting._"
        )
        drops.append({
            "drop_type": clue["category"].lower(),
            "recipient_name": recipient["player_name"],
            "recipient_phone": recipient["phone"],
            "message": message,
        })

    rng.shuffle(drops)
    Path(out_path).write_text(json.dumps(drops, indent=2), encoding="utf-8")
    return drops


if __name__ == "__main__":
    generated = build_blind_intel_drops(id_leaks_count=3, clue_drops_count=4)
    print(f"Created {len(generated)} blind private intel drops in private_intel_drops.json.")
