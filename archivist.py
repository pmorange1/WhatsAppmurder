"""The Archivist (game master) role: five hidden allegiances plus a full run file."""
from abilities import ABILITIES
from scenario import ROLES, door1_log_lines, twist_text
from skin import sk
from dossiers import role_parts, wifi_window, WIFI_REASON, SIDE_CRIMES

COMMON = ("You have complete access to every private file, every timeline, and the true solution of the weekend. "
          "The others know you hold this information. What they do not know is ")

BRIEFINGS = {
    "loyal": ("LOYAL ARCHIVIST", "that you are working for the truth.",
        "Guide the group toward the correct identification of the killer and the key events of the night. You may share information freely, but you are forbidden from simply stating the final answer. Make them earn it through deduction and conversation.",
        "Protect your own side-crime (the <<skim>> skim from the <<skim_short>>) for as long as possible. If it becomes public knowledge, it weakens your credibility as a reliable source.",
        "Be helpful but never spoon-feed. Ask good questions. Release information when it will spark useful discussion rather than end it. You win if the final majority vote is correct."),
    "corrupt": ("CORRUPT ARCHIVIST", "that you are working against them.",
        "Ensure the group reaches the wrong conclusion. The final majority vote must name the incorrect person as the killer (or fail to reach a clear majority).",
        "Protect your own side-crime (the <<skim>> skim). Exposure would make people trust you less, which actually helps your goal, but only if it happens at the right moment.",
        "Lie when useful. Tell selective truths. Protect the real killer. Sow doubt about the strongest theories. You may appear helpful one hour and obstructive the next. You win only if the group gets it wrong."),
    "chaotic": ("CHAOTIC ARCHIVIST", "that you have no interest in the \"correct\" answer.",
        "Maximise confusion, paranoia, and conflict. By the end of Day 5, at least three different people must have been seriously accused, and the group should still be divided.",
        "Keep your own side-crime hidden if convenient, or reveal it dramatically if it will create more chaos.",
        "Feed contradictory information to different people. Encourage wild theories. Praise weak logic and undermine strong logic. You are not trying to protect anyone or expose anyone; you are trying to make the weekend as messy and entertaining as possible. You win if the final discussion is still fractured."),
    "self_interested": ("SELF-INTERESTED ARCHIVIST", "that your only real priority is yourself.",
        "Ensure your own side-crime (the <<skim>> skim from the <<skim_short>>) is never publicly exposed. Everything else is secondary.",
        "You may help or hinder the murder investigation purely according to what best protects your secret. If pointing the group at the real killer helps bury your crime, do it. If protecting the killer helps bury your crime, do that instead.",
        "Be useful when it costs you nothing. Become obstructive or misleading the moment the conversation drifts toward money, the <<pot_label>>, or the <<stash>>. Your personal survival matters more than justice. You win if your side-crime remains hidden at the final reveal."),
    "vengeful": ("VENGEFUL ARCHIVIST", "that you already have a personal stake in the outcome.",
        "Make sure the real killer is both correctly identified and publicly ruined. You want more than a quiet correct vote; you want the killer's reputation damaged as much as possible.",
        "Protect your own side-crime unless revealing it somehow helps destroy the killer more thoroughly.",
        "Push hard toward the truth, but feel free to embellish secondary details, highlight the killer's worst actions, and encourage moral outrage. You are allowed to be emotionally invested. You win if the group correctly names the killer and the final discussion leaves that person socially damaged."),
}

def win_check(variant, s):
    m, n = s["majority"], s["voters"]
    return {
        "loyal": f"WIN if at least {m} of the {n} players name the killer in their final submission.",
        "corrupt": f"WIN if fewer than {m} of the {n} players name the killer (wrong majority or no majority).",
        "chaotic": f"WIN if 3+ different people are named as killer across final submissions AND no name gets {m}+ votes.",
        "self_interested": "WIN if no player's final submission correctly names the <<skim>> <<skim_adj>> skim.",
        "vengeful": f"WIN if {m}+ players name the killer AND {m}+ submissions cite the <<fraud_amount>> <<motive_adj>> motive (house rule; edit freely).",
    }[variant]


def briefing_text(variant, s):
    title, hidden, obj, sec, how = BRIEFINGS[variant]
    return (f"YOUR SECRET ROLE: {title}\n{COMMON}{hidden}\n\nYour Objective:\n{obj}\n\n"
            f"Secondary Objective:\n{sec}\n\nHow to play:\n{how}\n\nWIN CHECK (house rule): {win_check(variant, s)}")


def suspicion_scores(s):
    v = s["variants"]
    sc = {r: 0 for r in s["ids"]}
    sc[v["wifi_owner"]] += 2
    sc[v["coaster_owner"]] += 2
    sc["kitty"] += 3                    # glove finger + dropper bottle both point at the <<kitty_thief>>
    sc["router"] += 1                   # zero taps
    if v["decoy"] != "none":
        sc[v["decoy"]] += 1
    return sc


def variant_tips(s):
    I, v, kv = s["ids"], s["variants"], s["variants"]["wifi_owner"]
    sc = suspicion_scores(s)
    scapegoats = sorted([r for r in s["ids"] if r not in ("killer", "skimmer")], key=lambda r: -sc[r])
    top = scapegoats[0]
    tips = {
        "loyal": [f"Safe nudge questions: who has fewer than two Door 1 taps? whose phone left Wi-Fi and why? whose coaster could it be?",
                  f"Do not say {I['killer']} outright. Reward good logic with one extra fact, never the answer."],
        "corrupt": [f"Best scapegoat: {I['%s' % top]} ({top}); evidence score {sc[top]} without being the killer.",
                    f"Killer {I['killer']} has evidence score {sc['killer']}; downplay it. Real tells to bury: "
                    + ", ".join(t for t in [("Wi-Fi gap" if kv == "killer" else ""), ("coaster" if v["coaster_owner"] == "killer" else ""), ("planted glove" if v["glove_by"] == "killer" else "")] if t) + "." ],
        "chaotic": [f"Seed three accusations: {I[scapegoats[0]]}, {I[scapegoats[1]]}, then {I['killer']} late.",
                    "Tell each player a different 'confirmed' detail; praise weak logic."],
        "self_interested": [f"Only {I['killer']} holds a clue about your skim (<<victim>>'s records). Keep that player's attention on the Wi-Fi/coaster evidence, not money.",
                            f"Drift away from: <<pot_label>>, <<stash>>, <<skim_short>>. Your ID is {I['skimmer']}."],
        "vengeful": [f"Feed the motive: <<victim>> found <<fraud_amount>> in <<fraud_short>>. Only hint via the <<paper_short>> ({I['killer']} brought it) and <<victim>>'s records.",
                     "Encourage the group to share how they feel about the killer before the vote."],
    }
    return tips[s["archivist"]["variant"]]


def render_archivist_file(s):
    I, P, v = s["ids"], s["players"], s["variants"]
    a = s["archivist"]
    lines = [f"ARCHIVIST MASTER FILE — {P['skimmer']['name']}", "(Game master only. Do not forward or screenshot.)", "",
             briefing_text(a["variant"], s), "", "=== RUN TIPS ==="]
    lines += [f"• {t}" for t in variant_tips(s)]
    lines += ["", "=== THE TRUTH ===",
              f"Killer: {I['killer']} = {P['killer']['name']}. Motive: <<fraud_amount>> <<fraud_short>>, to be exposed <<expose_day>>.",
              f"Door 1 entry method (zero-tap, at {v['entry_time']}): {'folded silicone coaster wedge' if v['entry_method']=='coaster' else 'hand-catch / tailgate (no tool)'}.",
              "Door 2: 23:10 (6s, two slow typists: checker + " + {"kitty": "<<kitty_thief>>", "skimmer": "skimmer (you)", "killer": "the killer, scouting before the 23:14 solo unlock"}[v["opener2"]] + "); 23:14 (9s, killer alone, 0.35s keystrokes).",
              "Poison: <<poison>> dropped into <<victim>>'s glass at 23:14; call ended 23:12; <<camera>> offline 23:05–23:17.",
              "", "=== CAST ==="]
    for r in s["ids"]:
        who = P[r]["name"] + ("  [YOU]" if r == "skimmer" else "")
        lines.append(f"{I[r]:6} {r:9} {who}  | {'KILLER' if r=='killer' else SIDE_CRIMES[r]}")
    wa, wb = wifi_window(s)
    lines += ["", "=== EVIDENCE PROVENANCE (this run) ===",
              f"Wi-Fi gap: {I[v['wifi_owner']]} ({v['wifi_owner']}), {wa}–{wb}: {WIFI_REASON[v['wifi_owner']]}.",
              f"Silicone coaster: {I[v['coaster_owner']]} ({v['coaster_owner']}).",
              f"Glove finger: gloves are {I['kitty']}'s; left by {I[v['glove_by']]} ({v['glove_by']}).",
              f"Zero Door 1 taps: {I['router']} (router). Single-tap decoy: {I[v['decoy']] + ' (' + v['decoy'] + ')' if v['decoy']!='none' else 'none this run'}.",
              f"Dropper bottle: {I['router']} slipped it into {I['kitty']}'s coat at 22:40.",
              "", "=== DOOR 1 LOG (as published) ==="] + door1_log_lines(s)
    lines += ["", "=== WHO KNOWS WHAT (private clues) ==="]
    for r in s["ids"]:
        _, _, clues = role_parts(r, s)
        lines.append(f"{I[r]} ({P[r]['name']}):")
        lines += [f"  {c}" for c in clues]
    lines += ["", "=== ABILITIES (you resolve these; answers are system-true) ==="]
    for r in s["ids"]:
        if r in ABILITIES:
            lines.append(f"{I[r]} {P[r]['name']}: " + "; ".join(f"{a['key']} ({'daily' if a['limit'] == 'day' else 'once'})" for a in ABILITIES[r]))
    lines += ["Resolve: python ability.py use \"Name\" <key> [ID or HH:MM]   (add --preview to test)",
              "", "=== DAY 3 TWIST (21:00, public, true) ===", twist_text(s)]
    lines += ["", "Run `python dispatch_due_batch.py --preview` to see what is due without marking it sent."]
    return sk("\n".join(lines), s)
