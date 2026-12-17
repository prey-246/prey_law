"""Prepare my case: one message may hold several problems. Fixed rules split it into pieces,
Param 2 compares each piece and each pair of neighbours with the rights, with topics Parchi
does not cover and with plain background, and the best-supported set is kept. The worker decides."""
import datetime, json, re, unicodedata

import numpy as np

from .claim import unit
from .discover import SAME, discover, score
from .facts import facts
from .param2 import ROOT, ParamUnavailable, embed
from .restore import restore
from .search import DIM

FILE = ROOT / "data/case_examples.json"   # results stored once, so the examples work without the API
SAVED = json.loads(FILE.read_text(encoding="utf8")) if FILE.exists() else {}
EXAMPLES = ["I have worked in this shop for six years, from 9 in the morning to 9 at night, all seven days. My pay is 9000 a month.",
            "The contractor did not pay me for two months and then removed me without notice.",
            "रोज 12 घंटे काम कराते हैं, एक्स्ट्रा पैसा नहीं देते और छुट्टी भी नहीं मिलती।",
            "bina bataye kaam se nikal diya aur do mahine ka paisa bhi nahi diya"]
STOP = r"[।.!?؟;,،\n۔]+"
JOIN = ("and but also then aur lekin magar और लेकिन मगर तथा आणि पण અને পরন্তু এবং আর কিন্তু আৰু ਅਤੇ ਪਰ ଏବଂ କିନ୍ତୁ மேலும் ஆனால் మరియు కానీ ಮತ್ತು ಆದರೆ കൂടാതെ പക്ഷേ എന്നാൽ اور لیکن तर").split()
# Two names for one problem: keep the better match
FAMILY = {"old_dues": "late_pay", "esi_small": "pf_esi", "hours": "overtime"}
family = lambda r: FAMILY.get(r, r)
BACKGROUND = np.load(ROOT / "data/background.npy") if (ROOT / "data/background.npy").exists() else None
MAX = 4
ONLY = set("only just sirf keval bas फक्त सिर्फ केवल बस मात्र ફક્ત માત્ર মাত্র শুধু மட்டும் மட்டுமே మాత్రమే కేవలం ಮಾತ್ರ ಕೇವಲ മാത്രം ਸਿਰਫ਼ ਸਿਰਫ ମାତ୍ର କେବଳ صرف phakt fakt matra mattum matrame".split())
# Set on messages already seen, joined in pairs (python -m src.tune_case), never on case_locked.jsonl
CLOSER = .05
C = dict(back=.02, whole=1.0, keep=-.08, long=.04, sure=.04, gap=.04, floor=.6)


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


def spans(n):
    """The whole message first, then every piece, then every pair of neighbouring pieces."""
    return [(0, n)] + [(i, i + k) for k in (1, 2) for i in range(n) if i + k <= n and k < n]


def weigh(ix, S, texts, V):
    """For each span: its best right, how far that beats every other kind of text, and its lead over the next right."""
    E, top = [], None
    for sp, t, v in zip(S, texts, V):
        ids, s, d = ix.rank(t, v); far, topic = ix.outside(v); back = float(np.sort(BACKGROUND @ v)[-2:].mean()); sc = dict(zip(ids, map(float, s)))
        top = top or sc   # the whole message
        E.append(dict(span=sp, v=v, near=float(d.max()), id=ids[0], ids=ids, score=sc[ids[0]], lead=float(d.max()) - far, back=float(d.max()) - back, topic=topic if far > max(d.max(), back) else None,
                      gap=sc[ids[0]] - next(sc[r] for r in ids if family(r) != family(ids[0])), off=max(top.values()) - top[ids[0]]))
    return E


def choose(E, n, back, whole, keep, long, sure, gap, floor):
    """Cut the message into problems and background so that the total evidence is highest.
    Each problem counts once, and one that the whole message does not support loses evidence."""
    at = {}
    for e in E:
        m = min(e["lead"], e["back"] - back) - whole * e["off"]
        if E[0]["lead"] < 0 and m < 0: continue   # the message as a whole is closer to a topic Parchi does not cover
        if e["score"] >= floor and m > keep: at.setdefault(e["span"][0], []).append((e, m - keep + long * (e["span"][1] - e["span"][0] - 1), m))
    B = {0: [(0.0, {})]}
    for i in range(n):
        B[i] = sorted(B.get(i, []), key=lambda x: -x[0])[:12]
        for total, have in B[i]:
            B.setdefault(i + 1, []).append((total, have))
            for e, u, m in at.get(i, ()):
                f = family(e["id"]); more = u - (have[f][1] if f in have else 0)
                B.setdefault(e["span"][1], []).append((total + max(more, 0), {**have, f: (e, u, m)} if more > 0 else have))
    best = max(B[n], key=lambda x: x[0])[1].values()
    return [(e, "sure" if m >= sure and e["gap"] >= gap else "maybe") for e, u, m in best]


def only_pay(t):
    """"salary 20000 per month" says what the pay is. It does not say that it is unpaid."""
    return len(t.split()) < 6 and "pay" in facts(t)


def join_hours(picked, E):
    """"12 hours every day" followed by an unsure "no more money" is one problem: unpaid overtime."""
    h = next((e for e, _ in picked if e["id"] == "hours"), None); m = next((e for e, s in picked if family(e["id"]) == "late_pay" and s == "maybe"), None)
    if not h or not m or m["span"][0] != h["span"][1]: return picked
    both = dict(h, id="overtime", span=(h["span"][0], m["span"][1]), ids=["overtime", "hours", m["id"]])
    return [(e, s) for e, s in picked if e is not h and e is not m] + [(both, "maybe")]


def doubt(e, s, text):
    """An unsure match goes when a plain fact ("Sunday is my day off", "I am pregnant") is clearly closer than the right."""
    k = score(e["v"]); k.pop(SAME.get(e["id"], e["id"]), None); h = facts(text).get("hours", {})
    if max(k.values()) - e["near"] > CLOSER:
        if s == "maybe": return None
        s = "maybe"
    return (e, "maybe" if family(e["id"]) == "overtime" and 5 <= h.get("n", 0) <= 8 else s)   # eight hours is the normal day


def issues(ix, q):
    r = restore(q); native = r[1] if r else None; P = parts(q); S = spans(len(P))
    texts = [q] + [" ".join(P[i:j]) for i, j in S[1:]]; own = [native] + [(restore(t, r[0]) or (None, t))[1] if r else None for t in texts[1:]]
    other, missed, tell = [], [], []
    try:
        V = unit(embed([*texts, *(n for n in own if n)], query=True, purpose="case message", retries=2, timeout=15)[:, :DIM])
        extra = iter(V[len(texts):]); V = [unit(v + next(extra)) if n else v for v, n in zip(V, own)]; mode = "param2"
    except ParamUnavailable: mode = "words"
    if mode == "words":   # keyword matching, piece by piece, never confident
        L, found = [], set()
        for k, (sp, t) in enumerate(zip(S, texts)):
            if sp[1] - sp[0] > 1 and len(P) > 1: continue
            a = ix.answer(own[k] or t, None)
            if a["ids"] and family(a["ids"][0]) not in found: found.add(family(a["ids"][0])); L.append(dict(id=a["ids"][0], state="maybe", score=a.get("top", 0), said=t if k else None, near=a["ids"][1:3]))
    else:
        E = weigh(ix, S, [n or t for t, n in zip(texts, own)], V); picked = join_hours(choose(E, len(P), **C), E); used = set()
        picked = [(e, s) for e, s in picked if not (only_pay(" ".join(P[slice(*e["span"])])) and family(e["id"]) == "late_pay" and len(P) > 1)]
        picked = [x for x in (doubt(e, s, " ".join(P[slice(*e["span"])])) for e, s in picked) if x]
        for e, _ in picked: used |= set(range(*e["span"]))
        firm = set().union(*(range(*e["span"]) for e, s in picked if s == "sure")); have = {e["id"] for e, _ in picked}; hint, shown = [], set()
        for (i, j), t, n in zip(S, texts, own):   # what the numbers say, if no problem was found there: suggested, never ticked
            if j - i > 1 and len(P) > 1 or (len(P) > 1 and i in firm): continue
            f = facts(t, n); w = set(f"{t} {n or ''}".lower().split())
            for rid, yes in (("deductions", "cut" in f), ("min_wage", f.get("pay", {}).get("per") == "day" and w & ONLY)):
                if yes and rid not in have: have.add(rid); shown.add(i); hint.append(dict(id=rid, state="maybe", score=0.0, said=t if len(P) > 1 else None, near=["deductions" if rid == "min_wage" else "late_pay"]))
        # everyday facts that point to a right nobody asked about (discover.py): shown as questions, never ticked
        D = [(sp if sp != (0, len(P)) or len(P) == 1 else None, t, n, v, float(np.sort(BACKGROUND @ v)[-2:].mean()), (SAME.get(e["id"], e["id"]), e["near"])) for sp, t, n, v, e in zip(S, texts, own, V, E)]
        tell = discover([((0, 1), *x[1:]) if len(P) == 1 else x for x in D if x[0]], datetime.date.today().year)
        hurt = {i for x in tell if x["id"] == "injury" for i in range(*x["span"])}   # hurt at work, not on the way there: ask
        picked = [(e, "maybe" if e["id"] == "commute" and hurt & set(range(*e["span"])) else s) for e, s in picked]
        used |= {i for x in tell for i in range(*x["span"])} | {x[0][0] for x in D if x[0] and x[0][1] - x[0][0] == 1 and score(x[3])["fine"] > x[4] + .05}
        for e, t in zip(E, texts):
            if e["topic"] in ("injury", "harass") and e["topic"] not in other: other.append(e["topic"])
            # a piece that is neither a problem we found nor plain background is shown, not dropped
            if e["span"][1] - e["span"][0] == 1 < len(P) and e["span"][0] not in used and not e["topic"] and e["back"] >= -.04 and not e["span"][0] in shown and not (len(t.split()) < 6 and facts(t)): missed.append(t)
        L = [dict(id=e["id"], state=s, score=round(e["score"], 3), said=None if e["span"] == (0, len(P)) else " ".join(P[slice(*e["span"])]), near=[x for x in e["ids"][1:3]]) for e, s in picked] + hint
    L = sorted(L, key=lambda x: (x["state"] != "sure", -x["score"]))[:MAX]
    had = {SAME.get(x["id"], x["id"]) for x in L}; tell = [{k: v for k, v in x.items() if k not in ("s", "span")} for x in tell if x["id"] not in had][:3]
    return dict(mode=mode, issues=L, tell=tell, other=other, missed=missed, facts=facts(q, native), read_as=native, parts=len(P))


if __name__ == "__main__":
    from .search import Index
    ix = Index(); out = {q: issues(ix, q) for q in EXAMPLES}; assert all(r["mode"] == "param2" for r in out.values())
    FILE.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf8", newline="\n")
