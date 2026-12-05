"""The guided Range warm-up, from Slayerkey's 30-day routine video (about 10 minutes, Vandal only).

Say "Friday, start the warm-up" in the Range. The coach takes you through four stages:
  1. 2SS at a wall: two bullets, strafe, repeat, a little faster each day. The coach counts your
     2SS and moves on after 20 of them (or after 3 minutes).
  2. Practice bots, no strafe: track one bot left and right. Each time you stop, fire two shots.
  3. Practice bots, medium speed: keep moving. When a bot appears, stop and shoot. Goal: 25.
  4. Practice bots with strafe: keep moving. When the bot stops, do your 2SS until it is down.
     Match its movement, so your crosshair stays on it.
The coach cannot count bot kills, so in stages 2 to 4 say "Friday, next" when you finish.
After 4 minutes in a stage, the coach moves on by itself. At the end, it marks your warm-up as
done and says the Deathmatch goal: take 9 of every 10 fights with 2SS, and work on pre-aim and
crosshair placement.
"""

STAGES = [
    {"name": "2SS at a wall",
     "say": "Warm-up, about 10 minutes, Vandal only. Stage 1: 2SS at a wall. Fire two bullets, strafe, repeat. "
            "Go a little faster than yesterday. I will move on after 20 clean ones.",
     "need_2ss": 20, "max_s": 180},
    {"name": "Bots, no strafe",
     "say": "Stage 2: practice bots with no strafe. Pick one bot and track it as you move left and right. "
            "Each time you stop, fire two shots. About 30 seconds. Say Friday, next, when you are ready.",
     "max_s": 240},
    {"name": "Bots, medium speed",
     "say": "Stage 3: practice bots at medium speed. Keep moving. When a bot appears, stop and shoot. "
            "The goal is 25. Say Friday, next, when you finish.",
     "max_s": 240},
    {"name": "Bots with strafe",
     "say": "Stage 4: turn on strafing bots. Keep moving, and when the bot stops, do your 2SS until it is down. "
            "Try to match its movement, so your crosshair stays on it. Say Friday, next, when you finish.",
     "max_s": 240},
]

OUTRO = ("Range warm-up done. Now play one or two Deathmatches. Take 9 of every 10 fights with 2SS, "
         "and practise pre-aim and crosshair placement. Ask me, how's my 2SS, at any time.")


class Warmup:
    def __init__(self, t):
        self.stage = 0
        self.stage_t = t
        self.twoss = 0
        self.bursts = 0

    @property
    def done(self):
        return self.stage >= len(STAGES)

    def start(self):
        return STAGES[0]["say"]

    def next(self, t):
        """Go to the next stage. Returns the line to say."""
        if self.done:
            return OUTRO
        self.stage += 1
        self.stage_t = t
        self.twoss = 0
        return OUTRO if self.done else STAGES[self.stage]["say"]

    def add(self, kind, t):
        """One judged burst. Stage 1 counts 2SS. Returns a line to say, or None."""
        if self.done:
            return None
        self.bursts += 1
        need = STAGES[self.stage].get("need_2ss")
        if not need:
            return None
        if kind == "2ss":
            self.twoss += 1
            if self.twoss == need // 2:
                return f"{self.twoss}. Halfway. Push the pace."
            if self.twoss >= need:
                return f"{need} clean. " + self.next(t)
        return None

    def tick(self, t):
        """Move on after the time limit of a stage. Returns a line to say, or None."""
        if self.done:
            return None
        if t - self.stage_t >= STAGES[self.stage]["max_s"]:
            return "Time is up for this stage. " + self.next(t)
        return None

    def progress(self):
        if self.done:
            return "done"
        s = STAGES[self.stage]
        extra = f", {self.twoss} of {s['need_2ss']} 2SS" if s.get("need_2ss") else ""
        return f"stage {self.stage + 1} of {len(STAGES)}: {s['name']}{extra}"


def text_warmup():
    """The warm-up as text, for the Routine page."""
    return {"stages": [{"name": s["name"], "text": s["say"].split(": ", 1)[-1] if s is not STAGES[0]
                        else s["say"].split("Stage 1: ", 1)[-1]} for s in STAGES], "outro": OUTRO}
