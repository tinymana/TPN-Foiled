import copy, json, os, random, sys, tempfile, threading, time, unittest, urllib.parse, urllib.request
os.environ["FOILED_HOME"] = tempfile.mkdtemp(); os.environ["FOILED_SILENT"] = "1"; os.environ.pop("ANTHROPIC_API_KEY", None); os.environ["TPN_NO_SHARED_KEYS"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from show import memory as M, schedule, scout, script, server, settings, writer
ROOT = settings.ROOT; ALL = {d: script.folder(os.path.join(ROOT, "episodes", d)) for d in ("pilot", "shelf")}; flat = ALL["pilot"] + ALL["shelf"]; none = lambda l: None


def stocked():
    m = M.Memory(":memory:")
    for d, L in ALL.items(): [m.add(copy.deepcopy(s), d) for s in L]
    return m


SOURCE = {"name": "Wikipedia: Numbers station", "url": "https://en.wikipedia.org/wiki/Numbers_station", "text": "A numbers station is a shortwave radio station. The Lincolnshire Poacher was heard from the 1970s until 2008 and sent 200 groups. " * 8}
def answer(**k):
    L = [{"who": "lenny", "text": f"This is line number {i} about the {w} in the radio and nobody else has said it.", "note": False, "mood": "plain", "look": "cam", "act": "", "show": "", "board": [], "do": "", "arg": ""} for i, w in enumerate("lamp kettle spoon ladder window curtain pillow bucket hammer button pencil garden".split())]
    for l in L[1::2]: l["who"] = "hank"
    L[2]["show"] = "one"; L.insert(5, {**L[0], "who": "do", "text": "", "do": "beat", "arg": "9"})
    return {"title": "The Poacher", "evidence": [{"id": "one", "form": "photo", "art": "radio", "stamp": "record", "title": "Lincolnshire Poacher", "caption": "Heard until 2008", "body": [], "foot": ""}], "lines": L, "remember": ["Lenny heard numbers."], "open_question": "", "gags": ["gary"]} | k


class Scripts(unittest.TestCase):
    def test_every_episode_reads(s):
        s.assertEqual(len(ALL["pilot"]), 16); s.assertEqual({x["kind"] for x in flat} | {"bumper"}, set(script.KINDS))
    def test_real_things_have_sources_and_invented_things_do_not(s):
        for seg in flat:
            for e in seg["evidence"].values():
                if e["stamp"] in ("record", "claim"): s.assertTrue(e["src"]["url"].startswith("https://"))
                if e["stamp"] == "ours": s.assertNotIn("src", e)
    def test_the_yeti_gag_is_there_word_for_word(s):
        t = " ".join(l.get("text", "") for l in ALL["pilot"][0]["lines"])
        for x in ("are you absolutely sure you're not a Yeti?", "My grandad was Greek. That's where the hair comes from.", "Mother's side.", "My parents were on vacation.", "For seventeen years?", "They liked it."): s.assertIn(x, t)
    def test_pilot_is_about_half_an_hour(s): s.assertTrue(26 < sum(schedule.length(x, none) for x in ALL["pilot"]) / 60 < 33)
    def test_mistakes_are_explained(s):
        for bad, why in (("kind: foil_report\nbasis: ours\nLENNY (jolly): Hi there.", "unknown mood"), ("kind: foil_report\nbasis: ours\n@photo a art=moon stamp=record title=\"x\"\nLENNY (plain): Hi.", "needs src"), ("kind: foil_report\nbasis: ours\nLENNY (plain; show=zz): Hi.", "no evidence"), ("kind: nope\nbasis: ours\nLENNY (plain): Hi.", "unknown kind")):
            with s.assertRaisesRegex(script.Bad, why): script.parse(bad)
    def test_nothing_repeats_between_segments(s):
        for i, x in enumerate(flat): s.assertEqual(M.repeats(x, flat[:i] + flat[i + 1:]), [], x["file"])


class Blocks(unittest.TestCase):
    def test_a_day_of_half_hours(s):
        m = stocked(); clock = time.time()
        for seg in schedule.pilot(m.segments()): m.aired(seg)
        prev = None
        for i in range(48):
            clock += 1800; b = schedule.block(m.segments(), 30, none, rng=random.Random(i), now=clock); k = [x["kind"] for x in b]; mins = sum(schedule.length(x, none) for x in b) / 60 + .2
            s.assertTrue(26 < mins < 31.5, mins); s.assertEqual(k[0], "cold_open"); s.assertEqual(k[-1], "closing"); s.assertEqual(len({x["id"] for x in b}), len(b)); s.assertTrue(all(a != c for a, c in zip(k, k[1:])), k); s.assertNotEqual(prev, [x["id"] for x in b]); prev = [x["id"] for x in b]
            for x in b: m.do("UPDATE segments SET aired=aired+1, last=? WHERE id=?", clock, x["id"])
    def test_unseen_segments_go_first(s):
        m = stocked()
        for seg in flat: m.aired(seg)
        new = copy.deepcopy(next(x for x in flat if x["kind"] == "trust")); new["id"] = "trust-new"; new["topic"] = "new"; m.add(new, "claude"); s.assertIn("trust-new", [x["id"] for x in schedule.block(m.segments(), 30, none)])
    def test_copes_with_almost_nothing(s):
        m = M.Memory(":memory:"); s.assertEqual(schedule.block(m.segments(), 30, none), []); m.add(ALL["shelf"][0], "shelf"); s.assertEqual(len(schedule.block(m.segments(), 30, none)), 1)


class Remembering(unittest.TestCase):
    def test_hosts_remember_what_aired(s):
        m = stocked(); st = next(x for x in flat if x["kind"] == "string"); m.aired(st); m.aired(st); r = m.recall(); s.assertEqual(len([x for x in r["conclusions"] if "lunch" in x]), 1); s.assertTrue(r["strings"]); s.assertEqual(m.q("SELECT aired FROM segments WHERE id=?", st["id"])[0][0], 2); s.assertNotIn("board", r["gags"])
    def test_mail_waits_and_bad_mail_is_held(s):
        m = stocked(); s.assertEqual(m.post("Dana", "My fridge hums in the key of my old school song."), ""); m.post("X", "look at https://spam.example now please"); s.assertTrue(m.post("X", "hi")); s.assertEqual([r["status"] for r in m.q("SELECT status FROM mail ORDER BY n")], ["waiting", "held"])


class Writing(unittest.TestCase):
    S = dict(settings.DEFAULT)
    def go(s, raw, verdict=None, kind="midnight", real=True, m=None):
        m = m or stocked(); sent = []; ok = {"real_person": False, "false_as_true": False, "harmful": False, "off_show": False, "unfunny": False, "reason": ""} | (verdict or {})
        def send(body): sent.append(body); asks = "last reader" not in body["system"]; R = raw if isinstance(raw, list) else [raw]; return {"stop_reason": "end_turn", "usage": {"input_tokens": 1000, "output_tokens": 1000}, "content": [{"type": "text", "text": json.dumps(R[min(len(R), sum('last reader' not in b['system'] for b in sent)) - 1] if asks else ok)}]}
        orig = writer.wiki, writer.SIZE[kind]; writer.wiki = lambda t, f=None: SOURCE; writer.SIZE[kind] = (60, 400)
        try: return writer.write(s.S, m, kind, "" if real else "fog", {"topic": "numbers", "wiki": "Numbers station"} if real else None, send=send), sent, m
        finally: writer.wiki, writer.SIZE[kind] = orig
    def test_a_good_script_gets_through(s):
        seg, sent, m = s.go(answer()); s.assertEqual(seg["evidence"]["one"]["src"]["url"], SOURCE["url"]); s.assertEqual(seg["lines"][5]["arg"], "2.6"); s.assertEqual(len(sent), 2); s.assertGreater(m.spent()[0], 0); s.assertIn("CC BY-SA", seg["credit"])
    def test_made_up_facts_on_real_cards_are_caught(s):
        for cap in ("Heard until 1994", "Heard by Captain Wallace"):
            r = answer(); r["evidence"][0]["caption"] = cap
            with s.assertRaisesRegex(script.Bad, "isn't in the source"): s.go(r)
    def test_no_source_means_nothing_is_stamped_real(s):
        with s.assertRaisesRegex(script.Bad, "no source"): s.go(answer(), real=False, kind="foil_report")
    def test_second_reader_can_stop_it(s):
        with s.assertRaisesRegex(script.Bad, "real person"): s.go(answer(), {"real_person": True, "reason": "names somebody"})
    def test_old_jokes_are_caught(s):
        r = answer(); old = [l["text"] for l in ALL["pilot"][3]["lines"] if len(l.get("text", "").split()) > 10][:3]
        for l, t in zip(r["lines"], old): l["text"] = t
        with s.assertRaisesRegex(script.Bad, "repeats"): s.go(r)
    def test_a_mistake_goes_back_once(s):
        bad = answer(); bad["evidence"][0]["caption"] = "Heard by Captain Wallace"; seg, sent, m = s.go([bad, answer()]); s.assertEqual(len(sent), 3); s.assertIn("Wallace", sent[1]["messages"][0]["content"]); s.assertIn("sent back", sent[1]["messages"][0]["content"]); s.assertEqual({b["model"] for b in sent}, {"claude-haiku-5-5"})
    def test_budget_is_a_hard_stop(s):
        m = stocked(); m.spent(5)
        with s.assertRaises(writer.Broke): s.go(answer(), m=m)
    def test_chooser_fills_gaps_and_rests_topics(s):
        m = stocked(); seen = set()
        for i in range(30):
            k, seed, real, mail = writer.choose(m, s.S, random.Random(i), list(writer.SIZE)); t = real["topic"] if real else seed; s.assertNotEqual(k, "viewer_evidence"); s.assertNotIn((k, t), seen); seen.add((k, t)); m.add({"id": f"x{i}", "kind": k, "title": "t", "topic": t, "lines": [], "evidence": {}}, "claude")
        m.post("Dana", "Why does my kettle click twice?"); m.do("UPDATE mail SET status='approved'"); s.assertEqual(writer.choose(m, s.S, random.Random(1), ["viewer_evidence"])[0], "viewer_evidence")


class Scouting(unittest.TestCase):
    PAGES = {"Teapot rock": (["Category:Rock formations", "Category:Roadside attractions"], "A rock shaped like a teapot stands by the road. " * 80), "Jane Example": (["Category:Living people"], "Jane is a teacher. " * 200), "The Dark Cave": (["Category:Caves"], "Two people were killed here and a third died later. " * 80), "Tiny Page": (["Category:Jokes"], "Short."), "Lake Beast": (["Category:Lake monsters"], "Folk say something large swims there. " * 200)}
    def web(s, url):
        q = dict(urllib.parse.parse_qsl(url.split("?", 1)[1])); s.calls.append(q)
        if q["action"] == "parse": return json.dumps({"parse": {"links": [{"ns": 0, "title": t, "exists": True} for t in list(s.PAGES)[:4]] + [{"ns": 0, "title": "List of teapots"}, {"ns": 4, "title": "Wikipedia:About"}]}})
        if q.get("list"): return json.dumps({"query": {"categorymembers": [{"ns": 0, "title": "Lake Beast"}] if "Lake" in q["cmtitle"] else []}})
        return json.dumps({"query": {"pages": [{"title": q["titles"], "categories": [{"title": c} for c in s.PAGES[q["titles"]][0]]}]}})
    def test_brings_back_only_what_belongs(s):
        s.calls = []; real = writer.real_subjects(); wiki = lambda t, f: {"name": t, "url": "u", "text": s.PAGES[t][1]} if len(s.PAGES[t][1]) > 600 else None
        try:
            s.assertTrue(scout.due()); s.assertEqual(scout.look(["Bigfoot"], wiki, s.web, random.Random(1)), 2); s.assertFalse(scout.due()); F = {t["wiki"]: t["kinds"] for t in scout.subjects()}; s.assertEqual(set(F), {"Teapot rock", "Lake Beast"}); s.assertIn("midnight", F["Lake Beast"]); s.assertEqual(len(writer.real_subjects()), len(real) + 2)
            n = len(s.calls); s.assertEqual(scout.look([], wiki, s.web, random.Random(1)), 0); s.assertFalse([q for q in s.calls[n:] if q.get("titles")], "a subject it has judged is never fetched again")
            down = lambda u: (_ for _ in ()).throw(OSError("down")); s.assertEqual(scout.look([], wiki, down, random.Random(1)), 0); s.assertEqual(len(scout.subjects()), 2); os.remove(scout.FILE); s.assertEqual(scout.look([], wiki, down, random.Random(1)), 0); s.assertTrue(scout.due(), "a day with no internet isn't a day of scouting")
        finally: os.remove(scout.FILE) if os.path.exists(scout.FILE) else None
    def test_old_settings_and_shared_key(s):
        import tempfile; home, root = tempfile.mkdtemp(), tempfile.mkdtemp(); os.makedirs(home + "/redacted"); open(home + "/redacted/.env", "w").write("ANTHROPIC_API_KEY=" + "k" * 30 + "\n"); open(root + "/settings.json", "w").write('{"daily_usd": 2}'); R, U, K = settings.ROOT, os.path.expanduser, os.environ.pop("ANTHROPIC_API_KEY", None); no = os.environ.pop("TPN_NO_SHARED_KEYS", None)
        try:
            settings.ROOT = root; os.path.expanduser = lambda p: home if p == "~" else U(p); s.assertEqual(settings.load()["claude_daily_usd"], .25); s.assertEqual(os.environ.pop("ANTHROPIC_API_KEY"), "k" * 30)
            open(root + "/.env", "w").write("ANTHROPIC_API_KEY=\n"); settings.load(); s.assertNotIn("ANTHROPIC_API_KEY", os.environ)
        finally:
            settings.ROOT, os.path.expanduser = R, U; os.environ.pop("ANTHROPIC_API_KEY", None)
            if K: os.environ["ANTHROPIC_API_KEY"] = K
            if no: os.environ["TPN_NO_SHARED_KEYS"] = no


class OnAir(unittest.TestCase):
    @classmethod
    def setUpClass(c): server.setup(); c.srv = server.Server(("127.0.0.1", 0), server.Page); c.u = f"http://127.0.0.1:{c.srv.server_port}"; threading.Thread(target=c.srv.serve_forever, daemon=True).start()
    @classmethod
    def tearDownClass(c): c.srv.shutdown()
    def get(s, p): return json.load(urllib.request.urlopen(s.u + p))
    def post(s, p, d, **h): return json.load(urllib.request.urlopen(urllib.request.Request(s.u + p, json.dumps(d).encode(), {"content-type": "application/json", **h})))
    def test_plays_the_pilot_then_fresh_blocks_for_hours(s):
        air, kinds = "", []
        for i in range(120):
            x = s.get("/api/next?after=" + air)["segment"]; s.assertTrue(x); s.assertEqual(s.get("/api/next?after=" + air)["segment"]["air"], x["air"]); air = x["air"]; s.post("/api/aired", {"air": air}); kinds.append(x["kind"])
            if i == 40: s.post("/api/do", {"what": "play", "id": next(r["id"] for r in server.mem.segments() if r["kind"] == "survival")}); nxt = s.get("/api/next?after=" + air)["segment"]; s.assertEqual(nxt["kind"], "survival")
        s.assertEqual(kinds[:16], [x["kind"] for x in ALL["pilot"]]); s.assertEqual(kinds[16], "bumper"); s.assertGreater(kinds.count("bumper"), 4)
        s.assertTrue(s.post("/api/pulse", {"air": air, "fps": 30, "level": .1, "audio": "running", "t": 1, "dur": 9})["cmd"] > 1); st = s.get("/api/state"); s.assertTrue(st["live"]); s.assertEqual(st["warn"], []); s.assertTrue(st["memory"]["memory"])
        s.post("/api/do", {"what": "cam", "cam": 6}); s.assertEqual(s.post("/api/pulse", {})["cam"], 6); s.post("/api/do", {"what": "cam", "cam": None})
    def test_zz_coming_back_after_another_show_starts_a_new_half_hour(s):
        x = s.get("/api/next?after=")["segment"]; s.post("/api/aired", {"air": x["air"]}); server.PULSE["at"] = time.time() - 4000; k = []; a = ""
        for i in range(3): y = s.get("/api/next?after=" + a)["segment"]; a = y["air"]; k.append(y["kind"]); s.post("/api/aired", {"air": a}); server.PULSE["at"] = time.time()
        s.assertEqual(k, ["bumper", "cold_open", "opening"])
    def test_only_this_pc_can_press_buttons(s):
        for h in ({"Host": "evil.example"}, {"Origin": "https://evil.example"}):
            with s.assertRaises(urllib.error.HTTPError): s.post("/api/do", {"what": "skip"}, **h)
        for p in ("/.env", "/studio/../.env", "/show/server.py", "/studio/..%2fsettings.json"):
            with s.assertRaises(urllib.error.HTTPError): urllib.request.urlopen(s.u + p)


if __name__ == "__main__": unittest.main()
