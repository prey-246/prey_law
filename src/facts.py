"""Read simple facts out of a message with fixed rules: how long, how much, how many hours,
since when. No model is used. Only what is written is returned, with the words it came from."""
import re, unicodedata

UNITS = {   # beginnings of words, so that endings such as "महीने" or "மாதமாக" also match
 "year": "year yr saal sal varsh varsha barsa bochhor bochor varusham samvatsar varsham वर्ष साल बरस વર્ષ વરસ বছর বছৰ ਸਾਲ ବର୍ଷ வருட வருஷ ஆண்டு సంవత్సర ఏళ్ ఏడాది ವರ್ಷ വർഷ سال",
 "month": "month mahin mahen maheen mahina maas masa masam maasam nela tingal महीन महिन महीना माह মাস মাহ મહિન ਮਹੀਨ ਮਹੀਨੇ ମାସ மாத மாச నెల ತಿಂಗಳ മാസ مہین ماہ",
 "week": "week hafte hafta hafton athvad सप्ताह हफ्त हफ़्त आठवड અઠવાડિ সপ্তাহ ਹਫ਼ਤ ਹਫਤ ସପ୍ତାହ வார వార ವಾರ ആഴ്ച ہفت",
 "day": "day din divas dina naal roju दिन दिवस દિવસ দিন ਦਿਨ ଦିନ நாள் நாட்க రోజు ದಿನ ദിവസ دن",
 "hour": "hour hr ghant ghanta ghonta kalak taas tas gantalu ganta gante manikoor mani घंट घण्ट तास કલાક ঘণ্টা ঘন্টা ਘੰਟ ଘଣ୍ଟା மணி గంట ಗಂಟೆ മണിക്കൂ گھنٹ",
}
WORDS = {1: "one ek एक એક এক ਇੱਕ ଏକ ଏ ஒரு ఒక ಒಂದು ഒരു ایک oru", 2: "two do don be dui dono rendu randu eradu दो दोन બે দুই দু ਦੋ ଦୁଇ இரண்டு ரெண்டு రెండు ಎರಡು രണ്ടു രണ്ട് دو दुई", 3: "three teen tin tran moonu mudu mooru moonnu तीन ત્રણ তিন ਤਿੰਨ ତିନି மூன்று மூணு మూడు ಮೂರು മൂന്നു മൂന്ന് تین",
 4: "four char chaar naalu nalugu चार ચાર চার ਚਾਰ ଚାରି நான்கு நாலு నాలుగు ನಾಲ್ಕು നാല് چار", 5: "five paanch panch पांच पाँच पाच પાંચ পাঁচ ਪੰਜ ପାଞ୍ଚ ஐந்து அஞ்சு ఐదు ಐದು അഞ്ച് پانچ", 6: "six chhe chah che छह छः सहा છ ছয় ਛੇ ଛଅ ஆறு ఆరు ಆರು ആറ് چھ",
 7: "seven saat sat सात સાત সাত ਸੱਤ ସାତ ஏழு ఏడు ಏಳು ഏഴ് سات", 8: "eight aath आठ આઠ আট ਅੱਠ ଆଠ எட்டு ఎనిమిది ಎಂಟು എട്ട് آٹھ", 9: "nine nau नौ नऊ નવ নয় ਨੌਂ ନଅ ஒன்பது తొమ్మిది ಒಂಬತ್ತು ഒമ്പത് نو", 10: "ten das दस दहा દસ দশ ਦਸ ଦଶ பத்து పది ಹತ್ತು പത്ത് دس",
 11: "eleven gyarah ग्यारह अकरा અગિયાર এগারো ਗਿਆਰਾਂ ଏଗାର பதினொன்று పదకొండు ಹನ್ನೊಂದು പതിനൊന്ന് گیارہ", 12: "twelve barah baarah bara बारह बारा બાર বারো ਬਾਰਾਂ ବାର பன்னிரண்டு పన్నెండు ಹನ್ನೆರಡು പന്ത്രണ്ട് بارہ",
 13: "thirteen terah तेरह तेरा તેર তেরো பதிமூன்று పదమూడు ಹದಿಮೂರು പതിമൂന്ന് تیرہ", 14: "fourteen chaudah चौदह चौदा ચૌદ চৌদ্দ பதினான்கு పద్నాలుగు ಹದಿನಾಲ್ಕು പതിനാല് چودہ", 15: "fifteen pandrah पंद्रह पन्द्रह पंधरा પંદર পনেরো ਪੰਦਰਾਂ ପନ୍ଦର பதினைந்து పదిహేను ಹದಿನೈದು പതിനഞ്ച് پندرہ",
 20: "twenty bees बीस वीस વીસ কুড়ি ਵੀਹ କୋଡ଼ିଏ இருபது ఇరవై ಇಪ್ಪತ್ತು ഇരുപത് بیس", 25: "pachees pacchis पच्चीस पंचवीस પચ્ચીસ پچیس", 30: "thirty tees तीस ત્રીસ ত্রিশ முப்பது ముప్పై ಮೂವತ್ತು മുപ്പത് تیس", 50: "fifty pachas पचास पन्नास પચાસ পঞ্চাশ ஐம்பது యాభై ಐವತ್ತು അമ്പത് پچاس",
 1.5: "dedh deedh डेढ़ डेढ दीड દોઢ দেড় ਡੇਢ ଦେଢ଼ ڈیڑھ", 2.5: "dhai adhai ढाई अढ़ाई अडीच અઢી আড়াই ਢਾਈ ଅଢ଼େଇ ڈھائی", 500: "ಐನೂರು ఐదువందలు ஐநூறு അഞ്ഞൂറ്"}
TIMES = {100: "hundred sau soo सौ शंभर शे સો શো ਸੌ ଶହ நூறு வందల వందలు వంద ನೂರು നൂറ് سو", 1000: "thousand hazar hazaar hajar hajaar k हजार हज़ार હજાર হাজার ਹਜ਼ਾਰ ਹਜਾਰ ହଜାର ஆயிரம் వేలు వేల వెయ్యి ಸಾವಿರ ആയിരം ہزار", 100000: "lakh lac लाख લાખ লাখ ਲੱਖ ଲକ୍ଷ லட்சம் లక్ష ಲಕ್ಷ ലക്ഷം لاکھ"}
HALF = set("sadhe saadhe साढ़े साढे साडे સાડા সাড়ে ਸਾਢੇ ସାଢ଼େ ساڑھے".split())   # साढ़े तीन = 3.5
MONEY = "rupee rupay rupaye rupaiya rupya rs inr ₹ taka tanka roopa rupai रुप रू रु ₹ રૂ રૂપ টাকা টকা ਰੁਪ ଟଙ୍କା ரூ ரூபா రూ రూపా ರೂ ರೂಪಾ രൂപ روپ".split()
CUT = "cut deduct fine kaat kat kaap kaapi काट कट काप कपात दंड जुर्मान કાપ દંડ কাট জরিমান ਕੱਟ କାଟ பிடி குறை கட் కట్ కోత ಕಟ್ ಕಡಿತ കുറ കട്ട് کاٹ".split()
DAILY = "daily roz roj rozana dihadi dihari dinke रोज रोज़ दिहाड़ी दररोज રોજ দৈনিক ਦਿਹਾੜੀ ଦିନକୁ தினமும் தினசரி రోజుకు ದಿನಕ್ಕೆ ദിവസവും روزانہ".split()
MONTHS = {m: i + 1 for i, v in enumerate(["january jan जनवरी", "february feb फरवरी", "march मार्च", "april अप्रैल", "may मई", "june जून", "july जुलाई", "august aug अगस्त", "september sept sitambar सितंबर सितम्बर", "october oct aktubar अक्टूबर", "november nov navambar नवंबर नवम्बर", "december dec disambar दिसंबर दिसम्बर"]) for m in v.split()}
NUM = {w: n for n, ws in WORDS.items() for w in ws.split()}
MULT = {w: n for n, ws in TIMES.items() for w in ws.split()}
UNIT = [(p, u) for u, v in UNITS.items() for p in v.split()]
WHOLE = {"may", "march", "k"}   # only believed next to a word such as "since"
NOT_UNITS = set("salary salery sallary saalary manager mana masala dinner yearly dinesh".split())
MORNING, NIGHT = "subah morning am sakal savare सुबह सकाळी સવારે সকাল ਸਵੇਰੇ காலை ఉదయం ಬೆಳಗ್ಗೆ രാവിലെ صبح".split(), "raat night pm sham shaam evening रात रात्री शाम રાત્રે রাত ਰਾਤ ରାତି இரவு రాత్రి ರಾತ್ರಿ രാത്രി رات".split()
DAY, MONTH = set("din day दिन દિવસ দিন ਦਿਨ ଦିନ دن".split()), set("month mahina mahine maheene महीने महीना महिन्याला મહિને মাসে ਮਹੀਨੇ ମାସକୁ مہینے".split())
EVERY = set("per a har every each prati हर प्रति દર প্রতি ਹਰ ପ୍ରତି ہر".split())
OF = set("ke ka के का च्या ના নের ਦੇ کے".split())   # "mahine ke 8000"
SINCE = set("since from se from pasun thi theke nundi ton से पासून થી থেকে ਤੋਂ ରୁ முதல் నుండి నుంచి ಇಂದ മുതൽ سے".split())


def digits(s):
    """२, ২ and ௨ all become 2."""
    return "".join(str(unicodedata.digit(c)) if not c.isascii() and unicodedata.digit(c, None) is not None else c for c in s)


def unit_of(w):
    """A unit word, or None. Short beginnings must match the whole word, give or take an ending."""
    if w in NOT_UNITS: return None
    best = max((p for p, u in UNIT if w.startswith(p) and (not w.isascii() or len(w) - len(p) <= 4)), key=len, default=None)
    return dict(UNIT)[best] if best else None


starts = lambda w, L: any(w == p or (len(p) > 2 and w.startswith(p)) for p in L)


def number(W, i):
    """(low, high, words used) for a number starting at word i, or None. Knows 2-3, 1.5, 12k, sadhe teen, das hazaar."""
    w, n = W[i], 1
    if w in HALF and i + 1 < len(W):
        r = number(W, i + 1); return r and (r[0] + (.5 if r[0] < 100 else .5 * max(m for m in MULT.values() if m <= r[0])), r[1] + (.5 if r[1] < 100 else .5 * max(m for m in MULT.values() if m <= r[1])), r[2] + 1)
    m = re.fullmatch(r"(\d+(?:\.\d+)?)(?:-(\d+(?:\.\d+)?))?(k?)", w)
    if m: lo = float(m[1]); hi = float(m[2]) if m[2] else lo; mul = 1000 if m[3] else 1; lo, hi = lo * mul, hi * mul; word = False
    elif w in NUM: lo = hi = float(NUM[w]); word = True
    elif w in MULT and w != "k": lo = hi = 1.0; n = 0; word = True
    else: return None
    if hi < lo: lo, hi = hi, lo
    if word and i + 1 < len(W) and W[i + 1] in NUM and n: hi = float(NUM[W[i + 1]]); n = 2; lo, hi = min(lo, hi), max(lo, hi)   # "do teen" = 2 to 3
    while i + n < len(W) and W[i + n] in MULT: lo, hi, n = lo * MULT[W[i + n]], hi * MULT[W[i + n]], n + 1
    return (lo, hi, n) if n else None


tidy = lambda x: int(x) if float(x).is_integer() else x


def words(text):
    t = digits(unicodedata.normalize("NFC", text)).lower()
    t = re.sub(r"(?<=\d),(?=\d)", "", t)                              # 12,000
    t = re.sub(r"(?<!\d)(?:\+?91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\d)", " ", t)   # a phone number is not an amount
    t = re.sub(r"(?<=\d)\s*(?:-|–|/|se|to)\s*(?=\d+\s*\D)", "-", t)    # 2-3, 2 to 3
    t = re.sub(r"(₹|\brs\.?)\s*", r" \1 ", t); t = re.sub(r"(?<=\d)(?=[^\W\d_])(?!k\b)", " ", t); t = re.sub(r"/-", " ", t)
    t = re.sub(r"[।.!?؟;,،]+(?=\s|$)", " | ", t)                       # "|" ends a sentence or clause
    return re.sub(r"[\"'()]+(?=\s|$)|(?:(?<=\s)|^)[\"'(]+", " ", t).split()


def facts(*versions):
    """Facts from the message as typed, then from its own-script version. First find wins."""
    out = {}
    for text in filter(None, versions):
        W = words(text); raw = text
        day = re.search(r"(\S+)\s+(\d{1,2})\s*(?:baje|am|बजे|से|se|to|-)*\s+(?:(?:se|to|till|से)\s+)?(\S+)\s+(\d{1,2})\b", digits(text).lower())
        if day and starts(day[1], MORNING) and starts(day[3], NIGHT) and 1 <= int(day[2]) <= 12 and 1 <= int(day[4]) <= 12:
            out.setdefault("hours", dict(n=int(day[4]) + 12 - int(day[2]), unit="hour", said=day[0].strip()))   # subah 8 se raat 10 = 14
        i = 0
        while i < len(W):
            r = number(W, i)
            if not r: i += 1; continue
            lo, hi, n = r; nxt = W[i + n] if i + n < len(W) else ""; after = W[i + n + 1] if i + n + 1 < len(W) else ""; prev = W[i - 1] if i else ""
            u = unit_of(nxt); used = n + 1
            if not u and unit_of(after) and not starts(nxt, MONEY) and nxt not in EVERY and nxt != "|": u, used = unit_of(after), n + 2
            said = " ".join(W[i:i + used])
            if u and lo >= 100: u = None
            if starts(nxt, MONEY) or prev in MONEY or (not u and lo >= 100):
                a, b = max(0, i - 6), min(len(W), i + n + 7)
                a = max([k + 1 for k in range(a, i) if W[k] == "|"], default=a); b = min([k for k in range(i + n, b) if W[k] == "|"], default=b)
                near = W[a:b]
                kind = "cut" if any(starts(x, CUT) for x in near) else "amount"
                v = dict(n=tidy(lo), said=" ".join(W[i - (prev in MONEY):i + n + (1 if starts(nxt, MONEY) else 0)]))
                if kind == "amount":   # a rate, if the message says per day or per month
                    plain = lambda k: not (k and number(W, k - 1))   # "a day", not "3 days"
                    at = range(a, b)
                    per = ("day" if any(starts(W[k], DAILY) or (W[k] in DAY and plain(k)) for k in at) else
                           "month" if any(W[k] == "monthly" or (W[k] in MONTH and k and W[k - 1] in EVERY or (W[k] in MONTH and W[k + 1:k + 2] and W[k + 1] in OF and not (k and number(W, k - 1)) and k + 2 == i)) for k in at) else None)
                    if per == "day" and lo > 3000: per = None   # more likely a month or a total: the page asks
                    if per: kind, v["per"] = "pay", per
                if lo < 1900 or lo > 2100 or starts(nxt, MONEY) or prev in MONEY: out.setdefault(kind, v)
                i += n; continue
            if u:
                v = dict(n=tidy(lo), unit=u, said=said)
                if hi != lo: v["to"] = tidy(hi)
                if u == "hour":
                    if hi <= 24 and not re.search("(ಗಂಟೆಗೆ|గంటలకు|గంటకు|மணிக்கு|മണിക്ക്)$", said): out.setdefault("hours", v)
                else: out.setdefault("duration", v)
                i += used; continue
            i += n
        for k, w in enumerate(W):
            since = (k and W[k - 1] in SINCE) or (k + 1 < len(W) and W[k + 1] in SINCE)
            if w in MONTHS and (since or w not in WHOLE): out.setdefault("month", dict(n=MONTHS[w], said=w, since=bool(since))); break
        m = re.search(r"\b(contractor|th?ekedaa?r)\b|ठेकेदार|कंत्राटदार|ठेकेदा|કોન્ટ્રાક્ટર|ઠેકેદાર|ঠিকাদার|ਠੇਕੇਦਾਰ|ଠିକାଦାର|ஒப்பந்ததாரர்|కాంట్రాక్టర్|ಗುತ್ತಿಗೆದಾರ|കരാറുകാര|ٹھیکیدار", raw, re.I)
        if m: out.setdefault("contractor", dict(said=m[0]))
    return out
