"""Builds one run of the game: who is who, plus the variable evidence 'tells'.

Design rule: every strong public clue can be produced by at least two roles.
Supports 5 investigators (6 characters) or 6 investigators (adds the 'bystander').
"""
import random

from skin import load_case, sk

BASE_ROLES = ["killer", "kitty", "donor", "checker", "skimmer", "router"]
ROLES = BASE_ROLES + ["bystander"]
HUMAN_ROLES = ["killer", "kitty", "donor", "checker", "router", "bystander"]  # skimmer = Archivist
ARCHIVIST_VARIANTS = ["loyal", "corrupt", "chaotic", "self_interested", "vengeful"]

WIFI_WINDOWS = {
    "killer": ("23:01", "23:21"),
    "checker": ("23:07", "23:14"),
    "skimmer": ("23:06", "23:15"),
    "kitty": ("23:05", "23:21"),
    "router": ("23:03", "23:19"),
}


def _m(t):
    h, mi = t.split(":")
    return int(h) * 60 + int(mi)


def _pick_variants(rng, forced):
    for _ in range(500):
        opener2 = forced.get("opener2") or rng.choices(["skimmer", "kitty", "killer"], weights=[3, 2, 2])[0]
        w_opts = ["killer", "checker", "router"] + ([opener2] if opener2 != "killer" else [])
        w_w = [4, 2, 2] + ([2] if opener2 != "killer" else [])
        wifi_owner = forced.get("wifi_owner") or rng.choices(w_opts, weights=w_w)[0]
        c_opts = ["killer", "kitty", "checker"] + (["skimmer"] if opener2 == "skimmer" else [])
        c_w = [4, 2, 2] + ([2] if opener2 == "skimmer" else [])
        coaster_owner = forced.get("coaster_owner") or rng.choices(c_opts, weights=c_w)[0]
        glove_by = forced.get("glove_by") or rng.choices(["kitty", "killer", "router"], weights=[4, 3, 2])[0]
        decoy = forced.get("decoy") or rng.choices(["none", "donor", "checker"], weights=[3, 2, 2])[0]
        killer_tells = sum([wifi_owner == "killer", coaster_owner == "killer", glove_by == "killer"])
        ok = killer_tells <= 2 and not (opener2 == "killer" and decoy == "checker")
        if ok or forced:
            break
    if coaster_owner == "skimmer" and opener2 != "skimmer":
        raise ValueError("coaster_owner=skimmer needs opener2=skimmer")
    if wifi_owner not in ("killer", "checker", "router", opener2):
        raise ValueError("wifi_owner must be killer, checker, router or the second Door 2 typist")
    if opener2 == "killer" and decoy == "checker":
        raise ValueError("killer-scout variant needs the checker's 23:07 tap (decoy cannot be 'checker')")
    return {
        "opener2": opener2,            # who typed the <<pin_inner>> at 23:10 beside the checker
        "wifi_owner": wifi_owner,      # whose phone left upstairs Wi-Fi
        "coaster_owner": coaster_owner,
        "glove_by": glove_by,          # who left the torn glove finger (gloves are always the <<kitty_thief>>'s)
        "decoy": decoy,                # which ID has only one Door 1 tap besides the zero-tap router
        "entry_method": "coaster" if coaster_owner == "killer" else "hand_catch",
        "entry_time": "23:07" if opener2 == "killer" else "23:12",  # when the killer slips in untapped
    }


def door1_events(ids, decoy):
    ev = []
    if "bystander" in ids:
        ev += [("22:30", "tap", ids["bystander"]), ("22:45", "tap", ids["bystander"])]
    ev += [("22:50", "tap", ids["kitty"]), ("23:01", "tap", ids["killer"]), ("23:02", "tap", ids["donor"])]
    if decoy != "donor":
        ev.append(("23:04", "tap", ids["donor"]))
    ev += [("23:04", "tap", ids["killer"]),
           ("23:05", "sys", "_[ROUTER REBOOT — INDOOR <<camera_caps>> OFFLINE]_"),
           ("23:06", "tap", ids["skimmer"])]
    if decoy != "checker":
        ev.append(("23:07", "tap", ids["checker"]))
    ev += [("23:12", "tap", ids["checker"]), ("23:13", "tap", ids["skimmer"]),
           ("23:17", "sys", "_[<<camera_caps>> BACK ONLINE]_"), ("23:20", "tap", ids["kitty"])]
    return [{"time": t, "kind": k, "value": v} for t, k, v in ev]


def door1_log_lines(s):
    out = []
    for e in s["door1_log"]:
        val = f"*{e['value']}*" if e["kind"] == "tap" else e["value"]
        out.append(sk(f"`{e['time']}` — {val}", s))
    return out


def build_scenario(players, archivist_name, rng=None, archivist_variant=None, forced=None, case_id="cotswolds"):
    rng = rng or random.SystemRandom()
    forced = forced or {}
    archivist = next((p for p in players if p["name"] == archivist_name), None)
    humans = [p for p in players if p["name"] != archivist_name]
    if archivist is None or len(humans) not in (5, 6):
        raise ValueError("Need the Archivist plus 5 or 6 other players in PLAYERS.")
    roles = ROLES if len(humans) == 6 else BASE_ROLES
    human_roles = [r for r in HUMAN_ROLES if r in roles]
    ids = [f"ID #{i}" for i in range(1, len(roles) + 1)]
    rng.shuffle(ids)
    order = list(roles)
    rng.shuffle(order)
    role_id = dict(zip(order, ids))
    role_id = {r: role_id[r] for r in roles}  # stable role order
    shuffled = humans[:]
    rng.shuffle(shuffled)
    role_player = dict(zip(human_roles, shuffled))
    role_player["skimmer"] = archivist
    role_player = {r: role_player[r] for r in roles}
    variants = _pick_variants(rng, forced)
    variant = archivist_variant or rng.choice(ARCHIVIST_VARIANTS)
    if variant not in ARCHIVIST_VARIANTS:
        raise ValueError(f"variant must be one of {ARCHIVIST_VARIANTS}")
    return {
        "ids": role_id,
        "players": {r: {"name": p["name"], "phone": p.get("phone", "")} for r, p in role_player.items()},
        "variants": variants,
        "archivist": {"name": archivist_name, "variant": variant},
        "door1_log": door1_events(role_id, variants["decoy"]),
        "entry_taps_inside": 2 if variants["decoy"] == "checker" else 3,
        "case": load_case(case_id),
        "voters": len(humans),
        "majority": len(humans) // 2 + 1,
        "twist": rng.choice(["wifi_minutes", "coaster_time", "glove_age"]),
    }


def twist_text(s):
    """A true public clue for Day 3 evening; which one is chosen per run."""
    v = s["variants"]
    if s["twist"] == "wifi_minutes":
        a, b = WIFI_WINDOWS[v["wifi_owner"]]
        return f"*TWIST — SIGNAL LOSS*\n\nA closer read of the router log: the Wi-Fi gap lasted exactly *{_m(b) - _m(a)} minutes*."
    if s["twist"] == "coaster_time":
        t = {"killer": v["entry_time"], "kitty": "23:20", "checker": "23:08", "skimmer": "23:06"}[v["coaster_owner"]]
        rel = "before" if _m(t) < _m("23:10") else "after"
        return f"*TWIST — THE COASTER'S CLOCK*\n\nCompression analysis: the silicone coaster was placed *{rel}* the first Door 2 unlock at `23:10`."
    rel = "before `22:00`" if v["glove_by"] == "router" else "after `22:30`"
    return f"*TWIST — FIBRE ANALYSIS*\n\nThe torn glove finger was dropped *{rel}*."
