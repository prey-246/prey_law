"""Sort workers' own statements under the grounds of the official group claim form."""
import json, re

import numpy as np

from .grounds import GROUNDS
from .param2 import ROOT, ParamUnavailable, embed
from .restore import restore
from .search import BM25, DIM, tokens

NAMES = list(GROUNDS)
TEXTS = [p for g in NAMES for p in GROUNDS[g][1]]
OWNER = np.array([i for i, g in enumerate(NAMES) for _ in GROUNDS[g][1]])
OTHER = NAMES.index("other")
FILE = ROOT / "data/grounds.npy"
SURE = 0.10   # lead needed over the next ground, or over "other"
unit = lambda x: x / np.linalg.norm(x, axis=-1, keepdims=True)


def build(): np.save(FILE, unit(embed(TEXTS, purpose="build: grounds")[:, :DIM]).astype(np.float16))


def clauses(s):
    """Split a statement into sentences, so one worker can raise several grounds."""
    return [c.strip() for c in re.split(r"[।.!?؟;\n]+", s) if len(c.strip()) > 3] or [s.strip()]


def vectors(texts, purpose):
    """Param 2 vectors; text typed in English letters is averaged with its restored script."""
    R = [restore(t) for t in texts]
    V = embed([*texts, *(r[1] for r in R if r)], query=True, purpose=purpose, retries=2, timeout=15)[:, :DIM]
    out, extra = list(unit(V[:len(texts)])), iter(unit(V[len(texts):]))
    return unit(np.stack([v + next(extra) if r else v for v, r in zip(out, R)]))


class Sorter:
    def __init__(self):
        V = np.load(FILE).astype(np.float32)
        C = unit(np.stack([V[OWNER == i].mean(0) for i in range(len(NAMES))]))
        self.mu = C.mean(0); self.K = unit(C - self.mu); self.V = V
        self.bm = BM25([tokens(t) for t in TEXTS])
        self.demo = json.loads((ROOT / "data/claim_demo.json").read_text(encoding="utf8"))
        self.saved = dict(zip(self.demo["clauses"], np.load(ROOT / "data/claim_demo.npy").astype(np.float32)))

    def scores(self, Q):
        Q = unit(Q[:, :DIM])
        near = np.stack([np.sort((Q @ self.V.T)[:, OWNER == i], 1)[:, -2:].mean(1) for i in range(len(NAMES))], 1)
        return .5 * (unit(Q - self.mu) @ self.K.T) + near   # prototype + closest phrases

    def one(self, s):
        o = np.argsort(-s); lead = float(s[o[0]] - s[o[1]])
        if o[0] == OTHER: return dict(ground=None, state="other" if lead >= SURE else "ask", guess=NAMES[o[1]], lead=round(lead, 3))
        return dict(ground=NAMES[o[0]], state="sure" if lead >= SURE else "ask", guess=NAMES[o[0]], lead=round(lead, 3))

    def keyword(self, text):
        s = self.bm.scores(tokens(text)); best = np.array([s[OWNER == i].max() for i in range(len(NAMES))])
        g = NAMES[int(best.argmax())] if best.max() > 0 else None
        return None if g == "other" else g

    def sort(self, statements):
        parts = [(i, c) for i, s in enumerate(statements) for c in clauses(s)]
        new = list(dict.fromkeys(c for _, c in parts if c not in self.saved)); vec = dict(self.saved); mode = "saved"
        if new:
            try:
                vec.update(zip(new, vectors(new, "claim statements"))); mode = "param2"
            except ParamUnavailable: mode = "words"
        out = [[] for _ in statements]
        for i, c in parts:
            k = self.keyword(c)   # word matching is never treated as confident
            r = self.one(self.scores(vec[c][None])[0]) if c in vec else dict(ground=k, state="ask", guess=k, lead=0)
            out[i].append(dict(text=c, keyword=k, **r))
        return dict(mode=mode, items=out)


if __name__ == "__main__":
    build()
