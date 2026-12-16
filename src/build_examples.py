"""Store Param 2 vectors for the example questions, so they work without the API."""
import json
import numpy as np
from .param2 import ROOT, embed
EX = ["ठेकेदार ने दो महीने से पैसा नहीं दिया", "overtime ka paisa nahi dete", "இரண்டு மாதமாக சம்பளம் கொடுக்கவில்லை",
      "ମୋତେ କାମର କୌଣସି କାଗଜ ଦେଇନାହାନ୍ତି", "women are paid less than men here", "मुझे पत्नी से तलाक चाहिए"]
(ROOT / "data/examples.json").write_text(json.dumps(EX, ensure_ascii=False), encoding="utf8")
np.save(ROOT / "data/examples.npy", embed(EX, query=True, purpose="build: examples")[:, :512].astype(np.float16))
