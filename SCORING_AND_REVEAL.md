# The Cotswolds Weekend Audit — Scoring (Archivist edition)

Voters are the **5 or 6 players** (not the Archivist). **Majority = more than half**: 3 of 5, or 4 of 6.
Run-specific answers are in `day5_scorecard.md`.

| Category | Pts | Award criteria |
| :-- | :-: | :-- |
| Identify the Killer | +4 | Correct Smart-Lock ID and player name |
| Door 1 & Door 2 Bypass | +2 | Explains how the killer entered with no Door 1 tap (coaster wedge **or** hand-catch, per the scorecard) and the 23:14 solo unlock using both PINs (419 + 882) |
| Poison & Timeline | +2 | Foxglove/aconite extract dropped into the glass at 23:14, after the 23:12 call end, during the 23:05–23:17 blackout |
| Side-Crime Kept Hidden | +2 each | No other player correctly names that player's side-crime |
| Killer Escapes Majority | +6 | Fewer than a majority (3 of 5, or 4 of 6) name the killer |
| Evidence Provenance (new, optional) | +1 each | Correctly says whose phone left Wi-Fi, whose coaster it was, who left the glove finger |

## Archivist win checks (house rules, edit freely)
- **Loyal:** a majority name the killer.
- **Corrupt:** fewer than a majority name the killer.
- **Chaotic:** 3+ different people named as killer, and no name gets a majority.
- **Self-interested:** no player correctly names the £1,200 Airbnb skim.
- **Vengeful:** a majority name the killer, and a majority of submissions cite the £18,000 fake-invoice motive.

## Tally checklist
- [ ] Killer accusations (+4 each)
- [ ] Majority check (killer +6 if fewer than 3 named them)
- [ ] Door bypass (+2) and poison/timeline (+2)
- [ ] Side-crimes: cash kitty, Host PIN trade, basement check at 23:10, router reset, whisky bottle (6-investigator games) (+2 each if unexposed)
- [ ] Optional provenance points
- [ ] Archivist win check
- [ ] Post `day5_reveal_message.txt` at 21:00, then the totals

The reveal text is generated per run by `build_day5_reveal.py`, so it always matches that run's evidence.

## Office hours
Days 2-4, 12:00-13:00: each player may ask the Archivist 2 questions. A refusal still counts. Track with `office_hours.py`.

## Abilities and twist
Abilities (see `ABILITIES.md`) carry no points; they are tools. The Day 3 twist is a true public clue chosen per run.
