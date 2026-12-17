"""Rights the worker did not ask about. Everyday facts in a message ("I come in on all seven days")
point to a right. Number facts use fixed rules, the rest is compared with short phrases by Param 2.
Every result is a question for the worker, never a finding.

python -m src.discover    embed the phrases"""
import json, re

import numpy as np

from .events import EVENTS
from .facts import MORNING, NIGHT, NUM, facts, number, starts, words
from .param2 import ROOT, embed

FILE = ROOT / "data/events.npy"
NAMES = [k for k, v in EVENTS.items() for _ in v]
V = np.load(FILE).astype(np.float32) if FILE.exists() else None
ROW = {k: np.array([i for i, n in enumerate(NAMES) if n == k]) for k in EVENTS}
C = dict(lead=.03, pair=.02, floor=.63, tenure=-.1, near=.02)   # set on evaluation/hidden_dev.jsonl and case_dev.jsonl, never on hidden_locked.jsonl
LOW = min(x for v in json.loads((ROOT / "data/rates.json").read_text(encoding="utf8"))["rates"].values() for x in np.concatenate([np.atleast_1d(y) for y in (v.values() if isinstance(v, dict) else v)]).tolist())
SAME = {"hours": "overtime", "old_dues": "late_pay", "esi_small": "pf_esi"}
NOT_GIG = {"overtime", "rest", "gratuity", "letter", "payslip", "pf_esi", "min_wage"}   # rules for employees
AGE = re.compile(r"\b(?:old|age|aged|umar|umr|umra)\b|उम्र|उमर|की बेटी|का बेटा|वय|বয়স|ઉંમર|வயது|వయస్సు|వయసు|ವಯಸ್ಸು|വയസ്")
SEVEN = re.compile(r"\b(?:all|every one of the) (?:7|seven) days\b|\b(?:7|seven) days (?:a|per|every|in a|of the) week\b|\b24 ?[x*/] ?7\b|\bsaa?ton? (?:ke saa?ton? )?din\b|सातों दिन|सातही दिवस|সাত দিনই|সপ্তাহে (?:সাত|৭) ?দিন|સાતે(?:ય)? દિવસ|வாரத்தில் ஏழு நாட்களும்|ఏడు రోజులూ|వారానికి ఏడు రోజులు|ವಾರದ ಏಳು ದಿನ|ആഴ്ചയിൽ ഏഴ് ദിവസവും|ساتوں دن", re.I)
PEOPLE = "people persons workers employees labourers staff log logo mazdoor kamgar लोग लोक मजदूर मज़दूर कर्मचारी कामगार जण জন শ্রমিক માણસો લોકો કામદારો பேர் కార్మికు మంది ಜನ ಕಾರ್ಮಿಕ പേർ തൊഴിലാളി لوگ مزدور".split()
TENS = {"twelve": 12, "fifteen": 15, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90, "chalis": 40, "chaalis": 40, "pachas": 50, "चालीस": 40, "पचास": 50, "साठ": 60, "सत्तर": 70, "अस्सी": 80, "चाळीस": 40, "पन्नास": 50, "চল্লিশ": 40, "ষাট": 60, "ચાલીસ": 40, "સાઠ": 60, "நாற்பது": 40, "அறுபது": 60, "నలభై": 40, "అరవై": 60, "ನಲವತ್ತು": 40, "ಅರವತ್ತು": 60}


def clock(text):
    """Hours from the last morning time to the next evening time: "at 8 in the morning ... until 9 PM" is 13."""
    W = [w for w in words(text) if w != "|"]; am = None
    for i, w in enumerate(W):
        n = int(w) if w.isdigit() else NUM.get(w)
        if not n or n not in range(1, 13): continue
        near = W[max(0, i - 1):i + 5]; a = next((k for k, x in enumerate(near) if starts(x, MORNING)), 9); p = next((k for k, x in enumerate(near) if starts(x, NIGHT)), 9)
        half = "am" if a < p else "pm" if p < a else "am" if am and i and W[i - 1] == "at" else None
        if half == "am": am = n % 12
        elif half == "pm" and am is not None: return n % 12 + 12 - am if n != 12 else 24 - am
    return None


def years(text, f, now):
    """Years in the same job, or None. "since 2014" counts; a person's age does not."""
    m = re.search(r"\b(?:since|from|in)\s+((?:19|20)\d\d)\b|\b((?:19|20)\d\d)\s*(?:se|pasun|से|पासून|থেকে|થી|ਤੋਂ)(?=\s|$)", text.lower())
    if m: return now - int(m[1] or m[2])
    return f["duration"]["n"] if f.get("duration", {}).get("unit") == "year" and not AGE.search(text.lower()) else None


def headcount(text):
    """"about 40 people work here" is 40."""
    W = words(text)
    for i, w in enumerate(W):
        n = TENS.get(w) or (number(W, i) or (None,))[0]
        if n and 10 <= n < 100000 and any(starts(x, PEOPLE) for x in W[i + 1:i + 3]) or (n and n >= 10 and W[i + 1:i + 3] == ["of", "us"]): return int(n)
    return None


def score(v):
    """For each kind of fact, the average similarity to its two closest phrases."""
    s = V @ v; return {k: float(np.sort(s[r])[-2:].mean()) for k, r in ROW.items()}


def discover(spans, now):
    """spans: [((start, end), text as typed, own script or None, vector, similarity to plain background,
    (closest right, its similarity))], single pieces and pairs.
    Returns [{id, said, span, why}], best supported first."""
    out, ones = {}, [x for x in spans if x[0][1] - x[0][0] == 1]
    def add(sp, t, rid, why, s, **k):
        if rid not in out or s > out[rid]["s"]: out[rid] = dict(id=rid, said=t, span=sp, why=why, s=s, **k)
    for sp, t, n, v, b, (right, near) in spans:
        e = score(v); calm = max(b, e["fine"]); best = max((k for k in e if k != "fine"), key=e.get); lead = e[best] - calm; one = sp[1] - sp[0] == 1
        if lead > C["lead"] + (0 if one else C["pair"]) and e[best] > C["floor"] and (right == best or e[best] - near > C["near"]): add(sp, t, best, "fact", lead)
        if not one: continue
        f = facts(t, n); y = years(t, f, now) or (years(n, f, now) if n else None)
        if y and 5 <= y < 60 and e["gratuity"] - calm > C["tenure"]: add(sp, t, "gratuity", "years", 1 + y / 100, n=y)
        h = f.get("hours", {}).get("n")
        if h and 8 < h <= 24: add(sp, t, "overtime", "hours", 1 + h / 100, n=h)
        p = f.get("pay"); day = p and (p["n"] if p["per"] == "day" else p["n"] / 26)
        if day and day < LOW: add(sp, t, "min_wage", "pay", 1, n=round(day), low=LOW)
        if SEVEN.search(f"{t} {n or ''}"): add(sp, t, "rest", "week", 1)
        c = headcount(t) or (headcount(n) if n else None)
        if c: add(sp, t, "pf_esi", "people", 1, n=c)
    if out.get("pf_esi", {}).get("why") == "fact": del out["pf_esi"]      # needs a number of workers
    short = [y for _, t, n, *_ in ones for y in [years(t, facts(t, n), now)] if y]
    if out.get("gratuity", {}).get("why") == "fact" and short and max(short) < 5: del out["gratuity"]
    if "overtime" not in out or out["overtime"]["why"] == "fact":
        h = next((h for k in (1, 2) if (h := clock(" . ".join(x[k] or x[1] for x in ones)))), None)
        if h and h > 9:   # nine hours from start to end can include the meal break
            x = next((x for x in ones if clock(x[1]) or clock(x[2] or "")), None); add(x[0] if x else (0, len(ones)), x[1] if x else None, "overtime", "hours", 1 + h / 100, n=h)
        elif h: out.pop("overtime", None)
    if "gig" in out: out = {k: v for k, v in out.items() if k not in NOT_GIG}
    return sorted(out.values(), key=lambda x: -x["s"])


if __name__ == "__main__":
    X = embed([p for v in EVENTS.values() for p in v], purpose="build: everyday facts")[:, :512]
    np.save(FILE, (X / np.linalg.norm(X, axis=1, keepdims=True)).astype(np.float16)); print(X.shape)
