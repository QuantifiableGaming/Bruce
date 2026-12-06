"""The 30-day routine: your plan, your session focus, your journal and your stop rule.

Based on Slayerkey's SkyHigh Routine (the "30-Day Valorant Rank-Up Routine"). The plan is in
routine_plan.yaml. Your own data is in reports/routine.json: the Control Panel's Routine page
and the coach both read and write it.

A session is one calendar day. The coach keeps for each session:
- the focus (from "Friday, my focus is ..." or the Routine page; else the plan's focus for the day)
- the journal ("Friday, I feel ...": before your first game it is the "before" note, after it the "after" note)
- the games (result, mode, agent, map), for the reset after a block and the stop rule
- whether you played a Deathmatch warm-up
"""
import json
import os
from datetime import date, datetime

import yaml

PATH = os.path.join("reports", "routine.json")
PLAN_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "routine_plan.yaml")
DAYS = 30
KEEP_SESSIONS = 90

DEFAULTS = {
    "start_date": None,          # "2026-12-05". None: the plan is not started.
    "rank": "",
    "goal": "",
    "main_agent": "",
    "block_games": 3,            # After this many games in a session, the coach asks the reset questions.
    "stop_losses_in_row": 2,     # Stop rule: this many losses in a row. 0: off.
    "stop_games": 0,             # Stop rule: this many games in a session. 0: off.
    "done_days": [],
    "sessions": [],
    "checkins": {},              # week number (as text) -> {"improved", "repeating", "next", "feedback"}
    "journey": {},               # {"started", "start_rank", "goal", "agent", "ranks": [{"date", "rank"}]}
    "derank": "auto",            # The derank principle to work on: "auto" (one each week), a key of DERANK, or "all".
}

# Ranks, lowest first. "Radiant" has no number.
TIERS = ["Iron", "Bronze", "Silver", "Gold", "Platinum", "Diamond", "Ascendant", "Immortal"]
RANKS = [f"{t} {n}" for t in TIERS for n in (1, 2, 3)] + ["Radiant"]
_NUM = {"1": 1, "one": 1, "won": 1, "2": 2, "two": 2, "to": 2, "too": 2, "3": 3, "three": 3, "tree": 3, "free": 3}
_TIER_WORDS = {"iron": "Iron", "bronze": "Bronze", "silver": "Silver", "gold": "Gold", "platinum": "Platinum",
               "plat": "Platinum", "diamond": "Diamond", "dia": "Diamond", "ascendant": "Ascendant",
               "ascendent": "Ascendant", "immortal": "Immortal", "radiant": "Radiant"}


def parse_rank(text):
    """ "bronze two", "Silver 1", "plat 3", "radiant" -> "Bronze 2" ... or None."""
    words = str(text or "").lower().replace(",", " ").replace(".", " ").split()
    for i, w in enumerate(words):
        tier = _TIER_WORDS.get(w)
        if not tier:
            continue
        if tier == "Radiant":
            return "Radiant"
        for nxt in words[i + 1:i + 3]:
            if nxt in _NUM:
                return f"{tier} {_NUM[nxt]}"
        return f"{tier} 1" if len(words) == i + 1 else None
    return None


def rank_index(rank):
    try:
        return RANKS.index(str(rank).strip().title().replace("Of", "of"))
    except ValueError:
        return None


def rank_gap(rank, goal):
    """How many rank steps from rank to goal (negative: past it), or None."""
    a, b = rank_index(rank), rank_index(goal)
    return None if a is None or b is None else b - a


# The three derank principles from Slayerkey's routine video. Questions and reminders only: never tactics.
DERANK = {
    "blame": {"name": "Absorb the blame",
              "say": "Look at your own mistakes, not your teammates'. Ask: what could I do differently?",
              "question": "What could you do differently?"},
    "plan": {"name": "Have a plan before each round",
             "say": "Do not waste the buy phase. Start each round with one thing you will try.",
             "question": "What is your plan this round?"},
    "kind": {"name": "Do not beat yourself up",
             "say": "The result says nothing about you as a player. A mistake you can see is one you can fix.",
             "question": "Mistakes are how you improve. What would have made that good?"},
}
DERANK_ORDER = ["blame", "plan", "kind"]
# Words that sound like beating yourself up, in a journal note or a chat.
SELF_TALK = ["i'm trash", "im trash", "i am trash", "i suck", "i'm so bad", "i am so bad", "i'm terrible",
             "i am terrible", "i'm useless", "i am useless", "i'm garbage", "i'm hopeless", "i can't aim",
             "i'm the worst", "i am the worst", "i'm bad at this", "i'm playing terrible", "i'm playing badly",
             "i hate myself", "i'm awful", "i am awful"]
QUEUE_MODES = ("competitive", "premier", "unrated", "swiftplay")   # Games that count for the block and the stop rule.


def load_plan(path=PLAN_PATH):
    try:
        with open(path, encoding="utf-8") as fh:
            data = yaml.safe_load(fh) or {}
    except (OSError, ValueError) as exc:
        print(f"[routine] Could not read the plan {path}: {exc}")
        data = {}
    days = {int(k): v or {} for k, v in (data.get("days") or {}).items()}
    weeks = {int(k): v or {} for k, v in (data.get("weeks") or {}).items()}
    return {"days": days, "weeks": weeks}


def week_of(day):
    return min(5, (day - 1) // 7 + 1) if day else None


class Routine:
    def __init__(self, path=PATH, plan=None, today=None):
        self.path = path
        self.plan = plan or load_plan()
        self._today = today            # A fixed date for tests.
        self.data = self.load()

    # --- file ---
    def load(self):
        data = dict(DEFAULTS)
        data["done_days"], data["sessions"], data["checkins"] = [], [], {}
        try:
            with open(self.path, encoding="utf-8") as fh:
                data.update(json.load(fh) or {})
        except FileNotFoundError:
            pass
        except (OSError, ValueError) as exc:
            print(f"[routine] Could not read {self.path}: {exc}")
        return data

    def save(self):
        """Read the file again and merge, because the Control Panel can change it while the coach runs."""
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        self.data["sessions"] = self.data["sessions"][-KEEP_SESSIONS:]
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(self.data, fh, indent=1)
        os.replace(tmp, self.path)

    def reload_settings(self):
        """Take the settings from the file (the Routine page may have changed them). Keep the sessions."""
        fresh = self.load()
        for key in ("start_date", "rank", "goal", "main_agent", "block_games", "stop_losses_in_row", "stop_games",
                    "done_days", "checkins", "derank"):
            self.data[key] = fresh.get(key, self.data.get(key))
        # A focus typed on the Routine page while the coach runs.
        mine, theirs = self.session(create=False), None
        for s in fresh.get("sessions", []):
            if s.get("date") == self.today().isoformat():
                theirs = s
        if mine is not None and theirs and theirs.get("focus_set_t", 0) > mine.get("focus_set_t", 0):
            mine["focus"], mine["focus_set_t"] = theirs.get("focus"), theirs.get("focus_set_t")

    # --- the plan ---
    def today(self):
        return self._today or date.today()

    def day(self):
        """The plan day (1 to 30), or None when the plan is not started. After day 30: 30."""
        start = self.data.get("start_date")
        if not start:
            return None
        try:
            n = (self.today() - date.fromisoformat(str(start))).days + 1
        except ValueError:
            return None
        return max(1, min(DAYS, n)) if n >= 1 else None

    def day_plan(self, day=None):
        day = day or self.day()
        if not day:
            return None
        d = self.plan["days"].get(day, {})
        w = week_of(day)
        wk = self.plan["weeks"].get(w, {})
        return {"day": day, "week": w, "week_name": wk.get("name", ""), "base": wk.get("base", ""),
                "focus": d.get("focus", ""), "action": d.get("action", ""), "done": day in self.data["done_days"]}

    # --- the journey ---
    def start_journey(self, rank, goal, agent):
        """Start a new journey: day 1 is today. The plan settings take the same values."""
        today = self.today().isoformat()
        self.data.update(start_date=today, rank=rank, goal=goal, main_agent=agent or "", done_days=[], checkins={})
        self.data["journey"] = {"started": today, "start_rank": rank, "goal": goal, "agent": agent or "",
                                "ranks": [{"date": today, "rank": rank}]}
        self.save()

    def set_rank(self, rank):
        """A new current rank (a rank up or a derank). Returns the line for the coach."""
        old = self.data.get("rank")
        self.data["rank"] = rank
        j = self.data.setdefault("journey", {})
        j.setdefault("ranks", []).append({"date": self.today().isoformat(), "rank": rank})
        self.save()
        step = rank_gap(old, rank) if old else None
        goal = self.data.get("goal")
        gap = rank_gap(rank, goal) if goal else None
        text = f"Rank saved: {rank}."
        if step and step > 0:
            text = f"{rank}. Nice, that is {step} rank{'s' if step != 1 else ''} up."
        elif step and step < 0:
            text = f"{rank} saved. A derank is part of the climb. Keep to the plan."
        if gap is not None:
            if gap <= 0:
                text += f" You reached your goal, {goal}! Set a new goal on the Journey page."
            else:
                text += f" {gap} more to {goal}."
        return text

    def journey_line(self, entries=None):
        """ "How's my journey?" """
        j = self.data.get("journey") or {}
        if not j.get("started"):
            return "You have no journey yet. Say Friday, start my journey."
        day, rank, goal = self.day(), self.data.get("rank"), self.data.get("goal")
        text = f"Day {day} of {DAYS}. You started at {j.get('start_rank')}, you are {rank} now, and your goal is {goal}."
        gap = rank_gap(rank, goal)
        if gap is not None and gap > 0:
            text += f" {gap} rank{'s' if gap != 1 else ''} to go."
        if entries is not None:
            from . import history

            games = [e for e in history.matches(entries) if e.get("date", "")[:10] >= j["started"]
                     and e.get("result") in ("VICTORY", "DEFEAT")]
            if games:
                won = sum(e["result"] == "VICTORY" for e in games)
                text += f" Since the start: {won} wins and {len(games) - won} losses."
        return text

    def journey_info(self, entries):
        """Everything the Journey page shows."""
        from . import history

        j = dict(self.data.get("journey") or {})
        if not j.get("started"):
            return {"started": None}
        rank, goal = self.data.get("rank"), self.data.get("goal")
        a, b, c = rank_index(j.get("start_rank")), rank_index(rank), rank_index(goal)
        games = [e for e in history.matches(entries) if e.get("date", "")[:10] >= j["started"]]
        dms = [e for e in games if e.get("mode") == "deathmatch"]
        games = [e for e in games if e.get("mode") != "deathmatch"]      # Deathmatches have their own table.
        dm_rows = [dict(date=e.get("date"), minutes=e.get("minutes"), **{k: history.rates(e).get(k) for k in
                                                                         ("twoss", "moving", "crosshair_ok")})
                   for e in dms[-10:][::-1]]
        played = [e for e in games if e.get("result") in ("VICTORY", "DEFEAT")]
        won = sum(e["result"] == "VICTORY" for e in played)
        agent = (self.data.get("main_agent") or "").lower()
        on_main = sum(1 for e in games if agent and str(e.get("agent", "")).lower() == agent)
        with_agent = sum(1 for e in games if e.get("agent"))
        trend = []
        if len(games) >= 2:
            k = max(1, min(5, len(games) // 2))
            first, last = games[:k], games[-k:]
            for name, (label, _, smaller_better, _) in history.METRICS.items():
                def avg(group):
                    vals = [history.rates(e)[name] for e in group]
                    vals = [v for v in vals if v is not None]
                    return round(sum(vals) / len(vals), 1) if vals else None
                x, y = avg(first), avg(last)
                if x is None or y is None:
                    continue
                if name in history.PERCENT:
                    x, y = round(x), round(y)
                better = (y < x) if smaller_better else (y > x)
                trend.append({"label": label, "first": x, "last": y, "better": better if x != y else None,
                              "percent": name in history.PERCENT})
        return {"started": j["started"], "day": self.day(), "days": DAYS, "start_rank": j.get("start_rank"),
                "daily": self.daily(), "deathmatches": dm_rows,
                "rank": rank, "goal": goal, "agent": self.data.get("main_agent"),
                "ranks": j.get("ranks", []), "ladder": RANKS,
                "idx": {"start": a, "now": b, "goal": c},
                "record": {"played": len(played), "won": won, "lost": len(played) - won,
                           "rate": round(100 * won / len(played)) if played else None},
                "main_agent_games": {"on_main": on_main, "with_agent": with_agent},
                "trend": trend, "trend_n": max(1, min(5, len(games) // 2)) if len(games) >= 2 else 0,
                "done_days": len(self.data.get("done_days") or [])}

    def derank_keys(self):
        """The derank principles in use: one each week ("auto"), one you picked, or all of them."""
        choice = str(self.data.get("derank") or "auto")
        if choice == "all":
            return list(DERANK_ORDER)
        if choice in DERANK:
            return [choice]
        day = self.day()
        if not day:
            return list(DERANK_ORDER)          # No plan yet: all three.
        week = week_of(day)
        if week <= 3:
            return [DERANK_ORDER[week - 1]]
        return list(DERANK_ORDER)              # Week 4 and the last days: revisit all three.

    def derank_line(self):
        keys = self.derank_keys()
        if len(keys) == 1:
            d = DERANK[keys[0]]
            return f"This week's derank principle: {d['name']}. {d['say']}"
        return "This week, revisit the three derank principles: absorb the blame, plan each round, and be kind to yourself."

    @staticmethod
    def self_talk(text):
        t = " " + str(text or "").lower().replace("’", "'") + " "
        return any(f" {w} " in t or f" {w}," in t or f" {w}." in t for w in SELF_TALK)

    def intro_line(self):
        """What the coach says at the first start of the day."""
        p = self.day_plan()
        if not p:
            return None
        text = f"Day {p['day']} of {DAYS}: {p['focus']}. {p['action']}"
        focus = self.focus()
        if focus and focus.lower() != p["focus"].lower():
            text += f" Your session focus: {focus}."
        return text + " " + self.derank_line() + " Before you play, how do you feel? Say Friday, I feel, then your answer."

    # --- sessions ---
    def session(self, create=True):
        key = self.today().isoformat()
        for s in self.data["sessions"]:
            if s.get("date") == key:
                return s
        if not create:
            return None
        s = {"date": key, "focus": None, "focus_set_t": 0, "journal": [], "games": [], "warmup": False,
             "said": []}
        self.data["sessions"].append(s)
        return s

    def focus(self):
        """The session focus: the one you set today, else the plan's focus for the day."""
        s = self.session(create=False)
        if s and s.get("focus"):
            return s["focus"]
        p = self.day_plan()
        return p["focus"] if p else None

    def set_focus(self, text):
        s = self.session()
        s["focus"] = str(text).strip().rstrip(".")[:120]
        s["focus_set_t"] = datetime.now().timestamp()
        self.save()
        return s["focus"]

    def add_journal(self, text, kind=None):
        """Add a journal note. kind: "before", "after" or "reset". None: before the first game, else after."""
        s = self.session()
        games = len(self.queue_games(s))
        kind = kind or ("before" if games == 0 else "after")
        s["journal"].append({"time": datetime.now().strftime("%H:%M"), "kind": kind, "games": games,
                             "text": str(text).strip()[:400]})
        self.save()
        return kind

    def once(self, key):
        """True the first time today for this key (for lines the coach says once a day)."""
        s = self.session()
        if key in s["said"]:
            return False
        s["said"].append(key)
        self.save()
        return True

    @staticmethod
    def queue_games(s):
        return [g for g in s.get("games", []) if (g.get("mode") or "competitive") in QUEUE_MODES]

    RANGE_WARMUP_S = 600               # 10 minutes in the Range is the video's warm-up.

    def add_range(self, seconds):
        """Add Range time to today. Returns True when this makes the 10-minute Range warm-up complete."""
        s = self.session()
        before = s.get("range_s", 0.0)
        s["range_s"] = round(before + seconds, 1)
        done = before < self.RANGE_WARMUP_S <= s["range_s"]
        if done:
            s["warmup"] = True
        self.save()
        return done

    def deathmatches_today(self):
        s = self.session(create=False) or {}
        return sum(1 for g in s.get("games", []) if g.get("mode") == "deathmatch")

    def daily(self, days=14):
        """One line for each recent day: date, Range minutes, Deathmatches, games, wins, warm-up."""
        out = []
        for s in self.data["sessions"][-days:][::-1]:
            games = self.queue_games(s)
            out.append({"date": s.get("date"), "range_min": round(s.get("range_s", 0) / 60),
                        "deathmatches": sum(1 for g in s.get("games", []) if g.get("mode") == "deathmatch"),
                        "games": len(games), "won": sum(1 for g in games if g.get("result") == "VICTORY"),
                        "warmup": bool(s.get("warmup"))})
        return out

    def today_line(self):
        s = self.session(create=False) or {}
        mins = round(s.get("range_s", 0) / 60)
        dms = self.deathmatches_today()
        text = f"Today: {mins} minute{'s' if mins != 1 else ''} in the Range"
        text += f", {dms} Deathmatch{'es' if dms != 1 else ''}"
        games = len(self.queue_games(s))
        text += f", and {games} game{'s' if games != 1 else ''}."
        if mins < 10:
            text += " The warm-up is 10 minutes in the Range."
        if dms < 1:
            text += " The plan says 1 or 2 Deathmatches before ranked."
        return text

    def mark_warmup(self):
        s = self.session()
        if not s.get("warmup"):
            s["warmup"] = True
            self.save()

    def warmup_missing(self, mode):
        """True when you queue a ranked game today with no Deathmatch or Range warm-up first."""
        s = self.session()
        return (mode or "").lower() in ("competitive", "premier") and not s.get("warmup") \
            and not self.queue_games(s)

    def add_game(self, result, mode=None, agent=None, map_name=None):
        """Record a finished game. Returns the lines for the coach: the reset after a block and the stop rule."""
        s = self.session()
        s["games"].append({"time": datetime.now().strftime("%H:%M"), "result": result or "",
                           "mode": (mode or "").lower(), "agent": agent or "", "map": map_name or ""})
        self.save()
        if (mode or "").lower() == "deathmatch":
            self.mark_warmup()
            return []
        out = []
        games = self.queue_games(s)
        n = len(games)
        block = int(self.data.get("block_games") or 0)
        if block and n and n % block == 0:
            focus = self.focus()
            q = f"How are you doing on {focus}?" if focus else "How are you doing on what you said you would work on?"
            out.append(("reset", f"That is {n} games. Take a short break. {q} What could you do differently? "
                                 "Say Friday, journal, then your answer."))
        losses = 0
        for g in reversed(games):
            if g["result"] != "DEFEAT":
                break
            losses += 1
        rule_l, rule_g = int(self.data.get("stop_losses_in_row") or 0), int(self.data.get("stop_games") or 0)
        if rule_l and losses >= rule_l:
            out.append(("stop", f"Stop rule: {losses} losses in a row. You set this rule before you queued. "
                                "Take a real break, or stop for today."))
        elif rule_g and n >= rule_g:
            out.append(("stop", f"Stop rule: that is {n} games today, your limit. Stop for today."))
        return out

    def agent_note(self, agent):
        """A line when you are not on your main agent, or changed agent after a loss. None when all is fine."""
        main = (self.data.get("main_agent") or "").strip()
        if not agent:
            return None
        norm = lambda a: str(a).lower().replace("/", "").strip()
        if main and norm(agent) != norm(main):
            last = None
            for s in reversed(self.data["sessions"]):
                games = [g for g in self.queue_games(s) if g.get("agent")]
                if games:
                    last = games[-1]
                    break
            if last and last["result"] == "DEFEAT" and norm(last["agent"]) == norm(main):
                return (f"You changed from {main} after a loss. The plan says to stay on your main agent, "
                        "even after a bad game.")
            return f"Your main agent is {main}. The plan says to stay on one agent."
        return None

    # --- the weekly check-in ---
    def checkin_due(self):
        """The week number whose check-in is not done yet, or None."""
        day = self.day()
        if not day or day < 8:
            return None
        for w in range(1, min(4, (day - 1) // 7) + 1):
            if str(w) not in self.data["checkins"]:
                return w
        return None

    def save_checkin(self, week, answers):
        self.data["checkins"][str(week)] = {k: str(answers.get(k, "") or "")[:400]
                                            for k in ("improved", "repeating", "next", "feedback")}
        self.save()

    def week_dates(self, week):
        start = date.fromisoformat(str(self.data["start_date"]))
        from datetime import timedelta
        a = start + timedelta(days=7 * (week - 1))
        return a, a + timedelta(days=6)

    def snapshot(self):
        """Everything the Routine page shows."""
        p = self.day_plan()
        s = self.session(create=False) or {}
        settings = {k: self.data.get(k) for k in ("start_date", "rank", "goal", "main_agent", "block_games",
                                                    "stop_losses_in_row", "stop_games", "derank")}
        plan = [self.day_plan(d) for d in range(1, DAYS + 1)] if self.data.get("start_date") else \
            [dict(self.plan["days"].get(d, {}), day=d, week=week_of(d), done=False) for d in range(1, DAYS + 1)]
        return {"settings": settings, "today": p, "focus": self.focus(), "session": s, "plan": plan,
                "weeks": {str(k): v for k, v in self.plan["weeks"].items()}, "checkins": self.data["checkins"],
                "checkin_due": self.checkin_due(), "sessions": self.data["sessions"][-14:][::-1],
                "today_line": self.today_line(),
                "derank": {"keys": self.derank_keys(), "line": self.derank_line(),
                           "all": [dict(v, key=k) for k, v in DERANK.items()]}}
