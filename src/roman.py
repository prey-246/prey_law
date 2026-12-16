"""Indian scripts to English letters, by rule. No AI model and no training.

The nine scripts below share one Unicode layout, so one table covers them all.
`spell(text)` gives one fixed spelling; `spell(text, rng)` gives a different casual
spelling each time, for testing (v/w, aa/a, ee/i, oo/u, dropped h, doubled letters)."""
import re
START = {0x900: "hi", 0x980: "bn", 0xA00: "pa", 0xA80: "gu", 0xB00: "or", 0xB80: "ta", 0xC00: "te", 0xC80: "kn", 0xD00: "ml"}
CONS = dict(zip(range(0x15, 0x3A), "k kh g gh n ch chh j jh n t th d dh n t th d dh n n p ph b bh m y r r l l l v sh sh s h".split()))
VOW = {5: "a", 6: "aa", 7: "i", 8: "ee", 9: "u", 10: "oo", 11: "ri", 13: "e", 14: "e", 15: "e", 16: "ai", 17: "o", 18: "o", 19: "o", 20: "au"}
SIGN = {0x3E: "aa", 0x3F: "i", 0x40: "ee", 0x41: "u", 0x42: "oo", 0x43: "ri", 0x45: "e", 0x46: "e", 0x47: "e", 0x48: "ai", 0x49: "o", 0x4A: "o", 0x4B: "o", 0x4C: "au"}
NUKTA = {"k": "q", "kh": "kh", "g": "g", "j": "z", "d": "r", "dh": "rh", "ph": "f", "y": "y"}
EXTRA = {0x58: "q", 0x59: "kh", 0x5A: "g", 0x5B: "z", 0x5C: "r", 0x5D: "rh", 0x5E: "f", 0x5F: "y"}
DROP_A = {"hi", "pa", "gu", "bn"}   # these languages do not say the last "a" of a word


def word(w):
    import unicodedata
    out, lang = [], None   # pieces: [consonant, vowel]
    for ch in unicodedata.normalize("NFC", w):
        c = ord(ch); base = next((s for s in START if s <= c < s + 0x80), None)
        if base is None: out.append([ch, ""]); continue
        lang = START[base]; o = c - base
        if lang == "bn" and o in (0x70, 0x71): out.append(["r" if o == 0x70 else "w", "a"])
        elif lang == "or" and o == 0x71: out.append(["w", "a"])
        elif lang == "ml" and 0x7A <= o <= 0x7F: out.append([["n", "n", "r", "l", "l", "k"][o - 0x7A], ""])
        elif lang == "bn" and o == 0x4E: out.append(["t", ""])
        elif o in CONS: out.append([CONS[o], "a"])
        elif o in EXTRA: out.append([EXTRA[o], "a"])
        elif o in VOW: out.append(["", VOW[o]])
        elif o in SIGN and out: out[-1][1] = SIGN[o]
        elif o == 0x4D and out: out[-1][1] = ""
        elif o == 0x3C and out: out[-1][0] = NUKTA.get(out[-1][0], out[-1][0])
        elif o in (1, 2, 0x70) and out: out.append(["n" if lang != "ml" else "m", ""])
        elif 0x66 <= o <= 0x6F: out.append([str(o - 0x66), ""])
    if lang in ("te", "kn") and out and out[-1] == ["n", ""] and ord(w[-1]) & 0x7F == 2: out[-1][0] = "m"   # jeetam
    if lang == "ta":   # Tamil writes k/g, t/d, p/b with one letter: soft after a nasal or between vowels
        soft = {"k": "g", "t": "d", "p": "b"}
        for i in range(len(out)):   # sambalam, pesu; but pachai
            if out[i][0] == "ch" and out[i][1] and (i == 0 or out[i - 1][1]): out[i][0] = "s"
        for i in range(1, len(out)):
            prev, nxt = out[i - 1], out[i][1]
            if out[i][0] in soft and nxt and (prev[1] or prev[0] in ("n", "m")): out[i][0] = soft[out[i][0]]
    if lang == "ml":   # shambalam: hard letters soften after a nasal
        for i in range(1, len(out)):
            if out[i][0] in ("k", "t", "p") and out[i - 1][0] in ("n", "m") and not out[i - 1][1]: out[i][0] = {"k": "g", "t": "d", "p": "b"}[out[i][0]]
    if lang in DROP_A:
        if len(out) > 1 and out[-1][1] == "a" and out[-1][0]: out[-1][1] = ""
        for i in range(len(out) - 2, 0, -1):   # chalata -> chalta
            if out[i][1] == "a" and out[i][0] and out[i - 1][1] and out[i + 1][1] and out[i + 1][0]: out[i][1] = ""
    return "".join(a + b for a, b in out)


BACK = {"kh": 0x16, "gh": 0x18, "chh": 0x1B, "ch": 0x1A, "jh": 0x1D, "th": 0x25, "dh": 0x27, "ph": 0x2B, "bh": 0x2D, "sh": 0x36, "k": 0x15, "q": 0x15, "c": 0x15, "g": 0x17, "j": 0x1C, "z": 0x1C,
        "t": 0x24, "d": 0x26, "n": 0x28, "p": 0x2A, "f": 0x2B, "b": 0x2C, "m": 0x2E, "y": 0x2F, "r": 0x30, "l": 0x32, "v": 0x35, "w": 0x35, "s": 0x38, "h": 0x39, "x": 0x15}
BACK_V = {"aa": (6, 0x3E), "ee": (8, 0x40), "ii": (8, 0x40), "oo": (10, 0x42), "uu": (10, 0x42), "ai": (16, 0x48), "au": (20, 0x4C), "a": (5, None), "i": (7, 0x3F), "u": (9, 0x41), "e": (15, 0x47), "o": (19, 0x4B)}
BACK_FIX = {0xB80: {0x16: 0x15, 0x17: 0x15, 0x18: 0x15, 0x1B: 0x1A, 0x1D: 0x1C, 0x25: 0x24, 0x26: 0x24, 0x27: 0x24, 0x2B: 0x2A, 0x2C: 0x2A, 0x2D: 0x2A}, 0x980: {0x35: 0x2C}, 0xB00: {0x35: 0x2C}, 0xA00: {0x36: 0x38}}


def back(w, base):
    """Letter by letter into the script starting at `base`, for words no list contains."""
    w, out, open_ = re.sub("[^a-z]", "", w.lower()), [], False; fix = BACK_FIX.get(base, {})
    parts = re.findall("chh|[kgcjtdpbs]h|aa|ee|ii|oo|uu|ai|au|[a-z]", w)
    for i, x in enumerate(parts):
        if x in BACK_V:
            full, sign = BACK_V[x]
            if not open_: out.append(full)
            elif sign: out.append(sign)
            elif i == len(parts) - 1: out.append(0x3E)   # a typed final "a" is usually long
            open_ = False
        else:
            if open_: out.append(0x4D)
            c = BACK[x]; out.append(fix.get(c, c)); open_ = True
    if open_ and base in (0xB80, 0xC00, 0xC80, 0xD00): out.append(0x4D)
    return "".join(chr(base + c) for c in out)


def casual(w, rng=None):
    pick = (lambda p: rng.random() < p) if rng else (lambda p: p >= .5)
    for a, b, p in (("aa", "a", .75), ("ee", "i", .6), ("oo", "u", .7), ("chh", "ch", .4), ("v", "w", .3), ("ph", "f", .4), ("sh", "s", .2), ("z", "j", .4), ("au", "o", .2), ("ai", "e", .25), ("q", "k", .6)):
        if a in w and pick(p): w = w.replace(a, b)
    if rng and len(w) > 4:
        if pick(.12): w = re.sub(r"([bdgkpt])h", r"\1", w, count=1)
        if pick(.10): i = rng.randrange(1, len(w) - 1); w = w[:i] + w[i + 1:] if w[i] in "aeiou" else w
    return w


def spell(text, rng=None):
    return " ".join(casual(word(w), rng) for w in re.split(r"[\s।|,.!?؟]+", text) if w).strip()


def can(text):
    letters = [c for c in text if c.isalpha()]
    return bool(letters) and sum(0x900 <= ord(c) < 0xD80 for c in letters) / len(letters) > .6
