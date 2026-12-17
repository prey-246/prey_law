"""Prepare my case: one message may hold several problems. Split it with fixed rules, let
Param 2 match each part to a right, and leave every decision to the worker."""
import json, re, unicodedata

import numpy as np

from .claim import unit
from .facts import facts
from .param2 import ROOT, ParamUnavailable, embed
from .restore import restore
from .search import DIM

FILE = ROOT / "data/case_examples.json"   # results stored once, so the examples work without the API
SAVED = json.loads(FILE.read_text(encoding="utf8")) if FILE.exists() else {}
EXAMPLES = ["The contractor did not pay me for two months and then removed me without notice.",
            "रोज 12 घंटे काम कराते हैं, एक्स्ट्रा पैसा नहीं देते और छुट्टी भी नहीं मिलती।",
            "bina bataye kaam se nikal diya aur do mahine ka paisa bhi nahi diya"]
STOP = r"[।.!?؟;,،\n۔]+"
JOIN = ("and but also then aur lekin magar और लेकिन मगर तथा आणि पण અને পরন্তু এবং আর কিন্তু আৰু ਅਤੇ ਪਰ ଏବଂ କିନ୍ତୁ மேலும் ஆனால் మరియు కానీ ಮತ್ತು ಆದರೆ കൂടാതെ പക്ഷേ എന്നാൽ اور لیکن तर").split()
SAME = [{"late_pay", "old_dues"}, {"pf_esi", "esi_small"}]   # two names for one problem: keep the better match
MAX, CLOSE = 4, 0.06


def parts(q):
    """Sentences, then pieces around joining words. Short leftovers rejoin their neighbour."""
    out = []
    for s in re.split(STOP, unicodedata.normalize("NFC", q)):
        piece = []
        for w in s.split():
            if w.lower() in JOIN and len(piece) >= 2: out.append(piece); piece = []
            elif w.lower() not in JOIN: piece.append(w)
        if piece:
            if len(piece) < 2 and out: out[-1] = out[-1] + piece
            else: out.append(piece)
    return [" ".join(p) for p in out][:8] or [q.strip()]


def issues(ix, q):
    r = restore(q); native = r[1] if r else None; P = parts(q); P = P if len(P) > 1 else []
    N = [(restore(p, r[0]) or (None, p))[1] if r else None for p in P]
    texts, own = [q, *P], [native, *N]
    try:
        V = unit(embed([*texts, *(n for n in own if n)], query=True, purpose="case message", retries=2, timeout=15)[:, :DIM])
        extra = iter(V[len(texts):]); V = [unit(v + next(extra)) if n else v for v, n in zip(V, own)]; mode = "param2"
    except ParamUnavailable: V, mode = [None] * len(texts), "words"
    A = [ix.answer(n or t, v) for t, n, v in zip(texts, own, V)]
    found, other, missed = {}, [], []
    # Confident parts first, the whole message last, so an unsure part can look past a right already found.
    for k in sorted(range(len(texts)), key=lambda k: (k == 0, A[k]["state"] != "sure")):
        t, a, v = texts[k], A[k], V[k]
        if a.get("topic") in ("injury", "harass") and a["topic"] not in other: other.append(a["topic"])
        if k and a["ids"][:1] == ["late_pay"] and len(t.split()) < 6 and "pay" in facts(t, own[k]): continue   # "salary 20000 per month" only states the pay
        if not a["ids"]:
            if k and not a.get("topic") and not (len(t.split()) < 4 and facts(t, own[k])): missed.append(t)   # a bare amount is not a problem
            continue
        ids, score = a["ids"], a.get("top", 0); rid, state = ids[0], a["state"] if mode == "param2" else "maybe"
        if k and state == "maybe" and mode == "param2" and rid in found:
            order, sc, _ = ix.rank(own[k] or t, v)
            if sc[0] - sc[1] < CLOSE and order[1] not in found: rid, score = order[1], float(sc[1]); ids = [rid, order[0], *order[2:3]]
        twin = next((x for x in found if any({x, rid} <= g for g in SAME)), rid); old = found.get(twin)
        new = dict(id=rid, state=state, score=score, said=t if k else None, near=[x for x in ids if x != rid])
        if not old: found[rid] = new
        elif (state == "sure", score) > (old["state"] == "sure", old["score"]):
            del found[twin]; found[rid] = {**new, "said": new["said"] or old["said"]}
    if "overtime" in found and "hours" in found:   # long hours without extra pay is one problem
        h = found.pop("hours")
        if h["state"] != "sure" and h["said"]: missed.append(h["said"])
    L = sorted(found.values(), key=lambda x: (x["state"] != "sure", -x["score"]))[:MAX]
    return dict(mode=mode, issues=L, other=other, missed=missed, facts=facts(q, native), read_as=native, parts=len(P) or 1)


if __name__ == "__main__":
    from .search import Index
    ix = Index(); out = {q: issues(ix, q) for q in EXAMPLES}; assert all(r["mode"] == "param2" for r in out.values())
    FILE.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf8", newline="\n")
