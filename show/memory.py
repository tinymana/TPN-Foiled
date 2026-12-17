"""What the show remembers, in one small database: every segment, every airing, what the hosts concluded, running jokes, open questions and viewer mail."""
import json, os, re, sqlite3, threading, time
from . import settings
LOCK = threading.RLock()
SCHEMA = """
CREATE TABLE IF NOT EXISTS segments(id TEXT PRIMARY KEY, kind TEXT, title TEXT, topic TEXT, origin TEXT, body TEXT, made REAL, aired INTEGER DEFAULT 0, last REAL DEFAULT 0, off INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS airings(n INTEGER PRIMARY KEY, segment TEXT, at REAL);
CREATE TABLE IF NOT EXISTS facts(n INTEGER PRIMARY KEY, kind TEXT, text TEXT, segment TEXT, at REAL, UNIQUE(kind, text));
CREATE TABLE IF NOT EXISTS gags(name TEXT PRIMARY KEY, uses INTEGER DEFAULT 0, last REAL DEFAULT 0);
CREATE TABLE IF NOT EXISTS topics(name TEXT PRIMARY KEY, uses INTEGER DEFAULT 0, last REAL DEFAULT 0);
CREATE TABLE IF NOT EXISTS strings(a TEXT, b TEXT, segment TEXT, at REAL, UNIQUE(a, b));
CREATE TABLE IF NOT EXISTS mail(n INTEGER PRIMARY KEY, name TEXT, text TEXT, status TEXT, why TEXT, at REAL, segment TEXT);
CREATE TABLE IF NOT EXISTS requests(n INTEGER PRIMARY KEY, what TEXT, kind TEXT, topic TEXT, status TEXT, at REAL);
CREATE TABLE IF NOT EXISTS log(n INTEGER PRIMARY KEY, at REAL, text TEXT);
CREATE TABLE IF NOT EXISTS spend(day TEXT PRIMARY KEY, usd REAL DEFAULT 0, segments INTEGER DEFAULT 0);
"""
GAGS = {"crew": "Lenny believes the production crew is compromised.", "watches": "Hank won't explain why he owns 47 identical watches.", "door": "The bunker has a locked door. Hank says it's a supply closet.", "phone": "A telephone rings sometimes, and nobody is there.", "redlight": "A red light comes on when certain subjects come up.", "board": "Someone keeps moving the evidence board.",
        "gary": "Lenny has a source called Gary. Nobody has met Gary.", "coffee": "Hank's coffee disappears between camera cuts.", "puppets": "Both hosts sometimes wonder whether they are puppets, and change the subject.", "executives": "Neither host trusts the TPN network executives.",
        "yeti": "Hank is plainly a Yeti: tusks, white fur, born in the Himalayas. He doesn't believe in Yetis. He has an explanation for everything (Greek grandfather, mother's side, parents on vacation for seventeen years).", "squirrels": "Hank is calm about everything except squirrels.", "employment": "Hank answered an ad for a bookkeeper and worries about his job."}


class Memory:
    def __init__(s, path=None):
        path = path or os.path.join(settings.HOME, "memory.db"); os.makedirs(os.path.dirname(path), exist_ok=True) if path != ":memory:" else None
        s.db = sqlite3.connect(path, check_same_thread=False, timeout=20); s.db.row_factory = sqlite3.Row
        with LOCK, s.db:
            s.db.executescript(SCHEMA)
            for g in GAGS: s.db.execute("INSERT OR IGNORE INTO gags(name) VALUES(?)", (g,))

    def q(s, sql, *a):
        with LOCK: return s.db.execute(sql, a).fetchall()

    def do(s, sql, *a):
        with LOCK, s.db: return s.db.execute(sql, a)

    def say(s, text): print(time.strftime("%H:%M:%S"), text, flush=True); s.do("INSERT INTO log(at, text) VALUES(?,?)", time.time(), str(text)[:500]); s.do("DELETE FROM log WHERE n < (SELECT MAX(n) FROM log) - 500")

    # ---- segments
    def add(s, seg, origin):
        s.do("INSERT INTO segments(id, kind, title, topic, origin, body, made) VALUES(?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET body=excluded.body, title=excluded.title, topic=excluded.topic, origin=excluded.origin", seg["id"], seg["kind"], seg["title"], seg.get("topic", ""), origin, json.dumps(seg, ensure_ascii=False), time.time())

    def segments(s): return [dict(r) | {"body": json.loads(r["body"])} for r in s.q("SELECT * FROM segments WHERE off=0")]

    def aired(s, seg):
        """Called when a segment starts on screen: from now on the hosts remember it."""
        now = time.time(); first = not s.q("SELECT 1 FROM airings WHERE segment=?", seg["id"])
        with LOCK, s.db:
            s.db.execute("INSERT INTO airings(segment, at) VALUES(?,?)", (seg["id"], now)); s.db.execute("UPDATE segments SET aired=aired+1, last=? WHERE id=?", (now, seg["id"]))
            if not first: return
            for k in ("memory", "open", "disagreement"):
                for t in seg.get(k, []): s.db.execute("INSERT OR IGNORE INTO facts(kind, text, segment, at) VALUES(?,?,?,?)", (k, t, seg["id"], now))
            for g in seg.get("gag", []): s.db.execute("INSERT INTO gags(name, uses, last) VALUES(?,1,?) ON CONFLICT(name) DO UPDATE SET uses=uses+1, last=excluded.last", (g, now))
            if seg.get("topic"): s.db.execute("INSERT INTO topics(name, uses, last) VALUES(?,1,?) ON CONFLICT(name) DO UPDATE SET uses=uses+1, last=excluded.last", (seg["topic"], now))
            B = max((l["board"] for l in seg["lines"] if l.get("board")), key=len, default=[]); T = [seg["evidence"][x]["title"] for x in B]
            for a, b in zip(T, T[1:]): s.db.execute("INSERT OR IGNORE INTO strings(a, b, segment, at) VALUES(?,?,?,?)", (a, b, seg["id"], now))

    def recall(s, n=14):
        """The part of the past a writer needs: recent conclusions, open questions, arguments, jokes that have rested."""
        pick = lambda k, m: [r["text"] for r in s.q("SELECT text FROM facts WHERE kind=? ORDER BY at DESC LIMIT ?", k, m)]
        rested = [r["name"] for r in s.q("SELECT name FROM gags ORDER BY last ASC, uses ASC LIMIT 5")]
        return {"conclusions": pick("memory", n), "open": pick("open", 5), "disagreements": pick("disagreement", 4), "gags": {g: GAGS.get(g, "") for g in rested}, "strings": [f"{r['a']} > {r['b']}" for r in s.q("SELECT a, b FROM strings ORDER BY at DESC LIMIT 6")], "recent": [f"{r['kind']}: {r['title']}" + (f" ({r['topic']})" if r["topic"] else "") for r in s.q("SELECT kind, title, topic FROM segments ORDER BY made DESC LIMIT 25")]}

    # ---- money
    def spent(s, add=0., segments=0):
        day = time.strftime("%Y-%m-%d")
        if add or segments: s.do("INSERT INTO spend(day, usd, segments) VALUES(?,?,?) ON CONFLICT(day) DO UPDATE SET usd=usd+excluded.usd, segments=segments+excluded.segments", day, add, segments)
        r = s.q("SELECT usd, segments FROM spend WHERE day=?", day); return (r[0]["usd"], r[0]["segments"]) if r else (0., 0)

    # ---- viewer mail. Nothing from outside reaches a script until somebody presses Approve
    BAD = re.compile(r"https?:|www\.|\S+@\S+\.\w|\b\d{3}[-. ]?\d{3,4}[-. ]?\d{0,4}\b|\b(?:kill|suicid\w*|rape\w*|nazi\w*|porn\w*|nigg\w*|fagg?\w*|retard\w*|bomb\w*|shoot(?:ing|er)?)\b", re.I)

    def post(s, name, text):
        text, name = re.sub(r"\s+", " ", text).strip()[:400], re.sub(r"[^\w .'-]", "", name or "").strip()[:30] or "A viewer"
        if len(text) < 8: return "That's too short."
        bad = s.BAD.search(text + " " + name); s.do("INSERT INTO mail(name, text, status, why, at) VALUES(?,?,?,?,?)", name, text, "held" if bad else "waiting", f"has '{bad[0]}' in it" if bad else "", time.time()); return ""


def words(t): return re.findall(r"[a-z']+", t.lower())


def shingles(t, n=4): w = words(t); return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def repeats(seg, old):
    """Lines that are too close to something already said on the show. Short everyday lines don't count."""
    seen = {}
    for o in old:
        for l in o["lines"]:
            for x in shingles(l.get("text", "")): seen.setdefault(x, o["id"])
    out = []
    for l in seg["lines"]:
        s = shingles(l.get("text", ""))
        if len(s) >= 4 and sum(x in seen for x in s) / len(s) > .6: out.append(l["text"])
    return out
