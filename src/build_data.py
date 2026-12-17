"""Build data/slips.json and data/index.npz from the official release.
Usage: python -m src.build_data path/to/pib-parallel/documents/2025-11.parquet"""
import json, re, sys
import numpy as np, pandas as pd
from .align import align
from .param2 import ROOT, embed
from .checks import CHECK, EXTRA_NOTES, NOTE_ONLY
from .phrases import MORE
from .rights import EXTRA, R

PRID, DIM = "2192463", 512
SCRIPT = dict(hi="ऀ-ॿ", mr="ऀ-ॿ", bn="ঀ-৿", **{"as": "ঀ-৿"}, gu="઀-૿", te="ఀ-౿", kn="ಀ-೿", ml="ഀ-ൿ", ur="؀-ۿ", **{"or": "଀-୿"})
lines = lambda t: [x.strip() for x in str(t).split("\n") if x.strip()]
# only layout is cleaned: bullets, doubled spaces, space before punctuation
tidy = lambda s: re.sub(r"\s+([,.।۔])", r"\1", re.sub(r"\s+", " ", re.sub(r"^[\s•●*·\-–]+", "", s))).strip()


def in_script(s, lang):
    letters = [c for c in s if c.isalpha()]
    return bool(letters) and len(re.findall(f"[{SCRIPT[lang]}]", "".join(letters))) / len(letters) > .6


def main(path):
    d = full = pd.read_parquet(path)
    d = d[d.en_prid.astype(str) == PRID]
    en = lines(d.iloc[0].en_body)
    E = embed([t[:3000] for t in en], purpose="build: English lines")
    section, sec = {}, ""
    for i, t in enumerate(en):
        if re.match(r"^\d+\. ", t): sec = re.sub(r"^\d+\. |:$", "", t)
        if i < 38 or i > 117: sec = ""
        section[i] = sec
    tr, dropped = {}, []
    for _, r in d.iterrows():
        if r.lang not in SCRIPT: continue
        t = lines(r.body)
        for i, (j, cos, margin) in align(E, embed([x[:3000] for x in t], purpose="build: align")).items():
            tr.setdefault(i, {})[r.lang] = dict(text=tidy(t[j]), prid=str(r.text_prid), cos=round(cos, 3), margin=round(margin, 3))
    nums = lambda s: {str(int(x)) for x in re.findall(r"\d+", s)}
    slips, texts, owner, kind = [], [], [], []
    for rid, idx, phrases in R:
        rows = []
        for i in idx:
            row = {"en": dict(text=tidy(en[i]), prid=PRID)}
            for l, v in tr.get(i, {}).items():
                missing = nums(en[i]) - nums(v["text"])
                if not in_script(v["text"], l): dropped.append((rid, i, l, "not translated")); continue
                if v["cos"] < .80: dropped.append((rid, i, l, f"weak {v['cos']}")); continue
                if missing: v["check"] = "number not found as digits: " + ",".join(sorted(missing))
                row[l] = v
            rows.append(dict(line=i, section=section[i], t=row))
        slips.append(dict(id=rid, lines=[] if rid in NOTE_ONLY else rows, check=dict(zip(("section", "en", "hi"), CHECK[rid]))))
        for row in rows:
            for l, v in row["t"].items(): texts.append(v["text"]); owner.append(rid); kind.append("official")
        for p in phrases + MORE.get(rid, []): texts.append(p); owner.append(rid); kind.append("phrase")
    for rid, prid, find, phrases in EXTRA:   # same checks, from another release
        x = full[full.en_prid.astype(str) == prid]; el = lines(x.iloc[0].en_body); i = next(k for k, t in enumerate(el) if find in t)
        XE = embed([t[:3000] for t in el], purpose="build: align"); row = {"en": dict(text=tidy(el[i]), prid=prid)}
        for _, r in x.iterrows():
            if r.lang not in SCRIPT: continue
            t = lines(r.body); hit = align(XE, embed([y[:3000] for y in t], purpose="build: align")).get(i)
            if not hit or hit[1] < .80 or not in_script(t[hit[0]], r.lang): dropped.append((rid, i, r.lang, hit)); continue
            v = dict(text=tidy(t[hit[0]]), prid=str(r.text_prid), cos=round(hit[1], 3), margin=round(hit[2], 3)); missing = nums(el[i]) - nums(v["text"])
            if missing: v["check"] = "number not found as digits: " + ",".join(sorted(missing))
            row[r.lang] = v
        slips.append(dict(id=rid, lines=[dict(line=i, section="", t=row)], check=dict(zip(("section", "en", "hi"), CHECK[rid]))))
        for v in row.values(): texts.append(v["text"]); owner.append(rid); kind.append("official")
        for p in phrases + MORE.get(rid, []): texts.append(p); owner.append(rid); kind.append("phrase")
        print(rid, {k: (v.get("cos"), v.get("check"), v["text"]) for k, v in row.items()})
    slips += [dict(id=k, lines=[], check=dict(zip(("section", "en", "hi"), CHECK[k]))) for k in EXTRA_NOTES]
    V = embed(texts, purpose="build: index")[:, :DIM]
    V /= np.linalg.norm(V, axis=1, keepdims=True)
    out = ROOT / "data"; out.mkdir(exist_ok=True)
    (out / "slips.json").write_text(json.dumps(dict(source=f"https://www.pib.gov.in/PressReleasePage.aspx?PRID={PRID}", date="2025-11-21", slips=slips), ensure_ascii=False, indent=1), encoding="utf8")
    (out / "index.json").write_text(json.dumps(dict(texts=texts, owner=owner, kind=kind), ensure_ascii=False), encoding="utf8")
    np.save(out / "index.npy", V.astype(np.float16))
    cov = {}
    for s in slips:
        for l in (s["lines"][0]["t"] if s["lines"] else []): cov[l] = cov.get(l, 0) + 1
    print(len(slips), "slips;", len(texts), "index rows; main line available in:", cov)
    print("dropped:", dropped)
    for s in slips:
        for r in s["lines"]:
            for l, v in r["t"].items():
                if v.get("check"): print("CHECK", s["id"], r["line"], l, v["check"], "|", v["text"][:90])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    main(sys.argv[1])
