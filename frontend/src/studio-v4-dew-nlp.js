/**
 * Derma Dew — Multilingual Normalisation, Devanagari Mapping & Indian Phonetic Matcher (Phase 6.4)
 *
 * Handles:
 * - Indian English, Hindi (Devanagari), Romanised Hindi & Hinglish.
 * - Common Indian speech-to-text spellings & pronunciations (Melazma, Palora, Amphala, Lazr hair redction).
 * - Word-boundary safe matching, phonetic skeletons & bounded Levenshtein distance.
 */

const DEVANAGARI_RE = /[\u0900-\u097F]/;

/**
 * Maps common Hindi Devanagari phrases/words (including speech recognition variants)
 * into clean ASCII English/Hinglish search & intent concepts so the engine understands
 * Hindi voice and text natively without needing any external translation API.
 */
const DEVANAGARI_MAP = [
  // Greetings & small talk
  [/नमस्ते|नमस्कार|प्रणाम/g, ' namaste '],
  [/हेलो|हैलो|हाय/g, ' hello '],
  [/कैसे हो|कैसे हैं|कैसी हो/g, ' how are you '],
  [/धन्यवाद|शुक्रिया|थैंक्स|थैंक यू/g, ' thank you '],
  [/तुम्हारा नाम|आपका नाम|नाम क्या/g, ' whats your name '],
  [/क्या कर सकते|मदद कर सकते/g, ' what can you do '],
  [/मज़ाक|चुटकुला|जोक/g, ' tell me a short joke '],
  [/दिलचस्प|रोचक/g, ' tell me something interesting '],
  [/दोबारा|फिर से|रिपीट/g, ' repeat your answer '],
  [/सरल|आसान भाषा|समझ नहीं/g, ' explain more simply '],
  [/पहले क्या पूछा/g, ' what did i ask earlier '],

  // Safe website navigation commands in Hindi
  [/होम\s*पेज|मुख्य पृष्ठ|शुरुआत/g, ' go to homepage '],
  [/नीचे स्क्रॉल|नीचे जाओ|नीचे करो/g, ' scroll down '],
  [/ऊपर स्क्रॉल|ऊपर जाओ|ऊपर करो/g, ' scroll up '],
  [/पीछे जाओ|वापस जाओ/g, ' go back '],
  [/पढ़कर सुनाओ|पढ़ कर सुनाओ|इसे पढ़ो/g, ' read this section aloud '],
  [/बोलना बंद|चुप हो|आवाज़ बंद|आवाज बंद/g, ' stop speaking '],
  [/असिस्टेंट बंद|चैट बंद|इसे बंद करो/g, ' close the assistant '],
  [/एनीमेशन बंद|मोशन बंद|हलचल बंद/g, ' pause animations '],
  [/टेक्स्ट बड़ा|अक्षर बड़े|बड़ा करो|फ़ॉन्ट बड़ा/g, ' make the text bigger '],
  [/टेक्स्ट छोटा|अक्षर छोटे/g, ' make the text smaller '],

  // Clinic locations, doctor, fees, timings, booking
  [/पलौरा|पलोरा|पलोर/g, ' paloura '],
  [/करण\s*नगर|करन\s*नगर/g, ' karan nagar '],
  [/अम्फल्ला|अम्फाला|अंफल्ला/g, ' amphalla '],
  [/जम्मू/g, ' jammu '],
  [/क्लिनिक|क्लीनिक|अस्पताल|शाखा/g, ' clinic '],
  [/समय|टाइमिंग|टाइम|कब खुलता|कितने बजे/g, ' timings '],
  [/पता|एड्रेस|लोकेशन|कहाँ है|कहां है|रास्ता/g, ' address '],
  [/फीस|फ़ीस|शुल्क|खर्चा|चार्ज|कितने पैसे|कितना पैसा/g, ' fees '],
  [/फॉलो\s*अप|फ़ॉलो\s*अप|दोबारा दिखाना/g, ' follow up policy '],
  [/अपॉइंटमेंट|अपाइंटमेंट|बुक|बुकिंग|मिलने का समय/g, ' book appointment '],
  [/फॉर्म|फ़ॉर्म/g, ' form '],
  [/डॉक्टर|डॉ\.|चिकित्सक/g, ' doctor '],
  [/चीना|चिना/g, ' cheena '],
  [/लंगर|लांगर/g, ' langer '],
  [/प्रोफ़ाइल|प्रोफाइल/g, ' profile '],
  [/लेख|जर्नल|ब्लॉग|पढ़ना/g, ' journal '],

  // Clinical guardrail terms in Hindi
  [/दवाई|दवा|गोली|क्रीम बताओ|मलहम|इलाज बताओ|कौन सी क्रीम|क्या लगाऊं|क्या लगाऊँ/g, ' prescribe medicine cream '],
  [/फोटो भेज|तस्वीर भेज/g, ' send photo '],

  // Skin & hair conditions/treatments in Hindi
  [/मुंहासे|मुहासे|पिंपल्स|पिंपल|दाने|फोड़े/g, ' acne '],
  [/दाग|निशान|गड्ढे/g, ' acne scars '],
  [/झाइयां|झाइयाँ|झाई|मेलाज्मा|मेलास्मा/g, ' melasma '],
  [/कालापन|धब्बे|पिगमेंटेशन/g, ' pigmentation '],
  [/बाल\s*झड़ना|बालों\s*का\s*झड़ना|बाल\s*गिरना|बाल\s*टूटना/g, ' hair fall '],
  [/हेयर\s*ट्रांसप्लांट|गंजापन/g, ' hair transplant '],
  [/रूसी|डैंड्रफ/g, ' dandruff '],
  [/दाद|फंगल|संक्रमण|इंफेक्शन/g, ' fungal infection '],
  [/खुजली|एलर्जी|एलर्गी|चकत्ते/g, ' itching allergy '],
  [/सफेद\s*दाग|विटिलिगो/g, ' vitiligo '],
  [/सोरायसिस/g, ' psoriasis '],
  [/एक्जिमा|एक्ज़िमा/g, ' eczema '],
  [/लेजर|लेज़र/g, ' laser '],
  [/अनचाहे\s*बाल|बाल\s*हटाना/g, ' laser hair reduction '],
  [/बच्चों|बच्चे|शिशु/g, ' paediatric '],
  [/मस्सा|मस्से|तिल/g, ' wart mole '],
  [/नाखून/g, ' ingrown toenail '],
  [/खोलो|दिखाओ|ले चलो|जाओ|गाइड|पेज/g, ' open '],
];

const ROMANISED_HINDI_RE =
  /\b(namaste|shukriya|dhanyawad|kya|kitna|kitni|kahan|kab|kaise|batao|dikhao|kholo|muhase|muhanse|baal|jhadna|jhaiya|daad|khujli|daag|dhabbe|safed|dawai|dawa|kharcha|samay|pata|rasta|chutkula)\b/i;

export function hasDevanagari(text) {
  return DEVANAGARI_RE.test(String(text || ''));
}

export function detectReplyLanguage(rawQuery, preferredLang = 'en-IN') {
  if (hasDevanagari(rawQuery)) return 'hi-IN';
  if (preferredLang === 'hi-IN') return 'hi-IN';
  return 'en-IN';
}

export function isHinglish(rawQuery) {
  return ROMANISED_HINDI_RE.test(String(rawQuery || ''));
}

/**
 * Converts Devanagari Hindi & noisy speech punctuation into normalized Latin search text
 * while preserving original text for display.
 */
export function normaliseMultilingualText(rawQuery) {
  let out = String(rawQuery || '').trim();
  if (hasDevanagari(out)) {
    for (const [pattern, replacement] of DEVANAGARI_MAP) {
      out = out.replace(pattern, replacement);
    }
  }
  return out.replace(/\s+/g, ' ').trim();
}

/**
 * Lightweight Indian-English / Hinglish phonetic canonicaliser:
 * Maps common speech/typing variations (melazma->melasma, palora->paloura,
 * amphala->amphalla, lazr->laser, redction->reduction) to comparable phonetic forms.
 */
export function phoneticKey(word) {
  let w = String(word || '')
    .toLowerCase()
    .replace(/[^a-z0-9]/g, '');
  if (w.length < 3) return w;
  w = w
    .replace(/ph/g, 'f')
    .replace(/ck/g, 'k')
    .replace(/qu/g, 'k')
    .replace(/x/g, 'ks')
    .replace(/z/g, 's')
    .replace(/ee/g, 'i')
    .replace(/oo/g, 'u')
    .replace(/ou/g, 'o')
    .replace(/au/g, 'o')
    .replace(/aa/g, 'a')
    .replace(/([a-z])\1+/g, '$1');
  return w;
}

/** Consonant skeleton for handling dropped vowels from speech/typos (e.g., redction vs reduction, lazr vs laser). */
export function consonantSkeleton(word) {
  const pk = phoneticKey(word);
  if (pk.length < 4) return pk;
  return pk[0] + pk.slice(1).replace(/[aeiou]/g, '');
}

export function editDistance(a, b) {
  if (a === b) return 0;
  const al = a.length;
  const bl = b.length;
  if (Math.abs(al - bl) > 2) return 3;
  const prev = new Array(bl + 1);
  const curr = new Array(bl + 1);
  for (let j = 0; j <= bl; j++) prev[j] = j;
  for (let i = 1; i <= al; i++) {
    curr[0] = i;
    let rowMin = curr[0];
    for (let j = 1; j <= bl; j++) {
      const cost = a[i - 1] === b[j - 1] ? 0 : 1;
      curr[j] = Math.min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost);
      if (curr[j] < rowMin) rowMin = curr[j];
    }
    if (rowMin > 2) return 3;
    for (let j = 0; j <= bl; j++) prev[j] = curr[j];
  }
  return prev[bl];
}

/**
 * Word-boundary + phonetic + typo matcher that strictly ignores short words (< 3 chars)
 * to eliminate false substring collisions (e.g. "it" in "dermatitis").
 */
export function fuzzyWordMatch(haystackWords, token) {
  if (!token || token.length < 3) return false;
  const pkTok = phoneticKey(token);
  const skTok = consonantSkeleton(token);
  const maxDist = token.length >= 7 ? 2 : 1;

  for (const w of haystackWords) {
    if (w.length < 3) continue;
    if (w === token) return true;
    const pkW = phoneticKey(w);
    if (pkW === pkTok) return true;
    if (skTok.length >= 3 && consonantSkeleton(w) === skTok && Math.abs(w.length - token.length) <= 2) {
      return true;
    }
    if (token.length >= 5 && w.length >= 5 && Math.abs(pkW.length - pkTok.length) <= maxDist) {
      if (editDistance(pkW, pkTok) <= maxDist) return true;
    }
  }
  return false;
}
