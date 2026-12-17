"""The fixed rules behind "You may not know this"."""
import re, unittest

import numpy as np

from src.checks import CHECK
from src.coverage import upper
from src.discover import LOW, NAMES, SEVEN, V, clock, discover, headcount, years
from src.facts import facts
from src.param2 import ROOT


class Discover(unittest.TestCase):
    def test_clock(self):
        for q, want in [("from 9 in the morning to 11 at night", 14), ("I reach at 8 AM and work until 9 PM", 13), ("सुबह 7 बजे शुरू और शाम 7 बजे खत्म", 12), ("nine to five", None), ("the bus comes at 8", None)]: self.assertEqual(clock(q), want, q)

    def test_years_and_headcount(self):
        y = lambda q: years(q, facts(q), 2026)
        self.assertEqual((y("working here since 2014"), y("6 saal se yahan hu"), y("my son is 7 years old")), (12, 6, None))
        self.assertEqual((headcount("about 40 people work here"), headcount("sixty of us"), headcount("I have 2 brothers")), (40, 60, None))

    def test_seven_days(self):
        for q in ("I work all seven days", "हफ्ते के सातों दिन", "24x7 duty"): self.assertTrue(SEVEN.search(q), q)
        for q in ("seven days of pay is pending", "saat din se paisa nahi mila"): self.assertFalse(SEVEN.search(q), q)

    def test_number_rules(self):
        flat = V[[i for i, n in enumerate(NAMES) if n == "fine"]].mean(0); flat /= np.linalg.norm(flat)
        def run(q): return {x["id"]: x for x in discover([((0, 1), q, None, flat, .9, ("late_pay", .9))], 2026)}
        self.assertEqual(set(run("they give me 300 rupees a day")), {"min_wage"}); self.assertEqual(LOW, 486)
        self.assertEqual(set(run("they give me 600 rupees a day")), set())
        self.assertEqual(run("my shift is 12 hours")["overtime"]["n"], 12)
        self.assertEqual(run("my shift is 8 hours"), {})

    def test_every_suggestion_has_a_reason_and_a_law(self):
        why = set(re.findall(r"(\w+):\[", (ROOT / "src/static/case.html").read_text(encoding="utf8").split("const WHY={")[1].split("};")[0]))
        self.assertEqual(why, set(NAMES) - {"fine"} | {"min_wage"}); self.assertLessEqual(why, set(CHECK))
        self.assertEqual(len(NAMES), len(V))

    def test_priority(self):
        self.assertGreater(upper(0, 2), upper(0, 50)); self.assertGreater(upper(5, 10), upper(1, 10)); self.assertEqual(upper(0, 0), 1)


if __name__ == "__main__": unittest.main()
