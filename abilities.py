"""Role abilities. Each investigator has one daily and one once-per-game power.
Answers are system-true (the Archivist's allegiance cannot change them), except the
killer's Misdirect, which is an anonymous UNVERIFIED tip and may be false."""
import json
import random
import re
from datetime import date
from pathlib import Path

from skin import sk

LOG_PATH = Path("ability_log.json")


def _m(t):
    h, mi = t.split(":")
    return int(h) * 60 + int(mi)


def intervals(s, role):
    v = s["variants"]
    return {
        "bystander": [("22:30", "22:45")], "kitty": [("22:50", "23:20")],
        "killer": [("23:01", "23:04"), (v["entry_time"], "23:20")], "donor": [("23:02", "23:04")],
        "checker": [("23:06" if v["decoy"] == "checker" else "23:07", "23:12")],
        "skimmer": [("23:06", "23:13")], "router": [],
    }[role]


def below_at(s, hhmm):
    t = _m(hhmm)
    return [r for r in s["ids"] if any(_m(a) <= t < _m(b) for a, b in intervals(s, r))]


def pin_holders(s):
    second = "skimmer" if s["variants"]["opener2"] in ("skimmer", "killer") else "kitty"
    return {"host": ["donor", "checker"], "inner": ["killer", second]}


def role_of(s, text):
    m = re.search(r"(\d+)", text or "")
    if not m:
        raise ValueError("Give an ID like '#3'.")
    want = f"ID #{int(m.group(1))}"
    for r, i in s["ids"].items():
        if i == want:
            return r
    raise ValueError(f"{want} is not in this game.")


def yn(b):
    return "*YES*" if b else "*NO*"


# ---- handlers: (s, role, arg, rng, st) -> dict(reply, public, tips, gm_note)
def cover(s, role, arg, rng, st):
    v = s["variants"]
    return dict(reply="*COVER TRACKS*\n"
                f"• Wi-Fi gap points at you: {yn(v['wifi_owner'] == 'killer')}\n"
                f"• Silicone coaster points at you: {yn(v['coaster_owner'] == 'killer')}\n"
                f"• Glove finger points at you: {yn(v['glove_by'] == 'killer')}", gm_note="Truthful.")


def misdirect(s, role, arg, rng, st):
    target = role_of(s, arg)
    if target == "killer":
        raise ValueError("Pick an ID other than your own.")
    arch = s["archivist"]["name"]
    pool = [r for r in s["ids"] if r not in ("killer", "skimmer", target)]
    chosen = rng.sample(pool, min(2, len(pool)))
    msg = (f"*UNVERIFIED TIP (anonymous)*\n\nA source says *{s['ids'][target]}* was seen near Door 2 around `23:10`.\n\n"
           "_Source unknown. Treat as testimony, not evidence._")
    tips = [(s["players"][r]["name"], s["players"][r]["phone"], msg) for r in chosen]
    return dict(reply=f"*MISDIRECT*\nYour anonymous tip about *{s['ids'][target]}* goes to two players. The Archivist will never confirm or deny it.",
                tips=tips, gm_note=f"FALSE/unverified tip from the killer. Send the DMs below as written; never confirm. ({arch} stays neutral.)")


def eavesdrop_door(s, role, arg, rng, st):
    others = [r for r in below_at(s, "23:10") if r != "kitty"]
    if not others:
        return dict(reply="*EAVESDROP*\nBehind the <<hide>>, you heard nobody else near Door 2 at `23:10`.", gm_note="Truthful (nobody).")
    pick = rng.choice(others)
    return dict(reply=f"*EAVESDROP*\nBehind the <<hide>>, you caught a voice near Door 2 at `23:10`: *{s['ids'][pick]}*.", gm_note="Truthful.")


def lucky_find(s, role, arg, rng, st):
    return dict(reply=f"*LUCKY FIND*\nThe silicone coaster near Door 1 belongs to *{s['ids'][s['variants']['coaster_owner']]}*.", gm_note="Truthful.")


def keyholder(s, role, arg, rng, st):
    t = role_of(s, arg)
    ph = pin_holders(s)
    return dict(reply=f"*KEYHOLDER*\n*{s['ids'][t]}* holds a PIN: {yn(t in ph['host'] or t in ph['inner'])}.", gm_note="Truthful.")


def paper_trail(s, role, arg, rng, st):
    other = [r for r in pin_holders(s)["host"] if r != role][0]
    return dict(reply=f"*PAPER TRAIL*\nThe other <<pin_host>> holder is *{s['ids'][other]}*.", gm_note="Truthful.")


def sensor_ping(s, role, arg, rng, st):
    t = (arg or "").strip()
    if not re.fullmatch(r"\d{2}:\d{2}", t) or not ("23:00" <= t <= "23:20"):
        raise ValueError("Give a time between 23:00 and 23:20 like '23:10'.")
    return dict(reply=f"*SENSOR PING*\nAt `{t}` the <<sensor_name>> counted *{len(below_at(s, t))}* people below Door 1.", gm_note="Truthful (count only).")


def forensics(s, role, arg, rng, st):
    how = "a *tool* (something wedged the door)" if s["variants"]["entry_method"] == "coaster" else "*bare hands* (no tool, no trace)"
    return dict(reply=f"*DOOR FORENSICS*\nThe untapped entry through Door 1 was made with {how}.", gm_note="Truthful.")


def signal_trace(s, role, arg, rng, st):
    t = role_of(s, arg)
    return dict(reply=f"*SIGNAL TRACE*\nThe phone that left the upstairs Wi-Fi belongs to *{s['ids'][t]}*: {yn(s['variants']['wifi_owner'] == t)}.", gm_note="Truthful.")


def router_logs(s, role, arg, rng, st):
    from dossiers import wifi_window
    a, b = wifi_window(s)
    return dict(reply="*ROUTER LOGS*\nPublished anonymously to the group.",
                public=f"*ROUTER LOGS RECOVERED*\n\nThe phone that left the upstairs Wi-Fi dropped at `{a}` and rejoined at `{b}`.",
                gm_note="Post the PUBLIC message to the group chat (do not say who requested it).")


def overhear(s, role, arg, rng, st):
    from dossiers import intel_leads
    t = role_of(s, arg)
    used = st.setdefault("used_leads", {}).setdefault(t, [])
    fresh = [l for l in intel_leads(s) if l["role"] == t and l["text"] not in used]
    if not fresh:
        return dict(reply=f"*OVERHEARD*\nNothing new on *{s['ids'][t]}*.", gm_note="No unused leads.", spent=False)
    pick = rng.choice(fresh)
    used.append(pick["text"])
    return dict(reply=f"*OVERHEARD*\n{pick['text']}", gm_note="Truthful lead.")


def witness(s, role, arg, rng, st):
    t = role_of(s, arg)
    return dict(reply=f"*WITNESS STATEMENT*\n*{s['ids'][t]}* was upstairs the whole time between `23:05` and `23:20`: {yn(t in ('donor', 'router', 'bystander'))}.", gm_note="Truthful.")


H = {f.__name__: f for f in (cover, misdirect, eavesdrop_door, lucky_find, keyholder, paper_trail,
                             sensor_ping, forensics, signal_trace, router_logs, overhear, witness)}

ABILITIES = {
    "killer": [
        dict(key="cover", name="Cover Tracks", limit="day", arg=None, fn="cover", blurb="Learn which of the three public tells (Wi-Fi gap, coaster, glove finger) point at you."),
        dict(key="misdirect", name="Misdirect", limit="game", arg="id", fn="misdirect", blurb="Name an ID. The Archivist sends an anonymous UNVERIFIED tip placing it near Door 2 at 23:10 to two other players. It may be a lie, and the Archivist never confirms it."),
    ],
    "kitty": [
        dict(key="eavesdrop", name="Eavesdrop", limit="day", arg=None, fn="eavesdrop_door", blurb="Learn one ID (not you) who was below Door 1 at 23:10, if anyone."),
        dict(key="lucky", name="Lucky Find", limit="game", arg=None, fn="lucky_find", blurb="Learn who the silicone coaster belongs to."),
    ],
    "donor": [
        dict(key="keyholder", name="Keyholder", limit="day", arg="id", fn="keyholder", blurb="Learn whether a named ID holds any PIN."),
        dict(key="papertrail", name="Paper Trail", limit="game", arg=None, fn="paper_trail", blurb="Learn the other <<pin_host>> holder."),
    ],
    "checker": [
        dict(key="ping", name="Sensor Ping", limit="day", arg="time", fn="sensor_ping", blurb="Learn how many people were below Door 1 at a minute between 23:00 and 23:20."),
        dict(key="forensics", name="Door Forensics", limit="game", arg=None, fn="forensics", blurb="Learn whether the untapped Door 1 entry used a tool or bare hands."),
    ],
    "router": [
        dict(key="trace", name="Signal Trace", limit="day", arg="id", fn="signal_trace", blurb="Learn whether a named ID's phone is the one that left the upstairs Wi-Fi."),
        dict(key="logs", name="Router Logs", limit="game", arg=None, fn="router_logs", blurb="Anonymously publish the exact time that phone dropped off and rejoined the Wi-Fi."),
    ],
    "bystander": [
        dict(key="overhear", name="Overhear", limit="day", arg="id", fn="overhear", blurb="Learn one true lead about a named ID (not repeated)."),
        dict(key="witness", name="Witness Statement", limit="game", arg="id", fn="witness", blurb="Learn whether a named ID was upstairs the whole time from 23:05 to 23:20."),
    ],
}


def ability_lines(role):
    out = []
    for a in ABILITIES.get(role, []):
        when = "once per day" if a["limit"] == "day" else "once per game"
        use = f"ABILITY {a['key']}" + (" <ID>" if a["arg"] == "id" else " <HH:MM>" if a["arg"] == "time" else "")
        out.append(f"• *{a['name']}* ({when}): {a['blurb']} Use: DM the Archivist `{use}`")
    return out


def _load():
    return json.loads(LOG_PATH.read_text(encoding="utf-8")) if LOG_PATH.exists() else {"uses": [], "used_leads": {}}


def status_for(s, player_name, day=None):
    day = day or str(date.today())
    role = next((r for r, p in s["players"].items() if p["name"].lower() == player_name.lower()), None)
    if role is None or role == "skimmer":
        raise ValueError(f"{player_name!r} is not an investigator.")
    st = _load()
    rows = []
    for a in ABILITIES[role]:
        n = [u for u in st["uses"] if u["player"] == s["players"][role]["name"] and u["key"] == a["key"]]
        used = bool(n) if a["limit"] == "game" else any(u["date"] == day for u in n)
        rows.append((a, used))
    return role, rows


def use_ability(s, player_name, key, arg=None, day=None, preview=False, rng=None):
    rng = rng or random.SystemRandom()
    day = day or str(date.today())
    role, rows = status_for(s, player_name, day)
    match = [(a, used) for a, used in rows if a["key"] == key]
    if not match:
        raise ValueError(f"{s['players'][role]['name']} has no ability '{key}'. Theirs: {', '.join(a['key'] for a, _ in rows)}")
    a, used = match[0]
    if used:
        raise ValueError(f"'{a['name']}' is already used ({'today' if a['limit'] == 'day' else 'this game'}).")
    st = _load()
    res = H[a["fn"]](s, role, arg, rng, st)
    for k in ("reply", "public"):
        if res.get(k):
            res[k] = sk(res[k], s)
    res["tips"] = [(n, p, sk(m, s)) for n, p, m in res.get("tips", [])]
    res["player"], res["phone"] = s["players"][role]["name"], s["players"][role]["phone"]
    if not preview and res.get("spent", True):
        st["uses"].append({"date": day, "player": res["player"], "key": key, "arg": arg or ""})
    if not preview:
        LOG_PATH.write_text(json.dumps(st, indent=2), encoding="utf-8")
    return res
