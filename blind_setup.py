import json
import random
from pathlib import Path

# Fill in each player's phone number in E.164 format (e.g., "+447...")
PLAYERS = [
    {"name": "Sophie Bowell", "phone": "+447473747444"},
    {"name": "Georgie Hanks", "phone": "+447702176191"},
    {"name": "Sam Alexander", "phone": "+447825987994"},
    {"name": "Laura Smith", "phone": "+447738280587"},
    {"name": "Pip Orange", "phone": "+447585513619"},
    {"name": "Ben Jones", "phone": "+447824398362"},
]

MY_NAME = "Pip Orange"

# Six blind roles: one killer, five side-crime/alibi roles.
# Keys are role_a..role_f so the Killer ID is never predictable until shuffled.
ROLE_POOL = [
    {
        "role_key": "role_a",
        "is_killer": True,
        "summary_secret": "Faked £18,000 in joint freelance invoices; Callum planned to expose this on Sunday.",
        "body": (
            "*YOUR SECRET ROLE:* THE KILLER\n"
            "*YOUR PRIVATE SMART-LOCK ID:* {assigned_id} *(Keep private unless revealing/trading)*\n\n"
            "*YOUR REAL TIMELINE:*\n"
            "• You hold Cellar PIN (882) and got Host PIN (419) from {pin_donor_id} at 23:03 in the utility hall "
            "(tapping Door 1 in at {killer_in_1} and out at {killer_out_1}).\n"
            "• After {exit_3_id} tapped out of Door 1 at 23:12, you wedged Door 1 with a folded black silicone coaster "
            "for a zero-tap entry, unlocked Door 2 at 23:14 using both PINs, dosed Callum's iced espresso martini with "
            "concentrated foxglove/aconite extract, and exited Door 1 behind {kitty_id} at 23:20.\n\n"
            "*YOUR SECRET:*\n"
            "• Callum found £18,000 in faked joint freelance invoices and planned to expose you on Sunday.\n\n"
            "*YOUR FACTUAL CLUES:*\n"
            "• Callum had records showing {skimmer_id} skimmed £1,200 from the holiday pot.\n"
            "• A torn black nitrile glove finger matching {kitty_id}'s gloves was left under the cinema sofa."
        ),
    },
    {
        "role_key": "role_b",
        "is_killer": False,
        "summary_secret": "Stole the £4,500 cash kitty and swapped it for strips of today's Guardian.",
        "body": (
            "*YOUR SECRET ROLE:* INNOCENT (Hiding a Side-Crime)\n"
            "*YOUR PRIVATE SMART-LOCK ID:* {assigned_id} *(Keep private unless revealing/trading)*\n\n"
            "*YOUR REAL TIMELINE:*\n"
            "• Tapped Door 1 at 22:50 with an empty tote bag, hid behind the laundry rack during the 23:05–23:17 blackout, "
            "swapped the £4,500 cash kitty envelope for cut-up newspaper when Door 2 opened at 23:10 (while Callum was still on a call), "
            "and tapped out of Door 1 at 23:20.\n\n"
            "*YOUR SECRET:*\n"
            "• You took the £4,500 cash kitty.\n\n"
            "*YOUR FACTUAL CLUES:*\n"
            "• The decoy envelope held strips from today's Guardian—which {killer_id} brought on the trip.\n"
            "• Heard {checker_id} and {skimmer_id} speaking quietly near Door 2 at 23:08 before keypad beeps at 23:10."
        ),
    },
    {
        "role_key": "role_c",
        "is_killer": False,
        "summary_secret": "Shared Host PIN (419) in exchange for deleting a private screenshot.",
        "body": (
            "*YOUR SECRET ROLE:* INNOCENT (Hiding a Side-Crime)\n"
            "*YOUR PRIVATE SMART-LOCK ID:* {assigned_id} *(Keep private unless revealing/trading)*\n\n"
            "*YOUR REAL TIMELINE:*\n"
            "• You hold Host PIN (419). Tapped Door 1 at 23:02, handed Host PIN (419) to {killer_id} in the utility hall "
            "in exchange for deleting a private screenshot of you criticizing the group, and tapped out at 23:04.\n"
            "• Upstairs in the Kitchen/Lounge from 23:05 to 23:40.\n\n"
            "*YOUR SECRET:*\n"
            "• You traded Host PIN (419) to delete a private screenshot.\n\n"
            "*YOUR FACTUAL CLUES:*\n"
            "• Callum's 22:58 espresso martini batch shaker upstairs was clean—poison went straight into his glass after 23:10.\n"
            "• Saw {router_id} crouched by the hallway router cabinet with a paperclip at 22:45."
        ),
    },
    {
        "role_key": "role_d",
        "is_killer": False,
        "summary_secret": "Entered the basement during the blackout and helped unlock Door 2 at 23:10.",
        "body": (
            "*YOUR SECRET ROLE:* INNOCENT (Hiding a Side-Crime)\n"
            "*YOUR PRIVATE SMART-LOCK ID:* {assigned_id} *(Keep private unless revealing/trading)*\n\n"
            "*YOUR REAL TIMELINE:*\n"
            "• You hold Host PIN (419). Tapped Door 1 at 23:07 during the blackout to check the offline camera, met {skimmer_id}, "
            "and entered both PINs at 23:10 after {skimmer_id} reported a damp/burning smell. Waved off by Callum on a call; tapped out at 23:12.\n\n"
            "*YOUR SECRET:*\n"
            "• You entered the basement during the blackout and helped open Door 2 at 23:10.\n\n"
            "*YOUR FACTUAL CLUES:*\n"
            "• Door 2 logged two blackout unlocks: 23:10 (6s) and 23:14 (9s).\n"
            "• Saw {router_id} slip a small brown dropper bottle into {kitty_id}'s coat pocket in the boot room at 22:40."
        ),
    },
    {
        "role_key": "role_e",
        "is_killer": False,
        "summary_secret": "Skimmed £1,200 from Airbnb deposit cash and retrieved it during the blackout.",
        "body": (
            "*YOUR SECRET ROLE:* INNOCENT (Hiding a Side-Crime)\n"
            "*YOUR PRIVATE SMART-LOCK ID:* {assigned_id} *(Keep private unless revealing/trading)*\n\n"
            "*YOUR REAL TIMELINE:*\n"
            "• You hold Cellar PIN (882). Tapped Door 1 at 23:06 to retrieve £1,200 skimmed Airbnb deposit cash from the fuse cupboard "
            "during the blackout, ran into {checker_id} at 23:07, used a banging-pipe excuse to open Door 2 at 23:10, and tapped out at 23:13.\n\n"
            "*YOUR SECRET:*\n"
            "• You skimmed £1,200 from Airbnb deposit cash and retrieved it during the blackout.\n\n"
            "*YOUR FACTUAL CLUES:*\n"
            "• Spotted a folded black silicone coaster wedged under Door 1's bottom hinge after {checker_id} exited at 23:12.\n"
            "• Back in the kitchen at 23:13, {killer_id} was absent with a half-drunk wine glass left behind until 23:21."
        ),
    },
    {
        "role_key": "role_f",
        "is_killer": False,
        "summary_secret": "Manually reset the hallway router with a paperclip at 23:05 during a file transfer.",
        "body": (
            "*YOUR SECRET ROLE:* INNOCENT (Hiding a Side-Crime)\n"
            "*YOUR PRIVATE SMART-LOCK ID:* {assigned_id} *(Keep private unless revealing/trading)*\n\n"
            "*YOUR REAL TIMELINE:*\n"
            "• Zero Door 1 taps; upstairs 22:30–23:40. Manually pressed the router reset pinhole with a paperclip at 23:05 "
            "to blind the Ring camera while transferring files from Callum's laptop.\n\n"
            "*YOUR SECRET:*\n"
            "• You manually reset the router at 23:05 during a file transfer.\n\n"
            "*YOUR FACTUAL CLUES:*\n"
            "• Door 2 keystrokes were slow (two typists) at 23:10 vs. rapid (0.35s apart, one person) at 23:14.\n"
            "• Basement Nest sensor detected four people in the hall between 23:10 and 23:15 despite only three Door 1 taps."
        ),
    },
]


def build_blind_game() -> None:
    rng = random.SystemRandom()

    ids = [f"ID #{i}" for i in range(1, 7)]
    shuffled_ids = ids[:]
    rng.shuffle(shuffled_ids)

    shuffled_players = PLAYERS[:]
    rng.shuffle(shuffled_players)

    shuffled_roles = ROLE_POOL[:]
    rng.shuffle(shuffled_roles)

    # Map each role_key -> assigned Smart-Lock ID (#1..#6)
    role_to_id = {
        role["role_key"]: smart_id
        for role, smart_id in zip(shuffled_roles, shuffled_ids)
    }

    context = {
        "killer_id": role_to_id["role_a"],
        "kitty_id": role_to_id["role_b"],
        "pin_donor_id": role_to_id["role_c"],
        "checker_id": role_to_id["role_d"],
        "exit_3_id": role_to_id["role_d"],
        "skimmer_id": role_to_id["role_e"],
        "router_id": role_to_id["role_f"],
        "killer_in_1": "23:01",
        "killer_out_1": "23:04",
    }

    player_packets = []
    for player, smart_id, role in zip(shuffled_players, shuffled_ids, shuffled_roles):
        fmt_ctx = {**context, "assigned_id": smart_id}
        dossier_text = role["body"].format(**fmt_ctx) + (
            "\n\n*YOUR OBJECTIVE:*\n"
            "• Solve the murder, door bypass, poison/timeline, and test other players' stories."
        )
        player_packets.append({
            "player_name": player["name"],
            "phone": player["phone"],
            "smart_lock_id": smart_id,
            "role_key": role["role_key"],
            "is_killer": role["is_killer"],
            "secret_summary": role["summary_secret"],
            "dossier": dossier_text,
        })

        if player["name"] == MY_NAME:
            Path("my_dossier_only.txt").write_text(dossier_text, encoding="utf-8")

    # Save solution & player map for Day 5 reveal (do not open until Day 5 21:00)
    Path("game_packets.json").write_text(json.dumps(player_packets, indent=2), encoding="utf-8")
    Path("day5_solution_key.json").write_text(
        json.dumps(
            {
                "killer_id": context["killer_id"],
                "players": [
                    {
                        "player_name": p["player_name"],
                        "smart_lock_id": p["smart_lock_id"],
                        "is_killer": p["is_killer"],
                        "secret_summary": p["secret_summary"],
                    }
                    for p in player_packets
                ],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Blind game created for {len(player_packets)} players. Your dossier is in my_dossier_only.txt.")


if __name__ == "__main__":
    build_blind_game()
