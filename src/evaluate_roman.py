"""Ask the same questions twice: in their own script, and respelled in English letters
by rule with random casual misspellings. Writes evaluation/roman.md."""
import json, random, sys
import numpy as np
from . import search
from .evaluate import load
from .final_test import labels, questions
from .param2 import ROOT, embed
from .restore import restore
from .roman import can, spell
SEEDS = (41, 42, 43)   # not used while building


def main(seeds=SEEDS, write=True):
    L = labels(); ix = search.Index(); unit = lambda x: x / np.linalg.norm(x, axis=-1, keepdims=True)
    S = [(r["q"], r["gold"]) for r in load("dev") + load("test")] + [(q, L[q]) for q in questions()[0]]
    typed = [(q, g) for q, g in S if q.isascii()]; S = [(q, g) for q, g in S if can(q)]
    E = lambda t: unit(embed(t, query=True, purpose="roman test"))
    def score(G, T, V):
        A = [ix.answer(t, v) for t, v in zip(T, V)]; ids = [ix.rank(t, v)[0] for t, v in zip(T, V)]; P = [i for i, (_, g) in enumerate(G) if g]
        sure = [i for i, a in enumerate(A) if a["state"] == "sure"]
        return [np.mean([ids[i][0] in G[i][1] for i in P]), np.mean([bool(set(ids[i][:3]) & set(G[i][1])) for i in P]), sum(A[i]["ids"][0] not in G[i][1] for i in sure), len(sure), sum(A[i]["state"] == "none" for i in range(len(G)) if not G[i][1])]
    def both(T):
        R = [restore(t) for t in T]; X = [r[1] if r else t for r, t in zip(R, T)]; O = E(T)
        return X, [o if r is None else unit(o + w) for r, o, w in zip(R, O, E(X))], O, R
    neg = sum(not g for _, g in S); rows = [("Own script", score(S, [q for q, _ in S], E([q for q, _ in S])))]
    B, A = [], []
    for sd in seeds:
        T = [spell(q, random.Random(f"{sd}{q}")) for q, _ in S]; X, V, O, _ = both(T); B.append(score(S, T, O)); A.append(score(S, X, V))
    rows += [("English letters, before", np.mean(B, 0)), ("English letters, with word lookup", np.mean(A, 0))]
    fmt = lambda n, r: f"| {n} | {r[0]:.0%} | {r[1]:.0%} | {r[2]:.1f} of {r[3]:.1f} | {r[4]:.1f} of {neg} |"
    X, V, O, R = both([q for q, _ in typed]); hi = [i for i, r in enumerate(R) if r]; pick = lambda a: [a[i] for i in hi]
    h0, h1 = score(pick(typed), [typed[i][0] for i in hi], pick(O)), score(pick(typed), pick(X), pick(V)); nh = sum(bool(g) for _, g in pick(typed))
    o = ["# Questions typed in English letters", "", f"{len(S)} questions in nine scripts, {len(S) - neg} of them covered by Parchi. The English-letter versions were respelled by rule with random misspellings ({len(seeds)} versions, averaged), not typed by people. The questions were seen before; the misspellings were not.", "",
         "| | Right first | In top 3 | Confident and wrong | Uncovered refused |", "|---|---|---|---|---|", *[fmt(*r) for r in rows], "",
         f"On the {nh} covered questions first written in English letters: right first {h0[0]:.0%} before, {h1[0]:.0%} with the lookup; top 3 {h0[1]:.0%} before, {h1[1]:.0%} with it."]
    if write: (ROOT / "evaluation/roman.md").write_text("\n".join(o) + "\n", encoding="utf8")
    print("\n".join(o)); return [(typed[i][0], R[i]) for i in range(len(typed))]


if __name__ == "__main__":
    dev = "--dev" in sys.argv
    R = main((11, 12) if dev else SEEDS, not dev)
    if dev:
        for q, r in R: print(r and r[0], "|", q, "|", r and r[1])
