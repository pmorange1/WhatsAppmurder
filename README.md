# The Cotswolds Weekend Audit — Game Package

A spoiler-free 5-day WhatsApp murder mystery toolkit for 6 players (`Sophie Bowell`, `Georgie Hanks`, `Sam Alexander`, `Laura Smith`, `Pip Orange`, `Ben Jones`) where setup, IDs, and roles are randomized so you can play blind alongside everyone else.

## Package Contents
- `blind_setup.py` — Shuffles players, Smart-Lock IDs (`#1`–`#6`), and blind roles (`role_a`–`role_f`). Writes `game_packets.json`, `day5_solution_key.json`, and `my_dossier_only.txt`.
- `generate_blind_intel.py` — Randomly pairs ID-to-name matches and timeline/side-crime clues into `private_intel_drops.json`.
- `build_master_schedule.py` — Merges public drops, initial dossiers, and private intel drops into a sorted `master_schedule.json`.
- `build_day5_reveal.py` — Dynamically builds `day5_reveal_message.txt` from `day5_solution_key.json` and appends the `21:00` Day 5 reveal to `master_schedule.json`.
- `dispatch_due_batch.py` — Filters unsent drops up to a cutoff timestamp, updates `sent_drops.json`, and formats copy-pasteable text in `due_now_formatted.txt`.
- `reset_game_run.py` — Resets `sent_drops.json` and deletes stale output files from previous runs.
- `start_fresh_game.py` — Runs `reset_game_run()`, `build_blind_game()`, `build_blind_intel_drops()`, and `merge_schedule()` in sequence.
- `wrap_up_day5.py` — Runs `build_day5_reveal()` to prepare and schedule the Day 5 `21:00` reveal.
- `finalize_and_dispatch_day5.py` — Runs `wrap_up_day5()` followed by `dispatch_due_batch()`.
- `SCORING_AND_REVEAL.md` — Day 5 scoring rubric, tally checklist, and reveal text reference.

## Quick Start
1. Open `blind_setup.py` and add each player's phone number in `+44...` format inside `PLAYERS`.
2. Run `python start_fresh_game.py` to reset prior artifacts and generate a fresh blind run.
3. Read **only** `my_dossier_only.txt`—avoid opening `game_packets.json` or `day5_solution_key.json` until Day 5 at `21:00`.
4. Run `python dispatch_due_batch.py` whenever you are ready to pull unsent due drops into `due_now_formatted.txt` and record them in `sent_drops.json`.
5. At the end of Day 5 (`21:00`), run `python finalize_and_dispatch_day5.py` to build and format the final reveal.
