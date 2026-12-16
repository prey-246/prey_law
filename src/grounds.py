"""The six grounds of Form II, rule 49, Wages (Central) Rules 2026, plus "other".

Phrases are static text drafted with an AI coding tool at build time. They only
help matching and are never shown as official text.
"""
GROUNDS = {
 "min": ("a", ["न्यूनतम मजदूरी से कम दिया", "सरकारी रेट से कम पैसा मिला", "minimum wage se kam diya", "sarkari rate se kam dihadi dete the", "paid below the minimum wage", "daily rate was lower than the government rate", "সরকারি হারের চেয়ে কম মজুরি", "ప్రభుత్వ కనీస కూలి కంటే తక్కువ ఇచ్చారు", "ସରକାରୀ ହାରଠାରୁ କମ୍ ମଜୁରୀ", "அரசு கூலியை விட குறைவு"]),
 "rest": ("b", ["हफ्ते की छुट्टी के दिन का पैसा नहीं दिया", "रविवार को भी काम कराया पर पैसा नहीं दिया", "weekly off ka paisa nahi diya", "sunday ko kaam karwaya uska paisa nahi", "not paid for the weekly rest day", "সাপ্তাহিক ছুটির দিনের মজুরি দেয়নি", "వారాంతపు సెలవు రోజుకు కూలి ఇవ్వలేదు", "ସାପ୍ତାହିକ ଛୁଟି ଦିନର ମଜୁରୀ ଦେଲେ ନାହିଁ", "வார விடுமுறை நாள் சம்பளம் தரவில்லை"]),
 "ot": ("c", ["ओवरटाइम का पैसा नहीं दिया", "तय घंटों से ज्यादा काम कराया, अलग पैसा नहीं", "overtime ka paisa nahi diya", "extra ghante kaam kiya uska paisa nahi mila", "worked extra hours without overtime pay", "অতিরিক্ত ঘণ্টার টাকা দেয়নি", "అదనపు గంటలకు డబ్బు ఇవ్వలేదు", "ଅତିରିକ୍ତ ଘଣ୍ଟା କାମର ପଇସା ଦେଲେ ନାହିଁ", "கூடுதல் நேர வேலைக்கு பணம் தரவில்லை"]),
 "unpaid": ("d", ["मजदूरी नहीं मिली", "कई महीनों का वेतन बाकी है", "काम कराके पैसा नहीं दिया", "tankhwah nahi mili", "mazdoori baki hai paisa nahi diya", "wages not paid for months", "the contractor left without paying us", "মজুরি এখনও পাইনি", "కూలి డబ్బులు ఇంకా ఇవ్వలేదు", "ମଜୁରୀ ମିଳିନାହିଁ", "சம்பளம் வரவில்லை"]),
 "ded": ("e", ["मजदूरी से पैसे काट लिए", "खाने और कमरे के नाम पर वेतन से कटौती", "salary se paise kaat liye", "advance ya nuksan bata kar katauti ki", "money was deducted from my wages", "cut my pay for food, room or damage", "মজুরি থেকে টাকা কেটে নিয়েছে", "కూలి నుండి డబ్బు కోత పెట్టారు", "ମଜୁରୀରୁ ପଇସା କାଟିଦେଲେ", "சம்பளத்தில் பணம் பிடித்தார்கள்"]),
 "bonus": ("f", ["बोनस नहीं मिला", "साल का बोनस नहीं दिया", "bonus nahi diya", "salana bonus nahi mila", "yearly bonus was not paid", "বোনাস দেয়নি", "బోనస్ ఇవ్వలేదు", "ବୋନସ ମିଳିନାହିଁ", "போனஸ் தரவில்லை"]),
 "other": ("", ["मकान मालिक किराया बढ़ा रहा है", "kiraye ke ghar ka advance wapas nahi mila", "दोस्त ने उधार लिया पैसा वापस नहीं किया", "I lent money to a relative", "बैंक खाते से पैसे कट गए", "online fraud me paise chale gaye", "राशन कार्ड बनवाना है", "aadhaar card kho gaya", "बच्चे का स्कूल में एडमिशन", "ghar me bimari hai doctor chahiye", "ज़मीन का विवाद", "padosi se jhagda", "फसल में कीड़े लग गए", "bijli pani ka bill", "मोबाइल खराब हो गया", "shop gave me a defective product", "আমার কাগজপত্র হারিয়ে গেছে", "ఇంటి సమస్య", "ଘର ଜମି ସମସ୍ୟା", "வீட்டு வாடகை பிரச்சனை",
   "काम की जगह पर पानी नहीं है", "मालिक गाली देता है", "helmet nahi diya", "naukri ka kagaz nahi diya"]),
}
