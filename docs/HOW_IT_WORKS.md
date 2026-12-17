# How it works

## What was reused

| From | Used for |
| --- | --- |
| TPN News | Server layout, voice booth and Chatterbox worker, budget book, fact check in code, light baking, model packing, installer, `files.json` updates |
| REDACTED | Two hosts at one desk: attention, gestures, reaching arms, reading from paper |
| Your Weather Live | The voice model already on the PC |

Nothing in those projects was changed. FOILED! has its own folder, database, port (8011) and voices.

## From words to air

1. **Scripts.** `show/script.py` reads the files in `episodes/` and refuses anything malformed or unsourced.
2. **Writers' room.** `show/writer.py` picks the emptiest shelf and a rested topic, writes, and puts each script through four checks.
3. **Voices.** `show/voice.py` records every line once, in the order it's needed, and names each file by its words.
4. **Schedule.** `show/schedule.py` deals a half hour: cold open, titles, bunker update, Foil Report, games and investigations, squirrels, closing. Unseen first, then longest rested. Segment lengths come from the real recordings.
5. **Playout.** The studio page asks `/api/next` for one segment at a time and loads it while the last one plays.
6. **Memory.** `showdata/memory.db` learns a segment's conclusions when it airs, not when it's written.

## Cameras

| | |
| --- | --- |
| 1 | Both hosts at the desk |
| 2, 3 | Lenny, Hank |
| 4 | The corkboard |
| 5 | Overhead: documents and handwritten notes |
| 6 | Security camera, two angles |
| 7 | Very close |
| 8 | Evidence, full screen |

`studio/src/director.js` cuts on speaker, mood, evidence, silence, the phone and the door. Silences go to the face that has to live with them. Over-the-side angles, the door, the phone and the mug are extra.

## When something breaks

| Problem | What happens |
| --- | --- |
| Claude is down, slow or over budget | The show plays what's recorded. The writers try again later |
| A line won't record | Three tries, then it plays with captions only |
| The next part isn't recorded yet | A recorded one goes out in its place |
| The show's server stops | The start file reopens it in 15 seconds. The page carries on with the built-in pilot, then rejoins |
| The page crashes | It reloads itself |

## Extending it

- **Another kind of segment:** add it to `KINDS` in `script.py`, `SIZE` and `ABOUT` in `writer.py`, the pools in `schedule.py` and `KIND` in `graphics.js`
- **Another picture:** draw it in `studio/src/art.js` and add its name to `ART` in `script.py`
- **Real subjects:** `show/topics.json`
