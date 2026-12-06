"""Your numbers over many matches.

After each match the coach adds one line to reports/history.jsonl. The debrief then compares
this match with your last matches, and the Control Panel shows the list on the Reports page.
"""
import json
import os
from datetime import datetime
from statistics import median

PATH = os.path.join("reports", "history.jsonl")
COMPARE_LAST = 5        # The debrief compares with this many earlier matches.
MIN_EARLIER = 2         # It needs at least this many earlier matches.

# name: (label, how to compute it, smaller is better, minimum data to use it)
METRICS = {
    "moving": ("first shots while moving", lambda m: _rate(m["moving"], m["judged"]), True, ("judged", 5)),
    "long_sprays": ("long sprays", lambda m: _rate(m["long_sprays"], m["bursts"]), True, ("bursts", 5)),
    "deaths": ("deaths per round", lambda m: _rate(m["deaths"], m["rounds"], pct=False), True, ("rounds", 5)),
    "no_counter": ("stops without a counter-strafe", lambda m: _rate(m["stops"] - m["counter"], m["stops"]), True, ("stops", 5)),
    "bad_reloads": ("bad reloads per round", lambda m: _rate(m["bad_reloads"], m["rounds"], pct=False), True, ("rounds", 5)),
    # 2SS (two-shot strafe): short bursts followed by a strafe, of all judged bursts. Bigger is better.
    "twoss": ("bursts with a 2SS", lambda m: _rate(m["twoss"], m["twoss_judged"]), False, ("twoss_judged", 5)),
    # Crosshair placement: fights where the crosshair was at head height when the enemy appeared. Bigger is better.
    "crosshair_ok": ("fights with the crosshair at head height",
                     lambda m: _rate(m["crosshair_good"], m["fights"]), False, ("fights", 5)),
}
PERCENT = ("moving", "long_sprays", "no_counter", "twoss", "crosshair_ok")


def _rate(part, whole, pct=True):
    if not whole:
        return None
    return round(100.0 * part / whole) if pct else round(part / float(whole), 2)


RANKED = ("competitive", "premier")
CASUAL = ("unrated", "swiftplay")


def mode_kind(mode):
    """"ranked", "casual", "other" or "" (not known) for a game mode word."""
    mode = (mode or "").lower()
    if not mode:
        return ""
    if mode == "deathmatch":
        return "deathmatch"            # 6 Dec: Deathmatch sessions are compared only with each other.
    return "ranked" if mode in RANKED else "casual" if mode in CASUAL else "other"


def mode_name(mode):
    names = {"competitive": "Competitive (ranked)", "swiftplay": "Swiftplay", "unrated": "Unrated",
             "premier": "Premier", "deathmatch": "Deathmatch", "spikerush": "Spike Rush"}
    mode = (mode or "").lower()
    return names.get(mode, mode.capitalize())


def same_kind(entries, mode):
    """Only the matches of the same type: ranked with ranked, casual with casual (19 Nov).
    When the mode is not known, all matches count, as before."""
    kind = mode_kind(mode)
    if not kind:
        return [e for e in entries if mode_kind(e.get("mode")) != "deathmatch"]
    return [e for e in entries if mode_kind(e.get("mode")) == kind]


def summarize(rounds, result, won, lost, personality=None, when=None, mode=None, agent=None, map_name=None,
              tolerance=18):
    """One history line from the RoundStats of one match (or of one Deathmatch, as one "round")."""
    s = lambda k: sum(getattr(r, k, 0) for r in rounds)
    offsets = [o for r in rounds for o in r.crosshair_offsets]
    return {
        "date": (when or datetime.now()).strftime("%Y-%m-%d %H:%M"),
        "result": result or "", "won": won, "lost": lost, "rounds": len(rounds),
        "deaths": s("deaths"), "bursts": s("bursts"), "judged": s("judged_bursts"),
        "moving": s("moving_bursts"), "long_sprays": s("long_sprays"), "bad_reloads": s("bad_reloads"),
        "stops": s("stops"), "counter": s("counter_stops"),
        "fights": len(offsets), "crosshair": round(median(offsets), 1) if offsets else None,
        "crosshair_good": sum(1 for o in offsets if abs(o) <= tolerance),
        "personality": personality or "", "mode": (mode or "").lower(),
        "twoss": s("twoss"), "twoss_judged": s("twoss_judged"), "twoss_sprays": s("twoss_sprays"),
        "agent": agent or "", "map": map_name or "",
    }


def load(path=PATH):
    out = []
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass   # A broken line (for example a crash during writing) is skipped.
    return out


def add(entry, path=PATH):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def add_season(name, path=PATH, when=None):
    """Mark the start of a new competitive season. Trends then compare only matches after it."""
    add({"season": str(name).strip()[:40] or "New season", "date": (when or datetime.now()).strftime("%Y-%m-%d %H:%M")}, path)


def matches(entries):
    return [e for e in entries if "season" not in e]


def this_season(entries):
    """The matches after the newest season mark (all matches when there is no mark)."""
    for i in range(len(entries) - 1, -1, -1):
        if "season" in entries[i]:
            return matches(entries[i + 1:])
    return matches(entries)


def rates(entry):
    """The metrics of one match, as numbers (percent or per round). None when there is too little data."""
    out = {}
    for name, (_, fn, _, (need_key, need)) in METRICS.items():
        try:
            out[name] = fn(entry) if entry.get(need_key, 0) >= need else None
        except (KeyError, TypeError):
            out[name] = None            # An old or partial history line.
    return out


def trend(current, earlier):
    """One sentence about the biggest change against your earlier matches, or None.

    earlier is the history list. Only matches in the current season count.
    """
    earlier = same_kind(this_season(earlier), current.get("mode"))[-COMPARE_LAST:]
    if len(earlier) < MIN_EARLIER:
        return None
    now = rates(current)
    best = None
    for name, (label, _, smaller_better, _) in METRICS.items():
        before = [rates(e)[name] for e in earlier]
        before = [b for b in before if b is not None]
        if now[name] is None or len(before) < MIN_EARLIER:
            continue
        avg = sum(before) / len(before)
        change = now[name] - avg
        # Compare changes of different metrics on one scale: percent points, or deaths x 100.
        size = abs(change) if name in PERCENT else abs(change) * 100
        if size < 8:
            continue
        better = (change < 0) == smaller_better
        if best is None or size > best[0]:
            best = (size, name, label, now[name], avg, better, len(before))
    if best is None:
        return None
    _, name, label, value, avg, better, n = best
    kind = {"ranked": "ranked ", "casual": "casual "}.get(mode_kind(current.get("mode")), "")
    if name in PERCENT:
        text = f"{value} percent this match, against {round(avg)} percent in your last {n} {kind}matches"
    else:
        text = f"{value:.1f} this match, against {avg:.1f} in your last {n} {kind}matches"
    first = "Progress:" if better else "Watch this:"
    return f"{first} {label.capitalize()}, {text}."


def table(entries, last=20):
    """Rows for the Control Panel: newest first."""
    rows = []
    for e in reversed(entries[-last:]):
        if "season" in e:
            rows.append({"season": e["season"], "date": e.get("date", "")})
            continue
        r = rates(e)
        rows.append({"date": e.get("date", ""), "result": e.get("result", ""),
                     "score": f"{e.get('won', 0)}-{e.get('lost', 0)}", "rounds": e.get("rounds", 0), **r,
                     "crosshair": e.get("crosshair"), "combat": e.get("board_score"),
                     "mode": mode_name(e.get("mode")), "kind": mode_kind(e.get("mode")),
                     "map": e.get("map", ""), "agent": e.get("agent", ""),
                     "kda": (f"{e['board_kills']}/{e['board_deaths']}/{e['board_assists']}"
                             if "board_kills" in e else None)})
    return rows


def update_last(fields, path=PATH):
    """Add fields (for example the scoreboard numbers) to the newest match in the history."""
    entries = load(path)
    for i in range(len(entries) - 1, -1, -1):
        if "season" not in entries[i]:
            entries[i].update(fields)
            break
    else:
        return
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for e in entries:
            f.write(json.dumps(e) + "\n")
    os.replace(tmp, path)


def map_rates(entries, mode_kind_filter=None):
    """Win rate for each map, worst first: [{"map", "played", "won", "lost", "rate"}]. Only matches with a map name."""
    maps = {}
    for e in matches(entries):
        name = e.get("map")
        if not name or e.get("result") not in ("VICTORY", "DEFEAT"):
            continue
        if mode_kind_filter and mode_kind(e.get("mode")) != mode_kind_filter:
            continue
        m = maps.setdefault(name, {"map": name, "played": 0, "won": 0, "lost": 0})
        m["played"] += 1
        m["won" if e["result"] == "VICTORY" else "lost"] += 1
    out = list(maps.values())
    for m in out:
        m["rate"] = round(100 * m["won"] / m["played"])
    return sorted(out, key=lambda m: (m["rate"], -m["played"]))


def week_review(entries, start, end):
    """The weekly check-in from the numbers: (what improved, what keeps repeating), each a sentence or None.

    start and end are dates. The week is compared with the matches before it.
    """
    def day(e):
        try:
            return datetime.strptime(e.get("date", "")[:10], "%Y-%m-%d").date()
        except ValueError:
            return None
    ms = matches(entries)
    week = [e for e in ms if day(e) and start <= day(e) <= end]
    before = [e for e in ms if day(e) and day(e) < start][-10:]
    if not week:
        return None, None
    def avg(group, name):
        vals = [rates(e)[name] for e in group]
        vals = [v for v in vals if v is not None]
        return sum(vals) / len(vals) if vals else None
    improved, best = None, 0
    for name, (label, _, smaller_better, _) in METRICS.items():
        a, b = avg(before, name), avg(week, name)
        if a is None or b is None:
            continue
        gain = (a - b) if smaller_better else (b - a)
        size = gain if name in PERCENT else gain * 100
        if size > best and size >= 5:
            unit = " percent" if name in PERCENT else ""
            improved, best = f"{label.capitalize()}: {round(b, 1) if unit == '' else round(b)}{unit}, from {round(a, 1) if unit == '' else round(a)}{unit}.", size
    # What repeats: the metric that is worst against its goal most often this week.
    limits = {"moving": 30, "long_sprays": 20, "no_counter": 60, "twoss": None}
    counts = {}
    for e in week:
        r = rates(e)
        for name, limit in limits.items():
            v = r.get(name)
            if v is None:
                continue
            bad = (v < 30) if name == "twoss" else (v > limit)
            if bad:
                counts[name] = counts.get(name, 0) + 1
    repeating = None
    if counts:
        name = max(counts, key=counts.get)
        repeating = f"Too many {METRICS[name][0]} in {counts[name]} of {len(week)} matches." if name != "twoss" else \
            f"Few bursts with a 2SS in {counts[name]} of {len(week)} matches."
    return improved, repeating
