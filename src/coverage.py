"""Where does Parchi fail, and what should be fixed first? python -m src.coverage writes evaluation/coverage.md.

Every test message already seen goes through the current version. Failures are counted by right, language and mix-up.
Priority = severity x the highest failure rate the tests cannot rule out (upper end of a 95% Wilson interval).
So a thing that fails often ranks high, and so does a thing that was hardly tested. Plain counting, no AI judgement."""
import collections, json, math

from . import search
from .case import issues
from .checks import EXTRA_NOTES, NOTE_ONLY
from .claim import vectors
from .discover import SAME
from .param2 import ROOT
from .restore import restore

SEVERITY = dict(confident=3, missed=2, extra=1)   # wrong and sure; right not shown; wrong but marked "not sure"
WORD = dict(confident="wrong and confident", missed="right not shown", extra="wrong, marked unsure")
LANG = dict(en="English", hi="Hindi", mr="Marathi", bn="Bengali", gu="Gujarati", pa="Punjabi", ta="Tamil", te="Telugu", kn="Kannada", ml="Malayalam", ur="Urdu", **{"or": "Odia", "as": "Assamese"}, ne="Nepali", sd="Sindhi", sa="Sanskrit", kok="Konkani", gom="Konkani", doi="Dogri", ks="Kashmiri", mai="Maithili", sat="Santali", mni="Manipuri", brx="Bodo", bho="Bhojpuri")
same = lambda i: SAME.get(i, i)


def upper(f, n, z=1.96):
    """The highest failure rate that f failures in n tests cannot rule out."""
    if not n: return 1.0
    p = min(f / n, 1); return (p + z * z / (2 * n) + z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def read(name): return [json.loads(l) for l in (ROOT / f"evaluation/{name}.jsonl").read_text(encoding="utf8").splitlines()]


def lang(r):
    """"ta" for Tamil script, "ta-Latn" for Tamil typed in English letters. "?" if the test did not record a language."""
    l = r.get("lang", "?").split("-")[0]; return l + "-Latn" if l not in ("?", "en") and max(map(ord, r.get("typed") or r["q"])) < 0x300 else l


def run():
    """[(language, right ids wanted, {right shown: state})] for every test message."""
    ix, out = search.Index(), []
    one = [(lang(r), r["gold"], r.get("typed") or r["q"]) for f in ("test", "final", "typed", "locked") for r in read(f)]
    for (l, g, q), v in zip(one, vectors([q for *_, q in one], "coverage report")):
        x = restore(q); a = ix.answer(x[1] if x else q, v)
        # one question, one answer: the first slip if sure, else any of the choices shown
        got = {a["ids"][0]: "sure"} if a["state"] == "sure" else {}
        if a["state"] == "maybe": got = {i: "maybe" for i in a["ids"] if i in g} or {a["ids"][0]: "maybe"}
        out.append((l, {same(i) for i in (g if len(g) < 2 else [next((i for i in g if i in got), g[0])])}, {same(i): s for i, s in got.items()}))
    for f in ("case_test", "case_locked", "hidden_locked"):
        for r in read(f):
            a = issues(ix, r["q"]); assert a["mode"] == "param2"
            out.append((lang(r), {same(i) for i in r.get("gold", r.get("hidden", []) + r.get("asked", []))}, {**{x["id"]: "maybe" for x in a["tell"]}, **{same(i["id"]): i["state"] for i in a["issues"]}}))
    return out


def tally(rows):
    T = collections.defaultdict(lambda: [0, collections.Counter()]); mix = collections.Counter()
    for l, want, got in rows:
        bad = ["missed"] * len(want - set(got)) + ["confident" if got[i] == "sure" else "extra" for i in set(got) - want]
        if l != "?": t = T["language", l.split("-")[0] + (" in English letters" if "-" in l else "")]; t[0] += 1; t[1].update(bad[:1] if len(bad) < 2 else [max(bad, key=SEVERITY.get)])
        for i in want: T["right", i][0] += 1; T["right", i][1].update(["missed"] * (i not in got))
        for i in set(got) - want:
            T["right", i][0] += not want; T["right", i][1].update(["confident" if got[i] == "sure" else "extra"])
            for w in want - set(got): mix[w, i] += 1
    return T, mix


def main():
    rows = run(); T, mix = tally(rows); slips = json.loads((ROOT / "data/slips.json").read_text(encoding="utf8"))["slips"]
    for s in slips: T["right", same(s["id"])]
    names = {l.split(":[")[0]: l.split('["')[1].split('"')[0] for l in (ROOT / "src/static/names.js").read_text(encoding="utf8").split("const N={")[1].split("],") if '["' in l}
    L = []
    for (kind, k), (n, bad) in T.items():
        f = sum(bad.values()); sev = sum(SEVERITY[b] * c for b, c in bad.items()) / f if f else SEVERITY["missed"]; up = upper(min(f, max(n, 1)), max(n, 1)) if n else 1.0
        name = names.get(k, k) if kind == "right" else LANG[k.split()[0]] + k[len(k.split()[0]):]
        L.append((sev * up, kind, name, n, f, ", ".join(f"{c} {WORD[b]}" for b, c in bad.most_common()) or "none", "Write test messages" if n < 8 else "Fix the failures" if f else "Nothing urgent"))
    L.sort(key=lambda x: (-x[0], x[2])); bad = sum((b for (k, _), (_, b) in T.items() if k == "right"), collections.Counter())
    hit = sum(bool(w or g) and w == set(g) for _, w, g in rows); quiet = sum(not w and not g for _, w, g in rows)
    o = ["# Coverage report", "", "Where Parchi fails and what to fix first. Made by `python -m src.coverage`. It sends every test message through the current version. **These messages have been seen before, so use this to find weak spots, not to judge quality.** The messages were written by AI, so how often a right appears here says nothing about how common the problem is in real life. When Parchi is unsure and offers three choices, it counts as right if the right one is among them.", "",
         f"{len(rows)} messages: {hit + quiet} had no mistake at all ({quiet} of them were correctly left unanswered). Mistakes: {', '.join(f'{c} {WORD[b]}' for b, c in bad.most_common())}.", "",
         "**Priority** = severity × the highest failure rate that the tests cannot rule out (95%). Severity is 3 for wrong and confident, 2 for a right not shown, 1 for wrong but marked unsure. Something that was hardly tested therefore ranks high even with no failures.", ""]
    for kind, title in (("right", "Rights"), ("language", "Languages")):
        o += [f"## {title}", "", "| Priority | " + title[:-1] + " | Tests | Mistakes | What went wrong | Next step |", "|---|---|---|---|---|---|"] + [f"| {p:.2f} | {name} | {n} | {f} | {w} | {a} |" for p, k, name, n, f, w, a in L if k == kind] + [""]
    o += ["## Rights that get mixed up", "", "| Should be | Shown instead | Times |", "|---|---|---|"] + [f"| {names.get(a, a)} | {names.get(b, b)} | {c} |" for (a, b), c in mix.most_common(8)]
    langs = ("hi", "mr", "bn", "as", "gu", "te", "kn", "ml", "ur", "or"); gone = {l: [names[s["id"]] for s in slips if s["lines"] and l not in s["lines"][0]["t"]] for l in langs}
    o += ["", "## Gaps that tests cannot show", "", f"- **No official sentence:** {', '.join(names[k] for k in (*NOTE_ONLY, *EXTRA_NOTES))}. Only a note with its law section is shown.", "- **Official text missing in a language:** " + "; ".join(f"{LANG[l]}: {', '.join(v)}" for l, v in gone.items() if v) + ".",
          "- **No official text at all in:** Tamil, Punjabi and the other languages outside the 11.", "- **State rules:** none of the States' own rules are included.", f"- **Languages with fewer than 8 test messages:** {', '.join(x[2] for x in sorted(L, key=lambda x: x[2]) if x[1] == 'language' and x[3] < 8) or 'none'}.", "- **Real people:** no message from a real worker has been tested yet." if not any((ROOT / "people").glob("*.json")) else ""]
    (ROOT / "evaluation/coverage.md").write_text("\n".join(x for x in o) + "\n", encoding="utf8", newline="\n"); print("\n".join(o))


if __name__ == "__main__": main()
