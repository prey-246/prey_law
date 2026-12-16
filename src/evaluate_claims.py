"""Score the group-claim sorter on evaluation/claims_first.jsonl. Writes evaluation/claims.md."""
import json
from .claim import Sorter, vectors
from .param2 import ROOT
WITH = {"hi", "hi-Latn", "en", "bn", "te", "or", "ta"}   # languages that have example phrases


def main():
    R = [json.loads(l) for l in (ROOT / "evaluation/claims_first.jsonl").read_text(encoding="utf8").splitlines() if l]
    s = Sorter(); A = [s.one(x) for x in s.scores(vectors([r["q"] for r in R], "claim test"))]
    P = [(a["ground"] or "other") == r["ground"] for r, a in zip(R, A)]; K = [(s.keyword(r["q"]) or "other") == r["ground"] for r in R]
    f = lambda X, I: f"{sum(X[i] for i in I)} of {len(I)}"
    allr = range(len(R)); a = [i for i in allr if R[i]["lang"] in WITH]; b = [i for i in allr if i not in a]; sure = [i for i in allr if A[i]["state"] != "ask"]
    o = ["# Group-claim sorting", "", "Statements were drafted with an AI coding tool, as were the example phrases. This is a small first test, not evidence from workers.", "",
         "| Statements | Param 2 | Keyword search |", "|---|---|---|", f"| All | {f(P, allr)} | {f(K, allr)} |", f"| Languages with example phrases | {f(P, a)} | {f(K, a)} |", f"| Languages without any | {f(P, b)} | {f(K, b)} |", "",
         f"Shown without asking the worker to confirm: {len(sure)}, of which {sum(P[i] for i in sure)} were right.", "", "## Mistakes", ""]
    o += [f"- `{R[i]['lang']}` {R[i]['q']} (expected {R[i]['ground']}, guessed {A[i]['ground'] or 'other'}, {A[i]['state']})" for i in allr if not P[i]]
    (ROOT / "evaluation/claims.md").write_text("\n".join(o) + "\n", encoding="utf8"); print("\n".join(o[4:12]))


if __name__ == "__main__":
    main()
