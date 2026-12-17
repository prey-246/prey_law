"""Splitting, fact reading and the outage fallback of "Prepare my case"."""
import json, shutil, subprocess, unittest
from pathlib import Path
from unittest import mock

from src import case
from src.facts import facts
from src.param2 import ParamUnavailable
from src.search import Index


class Case(unittest.TestCase):
    def test_parts(self):
        self.assertEqual(case.parts("They did not pay me and they removed me."), ["They did not pay me", "they removed me"])
        self.assertEqual(case.parts("पैसा नहीं दिया और छुट्टी नहीं मिलती।"), ["पैसा नहीं दिया", "छुट्टी नहीं मिलती"])

    def test_facts_are_only_what_was_written(self):
        f = facts("रोज १२ घंटे काम, दो महीने से ₹4,500 नहीं मिले")
        self.assertEqual((f["hours"]["n"], f["duration"]["n"], f["duration"]["unit"], f["amount"]["n"]), (12, 2, "month", 4500))
        self.assertEqual(facts("They will not pay me"), {})

    def test_numbers(self):
        for q, key, want in [("डेढ़ महीने से पगार नहीं", "duration", 1.5), ("sadhe teen mahine", "duration", 3.5), ("15 hazaar rupaye baki", "amount", 15000), ("₹12,000/- nahi mila", "amount", 12000),
                             ("12k salary pending", "amount", 12000), ("roz ke 300 rupay", "pay", 300), ("500 rs kaat liye", "cut", 500), ("subah 8 se raat 10 tak kaam", "hours", 14), ("September se salary nahi", "month", 9)]:
            self.assertEqual(facts(q).get(key, {}).get("n"), want, q)
        for q in ("call me 9876543210", "you may call me", "boss calls at 10 pm", "2024 ka paisa baki"): self.assertEqual(facts(q), {}, q)

    @unittest.skipUnless(shutil.which("node"), "needs Node.js")
    def test_sum(self):
        js = str(Path(__file__).parents[1] / "src/static/money.js").replace("\\", "/")
        def owed(on, **v): return json.loads(subprocess.run(["node", "-e", f"console.log(JSON.stringify(require('{js}')({json.dumps(on)},{json.dumps(v)})))"], capture_output=True, check=True).stdout)["total"]
        self.assertEqual(owed(["late_pay"], pay=13000, per="month", unpaid=2, unit="month"), 26000)
        self.assertEqual(owed(["late_pay"], pay=13000, per="month", unpaid=10, unit="day"), 5000)
        self.assertEqual(owed(["overtime"], pay=400, per="day", ohours=12, odays=26), 10400)   # 4 hours x 26 days x Rs 50 x 2
        self.assertEqual(owed(["gratuity"], pay=26000, per="month", years=6.6), 105000)        # 1000 x 15 x 7
        self.assertEqual(owed(["gratuity"], pay=26000, per="month", years=4), 0)
        self.assertEqual(owed(["late_pay"], unpaid=2, unit="month"), 0)
        self.assertEqual(owed(["deductions", "late_pay"], cut=500, due=9000, pay=8000, unpaid=1), 9500)

    @unittest.skipUnless(shutil.which("node"), "needs Node.js")
    def test_minimum_wage(self):
        js = str(Path(__file__).parents[1] / "src/static/money.js").replace("\\", "/"); R = (Path(__file__).parents[1] / "data/rates.json").read_text(encoding="utf8")
        def m(a, **v): return json.loads(subprocess.run(["node", "-e", f"const o=require('{js}'),m=o.minimum({R},{json.dumps(a)},{json.dumps(v)});console.log(JSON.stringify(m&&{{...m,total:o(['min_wage'],{json.dumps(v)},null,m).total}}))"], capture_output=True, check=True, encoding="utf8").stdout)
        x = m(dict(place="central", work="clean", city="Delhi"), pay=600, per="day", wdays=10)
        self.assertEqual((x["rate"], x["area"], x["short"], x["total"]), (840, "A", 240, 2400))
        self.assertEqual(m(dict(place="central", work="build", skill="skill", city="Patna"), pay=20000, per="month")["rate"], 933)
        self.assertEqual(m(dict(place="central", work="build", skill="unk", city="other"), pay=565, per="day")["short"], 0)
        self.assertEqual(m(dict(place="central", work="mine_down", skill="high"), pay=1000, per="day")["short"], 95)
        self.assertIsNone(m(dict(place="other", work="clean", city="Delhi"), pay=300, per="day"))      # State rates are not ours to state
        self.assertIsNone(m(dict(place="central", work="none", city="Delhi"), pay=300, per="day"))

    def test_rates_add_up(self):
        from src import rates
        rates.check(); d = json.loads(rates.FILE.read_text(encoding="utf8")); self.assertEqual(d["doc"]["sha256"], rates.DOC["sha256"]); self.assertEqual(d["rates"]["clean"], [840, 704, 565])

    @unittest.skipUnless(shutil.which("node"), "needs Node.js")
    def test_questions_and_conflicts(self):
        js = str(Path(__file__).parents[1] / "src/static/ask.js").replace("\\", "/")
        def run(code): return json.loads(subprocess.run(["node", "-e", f"const m=require('{js}');console.log(JSON.stringify({code}))"], capture_output=True, check=True, encoding="utf8").stdout)
        nxt = lambda need, A, V, skip=(): run(f"m.nextQuestion({json.dumps(need)},()=>1,{json.dumps(A)},{json.dumps(V)},new Set({json.dumps(list(skip))}))")
        need = ["state", "place", "asked", "pay", "unpaid", "due", "boss"]
        self.assertEqual(nxt(need, {}, {})["next"], "place")
        self.assertEqual(nxt(need, {"place": "other"}, {})["next"], "state")
        self.assertEqual(nxt(need, {"place": "central"}, {})["next"], "unpaid")                       # the State matters little there
        self.assertNotEqual(nxt(need, {"place": "other"}, {"pay": 9000, "unpaid": 2}, ["state", "boss", "asked"])["next"], "due")   # already worked out
        self.assertTrue(nxt(need, {"place": "other", "state": "Goa"}, {"pay": 9000, "unpaid": 2}, ["boss"])["enough"])
        bad = lambda on, A, V, facts="null": [c["keys"] for c in run(f"m.conflicts({json.dumps(on)},{json.dumps(A)},{json.dumps(V)},{facts},new Date(2026,11,17))")]
        self.assertEqual(bad(["late_pay"], {"since": "2026-11"}, {"unpaid": 5, "unit": "month"}), [["unpaid", "since"]])
        self.assertEqual(bad(["late_pay"], {"since": "2026-01"}, {"unpaid": 5, "unit": "month", "pay": 9000, "per": "month"}), [])
        self.assertEqual(bad(["fired"], {"since": "2026-06", "last": "2026-01-10"}, {}), [["since", "last"]])
        self.assertEqual(bad(["overtime"], {}, {"ohours": 8, "pay": 9000, "per": "month"}), [["ohours"]])
        self.assertEqual(bad(["late_pay"], {}, {"pay": 12000, "per": "day"}), [["pay"]])
        self.assertEqual(bad(["late_pay"], {}, {"pay": 12000, "per": "month", "unpaid": 2, "unit": "month", "due": 5000}), [["due", "unpaid"]])
        self.assertEqual(bad(["gratuity"], {"since": "2024-12"}, {"years": 7}), [["years", "since"]])
        self.assertEqual(bad(["late_pay"], {"emp": "dir"}, {}, '{contractor:{said:"thekedar"}}'), [["emp"]])
        self.assertEqual(bad(["fired"], {"last": "2024-06-01"}, {}), [["last"]])
        self.assertEqual(bad(["fired"], {"last": "2026-06-01", "since": "2020-01"}, {}), [])

    def test_choice(self):
        """Background and a repeated problem add nothing; an unsupported piece is left out."""
        e = lambda a, b, rid, lead, back=.2, off=0: dict(span=(a, b), id=rid, score=.8, lead=lead, back=back, gap=.1, off=off)
        got = lambda E, n: {x["id"]: s for x, s in case.choose(E, n, **case.C)}
        self.assertEqual(got([e(0, 3, "leave", .1), e(0, 1, "late_pay", .2), e(1, 2, "migrant", .2, back=-.2), e(2, 3, "leave", .2)], 3), {"late_pay": "sure", "leave": "sure"})
        self.assertEqual(got([e(0, 2, "late_pay", .1), e(0, 1, "late_pay", .2), e(1, 2, "old_dues", .1)], 2), {"late_pay": "sure"})
        self.assertEqual(got([e(0, 2, "late_pay", .1), e(0, 1, "late_pay", .2), e(1, 2, "gig", .1, off=.3)], 2), {"late_pay": "sure"})
        self.assertEqual(case.spans(2), [(0, 2), (0, 1), (1, 2)])
        self.assertTrue(case.only_pay("salary 20000 per month")); self.assertFalse(case.only_pay("my salary is not paid"))

    def test_outage_is_never_confident(self):
        with mock.patch.object(case, "embed", side_effect=ParamUnavailable("down")):
            r = case.issues(Index(), "I have not been paid my wages and I got no bonus")
        self.assertEqual(r["mode"], "words")
        self.assertNotIn("sure", [i["state"] for i in r["issues"]])


if __name__ == "__main__":
    unittest.main()
