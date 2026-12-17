"""Official minimum wages for workplaces under the Central Government, from 1 October 2026. No AI model is used.
The order is a scan, so the numbers were typed in by reading its English and Hindi tables.
python -m src.rates   check every sum (basic + allowance = total), check the official file is unchanged, write data/rates.json"""
import datetime, hashlib, json, subprocess

from .param2 import ROOT

FILE = ROOT / "data/rates.json"
DOC = dict(title="Order on minimum wages, File No. 6/1/2026-VDA", publisher="Labour Bureau, Ministry of Labour and Employment", page="https://clc.gov.in/?page_id=144",
           url="https://clc.gov.in/wp-content/uploads/2026/10/VDA-Oct-26.pdf", sha256="dd88901c039b0dcbb400370e0cbc5213aa290629cea19b8f3e45b02ad51d0b75",
           published="2026-09-30", in_force="2026-10-01", until="2027-04-01")   # these rates are revised every 1 April and 1 October
SKILLS = ["un", "semi", "skill", "high"]
# (basic, variable dearness allowance, total) for areas A, B, C; by skill where the order has levels
T = {
 "farm": {"un": [(333, 204, 537), (303, 188, 491), (300, 186, 486)], "semi": [(364, 223, 587), (335, 204, 539), (307, 189, 496)],
          "skill": [(395, 242, 637), (364, 223, 587), (334, 204, 538)], "high": [(438, 267, 705), (407, 248, 655), (364, 223, 587)]},
 "build": {"un": [(523, 317, 840), (437, 267, 704), (350, 215, 565)], "semi": [(579, 354, 933), (494, 300, 794), (410, 251, 661)],
           "skill": [(637, 387, 1024), (579, 354, 933), (494, 300, 794)], "high": [(693, 418, 1111), (637, 387, 1024), (579, 354, 933)]},
 "clean": [(523, 317, 840), (437, 267, 704), (350, 215, 565)],
 "load": [(523, 317, 840), (437, 267, 704), (350, 215, 565)],
 "guard": [(637, 387, 1024), (579, 354, 933), (494, 300, 794)],
 "armed": [(693, 418, 1111), (637, 387, 1024), (579, 354, 933)],
 "mine_up": {"un": (350, 215, 565), "semi": (437, 267, 704), "skill": (523, 317, 840), "high": (610, 369, 979)},
 "mine_down": {"un": (437, 267, 704), "semi": (523, 317, 840), "skill": (610, 369, 979), "high": (683, 412, 1095)},
}
A = "Ahmedabad|Bengaluru|Delhi|Greater Mumbai|Kolkata|Navi Mumbai|Hyderabad|Kanpur|Chennai|Nagpur|Lucknow|Pune|Faridabad|Ghaziabad|Noida|Secunderabad|Gurgaon (Gurugram)".split("|")
B = """Agra|Ajmer|Aligarh|Allahabad (Prayagraj)|Amravati|Amritsar|Asansol|Aurangabad|Bareilly|Belgaum (Belagavi)|Bhavnagar|Bhiwandi|Bhopal|Bhubaneshwar|Bikaner|Bokaro Steel City|Chandigarh|Coimbatore|Cuttack|Dehradun|Dhanbad|Durgapur|Durg-Bhilai Nagar|Erode|Firozabad|Goa|Gorakhpur|Visakhapatnam|Gulbarga (Kalaburagi)|Guntur|Guwahati
Gwalior|Hubli-Dharwad|Indore|Jabalpur|Jaipur|Jalandhar|Jammu|Jamnagar|Jamshedpur|Jhansi|Jodhpur|Kannur|Kochi|Kolhapur|Kollam|Kota|Kozhikode|Ludhiana|Madurai|Malappuram|Malegaon|Mangalore (Mangaluru)|Meerut|Moradabad|Mysore (Mysuru)|Nanded Waghala|Nasik (Nashik)|Nellore|Panchkula|Patna
Port Blair|Puducherry|Raipur|Raurkela (Rourkela)|Rajkot|Ranchi|Saharanpur|Salem|Sangli|Shillong|Siliguri|Solapur|Srinagar|Surat|Thiruvananthapuram|Thrissur|Tiruchirappalli|Tiruppur|Ujjain|Vadodara|Varanasi|Vasai-Virar City|Vijayawada|Warangal""".replace("\n", "|").split("|")


def cells(t): return [t] if isinstance(t, tuple) else [c for x in (t.values() if isinstance(t, dict) else t) for c in cells(x)]


def check():
    for k, t in T.items():
        for b, v, total in cells(t): assert b + v == total, (k, b, v, total)
        for lv in (t.values() if isinstance(t, dict) else [t]):
            if isinstance(lv, list): assert lv[0][2] >= lv[1][2] >= lv[2][2], k          # A is never below B or C
        if isinstance(t, dict): assert [cells(t[s])[0][2] for s in SKILLS] == sorted(cells(t[s])[0][2] for s in SKILLS), k   # more skill, never less pay
    assert len(set(A + B)) == len(A) + len(B)


if __name__ == "__main__":
    check()
    raw = subprocess.run(["curl", "-sfL", "--retry", "2", "-m", "120", "-A", "Mozilla/5.0", DOC["url"]], capture_output=True, check=True).stdout
    if hashlib.sha256(raw).hexdigest() != DOC["sha256"]: raise SystemExit("the official file has changed: read it again")
    short = lambda t: t[2] if isinstance(t, tuple) else [short(x) for x in t] if isinstance(t, list) else {k: short(v) for k, v in t.items()}
    FILE.write_text(json.dumps(dict(doc={**DOC, "checked": datetime.date.today().isoformat()}, rates=short(T), A=sorted(A), B=sorted(B)), ensure_ascii=False, indent=1) + "\n", encoding="utf8", newline="\n")
    print(sum(len(cells(t)) for t in T.values()), "rates,", len(A) + len(B), "cities")
