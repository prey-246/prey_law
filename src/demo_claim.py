"""DEMONSTRATION DATA. Invented workers, contractor and site. Run to store Param 2 vectors,
so the demonstration still works without the API."""
import json
import numpy as np
from .claim import clauses
from .param2 import ROOT, embed
DEMO = dict(
 site=dict(establishment="Demo Cable Works (invented)", employer="Demo Contractor (invented)", address="", nature="Laying telecom cable", frm="2026-09-01", to="2026-10-31"),
 workers=[
  dict(name="Demo worker 1", lang="or", job="Helper", frm="2026-09-01", to="2026-10-31", amount="24000", text="ଠିକାଦାର ଦୁଇ ମାସ ହେଲା ମଜୁରୀ ଦେଇନାହାନ୍ତି।"),
  dict(name="Demo worker 2", lang="gu", job="Digger", frm="2026-09-01", to="2026-10-31", amount="26000", text="બે મહિનાનો પગાર બાકી છે. જમવાના નામે પગારમાંથી પૈસા કાપી લીધા."),
  dict(name="Demo worker 3", lang="ml", job="Helper", frm="2026-09-01", to="2026-10-31", amount="", text="രണ്ടു മാസത്തെ ശമ്പളം കിട്ടിയിട്ടില്ല. കൂടുതൽ സമയം പണിയെടുപ്പിച്ചു, അധിക കൂലി തന്നില്ല."),
  dict(name="Demo worker 4", lang="hi", job="Jointer", frm="2026-09-01", to="2026-10-31", amount="30000", text="काम पूरा कराके ठेकेदार ने मजदूरी नहीं दी। औजार टूटने पर मेरी मजदूरी से 500 रुपये काट लिए।"),
  dict(name="Demo worker 5", lang="kn", job="Helper", frm="2026-07-01", to="2026-10-31", amount="22000", text="ಸಂಬಳ ಇನ್ನೂ ಬಂದಿಲ್ಲ"),
  dict(name="Demo worker 6", lang="hi-Latn", job="", frm="2026-09-01", to="2026-10-31", amount="", text="room ka malik security deposit nahi lauta raha")])
if __name__ == "__main__":
    c = [x for w in DEMO["workers"] for x in clauses(w["text"])]
    (ROOT / "data/claim_demo.json").write_text(json.dumps(dict(**DEMO, clauses=c), ensure_ascii=False, indent=1), encoding="utf8")
    np.save(ROOT / "data/claim_demo.npy", embed(c, query=True, purpose="build: claim demo")[:, :512].astype(np.float16))
