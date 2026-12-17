"""A checked record for every law section Parchi mentions. No AI model is used.

python -m src.law            download the official texts, find each section, check the facts we state, write data/law.json
python -m src.law --audit    check the stored records and slips without the internet (also run by tests/test_law.py)"""
import datetime, hashlib, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

from .checks import EXTRA_NOTES, NOTE_ONLY
from .param2 import ROOT

FILE, REPORT, STALE_DAYS = ROOT / "data/law.json", ROOT / "evaluation/source_check.md", 180
G = "https://egazette.gov.in/WriteReadData/"
ALL_INDIA = "All of India. The State or Central Government is in charge, depending on the workplace (Code on Wages, s. 2(d))"
CENTRAL = "Workplaces under the Central Government only. States make their own rules"
# Codes in force since 21 November 2025: stated in the Industrial Relations Code (Amendment) Act, 2026, s. 1(2), and the labour ministry's release of that date.
DOCS = {
 "wages": dict(name="Code on Wages", title="The Code on Wages, 2019", type="Act", number="Act 29 of 2019", published="2019-08-08", in_force="2025-11-21", applies=ALL_INDIA, url=G + "2019/210356.pdf"),
 "ir": dict(name="Industrial Relations Code", title="The Industrial Relations Code, 2020", type="Act", number="Act 35 of 2020", published="2020-09-29", in_force="2025-11-21", applies=ALL_INDIA, url=G + "2020/222118.pdf",
            later=["Amended by Act 1 of 2026. It changes section 104 only, which Parchi does not use."]),
 "ss": dict(name="Social Security Code", title="The Code on Social Security, 2020", type="Act", number="Act 36 of 2020", published="2020-09-29", in_force="2025-11-21", applies=ALL_INDIA, url=G + "2020/222111.pdf"),
 "osh": dict(name="OSHWC Code", title="The Occupational Safety, Health and Working Conditions Code, 2020", type="Act", number="Act 37 of 2020", published="2020-09-29", in_force="2025-11-21", applies=ALL_INDIA, url=G + "2020/222112.pdf"),
 "wr": dict(name="Wages (Central) Rules", title="The Wages (Central) Rules, 2026", type="Rules", number="G.S.R. 343(E)", published="2026-05-08", in_force="2026-05-08", applies=CENTRAL, url=G + "2026/272365.pdf",
            later=["Corrected by G.S.R. 629(E) of 15 July 2026. It changes only the name of the rules."]),
 "oshr": dict(name="OSHWC Central Rules", title="The Occupational Safety, Health and Working Conditions (Central) Rules, 2026", type="Rules", number="G.S.R. 345(E)", published="2026-05-08", in_force="2026-05-08", applies=CENTRAL, url=G + "2026/272379.pdf"),
}
# document, section, words that open it, words that carry each fact we state, what it says in short
S = [
 ("wages", "2(d)", r'\(d\) "appropriate Government"', ["railways, mines, oil field, major ports", "banking and insurance", "contractors for the purposes of such establishment"], "Which workplaces come under the Central Government"),
 ("wages", "2(l)", r'\(l\) "employer"', ["contractor"], "Who counts as the employer"),
 ("wages", "3", r"3\. \(1\) There shall be no discrimination", ["ground of gender", "same work or work of a similar nature"], "Equal pay for the same or similar work"),
 ("wages", "5", r"5\. No employer shall pay", ["less than the minimum rate of wages"], "No pay below the minimum wage"),
 ("wages", "6", r"6\. \(1\) Subject to the provisions of section 9", ["shall fix", "skill"], "The government fixes the minimum rate"),
 ("wages", "7", r"7\. \(1\) Any minimum rate of wages", ["basic rate of wages"], "What the minimum rate is made of"),
 ("wages", "8", r"8\. \(1\) In fixing minimum rates", ["committees"], "How the rate is set and revised"),
 ("wages", "9", r"9\. \(1\) The Central Government shall fix floor wage", ["geographical"], "The national floor wage"),
 ("wages", "14", r"14\. Where an employee whose minimum rate", ["twice the normal rate of wages"], "Overtime at not less than twice the normal rate"),
 ("wages", "17", r"17\. \(1\) The employer shall pay", ["seventh day of the succeeding month", "within two working days"], "When wages must be paid"),
 ("wages", "18", r"18\. \(1\) Notwithstanding", ["absence from duty", "fines", "fifty per cent"], "Which cuts from pay are allowed"),
 ("wages", "26", r"26\. \(1\) There shall be paid", ["at least thirty days", "not exceeding such"], "Who gets a yearly bonus"),
 ("wages", "45", r"45\. \(1\) The appropriate Government may", ["three years", "compensation"], "How to claim unpaid wages, and by when"),
 ("wages", "50", r"50\. \(1\) Every employer", ["shall issue wage slips", "not more than five persons", "reasonable proof"], "Wage slips"),
 ("wages", "59", r"59\. Where a claim has been filed", ["burden to prove"], "The employer must prove that wages were paid"),
 ("wr", "3", r"3\. Manner of calculating minimum rate", ["divided by eight", "multiplied by twenty six"], "A day's pay is 8 hours, a month's is 26 days"),
 ("wr", "5", r"5\. Hours of work for normal working day", ["shall be eight hours", "forty-eight hours"], "The normal working day"),
 ("wr", "6", r"6\. Weekly day of rest", ["one day in every week", "dividing the monthly rate of wages by twenty-six", "twice the normal rate"], "Weekly rest, and pay for working on it"),
 ("wr", "49", r"49\. Form and procedure for filing claims", ["same wage period", "Form-II"], "The form for a group claim"),
 ("ir", "4", r"4\. \(1\) Every industrial establishment", ["two years from the date"], "Complaints and the time limit for a claim after losing a job"),
 ("ir", "70", r"70\. No worker employed in any industry", ["one month's notice in writing", "fifteen days' average pay", "one year"], "Notice and pay when a worker is let go"),
 ("ss", "53", r"53\. \(1\) Gratuity shall be payable", ["not less than five years", "fifteen days' wages", "six months", "twenty-six"], "Gratuity"),
 ("ss", "68", r"68\. \(1\) When a woman absents herself", ["shall be unlawful", "within sixty days"], "No dismissal for taking maternity leave"),
 ("ss", "74", r"74\. \(1\) If personal injury is caused", ["liable to pay compensation", "exceeding three days", "commuting from his residence", "nexus between the circumstances, time and place"], "Compensation for accidents at work, and on the way there"),
 ("ss", "59", r"59\. \(1\) No employer shall knowingly employ a woman", ["arduous nature", "long hours of standing"], "Lighter work before the birth, if asked for"),
 ("ss", "60", r"60\. \(1\) Subject to the other provisions", ["eighty days", "twenty-six weeks", "twelve weeks"], "Paid maternity leave"),
 ("ss", "82", r"82\. \(1\) No claim for compensation", ["notice of the accident", "within two years"], "Notice and time limit after an accident"),
 ("ss", "113", r"113\. \(1\) Every unorganised worker, gig worker", ["registration"], "Gig and platform workers must register"),
 ("ss", "114", r"114\. \(1\) The Central Government may frame", ["gig workers and platform workers"], "Schemes for gig and platform workers"),
 ("ss", "First Schedule", r"THE FIRST SCHEDULE", ["twenty or more employees", "ten or more persons", "hazardous", "single employee", "factory, mine or plantation", "to whom Chapter IV does not"], "Which workplaces each benefit covers"),
 ("osh", "6", r"6\. \(1\) Every employer shall", ["free from hazards", "letter of appointment", "annual health examination"], "The employer's basic duties"),
 ("osh", "23", r"23\. \(1\) The employer shall be responsible", ["potable drinking water", "latrine"], "Water, toilets and clean conditions"),
 ("osh", "24", r"24\. \(1\) The employer shall be responsible", ["canteen", "rest-room|rest-shelter|rest room"], "Canteen and rest rooms"),
 ("osh", "25", r"25\. \(1\) No worker shall be required", ["eight hours in a day"], "Eight hours of work a day"),
 ("osh", "26", r"26\. \(1\) No worker shall be allowed", ["more than six days", "compensatory holidays"], "No more than six days of work a week"),
 ("osh", "32", r"32\. \(1\) Every worker employed in an establishment shall be entitled", ["one hundred and eighty days or more"], "Paid yearly leave"),
 ("osh", "43", r"43\. Women shall be entitled", ["with their consent", "beyond 7 p.m"], "Night work for women needs consent"),
 ("osh", "45", r"45\. \(1\) This Part shall apply", ["fifty or more contract labour"], "When the contract-labour rules apply"),
 ("osh", "53", r"53\. Welfare facilities specified under section 23", ["principal employer"], "The main company provides welfare facilities"),
 ("osh", "55", r"55\. \(1\) A contractor shall be responsible for payment", ["principal employer"], "Who pays contract workers"),
 ("osh", "59", r"59\. This Part shall apply to every establishment", ["ten or more inter-State"], "When the migrant-worker rules apply"),
 ("osh", "60", r"60\. It shall be the duty of every contractor", ["suitable conditions of work"], "Duties towards migrant workers"),
 ("osh", "61", r"61\. The employer shall pay, to every inter-State", ["fare for to and fro journey"], "Yearly travel money for migrant workers"),
 ("osh", "62", r"62\. The appropriate Government shall make schemes", ["public distribution"], "Ration in either State"),
 ("oshr", "5", r"5\. Annual health examination of employees", ["dock work, building or other construction work", "free of cost", "forty years of age"], "Free yearly health check"),
]
NAMES = {d["name"]: k for k, d in DOCS.items()}
squash = lambda s: re.sub(r"\s+", " ", s.replace("’", "'").replace("�", "-").replace("-- ", "-- "))


def refs(text):
    """"Code on Wages, s. 45 and 59; OSHWC Code, s. 59 to 62" -> [(doc, section), ...]. Raises on anything it cannot read."""
    out = []
    for part in re.split(r";\s*", text):
        name = next((n for n in sorted(NAMES, key=len, reverse=True) if part.startswith(n)), None)
        if not name: raise ValueError(f"unknown law: {part}")
        rest = part[len(name):].lstrip(", ")
        if rest == "First Schedule": out.append((NAMES[name], rest)); continue
        m = re.fullmatch(r"(?:s\.|rules?) (.+)", rest)
        if not m: raise ValueError(f"no section: {part}")
        for bit in re.split(r", | and ", m[1]):
            if bit == "First Schedule": out.append((NAMES[name], bit)); continue
            r = re.fullmatch(r"(\d+) to (\d+)", bit)
            out += [(NAMES[name], str(i)) for i in range(int(r[1]), int(r[2]) + 1)] if r else [(NAMES[name], bit)]
    return out


def mentions():
    """Every place that names a law: the notes, the sums, and fixed text on the pages."""
    from .checks import CHECK
    out = [(f"note: {k}", v[0]) for k, v in CHECK.items()]
    st = ROOT / "src/static"
    out += [("money.js", m) for m in re.findall(r'"((?:%s), [^"]+)"\)' % "|".join(map(re.escape, NAMES)), (st / "money.js").read_text(encoding="utf8"))]
    out += [("case.html: central or State", "Code on Wages, s. 2(d)"), ("claim.html: time limit and proof", "Code on Wages, s. 45 and 59"), ("claim.html: employer", "Code on Wages, s. 2(l)"),
            ("claim.html: Form II", "Wages (Central) Rules, rule 49"), ("case.html: the sum", "Wages (Central) Rules, rule 3, 5 and 6")]
    return out


def verify(folder):
    today, docs, text, bad = datetime.date.today().isoformat(), {}, {}, []
    for k, d in DOCS.items():
        # curl, because the Gazette site sends an incomplete certificate chain that the system can complete and Python cannot
        raw = subprocess.run(["curl", "-sfL", "--retry", "2", "-m", "120", "-A", "Mozilla/5.0", d["url"]], capture_output=True, check=True).stdout
        if raw[:4] != b"%PDF": raise SystemExit(f"{d['url']} is not a PDF")
        p = Path(folder) / f"{k}.pdf"; p.write_bytes(raw); subprocess.run(["pdftotext", "-layout", str(p), str(p.with_suffix(".txt"))], check=True)
        text[k] = squash(p.with_suffix(".txt").read_text(encoding="utf8", errors="replace"))
        docs[k] = {**d, "publisher": "The Gazette of India", "sha256": hashlib.sha256(raw).hexdigest(), "checked": today}
    secs = {}
    for k, sec, opens, facts, gist in S:
        # Printed side notes can break up a line, so the facts are looked for close after the opening words.
        spots = [m.start() for m in re.finditer(opens, text[k])]; n = 9000 if sec in ("18", "45", "6", "4", "74", "First Schedule", "68") else 5000
        left = min(([f for f in facts if not re.search("|".join(map(re.escape, f.split("|"))), text[k][i:i + n], re.I)] for i in spots), key=len, default=None)
        if left is None or left: bad.append((k, sec, "section not found" if left is None else left)); continue
        secs[f"{k}|{sec}"] = dict(doc=k, section=sec, gist=gist, facts=facts)
    if bad: [print("FAILED", b) for b in bad]; raise SystemExit(1)
    FILE.write_text(json.dumps(dict(stale_days=STALE_DAYS, docs=docs, sections=secs), ensure_ascii=False, indent=1) + "\n", encoding="utf8", newline="\n")
    print(len(secs), "sections checked against", len(docs), "Gazette documents")


def audit(today=None):
    """Problems (must be empty) and remarks (for a person to look at)."""
    L, slips = json.loads(FILE.read_text(encoding="utf8")), json.loads((ROOT / "data/slips.json").read_text(encoding="utf8")); today = today or datetime.date.today(); bad, note = [], []
    need = ("title", "type", "number", "published", "in_force", "applies", "url", "publisher", "sha256", "checked")
    for k, d in L["docs"].items():
        bad += [f"{k}: no {f}" for f in need if not d.get(f)]
        if d["type"] not in ("Act", "Rules", "Notification", "Circular", "Press release"): bad.append(f"{k}: unknown type")
        if not d["published"] <= d["in_force"] <= d["checked"]: bad.append(f"{k}: dates do not fit together")
        if not d["url"].startswith("https://egazette.gov.in/"): bad.append(f"{k}: not an official address")
        if (today - datetime.date.fromisoformat(d["checked"])).days > L["stale_days"]: note.append(f"{d['title']}: last checked {d['checked']}, check again")
    for where, t in mentions():
        try: bad += [f"{where}: {a} {b} has no record" for a, b in refs(t) if f"{a}|{b}" not in L["sections"]]
        except ValueError as e: bad.append(f"{where}: {e}")
    num = lambda s: sorted({int(x) for x in re.findall(r"\d+", s)})
    for s in slips["slips"]:
        if s["id"] not in {*NOTE_ONLY, *EXTRA_NOTES} and not s["lines"]: bad.append(f"{s['id']}: no official line")
        for row in s["lines"]:
            a = num(row["t"]["en"]["text"])
            for l, v in row["t"].items():
                if not v.get("prid"): bad.append(f"{s['id']} {l}: no source")
                if l != "en" and num(v["text"]) != a: note.append(f"{s['id']}, {l}: the numbers differ from English ({', '.join(map(str, a)) or 'none'} / {', '.join(map(str, num(v['text']))) or 'none'}). \"{v['text'][:110]}\"")
        gone = sorted({"hi", "mr", "bn", "as", "gu", "te", "kn", "ml", "ur", "or"} - set(s["lines"][0]["t"])) if s["lines"] else []
        if gone: note.append(f"{s['id']}: not available in {', '.join(gone)}")
    return bad, note


if __name__ == "__main__":
    if "--audit" not in sys.argv:
        if not shutil.which("pdftotext"): raise SystemExit("needs pdftotext (Poppler)")
        with tempfile.TemporaryDirectory() as t: verify(t)
    bad, note = audit(); L = json.loads(FILE.read_text(encoding="utf8"))
    o = ["# Source check", "", f"{len(L['sections'])} law sections from {len(L['docs'])} documents in the Gazette of India, last checked {min(d['checked'] for d in L['docs'].values())}. Made by `python -m src.law`. For each section, code found it in the official text and confirmed the words that carry each fact Parchi states. It cannot judge what the law means: that needs a lawyer.", "",
         "| Document | Type | Number | In force from | Sections used |", "|---|---|---|---|---|"] + [f"| [{d['title']}]({d['url']}) | {d['type']} | {d['number']} | {d['in_force']} | {', '.join(s['section'] for s in L['sections'].values() if s['doc'] == k)} |" for k, d in L["docs"].items()]
    o += ["", "**Later changes found:** " + " ".join(f"{d['name']}: {x}" for d in L["docs"].values() for x in d.get("later", [])) + " These were found by searching by hand. The check does not discover new amendments by itself.", "", f"## Problems ({len(bad)})", ""] + [f"- {b}" for b in bad or ["None."]] + ["", f"## For a person to look at ({len(note)})", ""] + [f"- {b}" for b in note]
    REPORT.write_text("\n".join(o) + "\n", encoding="utf8", newline="\n"); print(len(bad), "problems", bad, "|", len(note), "remarks")
