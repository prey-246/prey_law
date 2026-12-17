"""Topics Parchi does NOT cover, so it can say so instead of showing the nearest right.
Static phrases drafted with an AI coding tool, after run 1 of the final test showed these gaps.
None is copied from the test. "injury" and "harass" get their own help text."""
import numpy as np
from .param2 import ROOT, embed
from .phrases import CONTEXT, EVERYDAY, NOT_OURS, OFFICE
OUTSIDE = {
 "office": ["the projector in the meeting room is not working", "my keyboard and mouse stopped working", "internet at work is very slow", "the lunch served today was tasteless", "the food quality in the mess is poor", "the fan in our cabin makes noise", "parking space is always full", "the elevator is under repair", "someone took my umbrella from the desk", "computer hang ho jata hai", "office ka fan kharab hai", "khana thanda aur bekar milta hai", "कंप्यूटर बहुत धीरे चलता है", "मीटिंग रूम का पंखा खराब है", "खाने का स्वाद खराब है", "मेज टूटी हुई है", "दरवाजा ठीक से बंद नहीं होता", "কম্পিউটার খুব আস্তে চলে", "খাবারের স্বাদ খারাপ", "கணினி மெதுவாக இயங்குகிறது", "கதவு உடைந்துவிட்டது", "కంప్యూటర్ చాలా నెమ్మదిగా ఉంది", "టేబుల్ విరిగిపోయింది", "ಕಂಪ್ಯೂಟರ್ ನಿಧಾನವಾಗಿದೆ", "കമ്പ്യൂട്ടർ വളരെ പതുക്കെയാണ്", "કમ્પ્યુટર બહુ ધીમું ચાલે છે", "କମ୍ପ୍ୟୁଟର ବହୁତ ଧୀରେ ଚାଲୁଛି", "ਕੰਪਿਊਟਰ ਬਹੁਤ ਹੌਲੀ ਚੱਲਦਾ ਹੈ", "کمپیوٹر بہت سست چلتا ہے", "ᱠᱚᱢᱯᱤᱭᱩᱴᱟᱨ ᱵᱟᱹᱲᱤᱡ ᱟᱠᱟᱱᱟ"],
 "injury": ["I was hurt by a machine and the owner did not pay the hospital bill", "accident at the factory, no money for treatment", "machine se ungli kat gayi ilaaj ka paisa nahi diya", "काम पर हादसा हुआ, अस्पताल का खर्च मालिक नहीं दे रहा", "কাজের সময় দুর্ঘটনা, চিকিৎসার টাকা দেয়নি", "வேலையில் காயம், மருத்துவ செலவு தரவில்லை", "పనిలో గాయం, వైద్య ఖర్చు ఇవ్వలేదు", "କାମ ସମୟରେ ଆଘାତ, ଚିକିତ୍ସା ଖର୍ଚ୍ଚ ଦେଲେ ନାହିଁ", "ਕੰਮ ਤੇ ਸੱਟ ਲੱਗੀ, ਇਲਾਜ ਦਾ ਖਰਚਾ ਨਹੀਂ ਦਿੱਤਾ"],
 "harass": ["a senior touches me and I am uncomfortable", "sexual harassment at work", "supervisor gaali deta hai", "दफ्तर में छेड़छाड़ होती है", "সহকর্মী অশ্লীল কথা বলে", "வேலையில் பாலியல் தொல்லை"],
}
OUTSIDE["office"] += OFFICE
OUTSIDE["other"] = NOT_OURS + EVERYDAY
FILE = ROOT / "data/outside.npy"
NAMES = [k for k, v in OUTSIDE.items() for _ in v]
if __name__ == "__main__":
    V = embed([p for v in OUTSIDE.values() for p in v], purpose="build: topics not covered")[:, :512]
    np.save(FILE, (V / np.linalg.norm(V, axis=1, keepdims=True)).astype(np.float16)); print(V.shape)
    V = embed(CONTEXT, purpose="build: plain background")[:, :512]
    np.save(ROOT / "data/background.npy", (V / np.linalg.norm(V, axis=1, keepdims=True)).astype(np.float16)); print(V.shape)
