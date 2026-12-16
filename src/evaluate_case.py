"""Does Parchi find every problem in a message? python -m src.evaluate_case dev|test [--show]"""
import json, sys, time
from . import search
from .case import issues
from .claim import unit, vectors
from .param2 import ROOT
D = ROOT / "evaluation"


def main(name, show=False):
    R = [json.loads(l) for l in (D / f"case_{name}.jsonl").read_text(encoding="utf8").splitlines()]; ix = search.Index(); rows = []
    one = [ix.answer(search.read_question(r["q"]) or r["q"], v) for r, v in zip(R, vectors([r["q"] for r in R], "case test"))]
    case = [issues(ix, r["q"]) for r in R]
    for label, G in (("One question, one slip (before)", [([a["ids"][0]] if a["state"] == "sure" else [], a["ids"][:1]) for a in one]),
                     ("One question, all three choices (before)", [([a["ids"][0]] if a["state"] == "sure" else [], a["ids"]) for a in one]),
                     ("Prepare my case", [([i["id"] for i in c["issues"] if i["state"] == "sure"], [i["id"] for i in c["issues"]]) for c in case])):
        two = [(g, set(r["gold"])) for (_, g), r in zip(G, R) if len(r["gold"]) > 1]; alls = [(g, set(r["gold"])) for (_, g), r in zip(G, R)]
        S = [(x, r["gold"]) for (s, _), r in zip(G, R) for x in s]
        rows.append((label, sum(g <= set(x) for x, g in two), len(two), sum(len(g & set(x)) for x, g in alls), sum(len(g) for _, g in alls), sum(len(set(x) - g) for x, g in alls), sum(x not in g for x, g in S), len(S)))
    if name == "test":
        with open(D / "case_runs.jsonl", "a", encoding="utf8", newline="\n") as f: f.write(json.dumps(dict(time=time.strftime("%Y-%m-%d %H:%M"), rows=rows)) + "\n")
        n = len((D / "case_runs.jsonl").read_text(encoding="utf8").splitlines())
    o = ["# Messages with more than one problem", "", (f"Run {n}. " + ("Unseen messages." if n == 1 else "**Not unseen: quote run 1 in case_runs.jsonl.**") if name == "test" else "Development messages.") + f" {len(R)} messages written by AI, not by workers, before this feature was built. {rows[0][2]} hold two problems.", "",
         "| | Both problems found | Problems found | Extra ones suggested | Confident and wrong |", "|---|---|---|---|---|"] + [f"| {a} | {b} of {c} | {d} of {e} | {f} | {g} of {h} |" for a, b, c, d, e, f, g, h in rows]
    print("\n".join(o))
    if name == "test": (D / "case.md").write_text("\n".join(o) + "\n", encoding="utf8", newline="\n")
    if show:
        for r, c, a in zip(R, case, one):
            g = {i["id"] for i in c["issues"]}; print("OK " if set(r["gold"]) == g else "ALL" if set(r["gold"]) <= g else "BAD", r["lang"], r["gold"], "|", [(i["id"], i["state"], i["said"]) for i in c["issues"]], c["other"], {k: v.get("said") for k, v in c["facts"].items()}, "| before:", a["ids"], "|", r["q"])


if __name__ == "__main__": main(sys.argv[1], "--show" in sys.argv)
