"""Read simple facts out of a message with fixed rules: how long, how much, how many hours.
No model is used. Only what is written is returned, with the words it came from."""
import re, unicodedata

UNITS = {
 "year": "years? saal sal varsh varsha barsa vela वर्ष साल बरस वर्षे વર્ષ વરસ বছর বছৰ বছৰ ਸਾਲ ବର୍ଷ வருட ஆண்டு సంవత్సర ఏళ్ళ ఏళ్లు ವರ್ಷ വർഷ سال",
 "month": "months? mahin[aeo]n? mahino mahine maheene महीन महिन माह মাস মাহ મહિન ਮਹੀਨ ମାସ மாத மாச నెల ತಿಂಗಳ മാസ مہین",
 "week": "weeks? hafte hafta हफ्त हफ़्त सप्ताह आठवड অઠવાડિ અઠવાડિ সপ্তাহ ਹਫ਼ਤ ਹਫਤ ସପ୍ତାହ வார వార ವಾರ ആഴ്ച ہفت",
 "day": "days? din दिन दिवस દિવસ দিন দিন ਦਿਨ ଦିନ நாள் நாட்க రోజ ದಿನ ദിവസ دن",
 "hour": "hours? hrs? ghant[aeo]n? घंट घण्ट तास કલાક ঘণ্টা ঘন্টা ਘੰਟ ଘଣ୍ଟା மணி గంట ಗಂಟೆ മണിക്കൂർ گھنٹ",
}
WORDS = {1: "one ek एक એક এক ਇੱਕ ଏକ ஒரு ఒక ಒಂದು ഒരു ایک", 2: "two do दो दोन બે দুই ਦੋ ଦୁଇ இரண்டு ரெண்டு రెండు ಎರಡು രണ്ടു രണ്ട് دو", 3: "three teen तीन ત્રણ তিন ਤਿੰਨ ତିନି மூன்று మూడు ಮೂರು മൂന്നു മൂന്ന് تین",
 4: "four char chaar चार ચાર চার ਚਾਰ ଚାରି நான்கு నాలుగు ನಾಲ್ಕು നാല് چار", 5: "five paanch panch पांच पाँच पाच પાંચ পাঁচ ਪੰਜ ପାଞ୍ଚ ஐந்து ఐదు ಐದು അഞ്ച് پانچ", 6: "six chhe chah छह छः सहा છ ছয় ਛੇ ଛଅ ஆறு ఆరు ಆರು ആറ് چھ",
 7: "seven saat सात સાત সাত ਸੱਤ ସାତ ஏழு ఏడు ಏಳು ഏഴ് سات", 8: "eight aath आठ આઠ আট ਅੱਠ ଆଠ எட்டு ఎనిమిది ಎಂಟು എട്ട് آٹھ", 10: "ten das दस दहा દસ দশ ਦਸ ଦଶ பத்து పది ಹತ್ತು പത്ത് دس", 12: "twelve barah baarah बारह बारा બાર বারো ਬਾਰਾਂ ବାର பன்னிரண்டு పన్నెండు ಹನ್ನೆರಡು പന്ത്രണ്ട് بارہ"}
NUM = {w: n for n, ws in WORDS.items() for w in ws.split()}
UNIT = {u: "|".join(v.split()) for u, v in UNITS.items()}
MONEY = r"(?:rupees?|rupay[ae]|rupaye|rs\.?|रुप[एयै]\w*|₹|રૂપિયા|টাকা|ਰੁਪ\w*|ଟଙ୍କା|ரூபாய்|రూపాయ|ರೂಪಾಯಿ|രൂപ|روپ)"


def digits(s):
    """२, ২ and ௨ all become 2."""
    return "".join(str(unicodedata.digit(c)) if c.isdigit() and not c.isascii() and unicodedata.digit(c, None) is not None else c for c in s)


def facts(*versions):
    """Facts from the message as typed, then from its own-script version. First find wins."""
    out = {}
    for text in filter(None, versions):
        t = digits(unicodedata.normalize("NFC", text))
        num = r"(?<![\w.,])(\d{1,3}|" + "|".join(sorted(map(re.escape, NUM), key=len, reverse=True)) + r")\s+(?:\w+\s+)?"
        for u, pat in UNIT.items():
            for m in re.finditer(num + f"((?:{pat})[\\w\u0900-\u0dff]*)", t, re.I):
                n = NUM.get(m[1].lower()) or (int(m[1]) if m[1].isdigit() else None)
                if not n: continue
                key = "hours" if u == "hour" else "duration"
                if key == "hours" and n > 24: continue
                out.setdefault(key, dict(n=n, unit=u, said=m[0].strip()))
        m = re.search(f"(?:{MONEY}\\s*(\\d[\\d,]*)|(\\d[\\d,]*)\\s*{MONEY})", t, re.I)
        if m: out.setdefault("amount", dict(n=int((m[1] or m[2]).replace(",", "")), said=m[0].strip()))
        m = re.search(r"\b(contractor|th?ekedaa?r)\b|ठेकेदार|कंत्राटदार|ठेकेदा|કોન્ટ્રાક્ટર|ઠેકેદાર|ঠিকাদার|ਠੇਕੇਦਾਰ|ଠିକାଦାର|ஒப்பந்ததாரர்|కాంట్రాక్టర్|ಗುತ್ತಿಗೆದಾರ|കരാറുകാര|ٹھیکیدار", t, re.I)
        if m: out.setdefault("contractor", dict(said=m[0]))
    return out
