"""The voice command list, in one place, for the Commands page of the Control Panel.

{coach} is the coach's name (the wake word). {mute} and {shot} are the hotkeys.
Each command is (what to say, what it does, other words that also work).
"""

GROUPS = [
    ("Coaching", [
        ("{coach}, how am I doing?", "A short report on your match so far.", "how am I going, stats, update"),
        ("{coach}, what should I work on?", "Your most repeated mistake, with a tip.", "what can I work on, any advice, tip"),
        ("{coach}, what's the score?", "The current score.", ""),
        ("{coach}, say that again", "Repeats the last line.", "repeat, what did you say, pardon"),
    ]),
    ("Control", [
        ("{coach}, mute / unmute", "The coach stops or starts talking. Hotkey: {mute}.", "quiet, stop talking / talk again"),
        ("{coach}, switch to Savage", "Changes the personality. Say Mix or Random for a new one each round.", ""),
        ("{coach}, help", "Reads the command list.", "what can I say, what can you do"),
        ("Hotkey {shot}", "Saves a screenshot in the screenshots folder.", ""),
    ]),
    ("Chat and memory", [
        ("Hey {coach}, ...", "A chat about anything between rounds. For 8 seconds after an answer, ask again "
                             "without the name.", ""),
        ("Hey {coach}, remember that ...", "Keeps a fact about you in player_profile.md, for example your "
                                           "favourite food.", "don't forget that"),
        ("{coach}, what do you know about me?", "Reads the facts that you asked it to remember.", "what do you remember"),
        ("{coach}, forget that", "Removes the last fact.", "forget it, forget the last thing"),
    ]),
    ("30-day routine", [
        ("{coach}, start my journey", "The coach asks your current rank, your goal rank and the agent you want to "
                                      "focus on. Answer without \"{coach}\". Day 1 starts today.",
         "start a new journey"),
        ("{coach}, I ranked up to Silver 1", "Saves your new rank and says how far you are from "
                                        "your goal.", "my rank is ..., I deranked to ..."),
        ("{coach}, how long in the Range?", "Today's minutes in the Range, Deathmatches and games.",
         "how many Deathmatches today"),
        ("{coach}, how's my journey?", "The day, your rank against your goal, and your record since the start.",
         "journey progress"),
        ("{coach}, my focus is ...", "Sets your session focus. The coach reminds you between rounds.",
         "focus on ..., I'm focusing on ..."),
        ("{coach}, what's my focus?", "The plan day, its focus and your session focus.", "what's the plan, what day is it"),
        ("{coach}, I feel ...", "A journal note. Before your first game it is the \"before\" note, after it the \"after\" note.",
         "journal, then your note"),
        ("{coach}, check in", "The weekly check-in: what improved, and what keeps repeating.", "weekly check in"),
        ("{coach}, warm up done", "Marks your warm-up when you did not play a Deathmatch.", "I warmed up"),
        ("{coach}, start the warm-up", "In the Range: the 10-minute warm-up from Slayerkey's video, in 4 stages. "
                                       "Say \"{coach}, next\" to finish a bot stage.",
         "stop the warm-up, next"),
        ("{coach}, how's my 2SS?", "Your 2SS percent this match or Deathmatch. The goal is 90.", "my 2SS score"),
        ("{coach}, teach me 2SS", "In the Range: a guided 2SS lesson in 3 steps. The coach watches your bursts and "
                                  "goes to the next step when you do each step 5 times.",
         "2SS lesson, explain 2SS, stop the lesson"),
        ("{coach}, start the strafe game", "In the Range: 60 seconds of 2SS (two shots, strafe), scored, with a "
                                           "result card. Turn off Infinite Ammo first.",
         "start two s s, stop the strafe game"),
    ]),
    ("Content creator", [
        ("{coach}, mark that", "Notes the moment in the match report. Presses your clip hotkey if you set one.",
         "clip that, bookmark"),
        ("{coach}, replay that", "Instant replay on your stream through OBS.", "instant replay, run it back"),
        ("{coach}, slow mo", "The last half of the replay at half speed, on your stream through OBS.",
         "slow motion, slow that down, replay that in slow motion"),
        ("{coach}, rate that round", "A score out of 10 for the last round, with the reason.", "rate me, out of ten"),
        ("{coach}, roast me", "A joke about your mistakes.", ""),
        ("{coach}, hype me up", "An energy line.", "pump me up, gas me up"),
        ("{coach}, recap", "The score, your deaths and your main mistake.", "sum up, story so far"),
        ("{coach}, say hi / sign off", "An intro or outro with your channel name.", "hi chat / bye chat, wrap it up"),
        ("{coach}, start the challenge", "In the Range: 20 stops, scored, with a result card.", "stop the challenge"),
    ]),
]

NOTES = [
    "The coach talks only between rounds, in the buy phase and in menus. It gives no tips in a live round.",
    "A coaching question in a live round gets its answer after the round.",
    "Mute, unmute, personality, help, mark, replay, slow mo, challenge, strafe game, the routine commands, say hi and sign off work at once.",
]


def command_groups(cfg):
    """The list with your coach name and hotkeys filled in."""
    from .util import coach_name

    keys = (cfg or {}).get("coach") or {}
    values = {"coach": coach_name(cfg), "mute": str(keys.get("mute_hotkey") or "F8").upper(),
              "shot": str(keys.get("screenshot_hotkey") or "F9").upper()}
    out = []
    for name, items in GROUPS:
        out.append({"name": name, "items": [{"say": s.format(**values), "does": d.format(**values), "also": a}
                                            for s, d, a in items]})
    return {"coach": values["coach"], "groups": out, "notes": NOTES}
