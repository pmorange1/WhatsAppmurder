# The Audit — Game Master Edition (swappable cases, role abilities)

A 5-day WhatsApp murder mystery for **5 or 6 investigators + the Archivist (you)**.
The scripts prepare everything; you send it by hand.

## What's new
- **Swappable cases.** 4 ready-made stories: `cotswolds`, `chalet`, `wedding`, `offsite`. Same evidence engine, different victim, venue, rooms, poison and motive. Make your own (e.g. your friend group, with in-jokes): see `CASE_GUIDE.md`.
- **Role abilities.** Every investigator has one daily and one once-per-game power. Players DM you `ABILITY <key>`; you run one command and paste the reply. Results are system-true, so your allegiance can't bend them. Full list in `ABILITIES.md`.
- **Day 3 twist.** One true public clue per run (Wi-Fi gap length, coaster timing, or glove fibre age).
- **Cold open** per case in the Day 1 briefing.

## Setup (5 min)
1. Edit `game_config.py`: phone numbers (`+44...`), `ARCHIVIST_NAME`, `START_DATE`. Add a 7th player for a 6-investigator game.
2. `python start_fresh_game.py --list-cases` then `python start_fresh_game.py --case wedding` (add `--variant vengeful` to choose your allegiance).
3. Read `archivist_master_file.txt`: the truth, who holds what, abilities and the twist.
4. Optional: `python selftest.py` (checks 2,000 random runs across all cases).

## During the game
| Task | Command |
| :-- | :-- |
| See what's next | `python dispatch_due_batch.py --next` |
| Collect drops due now | `python dispatch_due_batch.py` (or `--preview` to not mark sent) |
| Resolve an ability | `python ability.py use "Name" trace "#3"` (add `--preview` to test) |
| A player's abilities | `python ability.py list "Name"` |
| Office-hours limit | `python office_hours.py ask "Name"` |
| Day 5 reveal | `python finalize_and_dispatch_day5.py` |

DMs include a tap-to-send WhatsApp link when the player's phone is set.

## Evidence that varies per run
| Clue | Can belong to |
| :-- | :-- |
| Phone left upstairs Wi-Fi | killer, checker, router, or the second Door 2 typist |
| Silicone coaster | killer, kitty thief (planted), checker or skimmer |
| Torn glove finger | kitty thief, killer (plant), router (plant) |
| Zero-tap ID | always the router; a second ID sometimes has one tap |
| Door 2 at 23:10 | checker plus the skimmer, the kitty thief, or the killer (scouting) |

Guard rail: never more than two of the three tells point at the killer in one run.

## Files
`game_config.py` · `cases/` (case packs) · `skin.py` · `scenario.py` · `dossiers.py` · `abilities.py` · `ability.py` · `archivist.py` · `case_tools.py` · `blind_setup.py` · `generate_blind_intel.py` · `build_master_schedule.py` · `build_day5_reveal.py` · `dispatch_due_batch.py` · `office_hours.py` · `reset_game_run.py` · `start_fresh_game.py` · `wrap_up_day5.py` · `finalize_and_dispatch_day5.py` · `selftest.py` · `SCORING_AND_REVEAL.md`
