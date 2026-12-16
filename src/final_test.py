"""Final test on questions written by AI, separately from building Parchi.

  python -m src.final_test label    open http://localhost:8019 and mark the right answers (guesses are never shown)
  python -m src.final_test score    score once; every run is logged in evaluation/final_runs.jsonl

Thresholds are fixed before this test, so every question counts as unseen test data.
"""
import hashlib, json, math, os, re, sys, time
from pathlib import Path

import numpy as np

from . import search
from .claim import TEXTS as CLAIM_TEXTS
from .evaluate import load
from .param2 import ROOT, embed
from .rights import EXTRA, R

DIR = Path(os.environ.get("FINAL_DIR", ROOT / "evaluation"))
RAW, LAB, RUNS, OUT = (DIR / n for n in ("final_questions.txt", "final.jsonl", "final_runs.jsonl", "final_results.md"))
norm = lambda s: re.sub(r"\W+", " ", s.lower()).strip()
PRIVATE = re.compile(r"(?:\d[ -]?){10,}|\S+@\S+")   # phone, Aadhaar or email


def questions():
    """Usable questions, plus a count of what was left out and why."""
    ix = json.loads((ROOT / "data/index.json").read_text(encoding="utf8"))["texts"]
    seen = {norm(t) for t in [*ix, *CLAIM_TEXTS, *(r["q"] for r in load("dev") + load("test"))]}
    out, left = [], dict(private=0, already_seen=0, repeated=0)
    for q in (l.strip() for l in RAW.read_text(encoding="utf-8-sig").splitlines()):
        n = norm(q)
        if not n: continue
        if PRIVATE.search(q): left["private"] += 1
        elif n in seen: left["already_seen"] += 1
        elif any(norm(x) == n for x in out): left["repeated"] += 1
        else: out.append(q)
    return out, left


def labels():
    if not LAB.exists(): return {}
    return {r["q"]: r["gold"] for r in map(json.loads, LAB.read_text(encoding="utf8").splitlines())}   # last one wins


def upper(k, n, conf=.95):
    """Exact one-sided upper limit on an error rate after k errors in n tries (Clopper-Pearson)."""
    if not n or k >= n: return 1.0
    lo, hi = k / n, 1.0
    for _ in range(60):
        p = (lo + hi) / 2
        if sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1)) > 1 - conf: lo = p
        else: hi = p
    return hi


def score():
    qs, left = questions(); L = labels(); todo = [q for q in qs if q not in L]
    if todo: sys.exit(f"{len(todo)} questions still need a label. Run: python -m src.final_test label")
    rows = [(q, L[q]) for q in qs if L[q] is not None]; unclear = len(qs) - len(rows)   # null = the question is unclear
    if not rows: sys.exit("No labelled questions.")
    ix = search.Index(); V = embed([q for q, _ in rows], query=True, purpose="final test")
    A = [ix.answer(q, v) for (q, _), v in zip(rows, V)]; G = [set(g) for _, g in rows]; n = len(rows)
    sure = [i for i in range(n) if A[i]["state"] == "sure"]; bad = [i for i in sure if A[i]["ids"][0] not in G[i]]
    pos = [i for i in range(n) if G[i]]; neg = [i for i in range(n) if not G[i]]; m = max(len(pos), 1)
    def hits(mode):
        ids = [ix.rank(rows[i][0], V[i], mode)[0] for i in pos]
        return [sum(bool(set(x[:k]) & G[i]) for x, i in zip(ids, pos)) for k in (1, 3)]
    run = dict(time=time.strftime("%Y-%m-%d %H:%M"), thresholds=dict(search.CFG), questions=n, confident=len(sure), wrong=len(bad),
               data=hashlib.sha256(json.dumps([(q, sorted(g)) for (q, _), g in zip(rows, G)]).encode()).hexdigest()[:12],
               index=hashlib.sha256((ROOT / "data/index.npy").read_bytes()).hexdigest()[:12])
    with open(RUNS, "a", encoding="utf8") as f: f.write(json.dumps(run) + "\n")
    runs = len(RUNS.read_text(encoding="utf8").splitlines()); u = upper(len(bad), len(sure))
    o = ["# Final test", "", "The questions were written by AI, not by workers. The right answers were marked with an AI coding tool before any Parchi output was seen. No speaker of each language has checked them.", "", f"Run {runs} of this test, {run['time']}. " + ("The questions were unseen." if runs == 1 else "**Not the first run, so the questions are no longer unseen. Quote run 1 from final_runs.jsonl.**"), "",
         f"**When Parchi was confident, it was wrong {len(bad)} of {len(sure)} times. With 95% confidence, its true error rate on questions like these is at most {math.ceil(u * 100)}%.**" if sure else "**Parchi was never confident.**", "",
         "This holds only for AI-written questions like these. Real workers may ask differently, and questions from one source are less independent, so the real error rate may be higher.", "",
         f"| System | Right first (of {len(pos)}) | In top 3 |", "|---|---|---|"]
    o += [f"| {name} | {a} ({a / m:.0%}) | {b} ({b / m:.0%}) |" for name, (a, b) in (("Keyword search only", hits("keyword")), ("Param 2 only", hits("dense")), ("Product", hits("both")))]
    cnt = lambda I, s: sum(A[i]["state"] == s for i in I)
    o += ["", "| What Parchi showed | Has a right answer | Should be refused |", "|---|---|---|"] + [f"| {t} | {cnt(pos, s)} | {cnt(neg, s)} |" for t, s in (("One confident slip", "sure"), ("Pick from three", "maybe"), ("Not covered", "none"))]
    o += ["", f"Left out before scoring: {left['private']} with a phone number, ID or email, {left['already_seen']} already used in building, {left['repeated']} repeated, {unclear} marked unclear.", "", "## Confident mistakes", ""]
    o += [f"- {rows[i][0]} (expected {sorted(G[i]) or 'refusal'}, showed {A[i]['ids'][0]})" for i in bad] or ["None."]
    OUT.write_text("\n".join(o) + "\n", encoding="utf8"); print("\n".join(o))


PAGE = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Mark the right answer</title><style>body{font:17px/1.5 "Noto Sans",sans-serif;max-width:760px;margin:auto;padding:18px;color:#1c2430;background:#eef1f5}#q{font-size:26px;font-weight:600;margin:16px 0}button{font:inherit;min-height:46px;padding:8px 12px;border:1px solid #9aa5b4;border-radius:8px;background:#fff;cursor:pointer}button[aria-pressed=true]{background:#0b5d4e;color:#fff}#r,.b{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}:focus-visible{outline:3px solid #3b7ddd}</style>
<p id=n></p><div id=q dir=auto></div><p>Which work rights answer this? Pick one, or more if several truly fit.</p><div id=r></div><div class=b><button id=s>Save picks</button><button id=x>None of these</button><button id=u>Unclear, skip</button><button id=k>Back</button></div><script>
let D,i,P;const $=x=>document.getElementById(x);function show(){if(i>=D.q.length){document.body.textContent="All questions are marked. You can close this page.";return}$("n").textContent=`Question ${i+1} of ${D.q.length}`;$("q").textContent=D.q[i];P=new Set(D.l[D.q[i]]||[]);$("r").replaceChildren(...D.r.map(([k,t])=>{const b=document.createElement("button");b.textContent=t;b.ariaPressed=P.has(k);b.onclick=()=>{P.has(k)?P.delete(k):P.add(k);b.ariaPressed=P.has(k)};return b}))}
async function save(g){const r=await fetch("/save",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({q:D.q[i],gold:g})});if(!r.ok){alert("Not saved. Try again.");return}D.l[D.q[i]]=g;i++;show()}
$("s").onclick=()=>P.size?save([...P]):alert("Pick at least one, or choose None of these.");$("x").onclick=()=>save([]);$("u").onclick=()=>save(null);$("k").onclick=()=>{i=Math.max(0,i-1);show()};fetch("/data").then(r=>r.json()).then(d=>{D=d;i=D.q.findIndex(q=>!(q in D.l));if(i<0)i=D.q.length;show()})</script>"""


def label():
    import uvicorn
    from fastapi import FastAPI, HTTPException
    from fastapi.responses import HTMLResponse
    from pydantic import BaseModel
    html = (ROOT / "src/static/index.html").read_text(encoding="utf8"); ids = [r[0] for r in R + EXTRA]
    names = [(i, re.search(r'[{,]' + i + r':\["([^"]+)"', html).group(1)) for i in ids]   # same names as the app
    app = FastAPI(docs_url=None, redoc_url=None)

    class Mark(BaseModel):
        q: str
        gold: list[str] | None

    @app.get("/", response_class=HTMLResponse)
    def page(): return PAGE

    @app.get("/data")
    def data(): return dict(q=questions()[0], l=labels(), r=names)

    @app.post("/save")
    def save(m: Mark):
        if m.q not in questions()[0] or not set(m.gold or []) <= set(ids): raise HTTPException(400)
        with open(LAB, "a", encoding="utf8") as f: f.write(json.dumps(dict(q=m.q, gold=m.gold), ensure_ascii=False) + "\n")
        return True
    uvicorn.run(app, host="127.0.0.1", port=8019)


if __name__ == "__main__":
    if sys.argv[1:] not in (["label"], ["score"]): sys.exit(__doc__)
    if not RAW.exists(): sys.exit(f"Put one question per line in {RAW} first.")
    sys.stdout.reconfigure(encoding="utf8"); dict(label=label, score=score)[sys.argv[1]]()
