"""Does Parchi point out rights the worker did not ask about?
python -m src.evaluate_hidden dev | NAME    "dev" only prints; any other name scores the locked test and appends to evaluation/hidden_runs.jsonl."""
import collections, hashlib, json, sys

from . import search
from .case import issues
from .discover import SAME
from .param2 import ROOT

SHA = "7f57b5e5dede85db176f4f364850c69551a84d748102208d3ae2e248c3a96d90"
same = lambda i: SAME.get(i, i)


def main(name):
    raw = (ROOT / f"evaluation/hidden_{'dev' if name == 'dev' else 'locked'}.jsonl").read_bytes().replace(b"\r\n", b"\n")
    assert name == "dev" or hashlib.sha256(raw).hexdigest() == SHA, "the locked file changed"
    ix, c, notes = search.Index(), collections.Counter(), []
    for r in map(json.loads, raw.decode("utf8").splitlines()):
        a = issues(ix, r["q"]); assert a["mode"] == "param2"; H, A = set(r["hidden"]), set(r["asked"]); I = {same(i["id"]): i["state"] for i in a["issues"]}; T = {x["id"] for x in a["tell"]}; shown = set(I) | T
        c["messages"] += 1; c["hidden"] += len(H); c["before"] += len(H & set(I)); c["now"] += len(H & shown); c["told"] += len(T); c["told_wrong"] += len(T - H - A); c["issue_wrong"] += len(set(I) - H - A)
        c["sure_wrong"] += sum(s == "sure" for i, s in I.items() if i not in H | A); c["asked"] += len(A); c["asked_found"] += len(A & set(I))
        if not H: c["nothing_hidden"] += 1; c["nothing_told"] += not T
        if H - shown or T - H - A or set(I) - H - A: notes.append(dict(lang=r["lang"], q=r["q"], hidden=r["hidden"], asked=r["asked"], issues=I, told=sorted(T)))
    if name != "dev":
        with open(ROOT / "evaluation/hidden_runs.jsonl", "a", encoding="utf8", newline="\n") as f: f.write(json.dumps(dict(run=name, **c, misses=notes), ensure_ascii=False) + "\n")
    print(name, dict(c)); [print(n) for n in notes]


if __name__ == "__main__": main(sys.argv[1])
