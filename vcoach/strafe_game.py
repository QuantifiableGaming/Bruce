"""The 2SS game: a 60 second Range game for the two-shot strafe (Slayerkey's 2SS).

Say "Friday, start the strafe game" in the Range. Then fire a short burst (2 shots), strafe
(A or D), fire again, strafe again, for 60 seconds. Turn off Infinite Ammo in the Range
settings: the coach counts shots from the ammo number.

Scoring for each burst:
  2SS     1 to 3 shots, then an A or D press within 0.6 s: 10 points, plus 2 for each burst in
          the streak before it (up to 10 more)
  still   a short burst with no strafe after it: 0 points, and the streak ends
  spray   4 shots or more: minus 5 points, and the streak ends

At the end the coach says the score, saves a line in reports/strafe_games.jsonl and a result
card (1080 x 1920) in reports/challenges/. The game also counts as your warm-up for the routine.
"""
import json
import os
from datetime import datetime

import cv2
import numpy as np

POINTS = {"2ss": 10, "still": 0, "spray": -5}
STREAK_BONUS, MAX_BONUS = 2, 10
STREAK_CALLS = {5: "Streak 5.", 10: "Streak 10. Keep the rhythm.", 15: "Streak 15!", 20: "Streak 20. Clean."}


class StrafeGame:
    def __init__(self, t, seconds=60):
        self.start_t = t
        self.seconds = float(seconds)
        self.score = 0
        self.streak = 0
        self.best_streak = 0
        self.counts = {"2ss": 0, "still": 0, "spray": 0}
        self.said = set()
        self.started = datetime.now()

    def left(self, t):
        return max(0.0, self.start_t + self.seconds - t)

    def done(self, t):
        return t >= self.start_t + self.seconds

    def add(self, kind, t):
        """One judged burst. Returns a short line to say (a streak call), or None."""
        if self.done(t) or kind not in POINTS:
            return None
        self.counts[kind] += 1
        if kind == "2ss":
            self.score += POINTS[kind] + min(MAX_BONUS, STREAK_BONUS * self.streak)
            self.streak += 1
            self.best_streak = max(self.best_streak, self.streak)
            return STREAK_CALLS.get(self.streak)
        self.score = max(0, self.score + POINTS[kind])
        self.streak = 0
        return None

    def tick(self, t):
        """Time calls. Returns a line to say, or None."""
        half = self.seconds / 2
        if "half" not in self.said and t - self.start_t >= half and not self.done(t):
            self.said.add("half")
            return "Halfway."
        if "ten" not in self.said and self.left(t) <= 10 and not self.done(t) and self.seconds > 20:
            self.said.add("ten")
            return "10 seconds."
        return None

    def result(self):
        bursts = sum(self.counts.values())
        return {"date": self.started.strftime("%Y-%m-%d %H:%M"), "seconds": int(self.seconds), "score": self.score,
                "twoss": self.counts["2ss"], "still": self.counts["still"], "sprays": self.counts["spray"],
                "bursts": bursts, "best_streak": self.best_streak,
                "clean_pct": round(100 * self.counts["2ss"] / bursts) if bursts else 0}


def load_results(path):
    out = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
    return out


def save_result(res, folder):
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "strafe_games.jsonl"), "a", encoding="utf-8") as fh:
        fh.write(json.dumps(res) + "\n")


def summary_line(res, earlier):
    if not res["bursts"]:
        return ("Strafe game over. I saw no bursts. Turn off Infinite Ammo in the Range settings, "
                "because I count shots from the ammo number.")
    text = (f"Strafe game over. Score {res['score']}. {res['twoss']} clean 2SS out of {res['bursts']} bursts, "
            f"best streak {res['best_streak']}.")
    if res["sprays"]:
        text += f" {res['sprays']} spray{'s' if res['sprays'] != 1 else ''}."
    if earlier:
        best = max(e["score"] for e in earlier)
        if res["score"] > best:
            text += f" New best. Your old best was {best}."
        else:
            text += f" Your best is {best}."
    return text


def make_card(res, path, name="", earlier=None):
    """A 1080 x 1920 result card for a Short."""
    w, h = 1080, 1920
    img = np.full((h, w, 3), (24, 20, 18), np.uint8)
    red, white, grey = (85, 70, 255), (240, 240, 240), (150, 150, 150)
    font, bold = cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_DUPLEX

    def center(text, y, scale, color, thick=2, f=font):
        (tw, _), _ = cv2.getTextSize(text, f, scale, thick)
        cv2.putText(img, text, ((w - tw) // 2, y), f, scale, color, thick, cv2.LINE_AA)

    cv2.rectangle(img, (0, 0), (w, 28), red, -1)
    center("2SS", 250, 3.0, white, 6, bold)
    center("STRAFE GAME", 360, 2.2, red, 5, bold)
    center(str(res["score"]), 860, 8.0, white, 18, bold)
    center(f"{res['twoss']} clean 2SS of {res['bursts']} bursts", 1010, 1.6, white, 3)
    rows = [f"Best streak: {res['best_streak']}", f"Sprays: {res['sprays']}    No strafe: {res['still']}",
            f"{res['seconds']} seconds"]
    if earlier:
        rows.append(f"Best before: {max(e['score'] for e in earlier)}")
    for i, row in enumerate(rows):
        center(row, 1160 + i * 90, 1.25, grey, 2)
    center(res["date"], 1700, 1.2, grey, 2)
    if name:
        center(name, 1790, 1.6, red, 3, bold)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    cv2.imwrite(path, img)
    return path
