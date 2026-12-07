"""Player dossiers, intel leads and the Archivist's truth, all built from one scenario."""
from scenario import WIFI_WINDOWS
from abilities import ability_lines
from skin import sk

WIFI_REASON = {
    "killer": "switched phone to airplane mode while downstairs",
    "checker": "toggled Wi-Fi off because the <<camera_app>> kept pinging while checking the camera",
    "skimmer": "airplane mode so the <<stash>> trip left no phone trace",
    "kitty": "airplane mode to stay silent behind the <<hide>>",
    "router": "joined <<victim>>'s laptop hotspot for the file transfer",
}

SECRETS = {
    "killer": "<<victim>> found <<fraud_amount>> in <<fraud_detail>> and planned to expose you <<expose_short>>.",
    "kitty": "You took the <<cash>> <<cash_name>>.",
    "donor": "You traded <<pin_host>> (419) to delete a <<leverage>>.",
    "checker": "You entered <<lower>> during the blackout and helped open Door 2 at 23:10.",
    "skimmer": "You skimmed <<skim>> from <<skim_source>> and retrieved it during the blackout.",
    "router": "You manually reset the router at 23:05 during a file transfer.",
    "bystander": "You took a bottle of <<victim>>'s <<spirit>> from the <<hall_adj>> rack.",
}

SIDE_CRIMES = {
    "kitty": "Stole the <<cash>> <<cash_name>> and swapped it for strips of <<newspaper>>.",
    "donor": "Shared <<pin_host>> (419) in exchange for deleting a <<leverage>>.",
    "checker": "Entered <<lower>> during the blackout and helped unlock Door 2 at 23:10.",
    "skimmer": "Skimmed <<skim>> from <<skim_source>> and retrieved it during the blackout.",
    "router": "Manually reset the hallway router with a paperclip at 23:05 during a file transfer.",
    "bystander": "Took a bottle of <<victim>>'s <<spirit>> from the <<hall_adj>> rack at 22:35.",
}


def wifi_window(s):
    return WIFI_WINDOWS[s["variants"]["wifi_owner"]]


def _wifi_line(role, s):
    v = s["variants"]
    a, b = WIFI_WINDOWS[role]
    if v["wifi_owner"] != role:
        if role == "killer":
            return "• Your phone stayed on Wi-Fi the whole time (the <<inner_short>> mesh extender kept it connected)."
        return None
    return {
        "killer": f"• You switched your phone to airplane mode at {a} and back on at {b}.",
        "checker": f"• Your phone dropped off the upstairs Wi-Fi from {a} to {b}: you toggled Wi-Fi off because the <<camera_app>> kept pinging while you checked the camera.",
        "skimmer": f"• Your phone was in airplane mode from {a} to {b} so the <<stash>> trip left no phone trace.",
        "kitty": f"• Your phone was in airplane mode from {a} to {b} to stay silent behind the <<hide>>.",
        "router": f"• Your phone left the upstairs Wi-Fi from {a} to {b} because you joined <<victim>>'s laptop hotspot for the transfer.",
    }[role]


def coaster_witness(s):
    I, v = s["ids"], s["variants"]
    o = v["coaster_owner"]
    if o == "killer":
        if v["opener2"] == "killer":
            return "skimmer", "• Spotted a folded black silicone coaster wedged under Door 1's bottom hinge as you left at 23:13; it was not there when you came in at 23:06."
        return "skimmer", f"• Spotted a folded black silicone coaster wedged under Door 1's bottom hinge after {I['checker']} exited at 23:12."
    if o == "kitty":
        return "donor", f"• At 23:20 you saw {I['kitty']} crouch by Door 1's frame on the way up the stairs, but not what they left there."
    if o == "checker":
        return v["opener2"], f"• At 23:08 you saw {I['checker']} prop Door 1 with a folded black silicone coaster; it was kicked aside by 23:11."
    return "checker", f"• At 23:07 a folded black silicone coaster was propping Door 1 open and {I['skimmer']} was just ahead of you."


def role_parts(role, s):
    """Return (timeline, secret, clues) as lists of bullet strings for one role."""
    I, v = s["ids"], s["variants"]
    tl, clues = [], []
    k2 = v["opener2"] == "kitty"
    scout = v["opener2"] == "killer"
    excuse = "a banging pipe and a damp/burning smell"

    if role == "killer":
        note = f"; {I['donor']} walked out on your tap" if v["decoy"] == "donor" else ""
        tl.append(f"• You hold <<pin_inner>> (882) and got <<pin_host>> (419) from {I['donor']} at 23:03 in the <<hall_short>> (Door 1 tap in 23:01, out 23:04{note}).")
        tl.append(_wifi_line("killer", s))
        cue = f"{I['checker']} tapped into Door 1 at 23:07" if scout else f"{I['checker']} tapped out of Door 1 at 23:12"
        if v["entry_method"] == "coaster":
            tl.append(f"• After {cue}, you wedged Door 1 with a folded black silicone coaster for a zero-tap entry, and left it behind when you rushed out.")
        else:
            tl.append(f"• After {cue}, you caught the door by hand before its 3-second auto-lock and slipped in behind them: zero-tap entry, no tool, no trace.")
        if scout:
            tl.append(f"• You hid in the <<hall_short>>. At 23:10 you joined {I['checker']} with a false banging-pipe excuse and typed <<pin_inner>> (882) beside their <<pin_host>> (419) to scout the <<inner_short>>. <<victim>>, still on <<his>> call, waved you both off. You stayed hidden when {I['checker']} tapped out at 23:12.")
        tl.append("• You unlocked Door 2 at 23:14 using both PINs, dosed <<victim>>'s <<drink>> glass with concentrated <<poison>> (the clean 22:58 <<vessel>> was never touched), and exited Door 1 behind "
                  f"{I['kitty']} at 23:20.")
        if v["glove_by"] == "killer":
            tl.append(f"• You wore black nitrile gloves lifted from {I['kitty']}'s coat at 22:35 and left a torn finger under the <<sofa>> on purpose to frame {I['kitty']}.")
        else:
            tl.append("• You wore your own black nitrile gloves for the dosing and took them away with you.")
        clues.append(f"• <<victim>> had records showing {I['skimmer']} skimmed <<skim>> from the <<pot_label>>.")
        if v["glove_by"] != "killer":
            clues.append(f"• A torn black nitrile glove finger matching {I['kitty']}'s gloves was left under the <<sofa>>. You did not leave it.")
        if v["coaster_owner"] != "killer":
            clues.append("• The silicone coaster found near Door 1 is not yours.")

    elif role == "kitty":
        tl.append("• You tapped Door 1 at 22:50 with an empty tote bag and hid behind the <<hide>> in the <<hall_short>> during the 23:05–23:17 blackout.")
        if k2:
            tl.append(f"• You hold <<pin_inner>> (882). At 23:08 you stepped out, reported {excuse}, and typed <<pin_inner>> (882) while {I['checker']} typed <<pin_host>> (419) to open Door 2 at 23:10. You swapped the <<cash>> <<cash_name>> envelope for cut-up newspaper while <<victim>>, still on <<his>> call, waved {I['checker']} off.")
        else:
            tl.append("• You swapped the <<cash>> <<cash_name>> envelope for cut-up newspaper when Door 2 opened at 23:10 (while <<victim>> was still on a call).")
        tl.append("• You tapped out of Door 1 at 23:20.")
        w = _wifi_line("kitty", s)
        if w:
            tl.append(w)
        if v["coaster_owner"] == "kitty":
            tl.append("• On your way out at 23:20 you left a folded black silicone coaster against Door 1's frame as misdirection.")
        if v["glove_by"] == "kitty":
            tl.append("• You wore black nitrile gloves for the swap; one finger tore on the sofa edge and you never noticed.")
        else:
            tl.append("• You wore black nitrile gloves for the swap and kept a spare pair in your coat; you haven't checked them since 22:30.")
        clues.append(f"• The decoy envelope held strips from <<newspaper>>, which {I['killer']} brought on <<trip>>.")
        if k2:
            clues.append(f"• Saw {I['skimmer']} come out of the <<stash>> at 23:09 stuffing something into a jacket pocket.")
        else:
            other = I["killer"] if scout else I["skimmer"]
            clues.append(f"• Heard {I['checker']} and {other} speaking quietly near Door 2 at 23:08 before keypad beeps at 23:10.")

    elif role == "donor":
        out = f" on {I['killer']}'s tap (you did not tap out)" if v["decoy"] == "donor" else ""
        tl.append("• You hold <<pin_host>> (419).")
        tl.append(f"• You tapped Door 1 at 23:02, handed <<pin_host>> (419) to {I['killer']} in the <<hall_short>> in exchange for deleting a <<leverage>> of you criticizing the group, and left at 23:04{out}.")
        tl.append("• Upstairs in the <<upstairs_short>> from 23:05 to 23:40.")
        clues.append("• <<victim>>'s 22:58 <<drink_plain>> batch <<vessel>> upstairs was clean; the poison went straight into <<his>> glass after 23:10.")
        clues.append(f"• Saw {I['router']} crouched by the hallway router cabinet with a paperclip at 22:45.")

    elif role == "checker":
        tl.append("• You hold <<pin_host>> (419).")
        if v["decoy"] == "checker":
            tl.append(f"• You followed {I['skimmer']} through Door 1 at 23:06 on their tap, so your only tap is the 23:12 exit. You went down to check the offline camera.")
        else:
            tl.append("• You tapped Door 1 at 23:07 during the blackout to check the offline camera.")
        who = I[v["opener2"]]
        tl.append(f"• {who} reported {excuse}. You typed <<pin_host>> (419) while {who} typed <<pin_inner>> (882) to open Door 2 at 23:10. <<victim>>, on a call, waved you off; you tapped out at 23:12.")
        w = _wifi_line("checker", s)
        if w:
            tl.append(w)
        if v["coaster_owner"] == "checker":
            tl.append("• At 23:08 you propped Door 1 open with your folded black silicone coaster to listen for the pipe noise, kicked it aside at 23:11 and forgot it.")
        clues.append("• Door 2 logged two blackout unlocks: 23:10 (6s) and 23:14 (9s).")
        clues.append(f"• Saw {I['router']} slip a small brown dropper bottle into {I['kitty']}'s coat pocket in the <<coat_room>> at 22:40.")

    elif role == "skimmer":
        if v["opener2"] in ("skimmer", "killer"):
            tl.append("• You hold <<pin_inner>> (882).")
        first = f"{I['checker']} followed you through on your tap" if v["decoy"] == "checker" else f"ran into {I['checker']} at 23:07"
        tl.append(f"• You tapped Door 1 at 23:06 to retrieve <<skim>> of skimmed <<skim_source>> from the <<stash>> during the blackout ({first}).")
        if v["opener2"] == "skimmer":
            tl.append(f"• You used a banging-pipe excuse and typed <<pin_inner>> (882) with {I['checker']}'s <<pin_host>> (419) to open Door 2 at 23:10, then tapped out at 23:13.")
        else:
            tl.append("• You did not touch Door 2. You left the <<stash>> at 23:09 with the cash in a jacket pocket and tapped out at 23:13.")
        w = _wifi_line("skimmer", s)
        if w:
            tl.append(w)
        if v["coaster_owner"] == "skimmer":
            tl.append("• At 23:06 you propped Door 1 with your folded black silicone coaster so you could bolt back quickly, and forgot it.")
        clues.append(f"• Back in the kitchen at 23:13, {I['killer']} was absent with a half-drunk wine glass left behind until 23:21.")

    elif role == "router":
        tl.append("• Zero Door 1 taps; upstairs 22:30–23:40.")
        tl.append("• At 23:05 you pressed the router reset pinhole with a paperclip to blind the <<camera>> while transferring files from <<victim>>'s laptop.")
        w = _wifi_line("router", s)
        if w:
            tl.append(w)
        tl.append(f"• At 22:40 you slipped a small brown dropper bottle into {I['kitty']}'s coat pocket in the <<coat_room>> as a prank.")
        if v["glove_by"] == "router":
            tl.append(f"• At 21:40, before the <<lockin>>, you lifted a spare nitrile glove from {I['kitty']}'s coat, tore off a finger and tucked it under the <<sofa>> while helping set up.")
        clues.append("• Door 2 keystrokes were slow (two typists) at 23:10 vs. rapid (0.35s apart, one person) at 23:14.")
        clues.append(f"• <<sensor_name>> detected four people in the <<hall_noun>> between 23:10 and 23:15 despite only {s['entry_taps_inside']} matching Door 1 entry taps.")

    elif role == "bystander":
        tl.append("• You tapped Door 1 at 22:30 and again at 22:45. In between you took a bottle of <<victim>>'s <<spirit>> from the <<hall_adj>> rack at 22:35.")
        tl.append("• Upstairs in the <<upstairs_short>> from 22:45 to 23:40; you never went back down.")
        clues.append(f"• At 22:20 you heard {I['killer']} arguing quietly with <<victim>> about <<motive_hint>>.")
        clues.append(f"• At 22:48 you saw {I['kitty']} heading for Door 1 with an empty tote bag.")

    tl = [x for x in tl if x]
    w_role, w_text = coaster_witness(s)
    if role == w_role:
        clues.append(w_text)
    return tl, [f"• {SECRETS[role]}"], clues


def render_dossier(role, s):
    I = s["ids"]
    tl, secret, clues = role_parts(role, s)
    head = "*YOUR SECRET ROLE:* THE KILLER" if role == "killer" else "*YOUR SECRET ROLE:* INNOCENT (Hiding a Side-Crime)"
    arch = s["archivist"]["name"]
    obj = ("• Solve the murder, door bypass, poison/timeline, and test other players' stories.\n"
           f"• {arch} (the Archivist) holds the full file but may be loyal, corrupt, chaotic, self-interested or vengeful. Treat their word as testimony, not evidence.")
    if role == "killer":
        obj += "\n• Stay below a majority of votes naming you."
    text = (f"{head}\n*YOUR PRIVATE SMART-LOCK ID:* {I[role]} *(Keep private unless revealing/trading)*\n\n"
            "*YOUR REAL TIMELINE:*\n" + "\n".join(tl) + "\n\n"
            "*YOUR SECRET:*\n" + "\n".join(secret) + "\n\n"
            "*YOUR FACTUAL CLUES:*\n" + "\n".join(clues) + "\n\n"
            "*YOUR ABILITIES:* (usable from Day 2; results are system-true unless stated)\n" + "\n".join(ability_lines(role)) + "\n\n"
            "*YOUR OBJECTIVE:*\n" + obj)
    return sk(text, s)


def intel_leads(s):
    """Safe, true leads the system can drop to players (never full confessions)."""
    I = s["ids"]
    leads = [
        {"category": "TIMELINE TRACE", "text": f"{I['killer']}'s half-drunk wine glass sat untouched in the kitchen from 23:13 to 23:21."},
        {"category": "TIMELINE TRACE", "text": f"{I['kitty']} went down to <<lower>> at 22:50 carrying an empty tote bag."},
        {"category": "TIMELINE TRACE", "text": f"{I['donor']} was in the <<hall_short>> between 23:02 and 23:04 with at least one other person."},
        {"category": "TIMELINE TRACE", "text": f"{I['checker']} went down to check the offline camera and was waved off by <<victim>> on <<his>> call."},
        {"category": "TIMELINE TRACE", "text": f"{I['router']} was crouched by the hallway router cabinet with a paperclip at 22:45."},
        {"category": "SIDE-CRIME LEAD", "text": f"A small brown dropper bottle was tucked into {I['kitty']}'s coat pocket before dinner."},
        {"category": "SIDE-CRIME LEAD", "text": f"{I['skimmer']} was seen near the <<stash>> during the blackout."},
        {"category": "SIDE-CRIME LEAD", "text": f"{I['killer']} brought <<newspaper>> on <<trip>>."},
    ]
    if "bystander" in I:
        leads.append({"category": "TIMELINE TRACE", "text": f"{I['bystander']} came back upstairs at 22:45 carrying something wrapped in a tea towel."})
    out = []
    for l in leads:
        who = next(r for r, i in I.items() if i in l["text"])
        out.append(dict(l, role=who, text=sk(l["text"], s)))
    return out
