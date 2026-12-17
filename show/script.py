"""Reads the show's script files, checks them, and turns them into what the studio plays.

A script is a plain text file, so anybody can write one:

    kind: foil_report
    title: The Foil Report
    basis: ours
    memory: something the hosts should remember later

    @photo moon art=moon stamp=ours title="The moon" cap="New owner"

    LENNY (excited; look=screen; show=moon): The moon has changed management!
    HANK (tired): It has not.
    * beat 1.2
    * sfx knock
    NOTE HANK: A handwritten note held up to the camera

stamp says what kind of thing it is: record (a fact, needs src), claim (somebody said so, needs src), folklore, ours (we made it up)."""
import hashlib, os, re
KINDS = {"cold_open": "Cold open", "opening": "FOILED!", "bunker": "Bunker Update", "foil_report": "The Foil Report", "rabbit_hole": "The Rabbit Hole", "string": "Follow the String", "coincidence": "Coincidence?", "big_if_true": "Big If True",
         "declassified": "Declassified", "ordinary": "What They Don't Want You to Know", "fact_check": "Hank's Fact Check", "viewer_evidence": "Viewer Evidence", "midnight": "The Midnight Files", "trust": "Trust No One", "squirrel": "The Squirrel Files",
         "crap": "Conspiracy or Crap?", "survival": "Bunker Survival", "listening": "The Government Is Listening", "closing": "Closing remarks", "bumper": "Bumper"}
WHO = ("lenny", "hank", "announcer")
MOODS = ("plain", "excited", "alarm", "whisper", "dry", "tired", "firm", "sheepish", "proud", "warm")
LOOKS = ("cam", "partner", "screen", "board", "door", "phone", "mug", "notes", "desk", "up", "under")
ACTS = ("lean", "camlean", "glance", "startle", "point", "facepalm", "glasses", "write", "gesture", "turn", "hat", "freeze", "shrug")
STAMPS = ("record", "claim", "folklore", "ours"); BASIS = ("record", "mixed", "folklore", "ours")
SFX = ("sting", "ding", "buzz", "knock", "creak", "ticks", "hum", "wind", "chitter", "static")
ART = ("footprint", "yeti_far", "yeti_glasses", "yeti_desk", "bear", "bigfoot", "lochness", "submarine", "hippofoot", "ufo", "moon", "comet", "squirrel", "foil_squirrel", "acorn", "pigeon", "medal", "goose", "cat", "emu", "sock", "hotel", "checkout", "aisles", "lawn",
       "suit", "author", "runner", "sandwich", "microwave", "dish", "radio", "toaster", "dial", "tray", "watch", "door", "phone", "mug", "umbrella", "lift", "pen", "screw", "shelf", "can", "kit", "tower", "pyramid", "stones", "triangle", "ship", "plane", "tree", "house", "key", "eye", "board", "security", "letter", "list", "news", "file")


class Bad(ValueError): pass


SAY = [(r"\bTPN\b", "T P N"), (r"\bCIA\b", "C I A"), (r"\bFBI\b", "F B I"), (r"\bDNA\b", "D N A"), (r"\bG\.I\. ", "G I "), (r"\bA\.M\.", "A M"), (r"\bP\.M\.", "P M"), (r"\bSt\. ", "Saint "), (r"\bUS\b", "U S"), (r"\bUFO(s?)\b", r"U F O\1"), (r"\bNASA\b", "Nassa"), (r"\bMakalu\b", "Mack-a-loo"),
       (r"\bFOILED!", "Foiled!"), (r"\b1[89](\d\d)\b", lambda m: m[0]), (r"(\d)\s?%", r"\1 percent"), (r"\s*\.\.\.\s*", "... "), (r"[“”\"]", ""), (r"\s+", " ")]


def say(t):
    for a, b in SAY: t = re.sub(a, b, t)
    return t.strip()


def finish(seg, where="script"):
    """Checks a segment and fills in what the studio needs. Raises Bad with a plain reason."""
    def no(m): raise Bad(f"{where}: {m}")
    if seg.get("kind") not in KINDS: no(f"unknown kind '{seg.get('kind')}'")
    if seg.get("basis") not in BASIS: no(f"basis must be one of {', '.join(BASIS)}")
    seg["title"] = (seg.get("title") or KINDS[seg["kind"]]).strip(); ev = seg.setdefault("evidence", {})
    for k, e in ev.items():
        if e.get("art") not in ART: no(f"evidence '{k}' has unknown art '{e.get('art')}'")
        if e.get("stamp") not in STAMPS: no(f"evidence '{k}' needs a stamp: {', '.join(STAMPS)}")
        if e["stamp"] in ("record", "claim") and not (e.get("src") or {}).get("url", "").startswith("https://"): no(f"evidence '{k}' is stamped {e['stamp']}, so it needs src=\"Name|https://...\"")
    n = 0
    for l in seg["lines"]:
        w = l["who"]
        if w == "do": continue
        n += 1
        if w not in WHO: no(f"unknown speaker '{w}'")
        if l.get("note"): l.setdefault("mood", "plain"); l["dur"] = round(max(2.4, 1.5 + len(l["note"]) * .058), 2); continue
        if l.get("mood", "plain") not in MOODS: no(f"unknown mood '{l.get('mood')}' at '{l['text'][:40]}'")
        l.setdefault("mood", "plain"); l.setdefault("look", "partner")
        if l["look"] not in LOOKS: no(f"unknown look '{l['look']}' at '{l['text'][:40]}'")
        if l.get("act") and l["act"] not in ACTS: no(f"unknown act '{l['act']}' at '{l['text'][:40]}'")
        for x in [l.get("show")] + list(l.get("board") or []):
            if x and x not in ev: no(f"there is no evidence called '{x}'")
        if not l["text"].strip(): no("an empty line")
        if l["text"].strip() == "...": l["dur"] = 2.2; l["silent"] = True
        else: l["say"] = say(l["text"])
    if not n: no("nobody says anything")
    seg.setdefault("memory", []); seg.setdefault("gag", []); seg.setdefault("open", []); seg.setdefault("topic", ""); seg.setdefault("disagreement", [])
    if not seg.get("id"): seg["id"] = seg["kind"] + "-" + hashlib.sha1("|".join(l.get("text", l.get("note", "")) for l in seg["lines"]).encode()).hexdigest()[:10]
    return seg


def parse(text, where="script"):
    seg = {"evidence": {}, "lines": []}; head = True
    for no, raw in enumerate(text.splitlines(), 1):
        s = raw.strip(); at = f"{where}, line {no}"
        if not s or s.startswith("#"): head = head and not seg["lines"]; continue
        if m := re.match(r"@(\w+) (\w+) (.*)", s):
            e = {"form": m[1]}
            for k, q, v in re.findall(r'(\w+)=(?:"([^"]*)"|(\S+))', m[3]): e[k] = q or v
            if e.get("src"): n, _, u = e["src"].partition("|"); e["src"] = {"name": n, "url": u}
            if "body" in e: e["body"] = e["body"].split("|")
            seg["evidence"][m[2]] = e
        elif m := re.match(r"\* (\w+)\s*(.*)", s): seg["lines"].append({"who": "do", "do": m[1], "arg": m[2]})
        elif m := re.match(r"NOTE (\w+): (.*)", s): seg["lines"].append({"who": m[1].lower(), "note": m[2]})
        elif m := re.match(r"([A-Z]+) \(([^)]*)\): (.*)", s):
            l = {"who": m[1].lower(), "text": m[3]}
            for i, p in enumerate(x.strip() for x in m[2].split(";")):
                if i == 0: l["mood"] = p
                elif p == "hide": l["show"] = ""
                elif "=" in p:
                    k, _, v = p.partition("=")
                    if k == "board": l["board"] = [x for x in v.split(",") if x]
                    else: l[k] = v
                else: raise Bad(f"{at}: can't read '{p}'")
            seg["lines"].append(l)
        elif head and (m := re.match(r"(\w+):\s*(.*)", s)):
            k, v = m[1], m[2]
            if k in ("memory", "open", "disagreement"): seg.setdefault(k, []).append(v)
            elif k == "gag": seg[k] = [x.strip() for x in v.split(",")]
            else: seg[k] = v
        else: raise Bad(f"{at}: can't read '{s[:50]}'")
    return finish(seg, where)


def load(path):
    with open(path, encoding="utf-8") as f: seg = parse(f.read(), os.path.basename(path))
    seg["file"] = os.path.basename(path); return seg


def folder(d): return [load(os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.endswith(".txt")] if os.path.isdir(d) else []


def guess(seg):
    """About how long a segment runs before it has been recorded."""
    t = 3.4 if seg["kind"] not in ("cold_open", "opening", "closing") else .6
    for l in seg["lines"]: t += float(l["arg"] or 1) if l["who"] == "do" and l["do"] == "beat" else 0 if l["who"] == "do" else l.get("dur") or .42 + len(l["say"]) / (13.2 if l["mood"] in ("dry", "tired", "whisper") else 15.5)
    return t + (10 if seg["kind"] == "opening" else 0)
