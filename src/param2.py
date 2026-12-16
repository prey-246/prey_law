"""The ONLY file in this product that talks to an AI model.

Model: BharatGen param2-embedding. Every network call is appended to
.cache/model_calls.jsonl (time, purpose, number of texts; never the key or the text).
"""
import hashlib, json, os, time
from pathlib import Path

import httpx
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
URL = os.environ.get("PARAM_API_URL", "https://api-3cf4b59f.bharatgen.com/v1/embeddings")
MODEL = "param2-embedding"
QUERY_INSTRUCTION = "Retrieve text based on user query."
CACHE = ROOT / ".cache"


# Public site only: stop after this many texts a day, and pause after a failure.
# Counts live in memory, so each server instance has its own.
DAILY = int(os.environ.get("PARAM_DAILY_TEXTS", "0"))
_use = dict(day="", texts=0, down_until=0.0)


class ParamUnavailable(RuntimeError):
    """The Param 2 API could not be used; callers must fall back openly."""


def _key():
    if os.environ.get("PARAM_API_KEY"):
        return os.environ["PARAM_API_KEY"].strip()
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8-sig").splitlines():
            if line.startswith("PARAM_API_KEY="):
                return line.split("=", 1)[1].strip().strip("\"'")
    raise ParamUnavailable("PARAM_API_KEY is not set")


def post(texts, instruction=None, purpose="", retries=4, timeout=60, **extra):
    """One raw API call. Returns the httpx response (status 200) or raises."""
    if DAILY:
        day = time.strftime("%Y-%m-%d")
        if _use["day"] != day: _use.update(day=day, texts=0)
        if time.time() < _use["down_until"]: raise ParamUnavailable("paused after a failure")
        if _use["texts"] + len(texts) > DAILY: raise ParamUnavailable("daily limit reached")
        _use["texts"] += len(texts)
    body = {"model": MODEL, "input": texts, **extra}
    if instruction:
        body["instruction"] = instruction
    last = ""
    for attempt in range(retries):
        t0 = time.time()
        try:
            r = httpx.post(URL, json=body, timeout=timeout,
                           headers={"Authorization": f"Bearer {_key()}"})
            status = r.status_code
        except httpx.HTTPError as e:
            r, status, last = None, type(e).__name__, type(e).__name__
        _log(purpose, len(texts), status, time.time() - t0, bool(instruction))
        if status == 200:
            return r
        if r is not None:
            last = f"HTTP {status}: {r.text[:300]}"
            if status not in (429, 500, 502, 503, 504):
                break
        if attempt < retries - 1:
            time.sleep(2 ** attempt)
    if DAILY: _use["down_until"] = time.time() + 60
    raise ParamUnavailable(last)


def _log(purpose, n, status, secs, instructed):
    try:
        CACHE.mkdir(exist_ok=True)
        with open(CACHE / "model_calls.jsonl", "a", encoding="utf8") as f:
            f.write(json.dumps({"t": round(time.time()), "model": MODEL, "purpose": purpose, "texts": n,
                                "status": status, "secs": round(secs, 2), "instruction": instructed}) + "\n")
    except OSError:
        pass  # read-only host


def embed(texts, query=False, purpose="", batch=32, **kw):
    """Unit vectors for texts. Cached on disk by content, so repeats cost nothing."""
    ins = QUERY_INSTRUCTION if query else None
    paths = [CACHE / "vec" / (hashlib.sha256(f"{MODEL}|{ins}|{t}".encode()).hexdigest() + ".npy") for t in texts]
    out = [np.load(p) if p.exists() else None for p in paths]
    todo = list({texts[i]: i for i, v in enumerate(out) if v is None}.values())
    got = {}
    for s in range(0, len(todo), batch):
        ids = todo[s:s + batch]
        data = post([texts[i] for i in ids], ins, purpose, **kw).json()["data"]
        for d in data:
            v = np.asarray(d["embedding"], dtype=np.float32)
            v /= np.linalg.norm(v)
            i = ids[d["index"]]
            got[texts[i]] = v
            try:
                paths[i].parent.mkdir(parents=True, exist_ok=True)
                np.save(paths[i], v)
            except OSError:
                pass
    return np.stack([got[t] if v is None else v for t, v in zip(texts, out)])
