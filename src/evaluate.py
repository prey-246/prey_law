"""python -m src.evaluate --tune   set thresholds on dev.jsonl and the already seen first test set
   python -m src.evaluate          score test.jsonl, write evaluation/results.md"""
import itertools, json, sys
import numpy as np
from .param2 import ROOT, embed
from . import search

load = lambda n: [json.loads(l) for l in open(ROOT / f"evaluation/{n}.jsonl", encoding="utf8") if l.strip()]


def run(rows, ix):
    V = embed([r["q"] for r in rows], query=True, purpose="evaluation")
    return [{m: ix.rank(r["q"], v, m) for m in ("keyword", "param2", "both")} for r, v in zip(rows, V)], V


def boot(x, n=4000):
    x = np.array(x, float); g = np.random.default_rng(0)
    return np.percentile(x[g.integers(0, len(x), (n, len(x)))].mean(1), [2.5, 97.5])


def states(rows, V, ix): return [ix.answer(r["q"], v) for r, v in zip(rows, V)]


def tune():
    """Uses dev.jsonl and the first test set (already seen, so it is now tuning data)."""
    ix, rows = search.Index(), load("dev") + load("test"); _, V = run(rows, ix); best = None
    A = states(rows, V, ix)   # search once; only the thresholds change below
    search_ids = [R["both"][0][:3] for R in run(rows, ix)[0]]
    near_, top_, gap_ = (np.array([a[k] for a in A]) for k in ("near", "top", "gap"))
    pos = np.array([bool(r["gold"]) for r in rows])
    first = np.array([i[0] in r["gold"] for i, r in zip(search_ids, rows)])
    top3 = np.array([bool(set(i) & set(r["gold"])) for i, r in zip(search_ids, rows)])
    for near, maybe, sure, gap in itertools.product(np.arange(.52, .72, .01), np.arange(.1, .5, .04), np.arange(.2, .7, .04), (0, .02, .04, .06, .1)):
        if sure < maybe: continue
        none = (near_ < near) | (top_ < maybe); is_sure = ~none & (top_ >= sure) & (gap_ >= gap); is_maybe = ~none & ~is_sure
        # a confident wrong right is the worst outcome
        u = float(np.where(pos, np.where(is_sure, np.where(first, 1, -3), np.where(is_maybe & top3, .6, -.5)), np.where(is_sure, -3, np.where(is_maybe, -.5, 1))).sum())
        if best is None or u > best[0]: best = (u, dict(near=round(float(near), 3), maybe=round(float(maybe), 3), sure=round(float(sure), 3), gap=gap))
    (ROOT / "data/thresholds.json").write_text(json.dumps(best[1])); print("thresholds:", best)


def main():
    ix, rows = search.Index(), load("test"); R, V = run(rows, ix); pos = [i for i, r in enumerate(rows) if r["gold"]]; neg = [i for i, r in enumerate(rows) if not r["gold"]]
    o = [f"Test questions: {len(pos)} answerable, {len(neg)} that should be refused. 95% intervals: bootstrap.\n", "| System | Right answer first | Right answer in top 3 |", "|---|---|---|"]
    for m, name in (("keyword", "Keyword search only (BM25)"), ("param2", "Param 2 only"), ("both", "Param 2 + BM25 (product)")):
        c = []
        for k in (1, 3):
            x = [rows[i]["gold"][0] in R[i][m][0][:k] if R[i][m][1][0] > 0 else False for i in pos]; lo, hi = boot(x); c.append(f"{np.mean(x):.0%} ({lo:.0%} to {hi:.0%})")
        o.append(f"| {name} | {c[0]} | {c[1]} |")
    o += ["\n| Language | Questions | First | Top 3 |", "|---|---|---|---|"]
    for l in dict.fromkeys(rows[i]["lang"] for i in pos):
        I = [i for i in pos if rows[i]["lang"] == l]; o.append(f"| {l} | {len(I)} | {sum(rows[i]['gold'][0] == R[i]['both'][0][0] for i in I)} | {sum(rows[i]['gold'][0] in R[i]['both'][0][:3] for i in I)} |")
    S = states(rows, V, ix); sure = [i for i in range(len(rows)) if S[i]["state"] == "sure"]
    o += ["\n| What the product showed | Answerable | Should be refused |", "|---|---|---|"] + [f"| {n} | {sum(S[i]['state'] == s for i in pos)} | {sum(S[i]['state'] == s for i in neg)} |" for s, n in (("sure", "One confident slip"), ("maybe", "Not sure, pick from three"), ("none", "Not covered, call 15100"))]
    ok = sum(bool(rows[i]["gold"]) and S[i]["ids"][0] in rows[i]["gold"] for i in sure); o.append(f"\nConfident slips that were correct: {ok} of {len(sure)}.\n\n### Every failure\n")
    for i, r in enumerate(rows):
        a = S[i]; bad = (r["gold"] and not set(a["ids"]) & set(r["gold"])) or (a["state"] == "sure" and a["ids"][:1] != r["gold"]) or (not r["gold"] and a["state"] != "none")
        if bad: o.append(f"- `{r['lang']}` {r['q']} (expected {r['gold'] or 'refusal'}; showed {a['state']} {a['ids']}, {a['top']})")
    t = "\n".join(o); (ROOT / "evaluation/results.md").write_text("# Results\n\n" + t + "\n", encoding="utf8"); print(t)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8"); tune() if "--tune" in sys.argv else main()
