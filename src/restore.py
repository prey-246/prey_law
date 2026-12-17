"""Give romanized questions their own script back: "mazduri" -> मजदूरी.

This is a lookup, not a model. Each word is reduced to how it sounds, then matched
to a list of words counted in official press releases (PIB Parallel, November 2025)
plus Parchi's own phrases. The closest, most common word wins. The language whose
word list explains the whole sentence best is used; plain English is left alone.

Build the list: python -m src.restore path/to/pib-parallel/documents/2025-11.parquet"""
import collections, gzip, heapq, math, re, sys
from functools import lru_cache

from .param2 import ROOT
from .roman import back, spell

FILE = ROOT / "data/words.tsv.gz"
BLOCK = dict(hi=0x900, mr=0x900, ne=0x900, gu=0xA80, bn=0x980, **{"as": 0x980}, pa=0xA00, ta=0xB80, te=0xC00, kn=0xC80, ml=0xD00, **{"or": 0xB00})
CHAT = dict(h="hai", nhi="nahi", nai="nahi", hu="hoon", k="ke", m="main", krwate="karwate", krta="karta", krte="karte", krti="karti", kr="kar", gye="gaye", gya="gaya", bht="bahut", pr="par", kyu="kyon", plz="please")
PAIRS = (("chh", "c"), ("ch", "c"), ("sh", "s"), ("ph", "f"), ("th", "t"), ("dh", "d"), ("kh", "k"), ("gh", "g"), ("jh", "j"), ("bh", "b"), ("rh", "r"), ("v", "w"), ("z", "j"), ("q", "k"), ("x", "ks"),
         ("aa", "a"), ("ee", "i"), ("ii", "i"), ("oo", "u"), ("uu", "u"), ("ai", "e"), ("ei", "e"), ("au", "o"), ("ou", "o"))
# Everyday work words that press releases rarely use: salary, boss, leave, money.
DAILY = "पगार तनख्वाह सैलरी मालिक बॉस छुट्टी दिहाड़ी काटना पगार मालक सुट्टी পগার মাইনে বেতন মালিক ছুটি পয়সা দৰমহা પગાર શેઠ માલિક રજા પૈસા ਤਨਖਾਹ ਮਾਲਕ ਛੁੱਟੀ ਪੈਸੇ ଦରମା ମାଲିକ ଛୁଟି ପଇସା சம்பளம் முதலாளி விடுமுறை பணம் கூலி மாசம் எனக்கு தரல వేతనం జీతం యజమాని సెలవు డబ్బు కూలి ಸಂಬಳ ಮಾಲೀಕ ರಜೆ ಹಣ ಕೂಲಿ ശമ്പളം മുതലാളി അവധി പണം കൂലി".split()
OWN = {"ne": "मलाई तलब दिएको छैन छ छन् काम महिना देखि साहु छोड पैसा बिदा भन्छ हामी मेरो हुन्न",
       "as": "মোৰ মই আমাৰ দৰমহা পোৱা নাই মাহৰ মালিকে মালিক কথা কাম পইচা ছুটী দিয়া নিদিয়ে"}
HEAD = dict(en=8.0, hi=2.5)   # head start: leaves short English alone; Hindi before Marathi on a near tie
SPELL_OUT = True
UNKNOWN, COST, RAW = -19.0, 5.0, 0.8


def sound(w):
    w = re.sub("[^a-z]", "", w.lower())
    for a, b in PAIRS: w = w.replace(a, b)
    w = re.sub(r"(.)\1+", r"\1", w)
    w = re.sub(r"m(?=[^aeioumyhrl])", "n", w)          # kampani / kanpani
    return w


key = lambda s: (lambda s: (s[:1] if s[:1] in "aeiou" else "") + re.sub("[aeiouyh]", "", s))(re.sub("(?<=[aeiou])n$", "", s))   # nahin / nahi share a key


def distance(a, b):
    if a[-1:] != b[-1:] and (a[-1:] == "n" or b[-1:] == "n"):   # nahi / nahin
        return min(.3 + distance(a[:-1] if a[-1:] == "n" else a, b[:-1] if b[-1:] == "n" else b), 9)
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        q = [i]
        for j, y in enumerate(b, 1): q.append(min(p[j] + 1, q[-1] + 1, p[j - 1] + (x != y)))
        p = q
    return p[-1]


@lru_cache(20000)
def spelled(typed, word):
    """Distance between what was typed and the word's plain spelling, long vowels included."""
    return min(distance(typed, spell(word)), 6)


@lru_cache(1)
def table():
    T, en = {l: collections.defaultdict(list) for l in BLOCK}, {}
    with gzip.open(FILE, "rt", encoding="utf8") as f:
        for line in f:
            l, w, s, p = line.rstrip("\n").split("\t")
            if l == "en": en[w] = float(p)
            else: T[l][key(s)].append((s, w, float(p)))
    return T, en


def restore(q, lang=None):
    """(language, question in its own script), or None if it is English or not in English letters.
    `lang` fixes the language, for part of a message whose language is already known."""
    letters = [c for c in q if c.isalpha()]
    words = re.findall(r"[A-Za-z]+|\d+", q)[:60]
    if not letters or sum(c.isascii() for c in letters) < .9 * len(letters): return None
    T, en = table(); best = None
    for l in ([lang] if lang else ("en", *BLOCK)):
        total, out = HEAD.get(l, 0.0), []
        for w in words:
            if w.isdigit(): out.append(w); continue
            e = en.get(w.lower(), UNKNOWN)
            if l == "en": total += e; continue
            full = CHAT.get(w.lower(), w) if l in ("hi", "pa") else w   # nhi -> nahi
            s = sound(full)
            c = heapq.nlargest(5, ((p - COST * distance(s, r), x) for r, x, p in T[l].get(key(s), ())))
            c = max(((a - RAW * spelled(full.lower(), x), x) for a, x in c), default=(UNKNOWN, w))   # kal is कल, kaal is काल
            if c[0] <= UNKNOWN: c = (UNKNOWN, back(full, BLOCK[l]) if SPELL_OUT and e == UNKNOWN else w)
            if e - 3 > c[0]: c = (e - 3, w)            # an English word inside the sentence
            total += c[0]; out.append(c[1])
        if best is None or total > best[0]: best = (total, l, " ".join(out))
    return None if best[1] == "en" else best[1:]


def build(path):
    import pandas as pd
    from .claim import TEXTS
    from .facts import UNITS, WORDS
    from .spoken import SPOKEN
    from .search import Index
    d = pd.read_parquet(path); C = {}
    for l, b in BLOCK.items():
        c = collections.Counter(w for t in d[d.lang == l].body.drop_duplicates() for w in re.findall(f"[{chr(b)}-{chr(b + 0x63)}{chr(b + 0x70)}-{chr(b + 0x7F)}]+", t))
        C[l] = collections.Counter({w: n for w, n in c.items() if n >= (1 if l == "ne" else 3) and len(w) > 1 and w not in ("डॉ", "डा")})   # "Dr.", which would win over "do" (two)
    for t, n in ((OWN, 40), (SPOKEN, 60)):
        for l, ws in t.items():
            for w in set(ws.split()): C[l][w] += n
    for t in Index().texts + TEXTS + DAILY + " ".join([*UNITS.values(), *WORDS.values()]).split():                    # everyday words that press releases rarely use
        for w in re.findall(r"[\u0900-\u0963\u0970-\u0d7f]+", t):
            for l, b in BLOCK.items():
                if b <= ord(w[0]) < b + 0x80: C[l][w] += 15
    en = collections.Counter(w for t in d.en_body.drop_duplicates() for w in re.findall("[a-z]+", t.lower()))
    with gzip.GzipFile(FILE, "wb", mtime=0) as f:
        for l, c in [*C.items(), ("en", collections.Counter({w: n for w, n in en.items() if n >= 3}))]:
            N = sum(c.values())
            for w, n in c.items():
                s = w if l == "en" else sound(spell(w))
                if s: f.write(f"{l}\t{w}\t{s}\t{math.log(n / N):.2f}\n".encode("utf8"))
    print({l: len(c) for l, c in C.items()}, len(en), FILE.stat().st_size)


if __name__ == "__main__":
    build(sys.argv[1])
