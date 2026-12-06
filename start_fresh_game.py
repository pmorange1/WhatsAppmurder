from blind_setup import build_blind_game
from build_master_schedule import merge_schedule
from generate_blind_intel import build_blind_intel_drops
from reset_game_run import reset_game_run


def start_fresh_game(start_date_str: str = "2026-12-07") -> None:
    removed = reset_game_run()
    print(f"Step 1/4: Reset sent state and removed {len(removed)} old artifact(s).")

    build_blind_game()
    print("Step 2/4: Generated blind player/ID/role packets.")

    drops = build_blind_intel_drops()
    print(f"Step 3/4: Generated {len(drops)} blind private intel drop(s).")

    schedule = merge_schedule(start_date_str=start_date_str)
    print(f"Step 4/4: Built master schedule ({len(schedule)} total items) starting {start_date_str}.")
    print("Ready: read only my_dossier_only.txt and keep solution/schedule files closed.")


if __name__ == "__main__":
    start_fresh_game()
