"""The example phrases must not repeat, or nearly repeat, any test message."""
import json, unicodedata, unittest
from difflib import SequenceMatcher

from src.events import EVENTS
from src.param2 import ROOT
from src.phrases import CONTEXT, EVERYDAY, MORE, NOT_OURS, OFFICE

plain = lambda s: " ".join("".join(c if unicodedata.category(c)[0] in "LMN" else " " for c in s.lower()).split())


class Phrases(unittest.TestCase):
    def test_no_test_message_is_copied(self):
        seen = {plain(r[k]) for f in (ROOT / "evaluation").glob("*.jsonl") for r in map(json.loads, f.read_text(encoding="utf8").splitlines()) for k in ("q", "typed", "own") if isinstance(r.get(k), str)}
        seen |= {plain(l) for l in (ROOT / "evaluation/final_questions.txt").read_text(encoding="utf8").splitlines() if l.strip()}
        close = []
        for p in [p for v in MORE.values() for p in v] + NOT_OURS + OFFICE + CONTEXT + EVERYDAY + [p for v in EVENTS.values() for p in v]:
            m = SequenceMatcher(None, "", plain(p), autojunk=False)
            for q in seen:
                m.set_seq1(q)
                if m.real_quick_ratio() >= .86 and m.quick_ratio() >= .86 and m.ratio() >= .86: close.append((p, q))
        self.assertEqual(close, [])


if __name__ == "__main__":
    unittest.main()
