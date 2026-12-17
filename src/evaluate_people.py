"""Scores messages from real people, collected on the /collect page.
python -m src.evaluate_people            read people/*.json, score new messages, update the README
python -m src.evaluate_people --again    score all of them with today's version; printed only, because they are no longer unseen

The messages stay in people/, which is never committed. Only results are saved: the first result of each message is the
one that counts. Words are copied to evaluation/people_words.jsonl only if the person agreed to that."""
import collections, datetime, json, math, re, sys, unicodedata

from . import search
from .case import issues
from .claim import vectors
from .param2 import ROOT, ParamUnavailable
from .restore import restore

IN, OUT, WORDS, README = ROOT / "people", ROOT / "evaluation/people.jsonl", ROOT / "evaluation/people_words.jsonl", ROOT / "README.md"
A, B = "<!-- people:start -->", "<!-- people:end -->"
plain = lambda s: " ".join(re.findall(r"\w+", unicodedata.normalize("NFC", s.lower())))
personal = lambda s: bool(re.search(r"\d(?:[\s\-.]?\d){8,}|\S+@\S+|https?:|www\.", s, re.I))   # \d matches digits of every script
jsonl = lambda p: [json.loads(l) for l in p.read_text(encoding="utf8").splitlines() if l.strip()] if p.exists() else []


def load(folder, ids):
    """All entries, the newest copy of each, and the reasons for leaving any out."""
    rows, skip, words = {}, [], {}
    for f in sorted(folder.glob("*.json"), key=lambda f: f.stat().st_mtime):
        try: data = json.loads(f.read_text(encoding="utf-8-sig")); assert isinstance(data, list)
        except (ValueError, AssertionError): skip.append(f"{f.name}: not a file from the collect page"); continue
        for n, r in enumerate(data, 1):
            where = f"{f.name}, entry {n}"
            if not (isinstance(r, dict) and r.get("kit") == 1 and isinstance(r.get("id"), str) and isinstance(r.get("q"), str) and isinstance(r.get("gold"), list)): skip.append(f"{where}: incomplete"); continue
            if set(r["gold"]) - set(ids): skip.append(f"{where}: unknown problem name"); continue
            if not 2 <= len(r["q"].strip()) <= 600: skip.append(f"{where}: too short or too long"); continue
            if personal(r["q"]) or personal(str(r.get("note", ""))): skip.append(f"{where}: has a phone number, e-mail or link. Remove it first"); continue
            if words.setdefault(plain(r["q"]), r["id"]) != r["id"]: skip.append(f"{where}: the same message as another entry"); continue
            rows[r["id"]] = r
    return list(rows.values()), skip


def score(ix, r, v):
    x = restore(r["q"]); text = x[1] if x else r["q"]; G = set(r["gold"]); a = ix.answer(text, v); best = ix.rank(text, v)[0]; c = issues(ix, r["q"])
    if a["mode"] != "param2" or c["mode"] != "param2": raise ParamUnavailable("no answer from Param 2")
    got = {i["id"]: i["state"] for i in c["issues"]}
    out = dict(id=r["id"], lang=str(r.get("lang", ""))[:10], how=str(r.get("how", ""))[:10], gold=sorted(G), state=a["state"], got=a["ids"], first=best[0], top3=best[:3], case=got)
    return out | {k: r[k] for k in ("right", "clear", "use") if r.get(k) in ("yes", "partly", "no")}


def low(k, n, z=1.96):
    """The lowest true rate that still fits k of n (95% Wilson limit)."""
    if not n: return 0
    p = k / n; return max(0, (p + z * z / 2 / n - z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n)) / (1 + z * z / n))


def table(S):
    cov = [s for s in S if s["gold"]]; non = [s for s in S if not s["gold"]]; sure = [s for s in S if s["state"] == "sure"]; multi = [s for s in cov if len(s["gold"]) > 1]; g = lambda s: set(s["gold"])
    R = [("Right problem first", sum(s["first"] in g(s) for s in cov), len(cov)), ("Right problem in the top 3", sum(bool(g(s) & set(s["top3"])) for s in cov), len(cov)), ("Covered, but refused", sum(s["state"] == "none" for s in cov), len(cov)),
         ("Confident and wrong", sum(s["got"][0] not in g(s) for s in sure), len(sure)), ("Not covered, correctly refused", sum(s["state"] == "none" for s in non), len(non)),
         ("Prepare my case: problems found", sum(len(g(s) & set(s["case"])) for s in cov), sum(len(s["gold"]) for s in cov)), ("Prepare my case: every problem found, in messages with several", sum(g(s) <= set(s["case"]) for s in multi), len(multi))]
    for k, t in (("right", "People who said the right problem was shown"), ("clear", "People who understood it without help"), ("use", "People who would show it to an employer or office")):
        a = [s[k] for s in S if k in s]; R.append((t, a.count("yes"), len(a)))
    return [r for r in R if r[2]], sum(len(set(s["case"]) - g(s)) for s in S), len(cov)


def block(S):
    R, extra, cov = table(S); L = collections.Counter(s["lang"] for s in S); first = R[0] if cov else None
    o = [A, f"**Real people.** {len(S)} messages in their own words, in {len(L)} language{'s' * (len(L) > 1)}, collected with the [test kit](extra/test-kit/). The helper marked the right problem before seeing Parchi's answer. Each message counts once, with its first result.", "", "| Measure | Result |", "|---|---|"]
    o += [f"| {t} | {k} of {n} |" for t, k, n in R] + [f"| Prepare my case: extra problems suggested | {extra} |", ""]
    if first: o += [f"This is a small group and not a random one. With {first[2]} messages, the true right-first rate could be as low as {100 * low(first[1], first[2]):.0f}% (95% limit). No lawyer checked the marks.", ""]
    return "\n".join(o + [B])


def main(again=False):
    ix = search.Index(); rows, skip = load(IN, ix.ids); [print("LEFT OUT", s) for s in skip]
    old = {s["id"]: s for s in jsonl(OUT)}; todo = rows if again else [r for r in rows if r["id"] not in old]
    if not rows and not old: return print("No messages yet. Put the downloaded files in the people folder.")
    new = [score(ix, r, v) for r, v in zip(todo, vectors([r["q"] for r in todo], "people test"))] if todo else []
    words = {r["id"]: r["q"] for r in rows}
    for s in new:
        if s["first"] not in s["gold"] and (s["gold"] or s["state"] != "none"): print("LOOK AT", s["state"], "marked", s["gold"] or "none", "| Parchi", s["got"] or "refused", "|", words[s["id"]])
    if again: print("\nToday's version, no longer unseen:"); [print(f"  {t}: {k} of {n}") for t, k, n in table(new)[0]]; return
    for r in rows:     # answers to the three questions may be added later; Parchi's first result never changes
        if r["id"] in old: old[r["id"]] |= {k: r[k] for k in ("right", "clear", "use") if r.get(k) in ("yes", "partly", "no")}
    day = datetime.date.today().isoformat(); S = list(old.values()) + [s | dict(day=day) for s in new]
    write = lambda p, R: p.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in R), encoding="utf8", newline="\n")
    write(OUT, S); W = {w["id"]: w for w in jsonl(WORDS)}
    for r in rows:
        if r.get("publish") is True: W[r["id"]] = dict(id=r["id"], q=r["q"], gold=r["gold"], lang=r.get("lang"))
        else: W.pop(r["id"], None)
    if W or WORDS.exists(): write(WORDS, W.values())
    t = README.read_text(encoding="utf8"); i, j = t.index(A), t.index(B) + len(B); README.write_text(t[:i] + block(S) + t[j:], encoding="utf8", newline="\n")
    print(f"\n{len(new)} new, {len(S)} in all. README updated."); [print(f"  {x}: {k} of {n}") for x, k, n in table(S)[0]]


if __name__ == "__main__":
    try: main("--again" in sys.argv)
    except ParamUnavailable as e: raise SystemExit(f"Param 2 could not be reached, nothing was saved: {e}")
