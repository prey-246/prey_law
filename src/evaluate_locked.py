"""The locked test: 124 AI-written messages, committed (a6ff241) before the code was improved.
python -m src.evaluate_locked NAME appends one run to evaluation/locked_runs.jsonl."""
import collections, hashlib, json, sys

from . import search
from .claim import vectors
from .param2 import ROOT
from .restore import restore

SHA = "3ef5a99d8cd3362b68883dac3436a698a84943d8236c30d98574b34e1ee6b4d1"


def main(name):
    raw = (ROOT / "evaluation/locked.jsonl").read_bytes().replace(b"\r\n", b"\n"); assert hashlib.sha256(raw).hexdigest() == SHA, "the locked file changed"
    rows = [json.loads(l) for l in raw.decode("utf8").splitlines()]; ix = search.Index(); C = collections.defaultdict(collections.Counter); miss = []
    for r, v in zip(rows, vectors([r["q"] for r in rows], "locked test")):
        x = restore(r["q"]); text = x[1] if x else r["q"]; a = ix.answer(text, v); best = ix.rank(text, v)[0]
        for c in (C[r["kind"]], C["all"]):
            c["sure"] += a["state"] == "sure"; c["sure_wrong"] += a["state"] == "sure" and a["ids"][0] not in r["gold"]
            if r["gold"]: c["covered"] += 1; c["first"] += best[0] in r["gold"]; c["top3"] += bool(set(best[:3]) & set(r["gold"])); c["shown"] += bool(set(a["ids"]) & set(r["gold"])); c["missed"] += a["state"] == "none"
            else: c["uncovered"] += 1; c["refused"] += a["state"] == "none"
        if (a["state"] == "sure" and a["ids"][0] not in r["gold"]) or (r["gold"] and best[0] not in r["gold"]): miss.append(dict(lang=r["lang"], q=r["q"], gold=r["gold"], state=a["state"], got=best[0], read_as=x and x[1]))
    out = dict(run=name, groups={k: dict(c) for k, c in C.items()}, misses=miss)
    with open(ROOT / "evaluation/locked_runs.jsonl", "a", encoding="utf8", newline="\n") as f: f.write(json.dumps(out, ensure_ascii=False) + "\n")
    for k, c in C.items(): print(f"{k:8} first {c['first']}/{c['covered']} top3 {c['top3']}/{c['covered']} answer shown {c['shown']}/{c['covered']} | confident and wrong {c['sure_wrong']}/{c['sure']} | refused {c['refused']}/{c['uncovered']}")
    for m in miss: print(m)


if __name__ == "__main__": main(sys.argv[1])
