"""Everything you might want to change is in settings.json. This file only reads it. Keys live in .env, never here."""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT = {
    "block_minutes": 30,            # how long one programming block runs
    "buffer_minutes": 45,           # how much unseen, fully recorded show to keep ready
    "writer": "auto",               # auto: Claude writes new segments when there's a key. off: only the episodes in this folder
    "claude_daily_usd": 0.25,       # the most Claude can spend in a day, in dollars. It replaces daily_usd, which is ignored now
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
    if os.environ.get("TPN_NO_SHARED_KEYS") != "1": shared()
    return s


def shared():
    """The Claude key already on this PC for REDACTED. A line for the key in this show's own .env always wins, even an empty one."""
    name = "ANTHROPIC_API_KEY"; own = ""
    try:
        with open(os.path.join(ROOT, ".env"), encoding="utf-8-sig") as f: own = f.read()
    except OSError: pass
    if os.environ.get(name) or any(x.strip().startswith(name + "=") for x in own.splitlines()): return
    for p in (os.path.join(os.path.expanduser("~"), "redacted", ".env"), "D:\\redacted\\.env"):
        try:
            with open(p, encoding="utf-8-sig", errors="replace") as f: v = next((x.split("=", 1)[1].strip().strip('"') for x in f if x.strip().startswith(name + "=")), "")
        except OSError: continue
        if re.fullmatch(r"[\w-]{20,300}", v): os.environ[name] = v; return


HOME = os.environ.get("FOILED_HOME") or os.path.join(ROOT, "showdata")
