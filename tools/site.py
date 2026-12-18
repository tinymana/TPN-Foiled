"""Picks the evidence for the website's guessing game, and lists the real sources, straight from the show's own scripts.   python3 tools/site.py <folder of pictures>"""
import glob, json, os, shutil, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT); os.environ.setdefault("SHOW_SILENT", "1")
from show import script
GAME = [("Western Australia, 1932", "emu"), ("The moon, Tuesday", "moon"), ("CIA memo, March 1967", "cat"), ("The Leaning Tower, 1961", "tower"), ("The Surgeon's Photograph, 1934", "lochness"), ("St. Louis, August 30, 1904", "runner"), ("Elevator", "lift"), ("The source, 2015", "microwave"), ("The path by the lake", "goose"), ("The first footprints, 1933", "hippofoot"), ("32 pigeons", "medal"), ("Pigeon, on duty", "pigeon"),
        ("The Greenbrier, West Virginia", "hotel"), ("Reported to be carrying", "foil_squirrel"), ("The toaster", "toaster"), ("The moon, as reported", "moon"), ("The empty hole", "acorn"), ("Umbrella", "umbrella"), ("The Lincolnshire Poacher", "radio"), ("Prints near Makalu, 2019", "footprint"), ("Watch, 1 of 47", "watch"), ("The yeti samples, 2017", "bear"), ("The suspect", "toaster"), ("3,000", "squirrel")]
cards, src = {}, {}
for p in sorted(glob.glob(os.path.join(ROOT, "episodes", "pilot", "*.txt")) + glob.glob(os.path.join(ROOT, "episodes", "shelf", "*.txt"))):
    for e in script.load(p)["evidence"].values():
        cards.setdefault((e["title"], e.get("art")), e)
        if e.get("cap") and "13" in e["cap"] and e["title"] == "Elevator": cards[("Elevator", "lift")] = e
        if e["stamp"] in ("record", "claim") and e.get("src"): src.setdefault(e["src"]["url"], (e["title"].title() if e["title"].isupper() else e["title"], e["src"]["name"]))
out = []
for k in GAME:
    e = cards.get(k)
    if not e or not e.get("cap"): continue
    out.append({"title": e["title"], "cap": e["cap"], "stamp": e["stamp"], "pic": k[1], **({"src": e["src"]} if e["stamp"] != "ours" and e.get("src") else {})})
    if len(sys.argv) > 1: shutil.copy(os.path.join(sys.argv[1], k[1] + ".webp"), os.path.join(ROOT, "site", "ev", k[1] + ".webp"))
with open(os.path.join(ROOT, "site", "evidence.json"), "w", encoding="utf-8") as f: json.dump({"game": out, "sources": sorted(({"title": t, "name": n, "url": u} for u, (t, n) in src.items()), key=lambda x: x["title"].lower())}, f, ensure_ascii=False, separators=(",", ":"))
import collections; print(len(out), "pieces of evidence", dict(collections.Counter(e["stamp"] for e in out)), len(src), "sources")
