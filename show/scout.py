"""The scout. Once a day it goes through Wikipedia's lists of odd but real things and brings back new subjects for the show. It's free and needs no key.

A subject gets in only if its article is long enough to write from, and isn't about a person, a crime, a death, a faith, politics or anything else that isn't funny.
What it finds is kept in showdata/found.json and used next to the subjects in topics.json."""
import json, os, random, re, time, urllib.parse
from . import settings
API = "https://en.wikipedia.org/w/api.php?"; FILE = os.path.join(settings.HOME, "found.json"); KEEP, DAILY = 400, 14
LISTS = ["Wikipedia:Unusual articles"]
SHELVES = ["Lake monsters", "Cryptids", "Urban legends", "Unexplained sounds", "Journalistic hoaxes", "Archaeological forgeries", "Hoaxes in science", "UFO sightings", "Unsolved problems in physics", "Roadside attractions in the United States", "Cold War military history of the United States", "Central Intelligence Agency operations", "Novelty items", "Practical jokes"]
PEOPLE = re.compile(r"\b(?:living people|births|deaths|biograph|people from|murder|crimes?|criminals?|suicid|killing|massacre|genocide|terroris|rape|sexual|sex |pornograph|slavery|racis|antisemit|nazi|holocaust|lynching|abortion|religio|christian|islam|jewish|judaism|hindu|cults?|politic|elections?|presidenc|diseases?|medical|disasters?|accidents|war crimes|torture|drug|human experimentation|disability|executions?|cannibal)", re.I)
SAD = re.compile(r"\b(?:killed|murder\w*|suicid\w*|died|deaths?|rape\w*|massacre\w*|tortur\w*|genocid\w*|executed|corpses?|abus\w+|slaves?|slavery|nazi\w*|racis\w+|sexual\w*|genital\w*|penis|vagina|cancer|miscarr\w*|overdos\w*)\b", re.I)
KIND = [("declassified", r"central intelligence|cold war|military project|nuclear|espionage|air force|secret"), ("midnight", r"legend|folklore|cryptid|monster|ghost|haunt|unexplained|mysteri|ufo|unidentified"), ("crap", r"hoax|forger|joke|novelty|unusual|roadside|invention|animal|food|law|place|building|sport")]


def load():
    try:
        with open(FILE, encoding="utf-8") as f: d = json.load(f)
        return {"at": d["at"], "found": d["found"], "seen": d["seen"], "names": d.get("names", [])}
    except (OSError, ValueError, KeyError): return {"at": 0, "found": [], "seen": [], "names": []}


def save(d):
    os.makedirs(settings.HOME, exist_ok=True)
    with open(FILE + ".tmp", "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False)
    os.replace(FILE + ".tmp", FILE)


def subjects(): return load()["found"]


def names(fetch):
    """Every article the lists point to."""
    out = []; ask = lambda **k: json.loads(fetch(API + urllib.parse.urlencode({"format": "json", "formatversion": 2, **k})))
    for p in LISTS:
        try: out += [l["title"] for l in ask(action="parse", page=p, prop="links", redirects=1)["parse"]["links"] if l["ns"] == 0 and l.get("exists", True)]
        except (OSError, ValueError, KeyError) as e: print("scout:", p, repr(e)[:120], flush=True)
    for c in SHELVES:
        try: out += [m["title"] for m in ask(action="query", list="categorymembers", cmtitle="Category:" + c, cmtype="page", cmlimit=200)["query"]["categorymembers"] if m["ns"] == 0]
        except (OSError, ValueError, KeyError) as e: print("scout:", c, repr(e)[:120], flush=True)
        time.sleep(.5 if fetch.__name__ == "get" else 0)
    return [t for t in dict.fromkeys(out) if not re.match(r"(?:List of|Lists of|Index of|Outline of|\d{3,4}s?\b)", t)]


def judge(title, cats, text):
    """The kinds of segment a subject suits, or nothing when it doesn't belong on the show."""
    shelf = " | ".join(cats)
    if len(text) < 2500 or PEOPLE.search(shelf) or PEOPLE.search(title) or len(SAD.findall(text)) > 1: return []
    kinds = [k for k, p in KIND if re.search(p, title + " | " + shelf, re.I)]; return (["squirrel"] if "squirrel" in title.lower() else []) + kinds[:2] + ["rabbit_hole"] * (len(text) > 5000) or ["crap"]


def look(taken, wiki, fetch, rng=None, now=None):
    """One day's scouting. Returns how many new subjects came back."""
    rng, now = rng or random.Random(), now or time.time(); d = load(); seen = set(d["seen"]); taken = {t.lower() for t in taken} | {t["wiki"].lower() for t in d["found"]}
    if not d["names"] or now - d.get("at", 0) > 20 * 86400 or not [t for t in d["names"] if t not in seen]: d["names"] = names(fetch) or d["names"]
    left = [t for t in d["names"] if t not in seen and t.lower() not in taken]; rng.shuffle(left); n = reached = 0
    for t in left[:DAILY * 5]:
        if n >= DAILY: break
        try:
            src = wiki(t, fetch); reached += 1; seen.add(t)
            if not src: continue
            page = json.loads(fetch(API + urllib.parse.urlencode({"action": "query", "format": "json", "formatversion": 2, "prop": "categories", "cllimit": "max", "redirects": 1, "titles": t})))["query"]["pages"][0]
            if kinds := judge(t, [c["title"][9:] for c in page.get("categories", [])], src["text"]): d["found"].append({"topic": re.sub(r"\W+", "_", t.lower()).strip("_")[:60], "wiki": t, "kinds": kinds, "at": now}); n += 1
        except (OSError, ValueError, KeyError, IndexError) as e: print("scout:", t, repr(e)[:120], flush=True)
        time.sleep(.5 if fetch.__name__ == "get" else 0)
    if not reached: return 0          # Wikipedia couldn't be reached, so it tries again in half an hour
    d.update(at=now, seen=sorted(seen)[-6000:], found=d["found"][-KEEP:]); save(d); return n


def due(now=None): return (now or time.time()) - load()["at"] > 20 * 3600
