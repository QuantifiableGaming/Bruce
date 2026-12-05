"""The 2SS lesson: a guided lesson in the Range.

Say "Friday, teach me 2SS". The coach explains the two-shot strafe, then takes you through three
steps. It watches each burst (the same check as the strafe game) and goes to the next step when
you do the step 5 times. Turn off Infinite Ammo first: the coach counts shots from the ammo number.

2SS is from Slayerkey's SkyHigh Routine and his video "the two-strafe Slayer": with the Vandal,
fire two bullets at a wall, strafe, and repeat. Push the pace a little each day. Some movement
error means you are near the limit, which is the point.
"""

INTRO = ("2SS lesson. 2SS means two-shot strafe. Take the Vandal and pick any wall. Fire two bullets, strafe "
         "with A or D, then fire two more. Your shots are accurate only when you stop, so you stop, fire two, "
         "and move again. Done fast, it is close to the fastest you can shoot accurately, and you are the "
         "hardest target to hit. It is your main fighting style. Do it slowly first. Speed comes later.")

STEPS = [
    {"name": "Two shots only",
     "say": "Step 1. Fire two shots, then let go of the fire button. Two shots, every time. Do it 5 times.",
     "goal": "short", "need": 5,
     "done": "Good. That is a clean two-shot burst."},
    {"name": "Burst, then strafe",
     "say": "Step 2. Now strafe right after the burst. Fire two shots, then press A or D at once. Do it 5 times.",
     "goal": "2ss", "need": 5,
     "done": "Good. That is a 2SS."},
    {"name": "Keep the rhythm",
     "say": "Step 3. Now string them together. Two shots, strafe, two shots, strafe. Get 5 in a row with no spray.",
     "goal": "streak", "need": 5,
     "done": "That is the rhythm."},
    {"name": "Push the pace",
     "say": "Step 4. Now push the pace. Get 8 in a row, each one less than a second after the last. "
            "Some movement error is fine. It means you are near the limit.",
     "goal": "fast", "need": 8, "gap_s": 1.0,
     "done": "Fast and clean."},
]

OUTRO = ("Lesson done. Push the pace a little more each day. In Deathmatch, take 9 of every 10 fights with 2SS, "
         "and do not panic spray when someone shoots first. For a score, say Friday, start the strafe game.")

SPRAY_HINT = "That was a spray. Let go of the fire button after two shots."
STILL_HINT = "You stood still after the burst. Press A or D right after your two shots."


class Lesson:
    def __init__(self):
        self.step = -1             # -1: the intro has not been said yet
        self.count = 0
        self.streak = 0
        self.hints = {"spray": 0, "still": 0}
        self.last_t = None

    @property
    def done(self):
        return self.step >= len(STEPS)

    def start(self):
        """The first lines to say."""
        self.step = 0
        return [INTRO, STEPS[0]["say"]]

    def add(self, kind, t=None):
        """One judged burst ("2ss", "still" or "spray") at time t. Returns the lines to say (often none)."""
        if self.step < 0 or self.done:
            return []
        prev, self.last_t = self.last_t, t
        goal = STEPS[self.step]["goal"]
        out = []
        if kind == "spray":
            self.streak = 0
            self.hints["spray"] += 1
            if self.hints["spray"] in (1, 3, 6):
                out.append(SPRAY_HINT)
            if goal in ("streak", "fast"):
                self.count = 0
            return out
        if goal == "short":
            self.count += 1                       # 1 to 3 shots: a short burst, with or without a strafe
        elif goal == "2ss":
            if kind == "2ss":
                self.count += 1
            else:
                self.hints["still"] += 1
                if self.hints["still"] in (1, 3, 6):
                    out.append(STILL_HINT)
        elif goal == "fast":
            quick = t is None or prev is None or t - prev <= STEPS[self.step].get("gap_s", 1.0)
            if kind == "2ss" and (quick or self.count == 0):
                self.count += 1
            elif kind == "2ss":
                self.count = 1                    # Too slow: this one starts a new run.
                if self.hints.get("slow", 0) in (0, 3):
                    out.append("A bit faster. Less than a second between bursts.")
                self.hints["slow"] = self.hints.get("slow", 0) + 1
            else:
                self.count = 0
        elif goal == "streak":
            if kind == "2ss":
                self.streak += 1
                self.count = self.streak
            else:
                self.streak = self.count = 0
                out.append("Streak reset. Strafe after every burst.")
        if self.count >= STEPS[self.step]["need"]:
            out.append(STEPS[self.step]["done"])
            self.step += 1
            self.count = self.streak = 0
            out.append(STEPS[self.step]["say"] if not self.done else OUTRO)
        return out

    def progress(self):
        if self.step < 0:
            return "not started"
        if self.done:
            return "done"
        s = STEPS[self.step]
        return f"step {self.step + 1} of {len(STEPS)}: {s['name']}, {self.count} of {s['need']}"


def text_lesson():
    """The lesson as text, for the Routine page."""
    return {"intro": INTRO, "steps": [{"name": s["name"], "text": s["say"]} for s in STEPS], "outro": OUTRO}
