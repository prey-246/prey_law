"""Parchi web server. The API key stays here and never reaches the browser."""
import json, time
from collections import deque
from pathlib import Path

import numpy as np
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field

from .case import EXAMPLES, SAVED, issues
from .claim import Sorter
from .law import FILE as LAW, refs
from .param2 import ROOT, ParamUnavailable
from .search import Index, explain, query_vector, read_question

app = FastAPI(title="Parchi", docs_url=None, redoc_url=None, openapi_url=None)
ix = Index()
sorter = Sorter()
PER_MINUTE, MAX_BODY, recent = 20, 80_000, {}   # per visitor; in memory only, never stored
HEADERS = {
    "Content-Security-Policy": "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
    "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer", "Permissions-Policy": "microphone=(), camera=(), geolocation=()"}


@app.middleware("http")
async def guard(req: Request, go):
    if req.method == "POST":
        if not req.headers.get("content-length", "").isdigit() or int(req.headers["content-length"]) > MAX_BODY:
            return JSONResponse({"error": "too large"}, 413)
        who, now = req.headers.get("x-real-ip") or (req.client.host if req.client else ""), time.time()
        if len(recent) > 5000: recent.clear()
        seen = recent.setdefault(who, deque())
        while seen and now - seen[0] > 60: seen.popleft()
        if len(seen) >= PER_MINUTE: return JSONResponse({"error": "busy"}, 429)
        seen.append(now)
    r = await go(req)
    r.headers.update(HEADERS)
    return r


SLIPS = json.loads((ROOT / "data/slips.json").read_text(encoding="utf8"))
SLIPS["law"] = json.loads(LAW.read_text(encoding="utf8"))
SLIPS["rates"] = json.loads((ROOT / "data/rates.json").read_text(encoding="utf8"))
for s in SLIPS["slips"]: s["law"] = ["|".join(r) for r in refs(s["check"]["section"])]
EX = json.loads((ROOT / "data/examples.json").read_text(encoding="utf8")) if (ROOT / "data/examples.json").exists() else []
EXV = np.load(ROOT / "data/examples.npy").astype(np.float32) if EX else None


class Ask(BaseModel):
    q: str = Field(min_length=2, max_length=600)


class Why(Ask):
    id: str = Field(max_length=40)


@app.post("/api/why")
def why(a: Why):
    if a.id not in ix.ids: raise HTTPException(404)
    try: return explain(ix, a.q.strip(), a.id)
    except ParamUnavailable: raise HTTPException(503)


@app.get("/style.css")
def css(): return FileResponse(Path(__file__).parent / "static/style.css")


@app.get("/qrcode.js")
def qr(): return FileResponse(Path(__file__).parent / "static/vendor/qrcode.js")


@app.get("/money.js")
def money(): return FileResponse(Path(__file__).parent / "static/money.js")


@app.get("/ask.js")
def ask_js(): return FileResponse(Path(__file__).parent / "static/ask.js")


@app.get("/law.js")
def law_js(): return FileResponse(Path(__file__).parent / "static/law.js")


@app.get("/names.js")
def names(): return FileResponse(Path(__file__).parent / "static/names.js")


@app.get("/case")
def case_page(): return FileResponse(Path(__file__).parent / "static/case.html")


class Message(BaseModel):
    q: str = Field(min_length=2, max_length=1200)


@app.post("/api/case")
def case(m: Message): 
    q = m.q.strip()
    return SAVED.get(q) or issues(ix, q)


@app.get("/")
def home(): return FileResponse(Path(__file__).parent / "static/index.html")


class Claim(BaseModel):
    statements: list[str] = Field(min_length=1, max_length=40)   # no names or phone numbers are sent


@app.get("/collect")
def collect_page(): return FileResponse(Path(__file__).parent / "static/collect.html")


@app.get("/claim")
def claim_page(): return FileResponse(Path(__file__).parent / "static/claim.html")


@app.get("/api/claim/demo")
def claim_demo(): return {k: sorter.demo[k] for k in ("site", "workers")}


@app.post("/api/claim")
def claim(c: Claim): return sorter.sort([s[:1500] for s in c.statements])


@app.get("/api/slips")
def slips(): return {**SLIPS, "examples": EX, "case_examples": EXAMPLES}


@app.post("/api/ask")
def ask(a: Ask):
    q = a.q.strip()
    if q in EX:
        return {**ix.answer(q, EXV[EX.index(q)]), "mode": "saved"}
    native = read_question(q)
    try:
        return {**ix.answer(native or q, query_vector(q, native)), "read_as": native}
    except ParamUnavailable:
        return {**ix.answer(native or q), "read_as": native}   # word match only; the page says so
