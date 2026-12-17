"""Builds each half hour. The first block ever is the pilot, as written. After that every block is dealt fresh from whatever is recorded:
unseen segments first, then the ones that have rested longest, never two of a kind in a row, timed to come out at the half hour."""
import json, os, random, time
from . import script
MAIN = ("rabbit_hole", "midnight", "declassified"); GAMES = ("crap", "big_if_true", "coincidence", "string"); SHORT = ("listening", "ordinary", "trust", "survival", "squirrel", "viewer_evidence", "fact_check")
TAGS = ("Question everything. Especially us.", "Two investigators. Zero credentials.", "Do not adjust your hat.", "If you can read this, the antenna held.", "The stamp was Hank's idea.", "Nobody moved the board. The board moved.")


def length(seg, dur):
    """Seconds on screen. dur gives each line's recorded length, or None."""
    t = {"opening": 12, "cold_open": 1, "closing": 2.5, "bumper": 12}.get(seg["kind"], 4.4)
    if seg["kind"] == "bumper": return t
    for l in seg["lines"]:
        if l["who"] == "do": t += float(l["arg"] or 1) if l["do"] == "beat" else 0
        else: t += .32 + (dur(l) or l.get("dur") or len(l.get("say", "")) / 14.5)
    return t


def bumper(nxt, rng): return {"id": "bumper", "kind": "bumper", "title": "Bumper", "basis": "ours", "evidence": {}, "lines": [], "tag": rng.choice(TAGS), "next": nxt}


def label(s): return s["title"] if s["title"] != script.KINDS[s["kind"]] and s["kind"] in ("rabbit_hole",) else script.KINDS[s["kind"]]


def block(segs, minutes, dur, rest_hours=10, rng=None, now=None, shuffle=True):
    """segs: rows from memory, recorded ones only. Returns the block as a list of segments, or [] if there's nothing to show."""
    rng, now = rng or random.Random(), now or time.time(); size = lambda r: length(r["body"], dur); target = minutes * 60; used = set()
    def score(r): return (r["aired"] > 0, 0 if now - r["last"] > rest_hours * 3600 else 1, r["last"] + rng.random() * 5400 * shuffle)
    def take(kinds, fits=None):
        c = [r for r in segs if r["kind"] in kinds and r["id"] not in used and not (r["body"].get("topic") and r["body"]["topic"] in topics) and (fits is None or size(r) <= fits)]
        if not c: return None
        r = min(c, key=score); used.add(r["id"]); topics.add(r["body"].get("topic") or r["id"]); return r
    topics = set(); head = [x for x in (take(("cold_open",)), take(("opening",)), take(("bunker",))) if x]; tail = [x for x in (take(("closing",)),) if x]; body = []; total = sum(map(size, head + tail)) + 12
    news, main = take(("foil_report",)), take(MAIN); total += sum(size(x) for x in (news, main) if x); pools = [GAMES, SHORT]; misses = 0; n = 0
    while total < target - 40 and misses < 3:
        r = take(pools[n % 2], target + 25 - total) or take(GAMES + SHORT + MAIN, target + 25 - total); n += 1
        if r: body.append(r); total += size(r)
        else: misses += 1
    if shuffle: rng.shuffle(body)
    body.sort(key=lambda r: r["kind"] == "squirrel")                                        # the squirrels close the show
    for i in range(1, len(body)):                                                           # no two of a kind together
        if body[i]["kind"] == body[i - 1]["kind"]:
            j = next((j for j in range(len(body)) if body[j]["kind"] != body[i]["kind"] and (j == 0 or body[j - 1]["kind"] != body[i]["kind"])), None)
            if j is not None: body.insert(j, body.pop(i))
    mid = ([news] if news else []) + body[:1] + ([main] if main else []) + body[1:] if body else [x for x in (news, main) if x]
    return [r["body"] for r in head + mid + tail]


def pilot(segs): return [r["body"] for r in sorted((r for r in segs if r["origin"] == "pilot"), key=lambda r: r["body"]["file"])]
