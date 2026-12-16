"""Messages typed in English letters, each with its own-script version beside it
(evaluation/typed.jsonl). Writes evaluation/typed.md; every run is logged."""
import json, sys, time
import numpy as np
from . import search
from .param2 import ROOT, embed
from .restore import restore
D = ROOT / "evaluation"


def main(show=False):
    R = [json.loads(l) for l in (D / "typed.jsonl").read_text(encoding="utf8").splitlines()]; ix = search.Index(); unit = lambda x: x / np.linalg.norm(x)
    r_ = [restore(r["typed"]) for r in R]; X = [x[1] if x else r["typed"] for x, r in zip(r_, R)]
    N, T, W = (embed(t, query=True, purpose="typed test") for t in ([r["own"] for r in R], [r["typed"] for r in R], X)); rows, per = [], []
    for name, text, V in (("Own script", [r["own"] for r in R], N), ("English letters, without the lookup", [r["typed"] for r in R], T), ("English letters, with the lookup", X, [t if x is None else unit(t + w) for x, t, w in zip(r_, T, W)])):
        A = [ix.answer(t, v) for t, v in zip(text, V)]; I = [ix.rank(t, v)[0] for t, v in zip(text, V)]; P = [i for i, r in enumerate(R) if r["gold"]]; sure = [i for i, a in enumerate(A) if a["state"] == "sure"]
        rows.append([name, sum(I[i][0] in R[i]["gold"] for i in P), sum(bool(set(I[i][:3]) & set(R[i]["gold"])) for i in P), sum(A[i]["ids"][0] not in R[i]["gold"] for i in sure), len(sure), sum(A[i]["state"] == "none" for i in range(len(R)) if not R[i]["gold"])]); per.append((A, I))
    with open(D / "typed_runs.jsonl", "a", encoding="utf8") as f: f.write(json.dumps(dict(time=time.strftime("%Y-%m-%d %H:%M"), rows=rows)) + "\n")
    n = len((D / "typed_runs.jsonl").read_text(encoding="utf8").splitlines()); c = sum(bool(r["gold"]) for r in R)
    o = ["# Messages typed in English letters", "", f"Run {n}. " + ("Unseen messages." if n == 1 else "**Not unseen: quote run 1 from typed_runs.jsonl.**") + f" {len(R)} messages written by AI to imitate chat typing (not typed by real people), {c} covered by Parchi. Right answers were marked with an AI coding tool before any output was seen.", "",
         "| | Right first | In top 3 | Confident and wrong | Uncovered refused |", "|---|---|---|---|---|"] + [f"| {a} | {b} of {c} | {t} of {c} | {w} of {s} | {u} of {len(R) - c} |" for a, b, t, w, s, u in rows]
    (D / "typed.md").write_text("\n".join(o) + "\n", encoding="utf8"); print("\n".join(o))
    if show:
        for i, r in enumerate(R):
            (A0, I0), (_, I1), (A2, I2) = per; print("OK " if (I2[i][0] in r["gold"] if r["gold"] else A2[i]["state"] == "none") else "BAD", r["lang"], r["gold"], "| own:", I0[i][0], "| typed:", I1[i][0], "| now:", A2[i]["state"], I2[i][:3], "|", r["typed"], "=>", r_[i])


if __name__ == "__main__": main("--show" in sys.argv)
