"""Verified Jammu locality-to-branch knowledge & regional multilingual glossary.

Combines clinic-verified defaults with live Wagtail CMS snippets
(JammuLocalityRecommendation and RegionalLanguageTerm) so staff can update
neighbourhood guidance, landmarks, and Dogri/Kashmiri/Hindi expressions in Wagtail
without developer edits.

Geographic truth rules:
- NEVER invent distances (km), travel times (minutes), or traffic claims.
- Roop Nagar / Rupnagar, Janipur, Bantalab, Muthi, Barnai, Chinore, Keran, Domana,
  Mishriwala, Patoli, Subash Nagar, Tope Sherkhanian, Thathar, Akhnoor Road, Kot Bhalwal,
  Bohri, and Talab Tillo align with Paloura Chowk (North-West / Akhnoor Road corridor).
- Karan Nagar, Amphalla, Bakshi Nagar, GMC Jammu, Rehari, Sarwal, New Plot, Old City /
  Kachi Chawni / Raghunath Bazar / Jewel Chowk / Residency Road / Bus Stand, Gandhi Nagar,
  Trikuta Nagar, Channi Himmat, Nanak Nagar, Shastri Nagar, Bahu Plaza, Satwari, Jammu
  Airport, Jammu Tawi Railway Station, Sainik Colony, Greater Kailash, Gangyal, Sidhra,
  Nagrota, Canal Road, and Bhagwati Nagar align with Karan Nagar / Amphalla.
- Out-of-city J&K / regional towns (Katra, Udhampur, Kathua, Samba, Rajouri, Poonch,
  Reasi, Srinagar, Anantnag, Baramulla, Pathankot) return 'both' so visitors compare
  both Jammu branches by their preferred daytime (Karan Nagar) vs evening (Paloura) slot.
"""

from __future__ import annotations

from typing import Any

from home.models import JammuLocalityRecommendation, RegionalLanguageTerm


DEFAULT_JAMMU_LOCALITIES: list[dict[str, Any]] = [
    # --- PALOURA CHOWK CORRIDOR (North / North-West Jammu & Akhnoor Road) ---
    {
        "slug": "roop-nagar",
        "name": "Roop Nagar / Rupnagar",
        "branch": "paloura",
        "aliases": [
            "rupnagar", "roopnagar", "rup nagar", "roop nagar", "rup ngr", "roop ngr",
            "roopnagar jammu", "rupnagar jammu", "रूपनगर", "रूप नगर", "روپ نگر",
        ],
        "note": (
            "Paloura Chowk is the closer Aastha branch for visitors coming from Roop Nagar / Rupnagar. "
            "Dr. Cheena Langer's published Paloura consultation window is 6:00 PM–8:00 PM; if you prefer "
            "a daytime slot (11:00 AM–3:00 PM), our Karan Nagar / Amphalla branch is also available."
        ),
    },
    {
        "slug": "paloura",
        "name": "Paloura / Paloura Chowk",
        "branch": "paloura",
        "aliases": [
            "paloura", "palora", "ploura", "palura", "paloura chowk", "palora chowk",
            "paloura jammu", "पलौरा", "पलोरा", "पलौरा चौक", "پلورا", "پالورہ",
        ],
        "note": (
            "Our Paloura Chowk branch is right in Paloura. Clinic hours are 10:00 AM–8:00 PM and "
            "Dr. Cheena Langer's published consultation slot here is 6:00 PM–8:00 PM (confirm same-day availability with reception)."
        ),
    },
    {
        "slug": "janipur",
        "name": "Janipur",
        "branch": "paloura",
        "aliases": [
            "janipur", "janipura", "janipur colony", "high court road jammu", "jammu high court",
            "जानीपुर", "जनीपुर", "جانی پور",
        ],
        "note": (
            "Paloura Chowk is the more convenient nearby Aastha branch for Janipur and High Court Road visitors. "
            "If you specifically need a daytime consultation with Dr. Cheena Langer (11:00 AM–3:00 PM), Karan Nagar / Amphalla is also an option."
        ),
    },
    {
        "slug": "bantalab",
        "name": "Bantalab",
        "branch": "paloura",
        "aliases": [
            "bantalab", "ban talab", "bantlab", "bantalab jammu", "बंतालाब", "बनतालाब", "بنتالاب",
        ],
        "note": "Paloura Chowk is the nearer Aastha branch on the Bantalab–Janipur side of Jammu.",
    },
    {
        "slug": "muthi",
        "name": "Muthi",
        "branch": "paloura",
        "aliases": ["muthi", "muthi jammu", "muthi camp", "मुट्ठी", "मुठी", "مٹھی"],
        "note": "Paloura Chowk is the closer Aastha branch for Muthi and Akhnoor Road visitors.",
    },
    {
        "slug": "barnai",
        "name": "Barnai",
        "branch": "paloura",
        "aliases": ["barnai", "barni", "बर्नाई", "बरनाई", "برنائی"],
        "note": "Paloura Chowk is the closer Aastha branch for Barnai visitors.",
    },
    {
        "slug": "chinore",
        "name": "Chinore",
        "branch": "paloura",
        "aliases": ["chinore", "chinor", "चिनोर", "چنور"],
        "note": "Paloura Chowk is the nearer Aastha branch for Chinore visitors.",
    },
    {
        "slug": "keran",
        "name": "Keran",
        "branch": "paloura",
        "aliases": ["keran", "keran jammu", "केरण", "केरन"],
        "note": "Paloura Chowk is the nearer Aastha branch for Keran visitors.",
    },
    {
        "slug": "domana",
        "name": "Domana",
        "branch": "paloura",
        "aliases": ["domana", "domna", "दोमाना", "دومانہ"],
        "note": "Paloura Chowk is the closer Aastha branch along the Domana–Akhnoor Road corridor.",
    },
    {
        "slug": "mishriwala",
        "name": "Mishriwala",
        "branch": "paloura",
        "aliases": ["mishriwala", "mishri wala", "मिश्रीवाला", "مشری والا"],
        "note": "Paloura Chowk is the closer Aastha branch along the Akhnoor Road side from Mishriwala.",
    },
    {
        "slug": "patoli",
        "name": "Patoli / Patoli Mangotrian",
        "branch": "paloura",
        "aliases": ["patoli", "patoli mangotrian", "mangotrian", "पटोली"],
        "note": "Paloura Chowk is the closer Aastha branch for Patoli visitors.",
    },
    {
        "slug": "subash-nagar",
        "name": "Subash Nagar",
        "branch": "paloura",
        "aliases": ["subash nagar", "subhash nagar", "सुभाष नगर"],
        "note": "Paloura Chowk is conveniently situated on the Subash Nagar–Janipur side; Karan Nagar / Amphalla is also accessible for daytime doctor slots.",
    },
    {
        "slug": "tope-sherkhanian",
        "name": "Tope Sherkhanian",
        "branch": "paloura",
        "aliases": ["tope sherkhanian", "tope", "sherkhanian", "टोप शेरखानियां"],
        "note": "Paloura Chowk is the closer Aastha branch for Tope Sherkhanian visitors.",
    },
    {
        "slug": "thathar",
        "name": "Thathar",
        "branch": "paloura",
        "aliases": ["thathar", "thather", "ठठर"],
        "note": "Paloura Chowk is the closer Aastha branch for Thathar visitors.",
    },
    {
        "slug": "akhnoor-road",
        "name": "Akhnoor Road / Akhnoor",
        "branch": "paloura",
        "aliases": ["akhnoor", "akhnoor road", "akhnur", "अखनूर", "अखनूर रोड", "اکھنور"],
        "note": "Paloura Chowk is the closer Aastha branch on the Akhnoor Road corridor.",
    },
    {
        "slug": "kot-bhalwal",
        "name": "Kot Bhalwal",
        "branch": "paloura",
        "aliases": ["kot bhalwal", "bhalwal", "कोट भलवाल"],
        "note": "Paloura Chowk is the closer Aastha branch on the Kot Bhalwal–Bantalab side.",
    },
    {
        "slug": "bohri-talab-tillo",
        "name": "Bohri / Talab Tillo / Gole Gujral",
        "branch": "paloura",
        "aliases": [
            "bohri", "talab tillo", "talab tilo", "gole gujral", "gol gujral",
            "camp gole gujral", "तालाब तिल्लो", "बोहड़ी", "بوہری", "تالاب تلو",
        ],
        "note": (
            "Paloura Chowk is typically convenient on the Bohri–Talab Tillo–Akhnoor Road side, "
            "while Karan Nagar / Amphalla is also reachable if you prefer Dr. Cheena Langer's daytime consultation slot (11:00 AM–3:00 PM)."
        ),
    },
    # --- KARAN NAGAR / AMPHALLA CORRIDOR (Central, Old City & South-East Jammu) ---
    {
        "slug": "karan-nagar",
        "name": "Karan Nagar",
        "branch": "karan-nagar",
        "aliases": ["karan nagar", "karannagar", "karan ngr", "करण नगर", "کرن نگر"],
        "note": (
            "Our Karan Nagar / Amphalla branch is right in Karan Nagar. Clinic hours are 10:00 AM–8:00 PM and "
            "Dr. Cheena Langer's published consultation slot here is 11:00 AM–3:00 PM (confirm same-day availability with reception)."
        ),
    },
    {
        "slug": "amphalla",
        "name": "Amphalla",
        "branch": "karan-nagar",
        "aliases": ["amphalla", "amphala", "amfalla", "amphalla chowk", "अम्फल्ला", "अमफल्ला", "امپھلہ"],
        "note": "Our Karan Nagar / Amphalla branch directly serves Amphalla and nearby central Jammu.",
    },
    {
        "slug": "bakshi-nagar",
        "name": "Bakshi Nagar / GMC Jammu",
        "branch": "karan-nagar",
        "aliases": ["bakshi nagar", "bakhshi nagar", "gmc jammu", "medical college jammu", "बख्शी नगर"],
        "note": "Karan Nagar / Amphalla is the closer Aastha branch for Bakshi Nagar and GMC Jammu visitors.",
    },
    {
        "slug": "rehari",
        "name": "Rehari / Rehari Colony",
        "branch": "karan-nagar",
        "aliases": ["rehari", "rehari colony", "rehari chungi", "रेहाड़ी", "رہاری"],
        "note": (
            "Karan Nagar / Amphalla is directly adjacent to Rehari Colony. "
            "If you prefer an evening consultation with Dr. Cheena Langer (6:00 PM–8:00 PM), Paloura Chowk is also nearby."
        ),
    },
    {
        "slug": "sarwal-new-plot",
        "name": "Sarwal / New Plot",
        "branch": "karan-nagar",
        "aliases": ["sarwal", "new plot", "newplot", "सरवाल", "न्यू प्लॉट"],
        "note": (
            "Karan Nagar / Amphalla is immediately adjacent to Sarwal and New Plot; "
            "Paloura Chowk is also convenient if you prefer an evening slot (6:00 PM–8:00 PM)."
        ),
    },
    {
        "slug": "old-city-jammu",
        "name": "Old City / Kachi Chawni / Raghunath Bazar / Parade",
        "branch": "karan-nagar",
        "aliases": [
            "old city", "kachi chawni", "kacchi chawni", "raghunath bazar", "raghunath bazaar",
            "parade", "parade ground", "pacca danga", "pakka danga", "moti bazar", "panjtirthi",
            "residency road", "jewel chowk", "jewel", "bus stand jammu", "bc road", "shalimar road",
            "कच्ची छावनी", "रघुनाथ बाजार", "परेड", "ریگھوناتھ بازار",
        ],
        "note": "Karan Nagar / Amphalla is the closer Aastha branch for Old City, Kachi Chawni, Raghunath Bazar, Parade, and Jewel Chowk visitors.",
    },
    {
        "slug": "gandhi-nagar",
        "name": "Gandhi Nagar",
        "branch": "karan-nagar",
        "aliases": ["gandhi nagar", "gandhinagar", "gole market jammu", "गांधी नगर", "گاندھی نگر"],
        "note": (
            "Karan Nagar / Amphalla is the closer central Jammu branch for Gandhi Nagar visitors. "
            "Dr. Cheena Langer's daytime slot is at Karan Nagar (11:00 AM–3:00 PM), while evening slots (6:00 PM–8:00 PM) are at Paloura Chowk."
        ),
    },
    {
        "slug": "trikuta-nagar",
        "name": "Trikuta Nagar",
        "branch": "karan-nagar",
        "aliases": ["trikuta nagar", "trikutanagar", "त्रिकुटा नगर", "تریکوتہ نگر"],
        "note": (
            "Karan Nagar / Amphalla is the more central Aastha branch for Trikuta Nagar visitors. "
            "If an evening consultation (6:00 PM–8:00 PM) suits your schedule better, Paloura Chowk is available too."
        ),
    },
    {
        "slug": "channi-himmat",
        "name": "Channi Himmat",
        "branch": "karan-nagar",
        "aliases": ["channi himmat", "channi", "chani himmat", "छन्नी हिम्मत", "چھنی ہمت"],
        "note": "Karan Nagar / Amphalla is generally the closer central Jammu branch for Channi Himmat visitors.",
    },
    {
        "slug": "shastri-nanak-nagar",
        "name": "Shastri Nagar / Nanak Nagar / Bahu Plaza",
        "branch": "karan-nagar",
        "aliases": [
            "shastri nagar", "nanak nagar", "bahu plaza", "bahu fort", "railhead complex",
            "jammu tawi", "jammu railway station", "railway station jammu", "jammu university",
            "शास्त्री नगर", "नानक नगर", "बाहू प्लाजा",
        ],
        "note": "Karan Nagar / Amphalla is the closer Aastha branch for Shastri Nagar, Nanak Nagar, Bahu Plaza, Jammu University, and Jammu Tawi Railway Station visitors.",
    },
    {
        "slug": "satwari-sainik-colony",
        "name": "Satwari / Jammu Airport / Sainik Colony / Greater Kailash / Gangyal",
        "branch": "karan-nagar",
        "aliases": [
            "satwari", "satwari chowk", "jammu airport", "sainik colony", "greater kailash",
            "gangyal", "bari brahmana", "digiana", "bhatindi", "sunjwan",
            "सतवारी", "सैनिक कॉलोनी", "गंग्याल",
        ],
        "note": (
            "Karan Nagar / Amphalla is typically the more central branch for south Jammu visitors "
            "(Satwari, Airport, Sainik Colony, Greater Kailash, Gangyal, Bhatindi), especially for daytime doctor slots (11:00 AM–3:00 PM)."
        ),
    },
    {
        "slug": "sidhra-nagrota",
        "name": "Sidhra / Nagrota",
        "branch": "karan-nagar",
        "aliases": ["sidhra", "nagrota", "majeen", "सिधड़ा", "नगरोटा", "سدھرا", "نگروٹہ"],
        "note": "Karan Nagar / Amphalla is the closer Aastha branch via the Amphalla / Sidhra side.",
    },
    {
        "slug": "canal-road-bhagwati-nagar",
        "name": "Canal Road / Bhagwati Nagar / Nowabad",
        "branch": "karan-nagar",
        "aliases": ["canal road", "bhagwati nagar", "nowabad", "शक्ति नगर", "shakti nagar", "कैनाल रोड"],
        "note": (
            "Karan Nagar / Amphalla is very close to Canal Road, Shakti Nagar, and Bhagwati Nagar; "
            "Paloura Chowk is also convenient for evening doctor slots (6:00 PM–8:00 PM)."
        ),
    },
    # --- REGIONAL / OUT-OF-CITY VISITORS (Offer BOTH branches cleanly) ---
    {
        "slug": "out-of-jammu-jk",
        "name": "Outside Jammu city (Katra / Udhampur / Kathua / Samba / Rajouri / Poonch / Reasi / Kashmir / Pathankot)",
        "branch": "both",
        "aliases": [
            "katra", "udhampur", "kathua", "samba", "rajouri", "poonch", "reasi",
            "srinagar", "anantnag", "baramulla", "pulwama", "budgam", "kupwara", "kashmir",
            "pathankot", "doda", "kishtwar", "ramban",
            "कटरा", "उधमपुर", "कठुआ", "सांबा", "राजौरी", "पुंछ", "श्रीनगर",
            "سرینگر", "اننت ناگ", "بارہمولہ", "کشمیر", "ادھم پور",
        ],
        "note": (
            "Since you are travelling from outside Jammu city, either Aastha branch may suit you depending on your route "
            "and preferred consultation window: Karan Nagar / Amphalla for daytime doctor slots (11:00 AM–3:00 PM) or "
            "Paloura Chowk for evening doctor slots (6:00 PM–8:00 PM). Please confirm same-day doctor availability with reception before travelling."
        ),
    },
]


DEFAULT_REGIONAL_TERMS: list[dict[str, Any]] = [
    # --- DOGRI (डोगरी + Roman Dogri) ---
    {
        "language": "dogri",
        "term": "खुरक / khurak",
        "aliases": ["खुरक", "खुरक होआ दी", "khurak", "khurak hoi", "चमड़ी ते खुरक", "chamdi te khurak", "खाज"],
        "intent": "itching-allergy",
        "meaning": "Skin itching, allergy, or rash",
        "hint": "अस समझदे आं जे खुरक तंग करदी ऐ — डॉ. चीना लांगर कन्नै जांच करौना सबतों बेहतर ऐ।",
        "reviewStatus": "draft",
    },
    {
        "language": "dogri",
        "term": "मुहांसे / दाने / phunsiyan",
        "aliases": ["मुहांसे", "दाने", "फुंसियां", "मूँह ते दाने", "munh te dane", "chehre te dane", "phunsiyan", "pimple hoi gaye"],
        "intent": "acne",
        "meaning": "Acne, pimples, or facial breakouts",
        "hint": "चेहरे ते दाने जां मुहांसे वास्ते अस तौह्‌नूं प्रमाणित गाइड दस्सी सकदे आं।",
        "reviewStatus": "draft",
    },
    {
        "language": "dogri",
        "term": "बाल झड़दे न / baal jhadde",
        "aliases": ["बाल झड़दे", "वाल झड़दे", "सिर दे बाल झड़ना", "baal jhadde", "wal jhadde", "sir de baal", "ganjapan"],
        "intent": "hair-fall",
        "meaning": "Hair fall, thinning, or scalp concern",
        "hint": "बाल झड़ने दी सही वजह् जांच कन्नै पता लगदी ऐ।",
        "reviewStatus": "draft",
    },
    {
        "language": "dogri",
        "term": "झाइयाँ / दाग / chhaiyan",
        "aliases": ["झाइयाँ", "झाइयां", "चहरे ते दाग", "काले दाग", "chhaiyan", "jhaiyan", "kale daag", "munh kala"],
        "intent": "pigmentation",
        "meaning": "Melasma, pigmentation, or dark patches",
        "hint": "झाइयां जां काले दागें वास्ते त्वचा रोग विशेषज्ञ दी सलाह जरूरी ऐ।",
        "reviewStatus": "draft",
    },
    {
        "language": "dogri",
        "term": "दाद / फंगल / daad",
        "aliases": ["दाद", "दाद खाज", "फंगल", "चक्कर दाग", "daad", "daad khaaj", "ringworm"],
        "intent": "fungal-infection",
        "meaning": "Fungal skin infection / ringworm",
        "hint": "दाद जां फंगल इन्फेक्शन दी ठीक जांच कन्नै सही इलाज तय होंदा ऐ।",
        "reviewStatus": "draft",
    },
    {
        "language": "dogri",
        "term": "बच्चे दी चमड़ी / bachhe di chamdi",
        "aliases": ["बच्चे दी चमड़ी", "निक्के बच्चे", "bachhe di chamdi", "nikke bache", "bache nu khurak"],
        "intent": "paediatric",
        "meaning": "Children's / paediatric dermatology",
        "hint": "बच्चें दी चमड़ी बड़े कोमल होंदी ऐ — डॉ. चीना लांगर कन्नै जांच करौना सुरक्षित ऐ।",
        "reviewStatus": "draft",
    },
    {
        "language": "dogri",
        "term": "कित्थे ऐ / कियां जाणा / kithe ae",
        "aliases": ["कित्थे ऐ", "कियां जाणा", "किधर जाना", "रास्ता दस्सो", "kithe ae", "kiyan jana", "rasta daso", "nedde clinic", "नेड़े क्लिनिक"],
        "intent": "clinic-directions",
        "meaning": "Where is the clinic / nearest clinic / directions",
        "hint": "जम्मू च आस्था स्किन सेंटर दे दो क्लिनिक न — करण नगर ते पलौरा चौक।",
        "reviewStatus": "draft",
    },
    {
        "language": "dogri",
        "term": "कदो आना / वक्त / अपॉइंटमेंट / kado aana",
        "aliases": ["कदो आना", "कदो मिलना", "वक्त की ऐ", "टाइम की ऐ", "नंबर लाना", "अपॉइंटमेंट", "kado aana", "number lana", "waqt ki ae", "milna ae"],
        "intent": "appointment-booking",
        "meaning": "Appointment request or clinic timings",
        "hint": "अस तुंदी अपॉइंटमेंट रिक्वेस्ट तैयार करी सकदे आं — रिसेप्शन समय पक्का करग।",
        "reviewStatus": "draft",
    },
    {
        "language": "dogri",
        "term": "फीस किन्नी ऐ / fees kinni ae",
        "aliases": ["फीस किन्नी", "किन्ने पैसे", "खर्चा किन्ना", "fees kinni", "kinne paise", "kharcha kinna"],
        "intent": "fees-policy",
        "meaning": "Consultation fee and follow-up policy",
        "hint": "परामर्श फीस ₹500 ऐ ते उस्सै परेशानी वास्ते 10 दिनें अंदर इक फॉलो-अप शामिल ऐ।",
        "reviewStatus": "draft",
    },
    # --- KASHMIRI (کٲشُر + Roman Kashmiri) ---
    {
        "language": "kashmiri",
        "term": "وال ژھُن / wal tshun / mas tshun",
        "aliases": ["وال ژھُن", "ماس ژھُن", "وال گژھن", "wal tshun", "mas tshun", "baal tshun", "mas gasan", "wal gasan"],
        "intent": "hair-fall",
        "meaning": "Hair fall / hair shedding",
        "hint": "ماس ژھُنک صحیح وجہ ڈاکٹر چینا لانگر سۭتۍ معائنہ کرنہٕ پتہٕ پتہ لگان چھُ۔",
        "reviewStatus": "draft",
    },
    {
        "language": "kashmiri",
        "term": "خارش / کَش / kharish / kash",
        "aliases": ["خارش", "کَش", "زِلدس خارش", "کھُجلی", "kharish", "kash chhu", "zildas kharish", "masla zild"],
        "intent": "itching-allergy",
        "meaning": "Skin itching, rash, or allergy",
        "hint": "خارش یا زِلدک الرجی خاطرٕ ماہرِ جلدس نِش معائنہ کرُن بہتر چھُ۔",
        "reviewStatus": "draft",
    },
    {
        "language": "kashmiri",
        "term": "دانہٕ / پھُنسی / daane",
        "aliases": ["دانہٕ", "بُتھس دانہٕ", "پھُنسی", "buthas daane", "buth te daane", "daane gasan"],
        "intent": "acne",
        "meaning": "Facial pimples / acne",
        "hint": "بُتھس پٮ۪ٹھ دانن خاطرٕ توہہِ ہٮ۪کو آستھا ہٕنٛز شائع گائیڈ پٔرِتھ۔",
        "reviewStatus": "draft",
    },
    {
        "language": "kashmiri",
        "term": "داغ / جھائیاں / daag",
        "aliases": ["داغ", "کٲلۍ داغ", "بُتھس داغ", "kael daag", "buthas daag", "siyaah daag"],
        "intent": "pigmentation",
        "meaning": "Pigmentation / dark spots / melasma",
        "hint": "بُتھس پٮ۪ٹھ داغ یا میلاسما خاطرٕ ڈاکٹر صٲبس نِش صلاح نِیُن بہتر چھُ۔",
        "reviewStatus": "draft",
    },
    {
        "language": "kashmiri",
        "term": "داد / فنگل / daad",
        "aliases": ["داد", "فنگل", "انفیکشن", "fungal infection", "daad chhu"],
        "intent": "fungal-infection",
        "meaning": "Fungal infection / ringworm",
        "hint": "داد یا فنگل انفیکشنک صحیح معائنہ ماہرِ جلد کران چھُ۔",
        "reviewStatus": "draft",
    },
    {
        "language": "kashmiri",
        "term": "شُرٮ۪ن ہٕنٛز زِلد / shuryn hanz zild",
        "aliases": ["شُرٮ۪ن ہٕنٛز زِلد", "شُرِس خارش", "shuryn", "shuris", "bachas zild", "shuris kharish"],
        "intent": "paediatric",
        "meaning": "Children's / paediatric skin care",
        "hint": "شُرٮ۪ن ہٕنٛز زِلد نازُک آسان چھِ — ڈاکٹر چینا لانگر نِش معائنہ محفوظ چھُ۔",
        "reviewStatus": "draft",
    },
    {
        "language": "kashmiri",
        "term": "کلینک کتہِ چھُ / kati chhu clinic",
        "aliases": ["کتہِ چھُ", "کلینک کتہِ", "وَتھ", "نزدیک کلینک", "kati chhu", "kat chhu", "clinic kati", "wath", "nazdeek clinic"],
        "intent": "clinic-directions",
        "meaning": "Where is the clinic / directions / nearer clinic",
        "hint": "جموں منز چھِ آستھا سکن سینٹرک زٕ کلینک — کرن نگر تہٕ پلورا چوک۔",
        "reviewStatus": "draft",
    },
    {
        "language": "kashmiri",
        "term": "ملاقات / وقت / اپائنٹمنٹ / mulaqat",
        "aliases": ["ملاقات", "وقت", "اپائنٹمنٹ", "ڈاکٹر کۄتہِ وقتہٕ", "mulaqat", "waqt kya chhu", "appointment karun", "pagah"],
        "intent": "appointment-booking",
        "meaning": "Appointment request / clinic timing / tomorrow (pagah)",
        "hint": "بہٕ ہٮ۪کہٕ تُہٕنٛز اپائنٹمنٹ درخواست تیار کٔرِتھ — ریسیپشن وقت پکہٕ کرِ۔",
        "reviewStatus": "draft",
    },
    {
        "language": "kashmiri",
        "term": "فیس کۭژاہ چھِ / fees kootah chhi",
        "aliases": ["فیس کۭژاہ", "فیس", "پونٛسہٕ", "fees kootah", "kootah fees", "kootah paise"],
        "intent": "fees-policy",
        "meaning": "Consultation fee & follow-up policy",
        "hint": "مشاورٕ فیس ₹500 چھِ تہٕ یِہوے مسئلہٕ خاطرٕ 10 دۄہن اندر اکھ فالو اپ شٲمل چھُ۔",
        "reviewStatus": "draft",
    },
]


def get_live_localities() -> list[dict[str, Any]]:
    """Returns verified default Jammu localities merged with live published Wagtail overrides."""
    merged: dict[str, dict[str, Any]] = {
        item["slug"]: {
            "slug": item["slug"],
            "name": item["name"],
            "branch": item["branch"],
            "aliases": list(item["aliases"]),
            "note": item["note"],
            "source": "verified_default",
        }
        for item in DEFAULT_JAMMU_LOCALITIES
    }
    try:
        for rec in JammuLocalityRecommendation.objects.filter(live=True, is_active=True).order_by("sort_order", "name"):
            merged[rec.slug] = {
                "slug": rec.slug,
                "name": rec.name,
                "branch": rec.recommended_branch,
                "aliases": rec.alias_list(),
                "note": (rec.guidance_note or "").strip(),
                "source": "wagtail_cms",
            }
    except Exception:
        pass
    return list(merged.values())


def get_live_regional_terms(request=None) -> list[dict[str, Any]]:
    """Returns default regional glossary merged with live published Wagtail RegionalLanguageTerm snippets."""
    items: list[dict[str, Any]] = [
        {
            "language": t["language"],
            "term": t["term"],
            "aliases": list(t["aliases"]),
            "intent": t["intent"],
            "meaning": t["meaning"],
            "hint": t["hint"],
            "url": "",
            "reviewStatus": t["reviewStatus"],
            "source": "verified_default",
        }
        for t in DEFAULT_REGIONAL_TERMS
    ]
    try:
        for rec in (
            RegionalLanguageTerm.objects.filter(live=True, is_active=True)
            .select_related("linked_page")
            .order_by("language", "sort_order", "term")
        ):
            linked_url = ""
            if rec.linked_page and rec.linked_page.live:
                linked_url = rec.linked_page.get_url(request=request) or ""
            items.insert(0, {
                "language": rec.language,
                "term": rec.term,
                "aliases": rec.alias_list(),
                "intent": rec.canonical_intent,
                "meaning": rec.english_meaning,
                "hint": (rec.regional_response_hint or "").strip(),
                "url": linked_url,
                "reviewStatus": rec.review_status,
                "source": "wagtail_cms",
            })
    except Exception:
        pass
    return items
