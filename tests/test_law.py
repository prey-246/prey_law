"""Every law Parchi names must have a complete, dated record from the Gazette of India."""
import datetime, json, unittest
from unittest import mock

from src import law


class Law(unittest.TestCase):
    def test_no_problems(self):
        self.assertEqual(law.audit()[0], [])

    def test_missing_record_is_caught(self):
        with mock.patch.object(law, "mentions", return_value=[("x", "Code on Wages, s. 99"), ("y", "Some Act, s. 1"), ("z", "OSHWC Code and Central Rules")]):
            self.assertEqual(len(law.audit()[0]), 3)

    def test_old_check_is_flagged(self):
        self.assertTrue(any("check again" in n for n in law.audit(datetime.date(2028, 1, 1))[1]))

    def test_refs(self):
        self.assertEqual(law.refs("Code on Wages, s. 45 and 59; OSHWC Code, s. 59 to 61"), [("wages", "45"), ("wages", "59"), ("osh", "59"), ("osh", "60"), ("osh", "61")])


if __name__ == "__main__":
    unittest.main()
