"""Everything you might want to change is in settings.json. This file only reads it. Keys live in .env, never here."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT = {
    "block_minutes": 30,            # how long one programming block runs
    "buffer_minutes": 45,           # how much unseen, fully recorded show to keep ready
    "writer": "auto",               # auto: Claude writes new segments when there's a key. off: only the episodes in this folder
    "daily_usd": 2,                 # the most Claude can spend in a day
    "new_segments_per_day": 24,     # and the most new segments it can write
    "topic_rest_days": 21,          # how long before a new segment can go back to the same topic
    "rerun_rest_hours": 10,         # how long before the same segment can air again, when there's a choice
    "captions": False,
    "shuffle": True,                # mix up which segments run and in what order
}


def load():
    s = dict(DEFAULT)
    try:
        with open(os.path.join(ROOT, "settings.json"), encoding="utf-8") as f: s.update({k: v for k, v in json.load(f).items() if k in DEFAULT})
    except (OSError, ValueError) as e: print("settings.json could not be read, using the usual settings:", e, flush=True)
    try:
        with open(os.path.join(ROOT, ".env"), encoding="utf-8-sig") as f:
            for line in f:
                k, _, v = line.strip().partition("=")
                if k and not k.startswith("#") and v.strip(): os.environ.setdefault(k.strip(), v.strip().strip('"'))
    except OSError: pass
    return s


HOME = os.environ.get("FOILED_HOME") or os.path.join(ROOT, "showdata")
