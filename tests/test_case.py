"""Splitting, fact reading and the outage fallback of "Prepare my case"."""
import unittest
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

    def test_outage_is_never_confident(self):
        with mock.patch.object(case, "embed", side_effect=ParamUnavailable("down")):
            r = case.issues(Index(), "I have not been paid my wages and I got no bonus")
        self.assertEqual(r["mode"], "words")
        self.assertNotIn("sure", [i["state"] for i in r["issues"]])


if __name__ == "__main__":
    unittest.main()
