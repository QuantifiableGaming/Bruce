# Quick Start

This page gives the minimum steps to install and use the coach. For details and tuning, see README.md.

## Install (one time)

1. Install Python 3.15 (or 3.14) from python.org/downloads. Use the 64-bit Windows installer. On the first installer screen, tick "Add python.exe to PATH".
2. Unzip this folder to a location you will keep, for example `C:\Games\valorant_coach`.
3. Double-click `install.bat`. It installs the Python packages and downloads the voice model for "Bruce". Words on the screen are read by the text reader built into Windows. If that does not work on your PC, install.bat offers Tesseract as a backup (press **Y**).
4. When it asks, press **Y** to put the two icons on your desktop:
   - **Valorant Coach Setup** (gear icon) opens the Control Panel in your web browser.
   - **Valorant Coach** (crosshair icon) starts the coach without the panel.
5. At the end, the Control Panel opens in your web browser.

## Set up Valorant (one time)

1. Set Display Mode to **Windowed Fullscreen**.
2. Note your Enemy Highlight Color (Settings > General). Purple or yellow gives fewer false alarms than red.
3. Note which hand shows your weapon (Settings > General > Show Weapon).
4. Turn on **Shooting Error** (Settings > Video > Stats). Choose **Text Only** or **Text and Graph**. The coach reads this number to know if you moved when you fired. If you forget, the coach reminds you once. The coach also reads your movement keys (W, A, S, D) for the counter-strafe check. If you move with other keys, change them in the Control Panel: **Settings > Movement keys**.

## Set up the coach in the Control Panel (one time)

Double-click **Valorant Coach Setup**. The Control Panel opens in your web browser. Keep the small black window open while you use it. You can minimise it.

1. **Home:** click **Install** or **Download** next to each red or yellow item.
2. **Screen regions:** start a Deathmatch in Valorant. Click **Take screenshot**, then switch to Valorant within 10 seconds.
   - Drag each box over its item: **Ammo** (the magazine number only), **Health**, **Round banner**, **Enemy search** (around the crosshair), and **Gun area** (your own gun).
   - Set **Enemy highlight colour** and **Gun side** to match Valorant.
   - Click **Test reading**. Make sure Ammo and Health show the numbers that were on screen.
   - Click **Save to config**.
3. **Personality:** click **Hear it** to listen, then **Use this** on the coach you like. **Random** picks a new coach each match. **Mix** changes the coach every round and does not say which one.
4. **Voice & mic:** choose your microphone. Click **Start test** and say "Bruce, how am I doing?"
5. **Settings > Coach voice (optional):** choose a Windows voice and speed, and click **Hear it**. To get more voices, click **Open Windows voice settings**, add a voice, then click **Refresh voice list**.
6. **AI coach (optional):** choose an AI, paste its key, and click **Test AI lines**. Free choices: **Groq** (spoken lines and the match review) and **GLM 5.3 Flash** (match review only). **Custom AI** works with Ollama on your PC, Gemini, Mistral and others.
7. **Content creator (optional):** Settings > **Content creator**. Type your channel name and your recorder's clip hotkey. Highlights (ACE, TEAM ACE, CLUTCH) then save a clip by themselves.
8. **Stream extras (optional):** Settings > **Stream instant replay (OBS)** and **Twitch chat**. The OBS steps are on page 2 of `Coach Commands and OBS Setup.pdf`.
9. **ElevenLabs voices (optional):** Settings > **ElevenLabs voices**. Paste your key, click **Load my voices**, choose a voice, and click **Hear it**. Each line uses ElevenLabs characters.

## Use it (every time)

1. Double-click **Valorant Coach Setup**.
2. Click **Start coach** at the top of the panel.
3. Start Valorant and play. The coach speaks in agent select, between rounds, and gives a debrief after the match. After a round where you died, it tells you if you had an advantage (a flash or info) before the death.
4. Click **Stop coach** when you finish. The coach saves a report after each match, and you can read it on the **Reports** page. Each report ends with **Clips to post**: your highlights with captions and hashtags. With an AI on, it also has a written match review.

You can also double-click **Valorant Coach** to start the coach without the panel. To stop it, close its window.

## The 30-day routine (optional)

1. Start the coach and say "Friday, start my journey". Answer the three questions: your rank, your goal and your agent. (Or use the **Journey** page in the Control Panel.)
2. Open the **Routine** page to see the plan for each day.
3. Before you play, say "Friday, my focus is ..." and "Friday, I feel ...".
4. In the Range, say "Friday, start the warm-up" (10 minutes). Then play a Deathmatch. Say "Friday, how's my 2SS?" to check your 2SS percent.

## Update to a new version

Unzip the new version over the coach folder. Your settings stay: they are in `config.yaml`, and the zip file does not contain that file. The coach adds new settings to it on the next start.

## Quick controls

| Action | How |
|---|---|
| Mute or unmute | Press **F8**, or say "Bruce, mute" / "Bruce, unmute". |
| Save a screenshot for the Screen regions page | Press **F9** during a match. |
| Ask how you are doing | Say "Bruce, how am I doing?" |
| Chat about anything | Say "Hey Bruce, ..." between rounds. For 8 seconds after an answer, ask again with no "Bruce". |
| Ask what to work on | Say "Bruce, what should I work on?" |
| Ask the score | Say "Bruce, what's the score?" |
| Repeat the last message | Say "Bruce, say that again." |
| Ask anything (AI on) | Say "Bruce, why do I keep losing gunfights?" |
| Change personality | Say "Bruce, switch to sassy", or use the menu at the top of the panel. |
| Mark a moment for a video | Say "Bruce, mark that". The time goes into the match report. |
| Instant replay on stream | Say "Bruce, replay that" (needs OBS, see the PDF). |
| Slow motion replay on stream | Say "Bruce, slow mo" or "Bruce, slow motion". It plays the last half of the clip at half speed. |
| Range challenge | In the Range, say "Bruce, start the challenge". Then do 20 strafe, stop and shoot. |
| Rate the last round | Say "Bruce, rate that round". |
| Get roasted | Say "Bruce, roast me". |
| Save your scoreboard numbers | After the match, open the SUMMARY tab while the coach runs. |
| Start a new season | Reports page > **Start a new season**. |
| Change how the coach works | Control Panel > **Settings**. |
| All voice commands on one page | Open `Coach Commands and OBS Setup.pdf`. |
| Check that the coach works on your PC | Home page > **Self-test** > **Run**. |
| Icons are missing or broken | Double-click `create_shortcuts.bat`. Run it again if you move the folder. |

Coaching questions get an answer between rounds. If you ask during a round, the coach answers when the round ends.

## If something does not work

| Problem | Fix |
|---|---|
| "Python was not found" | Install Python and tick "Add python.exe to PATH". Then run install.bat again. |
| The panel does not open in the browser | Open your browser and go to the address in the black window, for example `http://127.0.0.1:8765`. |
| "The panel helper is not running" | The black window was closed. Double-click **Valorant Coach Setup** again. |
| A red or yellow item on the Home page | Click the button next to it. |
| No sound | Settings > Coach voice > **Hear it**. Check that Windows sound goes to your headset. |
| A new Windows voice is not in the list | Click **Refresh voice list**. Some newer "Natural" Windows voices do not work with the coach. |
| The coach never speaks after a round | The coach gets round results from the score at the top of the screen. Check `logs\debug_log.txt` for `Round` lines. If there are none, record a match (see the next row). |
| The coach misses rounds or reads wrong numbers | Settings > Troubleshooting: turn on **Record the next match**. Play one match and click **Stop coach**. Open the newest folder in `recordings` and read `summary.txt`. |
| No report after a match | The coach saves a report only when it detects rounds. Fix the round banner first (see the row above). |
| "Bruce" hears the wrong words | Settings > Voice commands > Voice model: choose **Large**. Then click **Download** on the Home page. |
| Ammo or health shows a wrong number | Screen regions: make the box cover the whole number, with a little space around it. |
| "Enemy outline found" with no enemy on screen | Screen regions: look at the magenta pixels after **Test reading**. Move the **Gun area** box over your gun. Check the colour dropdown. |
| It does not hear "Bruce" | Voice & mic > **Start test**. Add the word it hears instead to `wake_aliases` in `config.yaml`. |
| AI lines do not play | AI coach > **Test AI lines** and read the error. The coach uses scripted lines until it works. |
| Black screenshot | Set Valorant to Windowed Fullscreen. |
| Something works on another PC but not on yours | Home page > **Self-test** > **Run**. If it fails, send `logs\self_test.txt`. |
| The panel does not work at all | Double-click `Classic Setup Menu.bat` in the coach folder. It has the same tools in a text menu. |

## Use at your own risk

- Riot Games did not make this tool and has not approved it. You are responsible for your own account.
- The coach speaks only in agent select, between rounds, and after the match. It gives habit tips, never tactical calls.
- Test it in Deathmatch and unrated first. Decide for yourself if you use it in Ranked.
- It is tested at 1920 x 1080 with the game in English. Other screens and languages work less well. See "Known limits" in README.md.

## Share it with a friend

Do not zip the coach folder yourself, because it has your API keys and recordings. Double-click **Make Share Zip.bat**. It makes a safe zip in the `share` folder inside the coach folder, and File Explorer shows it.
