"""Search = Param 2 similarity + plain BM25, then a plain-code decision."""
import json, math, re, unicodedata
from collections import Counter, defaultdict

import numpy as np

from . import outside
from .restore import restore
from .param2 import ROOT, embed

DIM, LEX_WEIGHT, NEAREST = 512, 0.04, 3
# Set on messages already seen (python -m src.evaluate --tune), never on evaluation/locked.jsonl
CFG = dict(sure=0.05, maybe=0.0, gap=0.02, floor=0.5)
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


unit = lambda x: x / np.linalg.norm(x, axis=-1, keepdims=True)


class Index:
    def __init__(self):
        j = json.loads((ROOT / "data/index.json").read_text(encoding="utf8"))
        self.texts, self.owner = j["texts"], j["owner"]
        self.V = np.load(ROOT / "data/index.npy").astype(np.float32)
        self.ids = list(dict.fromkeys(self.owner))
        self.rows = [np.array([i for i, o in enumerate(self.owner) if o == r]) for r in self.ids]
        self.O = np.load(outside.FILE).astype(np.float32); self.topic = np.array(outside.NAMES)
        self.bm = BM25([tokens(t) for t in self.texts])

    def _best(self, s): return np.array([s[r].max() for r in self.rows])

    def lexical(self, q): return self._best(self.bm.scores(tokens(q)))

    def dense(self, v):
        """For each right, the average similarity to its closest NEAREST stored lines."""
        s = self.V @ unit(v[:DIM])
        return np.array([np.sort(s[r])[-NEAREST:].mean() for r in self.rows])

    def outside(self, v):
        """The closest topic Parchi does not cover, scored the same way."""
        s = self.O @ unit(v[:DIM])
        return max((float(np.sort(s[self.topic == t])[-2:].mean()), str(t)) for t in sorted(set(outside.NAMES)))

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
        far, topic = self.outside(v); lead, gap = float(d.max()) - far, float(s[0] - s[1])
        if lead < CFG["maybe"] or s[0] < CFG["floor"]: state = "none"
        elif lead >= CFG["sure"] and gap >= CFG["gap"]: state = "sure"
        else: state = "maybe"
        return dict(mode="param2", state=state, topic=topic if state == "none" and topic != "other" and lead < 0 else None,
                    ids=[] if state == "none" else ids[:3], top=round(float(s[0]), 3), gap=round(gap, 3), lead=round(lead, 3))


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
