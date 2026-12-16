"""Hand-picked rights. Numbers are line positions in the English release PRID 2192463.

`phrases` are everyday ways to describe the problem. They were drafted with an AI
coding tool at build time and are static text: they only help search, and are never
shown as official text. Lines describing the law BEFORE the reform are never used.
"""
R = [
 ("late_pay", [23, 101], ["मेरी तनख्वाह नहीं मिली", "मालिक हर महीने पैसा देर से देता है", "meri salary time par nahi mili", "seth paisa rok ke baitha hai", "my employer is not paying my wages"]),
 ("deductions", [115], ["मालिक ने मजदूरी में से पैसा काट लिया", "galti bata kar paise kaat liye", "salary se bina bataye katauti", "money was cut from my wages without reason"]),
 ("old_dues", [98], ["पुराना बकाया पैसा कैसे मांगूं", "do saal purani mazdoori baki hai", "purana hisab abhi tak nahi kiya", "can I still claim wages from long ago"]),
 ("min_wage", [15, 119], ["न्यूनतम मजदूरी से कम पैसा मिलता है", "dihadi kam dete hain", "minimum wage se kam de rahe hain", "I am paid less than the minimum wage"]),
 ("overtime", [72, 99], ["ओवरटाइम का पैसा नहीं देते", "der raat tak kaam karwate hain overtime nahi dete", "extra time ka double paisa milna chahiye kya", "no extra pay for extra hours"]),
 ("hours", [71], ["दिन में कितने घंटे काम करना होता है", "subah se raat tak kaam karna padta hai", "din me kitne ghante kaam legal hai", "how many hours a week can they make me work"]),
 ("letter", [7, 8], ["काम का कोई लिखित सबूत नहीं है", "appointment letter nahi diya", "naukri ka likhit proof nahi hai", "I have no written proof of my job"]),
 ("pf_esi", [12], ["मेरा पीएफ जमा नहीं हो रहा", "pf aur esi nahi mil raha", "company pf jama nahi karti", "employer does not deposit my provident fund"]),
 ("esi_small", [31], ["छोटी दुकान में काम करता हूं, ईएसआई मिलेगा क्या", "factory me khatarnak kaam hai esi card nahi", "chhoti company me esi milega kya", "does ESI cover a small or hazardous workplace"]),
 ("gratuity", [40, 49], ["नौकरी छोड़ने पर ग्रेच्युटी", "contract khatam hone par gratuity", "gratuity kitne saal baad milti hai", "gratuity for a fixed term job"]),
 ("health_check", [19], ["मुफ्त स्वास्थ्य जांच", "40 saal se upar hu free checkup milega", "company se free medical checkup", "free yearly health check-up from employer"]),
 ("women_night", [27, 117], ["रात की पाली में महिलाओं की सुरक्षा", "ladies ko raat ki shift me majboor karte hain", "night shift ke liye meri marzi zaroori hai kya", "can a woman refuse night shift"]),
 ("equal_pay", [54, 120], ["औरत होने की वजह से कम पैसा मिलता है", "aadmi ko zyada aurat ko kam mazdoori", "same kaam par alag salary", "women are paid less than men for the same work"]),
 ("gig", [11, 46], ["मैं ऐप पर डिलीवरी का काम करता हूं", "ola uber driver hu koi suraksha hai", "delivery boy ko bima ya pension milta hai", "social security for app delivery riders and drivers"]),
 ("contract", [50], ["ठेका मजदूर को कंपनी से इलाज की सुविधा", "theke par kaam karta hu company zimmedari nahi leti", "contract worker ko suvidha kaun dega", "who gives benefits to contract workers"]),
 ("leave", [61, 114], ["छुट्टी ली तो मजदूरी काट ली", "chutti ke paise kaat liye", "saal me kitni chutti milti hai", "paid leave for workers"]),
 ("bonus", [74], ["बोनस नहीं दिया", "diwali bonus milega kya", "bonus ke liye kitne din kaam karna hota hai", "am I eligible for a bonus"]),
 ("facilities", [66, 111], ["काम की जगह पर शौचालय और पानी नहीं है", "kaam ki jagah paani toilet nahi", "aaram karne ki jagah nahi hai", "no drinking water or toilet at work"]),
 ("safety_gear", [79], ["हेलमेट और दस्ताने नहीं देते", "bina helmet gloves ke kaam karwate hain", "chemical ka kaam hai suraksha ka saman nahi", "no safety equipment for dangerous work"]),
 ("commute", [87], ["काम पर आते जाते दुर्घटना हो गई", "duty jaate waqt accident hua", "ghar lautte samay chot lag gayi", "accident while travelling to work"]),
 ("migrant", [97], ["दूसरे राज्य से आए मजदूर का हक", "pravasi mazdoor ko ration milega kya", "dusre state me kaam karta hu", "rights of migrant workers from another state"]),
]

# Rights whose sentence is in another official release: (id, release number, text that finds the line, phrases)
EXTRA = [("fired", "2192524", "Re-skilling Fund: To train retrenched", ["I was dismissed suddenly", "they removed me from the job without warning", "terminated while on maternity leave", "naukri se achanak hata diya", "kaam se nikal diya bina bataye", "मुझे अचानक काम से हटा दिया", "गर्भवती होने पर नौकरी से निकाला", "হঠাৎ কাজ থেকে বাদ দিয়েছে", "திடீரென வேலையை விட்டு நீக்கினார்கள்", "హఠాత్తుగా పనిలో నుంచి తొలగించారు", "ಇದ್ದಕ್ಕಿದ್ದಂತೆ ಕೆಲಸದಿಂದ ವಜಾ ಮಾಡಿದರು", "പെട്ടെന്ന് ജോലിയിൽ നിന്ന് പുറത്താക്കി", "અચાનક નોકરીમાંથી કાઢી મૂક્યો", "ହଠାତ୍ କାମରୁ ବାହାର କରିଦେଲେ", "ਅਚਾਨਕ ਕੰਮ ਤੋਂ ਹਟਾ ਦਿੱਤਾ", "اچانک کام سے ہٹا دیا", "ᱠᱟᱹᱢᱤ ᱠᱷᱚᱱ ᱚᱰᱚᱠ ᱠᱤᱫᱤᱧᱟ"])]
