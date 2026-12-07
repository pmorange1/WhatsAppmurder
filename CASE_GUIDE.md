# Making a case pack

A case pack swaps the story's words without touching the evidence engine.

1. `python case_tools.py new mycase` copies the template to `cases/mycase.json`.
2. Edit the **values** only. Keep every key.
3. `python case_tools.py check mycase` renders 25 test games and reports missing keys or unfilled tokens.
4. `python case_tools.py preview mycase` prints the Day 1 briefing and a dossier so you can read it aloud.
5. `python start_fresh_game.py --case mycase`.

## Grammar rules for values
- `lower`, `his` etc. are read in a sentence: "went down to **the basement**", "via **his** drink". Write them to fit.
- Nouns before "envelope" (`cash_name`): "cash kitty envelope".
- `hall_short` follows "the": "in the **utility hall**". `hall_adj` is the hyphenated form: "**utility-hall** rack".
- `his`: "his", "her" or "their".
- `lock2` may contain other tokens, like `<<pin_host>>`.
- Keep the amounts (pot, cash, skim, fraud) or change them together; scoring does not depend on them.

## Idea: "our friend group" case
Use real in-jokes: your own venue name, the victim's nickname, the group's favourite drink, the running gag as the `leverage` (blackmail) item. The engine, evidence and abilities stay the same.
