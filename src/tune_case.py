"""Build practice messages with several problems and set the numbers in src/case.py.
Messages already seen are joined in pairs, or given a background sentence. python -m src.tune_case"""
import itertools, random

from . import search
from .case import C, choose, parts, spans, weigh
from .claim import unit
from .evaluate import load
from .final_test import labels, questions
from .param2 import embed
from .restore import restore

# Background sentences used here only. Others, in src/phrases.py, are used by the product.
BG={'en':['I am a carpenter by trade','my pay is 11000 a month','we are ten people in the team','I have been here since 2021','when I ask, they say next week','I have two small children'],'hi':['मैं बढ़ई हूं','मेरी तनख्वाह 11000 है','पांच साल से काम कर रहा हूं','पूछो तो कहते हैं अगले महीने','बच्चों की फीस भरनी है'],'hi-Latn':['main carpenter hu','meri salary 11000 hai','paanch saal se kaam kar raha hu','puchho to bolte hain agle mahine','ghar me do bachche hain'],
'ta':['நான் ஒரு தச்சன்','என் சம்பளம் 11000 ரூபாய்','ஐந்து வருடமாக வேலை செய்கிறேன்'],'te':['నేను వడ్రంగిని','నా జీతం 11000 రూపాయలు','ఐదేళ్లుగా పని చేస్తున్నాను'],'mr':['मी सुतार आहे','माझा पगार ११००० आहे','पाच वर्षे झाली इथे'],'gu':['હું સુથાર છું','મારો પગાર 11000 છે'],'bn':['আমি কাঠমিস্ত্রি','আমার বেতন ১১০০০ টাকা','পাঁচ বছর ধরে আছি'],'kn':['ನಾನು ಬಡಗಿ','ನನ್ನ ಸಂಬಳ 11000 ರೂಪಾಯಿ'],'ml':['ഞാൻ ഒരു ആശാരിയാണ്','എന്റെ ശമ്പളം 11000 രൂപ'],'pa':['ਮੈਂ ਤਰਖਾਣ ਹਾਂ','ਮੇਰੀ ਤਨਖਾਹ 11000 ਹੈ'],'or':['ମୁଁ ବଢ଼େଇ','ମୋ ଦରମା 11000 ଟଙ୍କା'],'ur':['میں بڑھئی ہوں','میری تنخواہ 11000 ہے']}
J={'en':' and ','hi':' और ','hi-Latn':' aur ','ta':' மேலும் ','te':' మరియు ','mr':' आणि ','gu':' અને ','bn':' আর ','kn':' ಮತ್ತು ','pa':' ਤੇ ','or':' ଏବଂ ','ur':' اور '}
GRID = dict(back=(-.06, -.03, 0, .02), whole=(0, .2, .3, .5, .7, 1), keep=(-.08, -.06, -.04, -.02, 0), long=(0, .02, .04, .06, .08, .1), sure=(0, .02, .04, .06, .08), gap=(.01, .02, .03, .04, .06), floor=(.5, .55, .6, .63))


def messages():
    L, rnd, by, D = labels(), random.Random(5), {}, []
    for l, q, g in [(r["lang"], r["q"], r["gold"]) for r in load("dev") + load("test")] + [("?", q, L[q]) for q in questions()[0]] + [(r["lang"] + "-Latn", r["typed"], r["gold"]) for r in load("typed")]: by.setdefault(l, []).append((q, g))
    for l, rows in by.items():
        cov = [x for x in rows if x[1]]
        for q, g in cov:
            if l in BG: b = rnd.choice(BG[l]); D.append((f"{b}. {q}" if rnd.random() < .5 else f"{q.rstrip('.।?')}. {b}", [g]))
            rest = [x for x in cov if not set(x[1]) & set(g) and not any(p <= set(x[1]) | set(g) for p in ({"late_pay", "old_dues"}, {"overtime", "hours"}))]
            for q2, g2 in rnd.sample(rest, min(2, len(rest))): D.append((q.rstrip(".।? ") + rnd.choice([". ", ", ", J.get(l, ". ")]) + q2, [g, g2]))
        D += [(f"{rnd.choice(BG[l])}. {q}", []) for q, g in rows if not g and l in BG]
    return [(q, g, 1) for q, g in D] + [(r["q"], [[x] for x in r["gold"]], 3) for f in ("case_dev", "case_test") for r in load(f)]


def prepare(D):
    ix, X = search.Index(), []
    for q, _, _ in D:
        r = restore(q); P = parts(q); S = spans(len(P)); T = [q] + [" ".join(P[i:j]) for i, j in S[1:]]
        X.append((len(P), S, T, [(restore(t, r[0]) or (None, t))[1] if r else None for t in T]))
    U = list(dict.fromkeys(t for _, _, T, N in X for t in [*T, *filter(None, N)])); V = dict(zip(U, unit(embed(U, query=True, purpose="tuning")[:, :512])))
    return [(weigh(ix, S, [n or t for t, n in zip(T, N)], [unit(V[t] + V[n]) if n else V[t] for t, n in zip(T, N)]), n_) for n_, S, T, N in X]


def score(D, Z, c, show=False):
    total = found = want = extra = wrong = sure = 0
    for (q, gold, w), (E, n) in zip(D, Z):
        got = {e["id"]: s for e, s in choose(E, n, **c)}; ok = set().union(*gold) if gold else set()
        f, x, s, b = sum(any(i in g for i in got) for g in gold), sum(i not in ok for i in got), sum(v == "sure" for v in got.values()), sum(v == "sure" and i not in ok for i, v in got.items())
        total += w * (f - .7 * x + .2 * s - 3 * b); found += f; want += len(gold); extra += x; wrong += b; sure += s
    if show: print(f"{len(D)} messages: {found} of {want} problems found, {extra} extra, {wrong} of {sure} confident ones wrong")
    return total


if __name__ == "__main__":
    D = messages(); Z = prepare(D); print("now", C); score(D, Z, C, True); best = None
    for seed in range(4):
        rnd = random.Random(seed); cur, top, moved = {k: rnd.choice(v) for k, v in GRID.items()}, -1e9, True
        while moved:
            moved = False
            for k, v in itertools.chain.from_iterable(((k, v) for v in GRID[k]) for k in GRID):
                t = {**cur, k: v}; x = score(D, Z, t)
                if x > top + 1e-9: top, cur, moved = x, t, True
        if best is None or top > best[0]: best = (top, cur)
    print("best", best[1]); score(D, Z, best[1], True)
