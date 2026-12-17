"""The second multi-problem test: 51 AI-written messages, committed (9be6af4) before the code was changed.
python -m src.evaluate_case_locked NAME appends one run to evaluation/case_locked_runs.jsonl."""
import collections, hashlib, json, sys

from . import search
from .case import issues
from .param2 import ROOT

SHA = "f72338d820f79439e2393e59efc6e59e1953ad0c168d6a9f20d2a56f5749bcdc"


def main(name):
    raw = (ROOT / "evaluation/case_locked.jsonl").read_bytes().replace(b"\r\n", b"\n"); assert hashlib.sha256(raw).hexdigest() == SHA, "the locked file changed"
    ix, c, notes = search.Index(), collections.Counter(), []
    for r in map(json.loads, raw.decode("utf8").splitlines()):
        a = issues(ix, r["q"]); assert a["mode"] == "param2"; got = {i["id"]: i["state"] for i in a["issues"]}; G = set(r["gold"]); hit = G & set(got); more = set(got) - G
        c["messages"] += 1; c["exact"] += set(got) == G; c["found"] += len(hit); c["problems"] += len(G); c["extra"] += len(more); c["sure"] += sum(s == "sure" for s in got.values()); c["sure_wrong"] += sum(got[i] == "sure" for i in more)
        if len(G) > 1: c["several"] += 1; c["all_found"] += G <= set(got)
        if more or hit != G: notes.append(dict(lang=r["lang"], q=r["q"], gold=r["gold"], got=got, unmatched=a["missed"]))
    with open(ROOT / "evaluation/case_locked_runs.jsonl", "a", encoding="utf8", newline="\n") as f: f.write(json.dumps(dict(run=name, **c, misses=notes), ensure_ascii=False) + "\n")
    print(name, dict(c)); [print(n) for n in notes]


if __name__ == "__main__": main(sys.argv[1])
