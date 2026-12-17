"""Does Parchi stay quiet when the message is not about work rights?
Test data: MASSIVE (Amazon, CC BY 4.0), everyday messages translated by people. Never used to build or tune Parchi's index.
python -m src.evaluate_refusal --sample FOLDER   pick the same 200 messages in 8 languages (files <lang>.json.gz, test split)
python -m src.evaluate_refusal look|unseen NAME  run one half and append the result to evaluation/refusal_runs.jsonl"""
import collections, gzip, hashlib, json, sys

from . import search
from .claim import vectors
from .param2 import ROOT
from .restore import restore

FILE, LANGS = ROOT / "evaluation/refusal.jsonl", "en hi bn te kn ml ta ur".split()


def sample(folder):
    D = {l: {str(r["id"]): r for r in map(json.loads, gzip.open(f"{folder}/{l}.json.gz", "rt", encoding="utf8"))} for l in LANGS}
    ids = sorted(set.intersection(*(set(d) for d in D.values())), key=lambda i: hashlib.sha256(("parchi" + i).encode()).hexdigest())[:200]
    with open(FILE, "w", encoding="utf8", newline="\n") as f:
        for n, i in enumerate(ids):
            for l in LANGS: f.write(json.dumps(dict(id=i, half="look" if n < 100 else "unseen", lang=l, kind=D[l][i]["label"], q=D[l][i]["text"]), ensure_ascii=False) + "\n")


def main(half, name):
    rows = [r for r in map(json.loads, open(FILE, encoding="utf8")) if r["half"] == half]; ix = search.Index(); C = collections.defaultdict(collections.Counter); bad = []
    for r, v in zip(rows, vectors([r["q"] for r in rows], "refusal test")):
        x = restore(r["q"]); a = ix.answer(x[1] if x else r["q"], v)
        for c in (C[r["lang"]], C["all"]): c["n"] += 1; c[a["state"]] += 1
        if a["state"] != "none": bad.append(dict(lang=r["lang"], state=a["state"], got=a["ids"][0], lead=a["lead"], kind=r["kind"], q=r["q"]))
    with open(ROOT / "evaluation/refusal_runs.jsonl", "a", encoding="utf8", newline="\n") as f: f.write(json.dumps(dict(run=name, half=half, groups={k: dict(c) for k, c in C.items()}, answered=bad), ensure_ascii=False) + "\n")
    for k, c in C.items(): print(f"{k:4} refused {c['none']}/{c['n']}  'maybe' {c['maybe']}  confident {c['sure']}")
    return bad


if __name__ == "__main__":
    if sys.argv[1] == "--sample": sample(sys.argv[2])
    else:
        bad = main(*sys.argv[1:3])
        if sys.argv[1] == "look":
            for b in bad: print(b)
