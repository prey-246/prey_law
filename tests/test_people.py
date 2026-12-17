"""The real-people test: private details stay out, the first result counts, and words need permission."""
import contextlib, io, json, tempfile, unittest
from pathlib import Path
from unittest import mock

from src import evaluate_people as P

E = lambda i, q, gold, **k: dict(id=i, kit=1, q=q, gold=gold, lang="hi", how="typed", publish=False) | k


class People(unittest.TestCase):
    def test_private_details_and_bad_rows_are_left_out(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "a.json").write_text(json.dumps([E("1", "pagar nahi mila", ["late_pay"]), E("2", "call me 98765 43210", ["late_pay"]), E("3", "फोन ९८७६५४३२१०", []), E("4", "Pagar nahi mila!", ["late_pay"]),
                                                  E("5", "mail a@b.in", []), E("6", "no pay", ["nonsense"]), {"id": 7}, E("8", "मेरा वेतन 12000 है, 15/10/2026 से बाकी", ["late_pay"])]), encoding="utf8")
            (d / "b.json").write_text("not json", encoding="utf8")
            rows, skip = P.load(d, ["late_pay"])
        self.assertEqual([r["id"] for r in rows], ["1", "8"]); self.assertEqual(len(skip), 7)

    def test_first_result_counts_and_words_need_permission(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d); (d / "people").mkdir(); (d / "README.md").write_text(f"x\n{P.A}\n{P.B}\ny", encoding="utf8")
            made = lambda ix, r, v: dict(id=r["id"], lang="hi", how="typed", gold=r["gold"], state="sure", got=[first], first=first, top3=[first], case={first: "sure"})
            put = lambda *e: (d / "people/a.json").write_text(json.dumps(e), encoding="utf8")
            with mock.patch.multiple(P, IN=d / "people", OUT=d / "out.jsonl", WORDS=d / "words.jsonl", README=d / "README.md", score=made, vectors=lambda q, p: [None] * len(q)), contextlib.redirect_stdout(io.StringIO()):
                first = "late_pay"; put(E("1", "secret zebra", ["late_pay"]), E("2", "open zebra", ["late_pay"], publish=True)); P.main()
                first = "bonus"; put(E("1", "secret zebra", ["late_pay"], right="yes"), E("2", "open zebra", ["late_pay"])); P.main()
            saved = (d / "out.jsonl").read_text(encoding="utf8"); readme = (d / "README.md").read_text(encoding="utf8")
            self.assertNotIn("bonus", saved); self.assertNotIn("zebra", saved + readme); self.assertIn("| Right problem first | 2 of 2 |", readme)
            self.assertIn("right problem was shown | 1 of 1", readme); self.assertEqual((d / "words.jsonl").read_text(encoding="utf8"), "")     # permission was taken back
            self.assertTrue(readme.startswith("x\n") and readme.endswith("\ny"))

    def test_collected_words_are_never_committed(self):
        self.assertIn("people/", (P.ROOT / ".gitignore").read_text(encoding="utf8").splitlines())


if __name__ == "__main__":
    unittest.main()
