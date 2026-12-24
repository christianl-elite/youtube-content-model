import copy, csv, json, pathlib, tempfile, unittest
from PIL import Image, ImageDraw
import feedback, packaging, research, thumbnail
from common import config

CFG = config()
GOOD = dict(curiosity=8, visual_clarity=8, synergy=8, emotion_stakes=8, mobile_readability=8, originality=8, accuracy=9)
TITLES = ["Every Apology Drops a Pelican", "Martin Vanished During Math", "Forty Years Without Regret", "Something Inside the Egg Spoke", "Politeness Buried Our Harbor"]


def make_set(tmp):
    im = Image.new("RGB", (540, 960), "#2060c0")
    ImageDraw.Draw(im).ellipse((120, 230, 420, 730), fill="#ffd040")
    im.save(tmp / "good.png")
    (tmp / "script.txt").write_text("Every time you say sorry, a pelican appears. The end is a giant egg.")
    ev = [{"kind": "setup", "quote": "say sorry, a pelican"}, {"kind": "payoff", "quote": "a giant egg"}]
    ps = [{"id": str(i), "title": t, "scores": dict(GOOD), "evidence": ev,
           "thumbnail": {"idea": "x", "composition": f"c{i}", "image": "good.png", "subject_box": [.22, .24, .78, .76]}} for i, t in enumerate(TITLES)]
    ps.append({**copy.deepcopy(ps[0]), "id": "0b", "improves": "0"})
    return {"format": "short", "script": "script.txt", "packages": ps}


class Packaging(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(); self.addCleanup(d.cleanup)
        self.tmp = pathlib.Path(d.name); self.data = make_set(self.tmp)

    def test_weights_are_the_agreed_start_and_total_100(self):
        self.assertAlmostEqual(sum(CFG["package_weights"].values()), 100, delta=.1)

    def test_total(self):
        ranked, problems = packaging.rank(self.data, self.tmp, CFG)
        self.assertEqual((ranked[0]["total"], problems), (80.5, []))
        self.assertEqual(packaging.select(self.data, self.tmp, CFG)[0]["total"], 80.5)

    def test_misleading_loses_even_with_top_marks(self):
        p = self.data["packages"][1]; p["scores"] = {k: 10 for k in GOOD}; p["misleading"] = "no shark in the video"
        ranked, _ = packaging.rank(self.data, self.tmp, CFG)
        self.assertEqual(ranked[-1]["id"], "1"); self.assertNotEqual(packaging.select(self.data, self.tmp, CFG)[0]["id"], "1")

    def test_low_accuracy_is_rejected(self):
        self.data["packages"][1]["scores"]["accuracy"] = 6
        self.assertTrue(packaging.rank(self.data, self.tmp, CFG)[0][-1]["reject"])

    def test_needs_five_distinct_and_one_improvement(self):
        self.data["packages"] = self.data["packages"][:4]; self.data["packages"][1]["thumbnail"]["composition"] = "C0"; self.data["packages"][2]["title"] = TITLES[0] + " Here"
        text = " ".join(packaging.rank(self.data, self.tmp, CFG)[1])
        for want in ("only 4", "used twice", "variations", "not been improved"):
            self.assertIn(want, text)
        self.assertIsNone(packaging.select(self.data, self.tmp, CFG)[0])

    def test_repeating_the_title_and_generic_words_cost_points(self):
        t = self.data["packages"][1]; t["title"] = "Insane Martin Vanished"; t["thumbnail"].update(text="MARTIN VANISHED", text_box=[.1, .1, .9, .3])
        p = next(p for p in packaging.rank(self.data, self.tmp, CFG)[0] if p["id"] == "1")
        self.assertEqual((p["capped_scores"]["synergy"], p["capped_scores"]["curiosity"]), (4, 4))

    def test_promise(self):
        p, words = self.data["packages"][0], packaging.script_words(self.tmp / "script.txt")
        self.assertEqual(packaging.check_promise(p, "short", words, CFG), [])
        late = [("filler", None)] * 40 + words
        self.assertIn("after the 3 s limit", packaging.check_promise(p, "short", late, CFG)[0])
        p["evidence"][1] = {"kind": "payoff", "quote": "a shark"}
        self.assertIn("not in the script", packaging.check_promise(p, "short", words, CFG)[0])

    def test_wrong_scores_are_an_error(self):
        del self.data["packages"][0]["scores"]["synergy"]
        with self.assertRaises(ValueError):
            packaging.rank(self.data, self.tmp, CFG)

    def test_topic_decisions_match_the_old_plan(self):
        old = [((5, 5, 4, 5), 19, "pursue"), ((4, 4, 5, 4), 17, "pursue"), ((4, 4, 4, 4), 16, "pursue"), ((4, 4, 4, 3), 15, "pursue"), ((3, 4, 4, 3), 14, "pursue"),
               ((3, 4, 2, 4), 13, "hold"), ((3, 4, 1, 4), 12, "hold"), ((3, 4, 1, 2), 10, "hold"), ((3, 3, 1, 4), 11, "hold"), ((2, 4, 1, 3), 10, "hold"), ((2, 4, 1, 3), 10, "hold"), ((2, 3, 1, 3), 9, "hold")]
        for s, total, verdict in old:
            self.assertEqual(packaging.concept(dict(zip(CFG["concept_rules"]["criteria"], s)), CFG), (total, verdict))


class Thumbnail(unittest.TestCase):
    def check(self, draw, box, **kw):
        im = Image.new("RGB", (540, 960), "#2060c0"); draw(ImageDraw.Draw(im))
        with tempfile.TemporaryDirectory() as d:
            im.save(d + "/t.png"); return thumbnail.measure(d + "/t.png", "short", box, cfg=CFG, **kw)["fails"]

    def test_checks(self):
        big = lambda d: d.ellipse((120, 230, 420, 730), fill="#ffd040")
        self.assertEqual(self.check(big, [.22, .24, .78, .76]), [])
        self.assertIn("subject too small", self.check(lambda d: d.ellipse((240, 440, 300, 520), fill="#ffd040"), [.44, .46, .56, .54]))
        self.assertIn("subject blends into background", self.check(lambda d: d.ellipse((120, 230, 420, 730), fill="#2464c2"), [.22, .24, .78, .76]))
        busy = lambda d: (big(d), [d.rectangle((x, y, x + 9, y + 9), fill="#fff") for x in range(0, 540, 27) for y in list(range(0, 220, 27)) + list(range(740, 960, 27))])
        self.assertIn("scenery too busy", self.check(busy, [.22, .24, .78, .76]))
        self.assertIn("text unreadable on a phone", self.check(big, [.22, .24, .78, .76], text="hi", text_box=[.4, .1, .6, .12]))
        self.assertIn("text sits under app buttons or the time stamp", self.check(big, [.22, .24, .78, .76], text="hi", text_box=[.1, .85, .9, .97]))
        with self.assertRaises(ValueError):
            self.check(big, [.8, .2, .2, .7])


class Research(unittest.TestCase):
    def test_breakout_is_relative_to_neighbors_not_raw_views(self):
        # an old era of 1,000,000-view uploads and a new era of 1,000-view uploads
        vs = [{"title": f"n{i}", "view_count": 1000, "channel": "c"} for i in range(20)] + [{"title": f"o{i}", "view_count": 1_000_000, "channel": "c"} for i in range(20)]
        vs[5].update(view_count=8000)
        got = research.score_channel(vs, CFG)
        self.assertEqual((got[5]["ratio"], got[35]["ratio"]), (8, 1))

    def test_too_few_uploads_gives_no_ratio(self):
        self.assertIsNone(research.score_channel([{"title": "a", "view_count": 9, "channel": "c"}] * 3, CFG)[0]["ratio"])

    def test_pairs_prefer_same_channel_and_stay_on_topic(self):
        v = lambda t, r, c: {"title": t, "ratio": r, "channel": c}
        vs = [v("Goku vs Gojo", 6, "a"), v("Goku vs Gojo", .1, "b"), v("Goku vs Gojo again", .2, "a"), v("Cooking rice", 9, "a"), v("Cooking beans", .1, "a")]
        got = research.pairs(vs, CFG, ["goku animation"])
        self.assertEqual([(p["breakout"]["title"], p["underperformer"]["channel"]) for p in got], [("Goku vs Gojo", "a")])

    def test_shorts_labels(self):
        html = '"entityId":"shorts-shelf-item-abcdefghijk","accessibilityText":"Hi, \\"you\\", 1.2 million views - play Short"' + '"entityId":"shorts-shelf-item-abcdefghijl","accessibilityText":"One, 951 views - play Short"'
        self.assertEqual([(e["title"], e["view_count"]) for e in research.parse_shorts(html)], [('Hi, "you"', 1_200_000), ("One", 951)])

    def test_traits_say_when_the_sample_is_thin(self):
        vs = [{"id": "a", "ratio": 5}, {"id": "b", "ratio": .2}]
        got = research.traits(vs, {"a": ["stakes"], "b": []}, CFG)
        self.assertEqual((got["traits"][0]["gap"], got["read_as"]), (1, "too few videos: treat as ideas only"))


class Feedback(unittest.TestCase):
    def video(self, **kw):
        return {"format": "long", "impressions": 50000, "ctr": 4, "viewed_rate": None, "retention_30s": 60, "avg_percent_viewed": 40, **kw}

    def test_diagnosis(self):
        for want, kw in (("weak packaging", dict(ctr=2)), ("mismatched expectations", dict(ctr=9, retention_30s=30)), ("ineffective introduction", dict(retention_30s=40)),
                         ("retention problem", dict(avg_percent_viewed=20)), ("weak packaging and content", dict(ctr=2, avg_percent_viewed=20)),
                         ("not enough data", dict(impressions=200)), ("no clear problem", {}), ("weak packaging", dict(format="short", ctr=None, viewed_rate=40, avg_percent_viewed=80))):
            self.assertEqual(feedback.diagnose(self.video(**kw), [], CFG)[0], want, kw)

    def test_weak_demand_needs_a_channel_baseline(self):
        v = self.video(impressions=5000)
        self.assertEqual(feedback.diagnose(v, [v], CFG)[0], "no clear problem")
        self.assertEqual(feedback.diagnose(v, [v] + [self.video() for _ in range(5)], CFG)[0], "weak topic demand")

    def rows(self, n):
        return [self.video(ctr=i, package_file="f", package_id=str(i)) for i in range(n)], lambda r: [{"id": str(i), "scores": {**{k: 5 for k in GOOD}, "curiosity": i, "originality": -i}} for i in range(n)]

    def test_learning_waits_then_moves_slowly(self):
        rows, pk = self.rows(9)
        self.assertIsNone(feedback.learn(rows, CFG, pk)[0])
        rows, pk = self.rows(12); new, _ = feedback.learn(rows, CFG, pk); old = CFG["package_weights"]
        self.assertAlmostEqual(sum(new.values()), 100, delta=.1)
        self.assertGreater(new["curiosity"], old["curiosity"]); self.assertLess(new["originality"], old["originality"]); self.assertEqual(new["accuracy"], old["accuracy"])
        self.assertLess(new["curiosity"], old["curiosity"] * 1.1)

    def test_import_keeps_hand_entered_cells(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); res = d / "r.csv"; exp = d / "e.csv"
            with open(res, "w", newline="") as f:
                w = csv.DictWriter(f, feedback.FIELDS, restval=""); w.writeheader(); w.writerow({"video_id": "a", "retention_30s": "61", "format": "short"})
            exp.write_text("Content,Video title,Video publish time,Views,Average view duration,Impressions,Impressions click-through rate (%)\nTotal,,,9,,,\na,Hi,\"Dec 1, 2026\",\"1,200\",0:01:05,2000,4.5\nb,Yo,\"Dec 2, 2026\",5,0:00:09,10,1\n")
            self.assertEqual(feedback.import_studio(exp, "short", res), 2)
            a, b = feedback.read(res)
            self.assertEqual((a["retention_30s"], a["views"], a["avg_view_seconds"], a["ctr"], b["retention_30s"]), (61, 1200, 65, 4.5, None))


if __name__ == "__main__":
    unittest.main()
