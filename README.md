# FOILED!

**Question everything. Especially us.** Two felt puppets broadcast from a bunker on The Puppet Network. Lenny Leek believes all of it. Hank Doubt believes none of it, and is fairly obviously a Yeti.

It writes, records, directs and airs itself, half an hour at a time.

| Path | What it is |
| --- | --- |
| `episodes/` | The scripts, in plain text. `pilot/` is the 30-minute pilot, `shelf/` is extra segments, `mine/` is yours |
| `studio/` | The live 3D show: bunker, puppets, cameras, evidence, graphics |
| `show/` | Runs on the streaming PC: schedule, memory, writers' room, voices, producer's dashboard |
| `show/bible/` | Who Lenny and Hank are, and the rules of the show |
| `index.html`, `site/` | The website. `tools/site.py` fills its guessing game and source list from the scripts |
| `settings.json` | Block length, buffer, budget |
| `docs/` | How the parts fit together, and where every asset came from |

## Run it on the streaming PC

In PowerShell:

    irm https://raw.githubusercontent.com/tinymana/TPN-Foiled/main/install.ps1 | iex

It shares the free voice maker that came with Your Weather Live. The first lines take a few minutes to record. Then in OBS add a **Browser source**, 1920 x 1080, with "Control audio via OBS" on:

    http://127.0.0.1:8011/studio/?obs

The producer's dashboard is http://127.0.0.1:8011/

## Try it anywhere, free

Run `start_demo.sh` (or `START_DEMO.bat`) and open http://127.0.0.1:8011/studio/ . It's the whole show with captions and no voices. It needs only Python.

## The dashboard

- **Cameras:** pick one and it stays until you press Auto
- **Up next:** what's coming, and a way to remove it
- **Put a subject on the show:** the writers make a segment and it airs next
- **Viewer mail:** nothing is read out until you press Approve
- **What the hosts remember:** past conclusions, arguments and unsolved mysteries, with a Forget button
- Sound meter, frame rate and warnings when something is wrong

## Write a segment yourself

Make a text file in `episodes/mine/`, then restart the show:

    kind: foil_report
    title: The Foil Report
    basis: ours

    @photo moon art=moon stamp=ours title="The moon" cap="Same moon. New owner."

    LENNY (excited; look=screen; show=moon): The moon has changed management!
    HANK (tired): It has not.
    * beat 1.2

The top of `show/script.py` lists every kind, mood, look, act, picture and sound. A script with a mistake is skipped, and the log says which line.

## Real and not real

Every piece of evidence wears a stamp: **ON THE RECORD**, **UNVERIFIED**, **FOLKLORE** or **WE MADE THIS UP**. Code refuses a script whose real-world card has no source. The pilot's facts were checked against the pages it names.

Once a day the scout (`show/scout.py`) goes through Wikipedia's lists of odd but real things and brings back up to 14 new subjects, free. It skips people, crimes, deaths, faiths and politics. New segments about real subjects are written from that subject's Wikipedia article and nothing else. **Credit it in the YouTube description:** "Some facts come from Wikipedia contributors, CC BY-SA 4.0."

## New segments

With a Claude key in `.env`, the writers' room keeps `buffer_minutes` of unseen show ready. Haiku writes it, and `claude_daily_usd` (25 cents) is the most it can spend in a day. Each script is checked for shape, repeats, made-up facts, real people and safety. One that fails goes back once to be fixed, then it's thrown out. Without a key the show reshuffles the scripts in `episodes/`.

## Change the show

    npm install && npm run build && npm test

Models come from `FOILED_Yeti.blend`. See the top of each file in `tools/`.

A Tiny Mana Studios production.
