import json
from datetime import datetime
from pathlib import Path

DEFAULT_RUN_ARTIFACTS = [
    "game_packets.json",
    "day5_solution_key.json",
    "my_dossier_only.txt",
    "private_intel_drops.json",
    "master_schedule.json",
    "day5_reveal_message.txt",
    "due_now.json",
    "due_now_formatted.txt",
]


def reset_game_run(
    state_path: str = "sent_drops.json",
    artifact_paths: list[str] | tuple[str, ...] | None = None,
) -> list[str]:
    fresh_state = {
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "sent_ids": [],
    }
    Path(state_path).write_text(json.dumps(fresh_state, indent=2), encoding="utf-8")

    targets = list(artifact_paths) if artifact_paths is not None else DEFAULT_RUN_ARTIFACTS
    removed: list[str] = []

    for raw_path in targets:
        target = Path(raw_path)
        if target.exists() and target.is_file():
            target.unlink()
            removed.append(str(target))

    return removed


if __name__ == "__main__":
    deleted = reset_game_run()
    print(f"Reset sent_drops.json and removed {len(deleted)} previous run file(s).")
