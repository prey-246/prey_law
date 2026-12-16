"""Search = Param 2 similarity + plain BM25, then a plain-code decision."""
import json, math, re, unicodedata
from collections import Counter, defaultdict

import numpy as np

from . import outside
from .restore import restore
from .param2 import ROOT, embed

DIM, LEX_WEIGHT = 512, 0.06
# Set on evaluation/dev.jsonl only (python -m src.evaluate --tune)
CFG = dict(out=0.02, near=0.60, sure=0.3, maybe=0.2, gap=0.02)
if (ROOT / "data/thresholds.json").exists():
    CFG.update(json.loads((ROOT / "data/thresholds.json").read_text()))


def tokens(s):
    s = unicodedata.normalize("NFC", s.lower()).replace("़", "")
    words = re.findall(r"[^\W_]+(?:[ऀ-෿‌‍]+[^\W_]*)*", s)
    grams = [w[i:i + 4] for w in words if len(w) > 4 for i in range(len(w) - 3)]
    return words + ["#" + g for g in grams]


class BM25:
    def __init__(self, docs, k=1.2, b=.75):
        self.n, self.post = len(docs), defaultdict(list)
        L = [len(d) for d in docs]; avg = sum(L) / len(L)
        for i, d in enumerate(docs):
            for t, f in Counter(d).items():
                self.post[t].append((i, f * (k + 1) / (f + k * (1 - b + b * L[i] / avg))))

    def scores(self, q):
        s = np.zeros(self.n)
        for t in set(q):
            p = self.post.get(t, ())
            idf = math.log(1 + (self.n - len(p) + .5) / (len(p) + .5))
            for i, w in p: s[i] += idf * w
        return s


class Index:
    def __init__(self):
        j = json.loads((ROOT / "data/index.json").read_text(encoding="utf8"))
        self.texts, self.owner = j["texts"], j["owner"]
        official = np.array([k == "official" for k in j["kind"]])
        self.V = np.load(ROOT / "data/index.npy").astype(np.float32)
        self.ids = list(dict.fromkeys(self.owner))
        self.rows = [np.array([i for i, o in enumerate(self.owner) if o == r]) for r in self.ids]
        # One balanced, centred prototype per right, adapted from SimpleShot
        # (Wang et al., 2019): official and everyday wording count equally, and
        # what all rights have in common is subtracted.
        unit = lambda x: x / np.linalg.norm(x, axis=-1, keepdims=True)
        C = unit(np.stack([.5 * self.V[r[official[r]]].mean(0) + .5 * self.V[r[~official[r]]].mean(0) for r in self.rows]))
        self.mu = C.mean(0); self.K = unit(C - self.mu)
        self.O = np.load(outside.FILE).astype(np.float32); self.topic = np.array(outside.NAMES)
        self.bm = BM25([tokens(t) for t in self.texts])

    def _best(self, s): return np.array([s[r].max() for r in self.rows])

    def lexical(self, q): return self._best(self.bm.scores(tokens(q)))

    def dense(self, v):
        v = v[:DIM] / np.linalg.norm(v[:DIM])
        q = v - self.mu
        return self.K @ (q / np.linalg.norm(q))

    def nearest(self, v):
        """Plain best similarity to any stored line: used to spot unrelated questions."""
        v = v[:DIM] / np.linalg.norm(v[:DIM])
        return float((self.V @ v).max())

    def outside(self, v, rid):
        """Nearest topic Parchi does not cover, and its lead over the best right."""
        v = v[:DIM] / np.linalg.norm(v[:DIM]); top2 = lambda x: float(np.sort(x)[-2:].mean()); s = self.O @ v
        best = max((top2(s[self.topic == t]), t) for t in set(outside.NAMES))
        return best[0] - top2(self.V[self.rows[self.ids.index(rid)]] @ v), str(best[1])

    def rank(self, q, v=None, mode="both"):
        """Returns (right ids best first, combined scores, dense scores)."""
        lex = self.lexical(q)
        if mode == "keyword" or v is None:
            o = np.argsort(-lex, kind="stable"); return [self.ids[i] for i in o], lex[o], None
        d = self.dense(v)
        s = d + (LEX_WEIGHT * lex / (lex.max() + 8) if mode == "both" else 0)
        o = np.argsort(-s, kind="stable"); return [self.ids[i] for i in o], s[o], d[o]

    def answer(self, q, v=None):
        ids, s, d = self.rank(q, v)
        if d is None:
            return dict(mode="words", state="maybe" if s[0] > 4 else "none", ids=ids[:3] if s[0] > 4 else [])
        near = self.nearest(v)
        if near < CFG["near"] or s[0] < CFG["maybe"]: state = "none"
        elif s[0] >= CFG["sure"] and s[0] - s[1] >= CFG["gap"]: state = "sure"
        else: state = "maybe"
        lead, topic = self.outside(v, ids[0])
        if lead >= CFG["out"]: state = "none"
        elif lead >= 0 and state == "sure": state = "maybe"
        return dict(mode="param2", state=state, topic=topic if state == "none" and lead >= CFG["out"] else None, ids=[] if state == "none" else ids[:3],
                    top=round(float(s[0]), 3), gap=round(float(s[0] - s[1]), 3), near=round(near, 3))


def explain(ix, q, rid):
    """Which words mattered? Hide each word in turn and see how far the match drops
    (leave-one-out). Returns the question's words with a 0 to 1 weight each."""
    words = q.split()[:24]
    if len(words) < 2: return [dict(w=w, s=1.0) for w in words]
    V = embed([" ".join(words)] + [" ".join(words[:i] + words[i + 1:]) for i in range(len(words))],
              query=True, purpose="why this match", retries=2, timeout=20)
    k = ix.ids.index(rid); s = np.array([ix.dense(v)[k] for v in V])
    drop = np.maximum(s[0] - s[1:], 0); top = max(float(drop.max()), .02)   # tiny drops stay pale
    return [dict(w=w, s=round(float(d) / top, 2)) for w, d in zip(words, drop)]


def read_question(q):
    """The question's own script if it was typed in English letters, else None."""
    r = restore(q)
    return r[1] if r else None


def query_vector(q, native=None, timeout=12):
    """One Param 2 vector; the average of both spellings when there are two."""
    V = embed([q] + ([native] if native else []), query=True, purpose="user question", retries=2, timeout=timeout)
    v = V.mean(0)
    return v / np.linalg.norm(v)
