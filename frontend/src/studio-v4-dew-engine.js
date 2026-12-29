/**
 * Derma Dew — Modular Multilingual Conversational & Navigation Engine (Phase 6.4)
 *
 * Architecture:
 * - Conversational intelligence layer (small talk, fun facts, jokes, repeat, simplify, session recall).
 * - Safe allowlisted website navigation & accessibility command detector (English & Hindi).
 * - Multilingual normalisation & Indian phonetic/typo matching (Indian English, Devanagari Hindi, Hinglish).
 * - Deterministic Wagtail CMS provider for verified clinic truth (zero paid AI APIs, zero external transmission).
 * - Pluggable `provider` contract ready for an optional future local/authorized LLM adapter.
 */

import {
  normaliseMultilingualText,
  detectReplyLanguage,
  phoneticKey,
  editDistance,
  fuzzyWordMatch,
} from './studio-v4-dew-nlp.js';
import {
  createBookingStateMachine,
  extractConcern,
  extractPatientRelationship,
  getSharedAppointmentCore,
  SENSITIVE_MEDICAL_CONDITION_RE,
  extractConsultationContextFromUtterance,
} from './studio-v4-dew-booking.js';
import { createConversationOrchestrator, isClientCardCompatible } from './studio-v4-dew-orchestrator.js';
import { trackDewEvent } from './studio-v4-dew-analytics.js';
import {
  detectRegionalLanguage,
  detectLanguageSwitchCommand,
  matchJammuLocality,
  buildLocalityRecommendationResponse,
  extractLiveRoutingRequest,
  formatLiveRouteResponse,
  matchRegionalGlossaryTerm,
  cardsForRegionalIntent,
  CURRENT_LOCATION_INTENT_RE,
  UNSPECIFIED_CLINIC_SELECTION_RE,
} from './studio-v4-dew-localities.js';

const DIRECT_CONTACT_INTENT_RE =
  /\b(can\s+i\s+call|could\s+i\s+call|call\s+(?:you|clinic|reception|the\s+clinic|aastha|now|directly)|phone\s+number|contact\s+number|mobile\s+number|reception\s+number|talk\s+to\s+(?:reception|someone|clinic)|speak\s+to\s+(?:reception|someone|clinic)|whatsapp\s+(?:number|reception|you|clinic|directly)|how\s+(?:do\s+i|to)\s+(?:call|contact|reach\s+reception))\b|फ़ोन\s*नंबर|कॉल\s*कर/i;

const DETERMINISTIC_POLICY_INTENT_RE =
  /\b(consultation\s+fee|consult\s+fee|how\s+much\s+(?:is|for)\s+(?:a\s+|the\s+)?(?:consultation|visit|appointment|checkup)|fees?\s+(?:and|&)\s+follow[\s-]?up|follow[\s-]?up\s+(?:policy|visit|included|covered|free|days?|window)|is\s+(?:a\s+)?follow[\s-]?up\s+(?:covered|included|free))\b|फीस\s*कितनी|फॉलो[\s-]?अप/i;

const URGENT_OR_INJURY_RE =
  /\b(hurt\s+(in\s+)?my\s+(leg|arm|hand|foot|knee|back|head|neck|ankle|shoulder|chest|stomach)|injured\s+my|broke\s+my|fractur\w*|sprain\w*|twisted\s+my\s+(ankle|knee|leg)|heavy\s+bleeding|won'?t\s+stop\s+bleeding|deep\s+cut|severe\s+burn|dog\s+bite|snake\s+bite|chest\s+pain|can'?t\s+breathe|trouble\s+breathing|shortness\s+of\s+breath|swollen\s+(lips|tongue|throat)|anaphylaxis|unconscious|fainted|seizure|bleeding\s+mole|rapidly\s+(growing|changing)\s+(mole|spot)|suicid\w*|emergency|पैर\s*में\s*चोट|चोट\s*लग\s*गई|खून\s*बह\s*रहा|सांस\s*लेने\s*में\s*तकलीफ)\b/i;

const CLINICAL_GUARDRAIL_RE =
  /\b(diagnos\w*|prescrib\w*|medicine|medicines|tablet|tablets|capsule|antibiotic|steroid|dawai|dawa|goli|malham|ilaj\s+batao|cream\s+(should|can|for\s+my)|ointment\s+for|what\s+should\s+i\s+(use|apply|take)|which\s+(laser|peel|treatment|cream|shampoo|serum)\s+is\s+best\s+for\s+me|best\s+for\s+my|am\s+i\s+(a\s+candidate|suitable)|suitab\w*|can\s+i\s+send\s+(a\s+)?(photo|pic|picture|image)|upload\s+(a\s+)?(photo|pic|image)|send\s+photo|look\s+at\s+my\s+(photo|skin|rash)|confirm\s+(my\s+)?(appointment|slot|booking)|book\s+my\s+slot|is\s+this\s+(cancer|fungal|ringworm|eczema|psoriasis|melasma|vitiligo|herpes|infection)|cure\s+my|dosage|side\s+effects?\s+for\s+me)\b/i;

const SYNONYMS = {
  pimple: ['acne', 'papules', 'pustules'],
  pimples: ['acne', 'papules', 'pustules'],
  muhase: ['acne'],
  muhanse: ['acne'],
  daane: ['acne'],
  zit: ['acne'],
  zits: ['acne'],
  breakout: ['acne'],
  breakouts: ['acne'],
  jhaiya: ['melasma', 'pigmentation'],
  jhaiyan: ['melasma', 'pigmentation'],
  melazma: ['melasma'],
  spots: ['pigmentation', 'freckles', 'sun damage', 'melasma'],
  daag: ['pigmentation', 'acne scar', 'melasma'],
  dhabbe: ['pigmentation', 'melasma', 'freckles'],
  nishan: ['acne scar', 'post-acne', 'pigmentation'],
  kalapan: ['pigmentation', 'melasma', 'dark circles'],
  safed: ['vitiligo', 'white hair'],
  dark: ['pigmentation', 'melasma', 'post-acne', 'dark circles'],
  marks: ['acne scar', 'post-acne', 'pigmentation'],
  scar: ['acne scar', 'keloid', 'mnrf', 'fractional co2'],
  scars: ['acne scar', 'keloid', 'mnrf', 'fractional co2'],
  pits: ['acne scar', 'mnrf', 'fractional co2'],
  baal: ['hair fall', 'hair transplant', 'alopecia', 'dandruff'],
  jhadna: ['hair fall', 'alopecia'],
  ganjapan: ['hair transplant', 'hair fall', 'alopecia'],
  balding: ['hair fall', 'hair transplant', 'alopecia'],
  bald: ['hair fall', 'hair transplant', 'alopecia'],
  thinning: ['hair fall', 'prp', 'gfc'],
  shedding: ['hair fall'],
  dandruff: ['dandruff', 'seborrhoeic', 'scalp'],
  rusi: ['dandruff', 'seborrhoeic'],
  dad: ['fungal', 'ringworm'],
  daad: ['fungal', 'ringworm'],
  ringworm: ['fungal'],
  khujli: ['itching', 'eczema', 'scabies', 'allergy', 'fungal'],
  itch: ['itching', 'eczema', 'allergy', 'urticaria', 'scabies'],
  itchy: ['itching', 'eczema', 'dandruff', 'scabies'],
  rash: ['eczema', 'allergy', 'fungal', 'urticaria', 'psoriasis'],
  hives: ['urticaria', 'allergy'],
  white: ['vitiligo', 'white hair', 'grey hair', 'electrolysis'],
  grey: ['white hair', 'grey hair', 'electrolysis'],
  gray: ['white hair', 'grey hair', 'electrolysis'],
  botox: ['botulinum toxin', 'dermal fillers'],
  filler: ['dermal fillers', 'botulinum toxin'],
  fillers: ['dermal fillers', 'botulinum toxin'],
  wrinkles: ['botulinum toxin', 'hifu', 'rf skin tightening'],
  aging: ['botulinum toxin', 'hifu', 'rf skin tightening', 'anti-ageing'],
  ageing: ['botulinum toxin', 'hifu', 'rf skin tightening'],
  sagging: ['hifu', 'rf skin tightening'],
  tightening: ['hifu', 'rf skin tightening'],
  ultrasound: ['hifu'],
  facial: ['hydrafacial', 'medifacial', 'chemical peel'],
  glow: ['hydrafacial', 'chemical peel', 'q-switched'],
  tattoo: ['tattoo removal', 'q-switched'],
  mole: ['mole', 'skin tag', 'wart'],
  massa: ['wart', 'skin tag', 'mole'],
  warts: ['wart', 'molluscum'],
  tags: ['skin tag'],
  child: ['paediatric', 'children'],
  children: ['paediatric'],
  bacha: ['paediatric'],
  bachon: ['paediatric'],
  baby: ['paediatric'],
  kid: ['paediatric'],
  kids: ['paediatric'],
  nail: ['ingrown toenail', 'nail surgery'],
  toenail: ['ingrown toenail'],
  foot: ['corn', 'ingrown toenail', 'fungal'],
  sweat: ['hyperhidrosis', 'excessive sweating'],
  sweating: ['hyperhidrosis'],
  stretch: ['stretch marks'],
  keloid: ['keloid', 'hypertrophic'],
  underarm: ['laser hair reduction', 'hyperhidrosis'],
  unwanted: ['laser hair reduction', 'electrolysis'],
  fee: ['policy', 'consultation', '500'],
  fees: ['policy', 'consultation', '500'],
  kitna: ['policy', 'consultation', '500'],
  kitni: ['policy', 'consultation', '500'],
  kharcha: ['policy', 'consultation', '500'],
  cost: ['policy', 'consultation', '500'],
  charges: ['policy', 'consultation', '500'],
  price: ['policy', 'consultation', '500'],
  followup: ['policy', 'follow-up', '10 days'],
  timings: ['clinic', 'hours', 'karan nagar', 'paloura'],
  timing: ['clinic', 'hours', 'karan nagar', 'paloura'],
  samay: ['clinic', 'hours', 'karan nagar', 'paloura'],
  kab: ['clinic', 'hours'],
  hours: ['clinic', 'karan nagar', 'paloura'],
  open: ['clinic', 'hours'],
  khula: ['clinic', 'hours'],
  nearest: ['clinic', 'karan nagar', 'paloura', 'directions'],
  near: ['clinic', 'karan nagar', 'paloura', 'directions'],
  kahan: ['clinic', 'karan nagar', 'paloura', 'directions'],
  pata: ['clinic', 'karan nagar', 'paloura', 'directions'],
  rasta: ['clinic', 'karan nagar', 'paloura', 'directions'],
  address: ['clinic', 'karan nagar', 'paloura', 'directions'],
  location: ['clinic', 'karan nagar', 'paloura'],
  locations: ['clinic', 'karan nagar', 'paloura'],
  directions: ['clinic', 'karan nagar', 'paloura'],
  map: ['clinic', 'karan nagar', 'paloura'],
  amphalla: ['karan nagar'],
  amphala: ['karan nagar'],
  palora: ['paloura'],
  doctor: ['dr cheena langer', 'physician'],
  dermatologist: ['dr cheena langer', 'physician'],
  cheena: ['dr cheena langer'],
  langer: ['dr cheena langer'],
  publications: ['dr cheena langer', 'selected work'],
  book: ['appointment', 'request', 'whatsapp', 'reception'],
  appointment: ['booking', 'request', 'policy', 'whatsapp'],
  visit: ['booking', 'clinic', 'policy'],
  whatsapp: ['booking', 'reception'],
  phone: ['reception', 'call'],
  contact: ['reception', 'call'],
};

const GROUP_LABELS = {
  acne: 'Acne & scar care',
  pigment: 'Pigmentation & sun care',
  hair: 'Hair & scalp care',
  laser: 'Laser & light dermatology',
  aesthetic: 'Aesthetic dermatology',
  medical: 'Medical dermatology',
};

const STOP_WORDS = new Set([
  'the', 'and', 'for', 'with', 'about', 'what', 'where', 'when', 'how', 'can', 'you',
  'your', 'this', 'that', 'from', 'have', 'want', 'need', 'please', 'tell', 'show',
  'find', 'help', 'info', 'information', 'does', 'there', 'here', 'into', 'some',
  'any', 'all', 'are', 'get', 'see', 'look', 'looking', 'would', 'like', 'know',
  'read', 'guide', 'page', 'much', 'which', 'hai', 'kya', 'mein', 'ka', 'ki', 'ke',
  'aastha', 'skin', 'centre', 'center', 'jammu', 'do', 'is', 'in', 'on', 'to', 'of', 'me',
  'it', 'its', 'at', 'an', 'or', 'be', 'as', 'by', 'if', 'my', 'up', 'so', 'no', 'we', 'he', 'she',
  'take', 'open', 'go', 'profile', 'form', 'treatment', 'treatments', 'should', 'could', 'must', 'need',
]);

const ADMIN_TOKENS = new Set([
  'clinic', 'clinics', 'branch', 'branches', 'karan', 'nagar', 'amphalla', 'amphala', 'paloura', 'palora', 'chowk',
  'address', 'direction', 'directions', 'map', 'maps', 'timing', 'timings', 'hours', 'open',
  'nearest', 'near', 'phone', 'call', 'reception', 'contact', 'location', 'locations',
  'fee', 'fees', 'feess', 'cost', 'charge', 'charges', 'price', '500', 'follow', 'followup', 'policy',
  'bring', 'prepare', 'preparation', 'evening', 'morning', 'afternoon', 'sunday', 'saturday', 'today', 'tomorrow',
  'book', 'booking', 'appointment', 'request', 'whatsapp', 'slot', 'schedule', 'visit',
  'doctor', 'dr', 'cheena', 'langer', 'dermatologist', 'qualification', 'publications',
  'consultation', 'consult', 'kitna', 'kitni', 'kharcha', 'samay', 'kab', 'khula', 'kahan', 'pata', 'rasta',
]);

const INTERESTING_FACTS = {
  en: [
    'Here is a neat skin fact: your skin is your body’s largest organ, renewing its outer surface layers naturally every few weeks! Want to explore our Skin Journal for more everyday skin science?',
    'Fun fact: even on cloudy days in Jammu, ultraviolet rays still reach our skin — which is why dermatologists talk about daily sun protection! Would you like to browse our pigmentation or Skin Journal guides?',
    'Did you know your skin barrier holds natural lipids that keep moisture in and everyday irritants out? Gentle cleansing helps protect it. Want to read one of Dr. Langer’s educational articles?',
  ],
  hi: [
    'एक रोचक जानकारी: त्वचा हमारे शरीर का सबसे बड़ा अंग है और इसकी ऊपरी परत हर कुछ हफ़्तों में प्राकृतिक रूप से नई होती रहती है! क्या आप हमारे स्किन जर्नल के लेख देखना चाहेंगे?',
    'क्या आप जानते हैं कि बादल वाले दिनों में भी सूरज की यूवी किरणें त्वचा तक पहुँचती हैं? आप हमारे पिगमेंटेशन या स्किन जर्नल गाइड पढ़ सकते हैं।',
  ],
};

const SHORT_JOKES = {
  en: [
    'Why did the sunscreen go to school? Because it wanted to stay SPF-smart! Need help finding a guide or clinic hours?',
    'What did one healthy skin cell say to the other? “Keep glowing, we’ve got this covered!” What can I help you look up today?',
    'Why do dermatologists love calm routines? Because they don’t like things getting under anyone’s skin! How can I help you explore Aastha?',
  ],
  hi: [
    'एक छोटा सा चुटकुला: सनस्क्रीन हमेशा धूप में भी खुश क्यों रहती है? क्योंकि उसे हमेशा सही प्रोटेक्शन का भरोसा होता है! बताइए, मैं आज आपकी क्या मदद करूँ?',
    'एक स्वस्थ त्वचा ने दूसरी से क्या कहा? “मुस्कुराते रहो, ग्लो अपने आप आएगा!” आज आप किस विषय के बारे में जानना चाहेंगे?',
  ],
};

let factIdx = 0;
let jokeIdx = 0;

function cleanSummary(summary, group) {
  const text = String(summary || '').trim();
  if (!text || /^Dermatologist-led assessment and personalised care for /i.test(text)) {
    return GROUP_LABELS[group] || 'Published dermatology guide';
  }
  return text;
}

function tokenize(str) {
  return String(str || '')
    .toLowerCase()
    .split(/[^a-z0-9₹]+/)
    .filter(Boolean);
}

function singularize(w) {
  return w.length >= 4 && w.endsWith('s') && !w.endsWith('ss') && !w.endsWith('is') ? w.slice(0, -1) : w;
}

export function buildOpeningMessage(context, lang = 'en-IN') {
  const isHi = lang === 'hi-IN';
  const { pageFamily, pageTitle, clinicSlug, is404, isSearch, chapters = [], hasFolio = false } = context;

  if (isHi) {
    return {
      mood: 'greeting',
      lang: 'hi-IN',
      text: 'नमस्ते! मैं डर्मा ड्यू हूँ — आस्था स्किन सेंटर का आपका सहायक। आप बोलकर या लिखकर त्वचा, बाल, डॉ. चीना लंगर, जम्मू क्लिनिक, परामर्श शुल्क या पेज नेविगेशन के बारे में पूछ सकते हैं!',
      followUps: [
        { label: 'परामर्श शुल्क (₹500)', query: 'परामर्श शुल्क कितना है' },
        { label: 'जम्मू क्लिनिक समय', query: 'क्लिनिक का समय क्या है' },
        { label: 'मुंहासे और दाग', query: 'मुंहासे और दाग' },
        { label: 'बाल झड़ना', query: 'बाल झड़ना' },
      ],
    };
  }

  if (is404) {
    return {
      mood: 'curious',
      lang: 'en-IN',
      text: "Oops — this page seems to have wandered off! Tell me or speak what you were looking for and I'll lead you straight to the right Aastha guide or clinic.",
      followUps: [
        { label: 'Explore patient concerns', intent: 'concerns' },
        { label: 'Browse 52 treatments', intent: 'treatments' },
        { label: 'Find a Jammu clinic', intent: 'clinics' },
        { label: 'Fees & booking', intent: 'policy' },
      ],
    };
  }

  if (isSearch) {
    return {
      mood: 'greeting',
      lang: 'en-IN',
      text: "Hi! Ask or speak in your own words — even everyday terms like “acne scars”, “baal jhadna”, “jhaiya”, or “fees” — and I'll gather the matching published guides for you.",
      followUps: [
        { label: 'Popular concerns', intent: 'concerns' },
        { label: 'Key treatments', intent: 'treatments' },
        { label: 'Skin Journal', intent: 'journal' },
        { label: 'Jammu clinics', intent: 'clinics' },
      ],
    };
  }

  if ((pageFamily === 'treatment' || pageFamily === 'article') && chapters.length) {
    const folioChip = hasFolio ? [{ label: 'Open Clinical Folio', intent: 'folio' }] : [];
    return {
      mood: 'greeting',
      lang: 'en-IN',
      text: `You're reading “${pageTitle}”. Want to jump to a chapter, read this section aloud, open the Clinical Folio, or check consultation fees?`,
      followUps: [
        { label: 'Chapters on this page', intent: 'chapters' },
        ...folioChip,
        { label: 'Read this section aloud', query: 'read this section aloud' },
        { label: 'Fees & 10-day follow-up', intent: 'policy' },
      ],
    };
  }

  if (pageFamily === 'doctor') {
    return {
      mood: 'greeting',
      lang: 'en-IN',
      text: "Welcome! You're viewing Dr. Cheena Langer's profile. I can pull up her publications and talks, clinic consultation slots, or consultation policy.",
      followUps: [
        { label: 'Publications & talks', intent: 'doctor' },
        { label: 'Consultation hours', intent: 'clinics' },
        { label: 'Fee & follow-up policy', intent: 'policy' },
        { label: 'Explore treatments', intent: 'treatments' },
      ],
    };
  }

  if (pageFamily === 'locations' || pageFamily === 'location' || clinicSlug) {
    const branchNote =
      clinicSlug === 'karan-nagar'
        ? "You're viewing the Karan Nagar / Amphalla branch. "
        : clinicSlug === 'paloura'
          ? "You're viewing the Paloura Chowk branch. "
          : '';
    return {
      mood: 'greeting',
      lang: 'en-IN',
      text: `${branchNote}I can help you compare Jammu branches, open Google Maps directions, check Dr. Langer's consultation slots, or prepare your visit.`,
      followUps: [
        { label: 'Compare both clinics', intent: 'clinics' },
        { label: 'Fees & what to bring', intent: 'policy' },
        { label: 'Prepare a request', intent: 'booking' },
        { label: 'Meet Dr. Langer', intent: 'doctor' },
      ],
    };
  }

  if (pageFamily === 'booking' || pageFamily === 'contact') {
    return {
      mood: 'greeting',
      lang: 'en-IN',
      text: "Hi! Need a little help preparing your visit? I can share the ₹500 consultation fee, 10-day follow-up policy, clinic timings, or what to bring along.",
      followUps: [
        { label: 'Fee & 10-day follow-up', intent: 'policy' },
        { label: 'How WhatsApp request works', intent: 'booking' },
        { label: 'Branch hours & maps', intent: 'clinics' },
        { label: 'Browse skin concerns', intent: 'concerns' },
      ],
    };
  }

  if (pageFamily === 'journal') {
    return {
      mood: 'greeting',
      lang: 'en-IN',
      text: "Looking for something interesting to read? Ask about any topic and I'll suggest articles from The Skin Journal along with matching treatment guides.",
      followUps: [
        { label: 'All 10 journal articles', intent: 'journal' },
        { label: 'Patient concerns', intent: 'concerns' },
        { label: 'Treatment guides', intent: 'treatments' },
        { label: 'Meet the author', intent: 'doctor' },
      ],
    };
  }

  if (pageFamily === 'conditions' || pageFamily === 'treatments') {
    return {
      mood: 'greeting',
      lang: 'en-IN',
      text: "Not sure where to start? Type or tap the mic to tell me what you're noticing in English, Hindi, or Hinglish, and we'll explore together.",
      followUps: [
        { label: 'Browse 8 concern areas', intent: 'concerns' },
        { label: 'Popular treatment guides', intent: 'treatments' },
        { label: 'Jammu clinics & hours', intent: 'clinics' },
        { label: 'Fees & follow-up', intent: 'policy' },
      ],
    };
  }

  return {
    mood: 'greeting',
    lang: 'en-IN',
    text: "Hi! I'm Derma Dew, Aastha's friendly site companion. Type or tap the mic to ask about skin or hair concerns, clinics, fees, or say “take me to Paloura” or “make the text bigger”!",
    followUps: [
      { label: 'Browse skin & hair concerns', intent: 'concerns' },
      { label: 'Popular treatments', intent: 'treatments' },
      { label: 'Clinics & timings', intent: 'clinics' },
      { label: 'Consultation fees', intent: 'policy' },
      { label: 'Meet Dr. Cheena Langer', intent: 'doctor' },
    ],
  };
}

function buildPageNavigationResponse(context, index, isHi) {
  const { pageFamily, pageTitle, chapters = [], hasFolio = false } = context;

  if ((pageFamily === 'treatment' || pageFamily === 'article') && chapters.length) {
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi
        ? `“${pageTitle}” पेज के मुख्य भाग यहाँ हैं — किसी भी हिस्से पर जाने के लिए क्लिक करें:`
        : `Here are the sections inside “${pageTitle}” — click any chapter to jump straight there:`,
      cards: [
        ...chapters.map((c, idx) => ({
          badge: String(idx + 1).padStart(2, '0'),
          title: c.title,
          meta: 'Jump to section on this page',
          url: `#${c.anchor}`,
          inPage: true,
        })),
        ...(hasFolio
          ? [
              {
                badge: 'Folio',
                title: 'Before your consultation (Clinical Folio)',
                meta: 'Tick reading points & copy your consultation questions',
                url: '#guide-preparation',
                inPage: true,
              },
            ]
          : []),
      ],
      followUps: [
        { label: 'Read this section aloud', query: 'read this section aloud' },
        { label: 'Related guides', intent: 'related' },
        { label: 'Fees & 10-day follow-up', intent: 'policy' },
      ],
    };
  }

  if (pageFamily === 'home') {
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi
        ? 'होमपेज पर जल्दी जाने के लिए नीचे दिए गए सेक्शन चुनें:'
        : "Here's how to jump quickly around the homepage — or open one of our main directories:",
      cards: [
        { badge: 'On page', title: 'Concerns & treatments Atlas', meta: 'Explore skin & hair categories interactively', url: '#skin-atlas', inPage: true },
        { badge: 'On page', title: 'Featured treatment collection', meta: 'Interactive 6-pathway guide showcase', url: '#treatment-collection', inPage: true },
        { badge: 'On page', title: 'Jammu clinics & timings', meta: 'Compare Karan Nagar / Amphalla & Paloura', url: '#jammu-clinics', inPage: true },
        { badge: 'Directory', title: 'All 52 treatment guides', meta: 'Filter by medical, laser, hair & aesthetic care', url: '/treatments/' },
      ],
      followUps: [
        { label: 'Make the text bigger', query: 'make the text bigger' },
        { label: 'Pause animations', query: 'pause animations' },
        { label: 'Read this section aloud', query: 'read this section aloud' },
      ],
    };
  }

  return handleStructuredIntent('how-to', context, index, isHi);
}

/**
 * Safe Voice-Controlled Website Action Detector.
 * Recognises flexible natural phrasing in English and Hindi, resolves ambiguity safely,
 * and NEVER submits forms or initiates external communication automatically.
 */
function detectVoiceCommand(normLower, isHi, index) {
  // Never auto-submit forms or auto-send WhatsApp
  if (/\b(submit|send)\s+(my\s+)?(appointment|whatsapp|form|message|booking)\b/i.test(normLower)) {
    return {
      mood: 'reassure',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi
        ? 'मैं आपकी ओर से अपॉइंटमेंट फॉर्म या व्हाट्सऐप संदेश अपने आप नहीं भेजता — आप हमेशा खुद समीक्षा करके भेजते हैं। क्या मैं अपॉइंटमेंट पेज खोल दूँ?'
        : "For your privacy and safety, I never submit appointment forms or send WhatsApp messages automatically — you always review and send them yourself. Would you like me to open the appointment request form?",
      cards: [{ badge: 'Booking', title: 'Open appointment request form', meta: 'Review and send your WhatsApp draft yourself', url: '/book-appointment/' }],
      followUps: [
        { label: 'Open appointment form', query: 'open the appointment form' },
        { label: 'Check consultation fees', intent: 'policy' },
      ],
    };
  }

  // Stop speaking
  if (/\b(stop\s+(speaking|talking|reading|voice)|be\s+quiet|mute\s+voice|shut\s+up)\b/i.test(normLower)) {
    return {
      mood: 'acknowledge',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi ? 'ठीक है, मैंने बोलना बंद कर दिया है।' : 'Stopped speaking. Let me know whenever you need me!',
      silentReply: true,
      action: { type: 'stopSpeaking' },
    };
  }

  // Close assistant
  if (/\b(close\s+(the\s+)?(assistant|drawer|chat|derma\s+dew|this)|bye+|goodbye|exit\s+chat)\b/i.test(normLower)) {
    return {
      mood: 'greeting',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi ? 'अलविदा! जब भी ज़रूरत हो मुझे फिर से बुला लीजिएगा।' : 'Closing Derma Dew — tap me anytime you want to chat again!',
      silentReply: true,
      action: { type: 'closeAssistant' },
    };
  }

  // Read this section aloud
  if (/\b(read\s+(this|the)?\s*(section|page|part)?\s*(aloud|out\s+loud|to\s+me)|read\s+aloud)\b/i.test(normLower)) {
    return {
      mood: 'speaking',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi
        ? 'मैं इस पेज के मुख्य हिस्से को पढ़कर सुना रहा हूँ। रोकने के लिए ऊपर “Stop speaking” दबाएं।'
        : 'Reading this visible page section aloud now — tap “Stop speaking” anytime to pause.',
      silentReply: true, // readSection itself speaks the section cleanly
      action: { type: 'readSection' },
      followUps: [{ label: 'Stop speaking', query: 'stop speaking' }],
    };
  }

  // Scroll commands
  if (/\b(scroll\s+down|move\s+down|page\s+down)\b/i.test(normLower)) {
    return {
      mood: 'acknowledge',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi ? 'पेज को नीचे स्क्रॉल कर दिया है।' : 'Scrolled down for you!',
      action: { type: 'scroll', direction: 'down' },
      followUps: [
        { label: 'Scroll down more', query: 'scroll down' },
        { label: 'Scroll back up', query: 'scroll up' },
      ],
    };
  }
  if (/\b(scroll\s+up|move\s+up|page\s+up)\b/i.test(normLower)) {
    return {
      mood: 'acknowledge',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi ? 'पेज को ऊपर स्क्रॉल कर दिया है।' : 'Scrolled back up!',
      action: { type: 'scroll', direction: 'up' },
    };
  }
  if (/\b(scroll\s+to\s+(the\s+)?top|back\s+to\s+top)\b/i.test(normLower)) {
    return {
      mood: 'acknowledge',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi ? 'पेज के सबसे ऊपर पहुँच गए हैं।' : 'Back at the top of the page!',
      action: { type: 'scroll', direction: 'top' },
    };
  }

  // History back
  if (/^(go\s+back|previous\s+page|back\s+page|take\s+me\s+back)\b/i.test(normLower)) {
    return {
      mood: 'acknowledge',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi ? 'पिछले पेज पर वापस ले जा रहा हूँ।' : 'Taking you back to the previous page.',
      action: { type: 'historyBack' },
    };
  }

  // Pause / resume animations
  if (/\b(pause|stop|turn\s+off|disable)\s+(the\s+)?(animations?|motion)\b/i.test(normLower)) {
    return {
      mood: 'acknowledge',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi
        ? 'मैंने वेबसाइट की सभी एनीमेशन रोक दी हैं। आप कभी भी “Resume animations” कहकर इन्हें फिर चालू कर सकते हैं।'
        : 'Done — I have paused animations across the site. Say “resume animations” anytime to turn them back on.',
      accessibilityToggle: true,
      action: { type: 'motion', mode: 'pause' },
      followUps: [{ label: 'Resume animations', query: 'resume animations' }],
    };
  }
  if (/\b(resume|start|turn\s+on|enable)\s+(the\s+)?(animations?|motion)\b/i.test(normLower)) {
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi ? 'वेबसाइट की एनीमेशन फिर से चालू कर दी गई हैं।' : 'Animations are back on!',
      accessibilityToggle: true,
      action: { type: 'motion', mode: 'resume' },
    };
  }

  // Text size controls (elderly-friendly!)
  if (/\b(make\s+(the\s+)?text\s+(bigger|larger)|bigger\s+text|larger\s+text|increase\s+(text|font)\s*(size)?|zoom\s+in)\b/i.test(normLower)) {
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi
        ? 'मैंने पढ़ने के लिए टेक्स्ट को बड़ा कर दिया है। अगर और बड़ा या सामान्य करना हो तो नीचे चुनें।'
        : 'Done — I increased the reading text size across the page so it is easier to read.',
      action: { type: 'textSize', mode: 'bigger' },
      followUps: [
        { label: 'Make text even bigger', query: 'make the text bigger' },
        { label: 'Reset text size', query: 'reset text size' },
      ],
    };
  }
  if (/\b(make\s+(the\s+)?text\s+smaller|smaller\s+text|decrease\s+(text|font))\b/i.test(normLower)) {
    return {
      mood: 'acknowledge',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi ? 'टेक्स्ट का आकार थोड़ा छोटा कर दिया है।' : 'Reduced the text size a step.',
      action: { type: 'textSize', mode: 'smaller' },
      followUps: [{ label: 'Reset text size', query: 'reset text size' }],
    };
  }
  if (/\b(reset|normal|default)\s+(the\s+)?(text|font)\s*(size)?\b/i.test(normLower)) {
    return {
      mood: 'acknowledge',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi ? 'टेक्स्ट का आकार वापस सामान्य (100%) कर दिया गया है।' : 'Text size is back to normal (100%).',
      action: { type: 'textSize', mode: 'reset' },
    };
  }

  // Explicit navigation verb check (flexible natural phrasing — no rigid command syntax!)
  const hasNavVerb = /\b(take\s+me\s+to|go\s+to|open(\s+the)?|show(\s+me)?(\s+the)?|visit|navigate\s+to)\b/i.test(normLower);
  if (!hasNavVerb) return null;

  if (/\b(home\s*page|home|start\s+page)\b/i.test(normLower)) {
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi ? 'आपको होमपेज पर ले जा रहा हूँ!' : 'Taking you to the Aastha homepage now!',
      cards: [{ badge: 'Page', title: 'Aastha Skin Centre Homepage', meta: 'Opening /', url: '/' }],
      action: { type: 'navigate', url: '/' },
    };
  }

  if (/\b(appointment\s+form|booking\s+(page|form)|book\s+appointment)\b/i.test(normLower)) {
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi
        ? 'अपॉइंटमेंट अनुरोध फॉर्म खोल रहा हूँ — आप विवरण भरकर स्वयं समीक्षा करके भेज सकते हैं।'
        : 'Opening the appointment request form now — you can fill in your details and review before sending.',
      cards: [{ badge: 'Booking', title: 'Appointment Request Form', meta: 'Opening /book-appointment/', url: '/book-appointment/' }],
      action: { type: 'navigate', url: '/book-appointment/' },
    };
  }

  if (/\b(dr\.?\s*cheena|cheena|langer|doctor('?s)?\s+profile|physician)\b/i.test(normLower)) {
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi ? 'डॉ. चीना लंगर का प्रोफ़ाइल खोल रहा हूँ।' : "Opening Dr. Cheena Langer's profile now!",
      cards: [{ badge: 'Doctor', title: 'Dr. Cheena Langer', meta: 'MD Dermatology, Venereology & Leprology', url: '/dr-cheena-langer/' }],
      action: { type: 'navigate', url: '/dr-cheena-langer/' },
    };
  }

  if (/\b(paloura|palora)\b/i.test(normLower)) {
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi ? 'पलौरा चौक क्लिनिक पेज खोल रहा हूँ!' : 'Taking you to the Paloura Chowk clinic page now!',
      cards: [{ badge: 'Clinic', title: 'Paloura Chowk Clinic', meta: 'Opening /locations/paloura/', url: '/locations/paloura/' }],
      action: { type: 'navigate', url: '/locations/paloura/' },
    };
  }

  if (/\b(karan\s*nagar|amphalla|amphala)\b/i.test(normLower)) {
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi ? 'करण नगर / अम्फल्ला क्लिनिक पेज खोल रहा हूँ!' : 'Taking you to the Karan Nagar / Amphalla clinic page now!',
      cards: [{ badge: 'Clinic', title: 'Karan Nagar / Amphalla Clinic', meta: 'Opening /locations/karan-nagar/', url: '/locations/karan-nagar/' }],
      action: { type: 'navigate', url: '/locations/karan-nagar/' },
    };
  }

  // Ambiguous clinic navigation ("take me to the clinic page") -> ask clarifying follow-up!
  if (/\bclinic\s+page\b/i.test(normLower)) {
    return {
      mood: 'curious',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi
        ? 'हम जम्मू में दो क्लिनिक चलाते हैं — आप कौन सा पेज खोलना चाहेंगे?'
        : 'We have two Jammu clinics! Which clinic page would you like me to open?',
      followUps: [
        { label: 'Open Karan Nagar / Amphalla', query: 'take me to the karan nagar clinic page' },
        { label: 'Open Paloura Chowk', query: 'take me to the paloura clinic page' },
        { label: 'Compare both clinics', intent: 'clinics' },
      ],
    };
  }

  if (/\b(skin\s+journal|journal|blog)\b/i.test(normLower)) {
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi ? 'द स्किन जर्नल खोल रहा हूँ!' : 'Opening The Skin Journal now!',
      cards: [{ badge: 'Journal', title: 'The Skin Journal', meta: 'Opening /blog/', url: '/blog/' }],
      action: { type: 'navigate', url: '/blog/' },
    };
  }

  // Navigate to a specific treatment guide if explicitly requested ("open the hair fall guide", "show me acne treatments")
  if (/\b(open(\s+the)?|take\s+me\s+to|go\s+to|show(\s+me)?(\s+the)?)\b/i.test(normLower) && /\b(guide|treatments?|page)\b/i.test(normLower) && index?.treatments) {
    const queryWords = tokenize(normLower).filter(w => w.length >= 3 && !STOP_WORDS.has(w));
    const best = index.treatments
      .map(t => {
        const tWords = tokenize(`${t.shortTitle} ${t.title}`);
        let sc = 0;
        for (const qw of queryWords) {
          if (tWords.includes(qw) || tWords.includes(singularize(qw))) sc += 25;
          else if (fuzzyWordMatch(tWords, qw)) sc += 20;
        }
        return { item: t, sc };
      })
      .filter(x => x.sc >= 20)
      .sort((a, b) => b.sc - a.sc);

    if (best.length && best[0].sc >= 25 && (!best[1] || best[0].sc > best[1].sc)) {
      const target = best[0].item;
      return {
        mood: 'happy',
        lang: isHi ? 'hi-IN' : 'en-IN',
        topic: target.shortTitle,
        group: target.group,
        text: isHi
          ? `“${target.shortTitle}” गाइड खोल रहा हूँ!`
          : `Opening the ${target.shortTitle} guide for you now!`,
        cards: [{ badge: 'Guide', title: target.shortTitle, meta: cleanSummary(target.summary, target.group), url: target.url }],
        action: { type: 'navigate', url: target.url },
      };
    }
  }

  return null;
}

/**
 * Conversational Intelligence Layer — handles greetings, small talk, clarification,
 * repeat, simplify, jokes, fun facts, and session recall WITHOUT pushing them through treatment search.
 */
function detectConversationalIntent(normLower, history, isHi) {
  // Repeat last answer
  if (/\b(repeat(\s+your)?(\s+last)?(\s+answer)?|say\s+that\s+again|pardon|come\s+again)\b/i.test(normLower)) {
    const prevDew = [...history].reverse().find(m => m.role === 'dew' && m.text);
    if (prevDew) {
      return {
        mood: 'acknowledge',
        lang: isHi ? 'hi-IN' : 'en-IN',
        speakAgain: true,
        text: isHi ? `ज़रूर, मैं दोबारा बताता हूँ: ${prevDew.text}` : `Of course! Here is what I shared: ${prevDew.text}`,
        followUps: [
          { label: 'Explain more simply', query: 'could you explain that more simply' },
          { label: 'Clinics & timings', intent: 'clinics' },
        ],
      };
    }
  }

  // Explain more simply / didn't understand
  if (/\b(didn'?t\s+understand|do\s+not\s+understand|explain(\s+that)?\s+(more\s+)?simply|simpler|too\s+complicated|confused)\b/i.test(normLower)) {
    const prevDew = [...history].reverse().find(m => m.role === 'dew' && m.text);
    const simpleText = prevDew
      ? prevDew.text.split(/(?<=[.!?।])\s+/).slice(0, 2).join(' ')
      : '';
    return {
      mood: 'reassure',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi
        ? `कोई बात नहीं! सरल शब्दों में: ${simpleText || 'आप नीचे दिए गए बटन से परामर्श शुल्क (₹500), क्लिनिक समय या किसी भी त्वचा/बाल गाइड को सीधे खोल सकते हैं।'}`
        : `No problem at all — let me put that simply! ${simpleText || 'You can ask about any skin or hair concern, check our ₹500 consultation fee, or see Jammu clinic timings.'} Would you like to call reception on 70066 13362 or open a guide directly?`,
      followUps: [
        { label: 'Consultation fee (₹500)', intent: 'policy' },
        { label: 'Jammu clinic hours', intent: 'clinics' },
        { label: 'Browse concerns', intent: 'concerns' },
      ],
    };
  }

  // Session memory recall ("What did I ask you earlier?")
  if (/\b(what\s+did\s+i\s+ask(\s+you)?\s*(earlier|before)?|my\s+earlier\s+questions?|conversation\s+history|what\s+were\s+we\s+talking)\b/i.test(normLower)) {
    const userQuestions = history
      .filter(m => m.role === 'user' && m.text)
      .map(m => m.text)
      .slice(-5);
    if (!userQuestions.length) {
      return {
        mood: 'curious',
        lang: isHi ? 'hi-IN' : 'en-IN',
        text: isHi
          ? 'हमने अभी-अभी बातचीत शुरू की है! आप जो भी पूछेंगे, मैं इसी सेशन में याद रखूँगा (और बंद करते ही सब साफ़ हो जाता है)।'
          : "We just started chatting! Whatever you ask stays in temporary session memory while this tab is open, and is never saved to a server.",
        followUps: [
          { label: 'Browse skin concerns', intent: 'concerns' },
          { label: 'Jammu clinics & hours', intent: 'clinics' },
        ],
      };
    }
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi
        ? `इस सेशन में आपने अभी तक ये पूछा था: ${userQuestions.map(q => `“${q}”`).join(', ')}। क्या आप इनमें से किसी विषय पर आगे बढ़ना चाहेंगे?`
        : `Earlier in this session, you asked: ${userQuestions.map(q => `“${q}”`).join(', ')}. Would you like to continue with any of those?`,
      followUps: [
        { label: 'Fees & 10-day follow-up', intent: 'policy' },
        { label: 'Prepare a visit request', intent: 'booking' },
      ],
    };
  }

  // Tell me a short joke
  if (/\b(tell\s+me\s+a(\s+short)?\s+joke|short\s+joke|make\s+me\s+laugh|funny\s+joke)\b/i.test(normLower)) {
    const list = isHi ? SHORT_JOKES.hi : SHORT_JOKES.en;
    const joke = list[jokeIdx++ % list.length];
    return {
      mood: 'celebrate',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: joke,
      followUps: [
        { label: 'Tell me something interesting', query: 'tell me something interesting' },
        { label: 'Explore Skin Journal', intent: 'journal' },
      ],
    };
  }

  // Tell me something interesting
  if (/\b(tell\s+me\s+something\s+interesting|fun\s+fact|interesting\s+fact|something\s+cool)\b/i.test(normLower)) {
    const list = isHi ? INTERESTING_FACTS.hi : INTERESTING_FACTS.en;
    const fact = list[factIdx++ % list.length];
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: fact,
      followUps: [
        { label: 'Browse Skin Journal', intent: 'journal' },
        { label: 'Tell me a short joke', query: 'tell me a short joke' },
      ],
    };
  }

  // Seasonal wishes (only intercept standalone wishes; keep reply warm & free of irrelevant medical CTAs!)
  if (/\b(happy\s+(diwali|holi|eid|christmas|new\s+year|navratri|lohri|baisakhi|rakhi|dussehra|birthday|weekend)|merry\s+christmas|festive\s+wishes|diwali\s+mubarak|eid\s+mubarak|shubh\s+diwali)\b/i.test(normLower) && !/\b(fee|fees|cost|consultation|timing|clinic|paloura|karan|acne|hair|melasma|book|appointment)\b/i.test(normLower)) {
    const isChristmas = /christmas/i.test(normLower);
    return {
      mood: 'celebrate',
      lang: isHi ? 'hi-IN' : 'en-IN',
      isCasual: true,
      text: isHi
        ? 'आपको और आपके परिवार को ढेर सारी शुभकामनाएँ! आशा है आपका दिन खुशियों से भरा रहे।'
        : isChristmas
          ? 'Merry Christmas! Ho ho ho — wishing you a joyful, cozy holiday season! Let me know anytime if you need anything.'
          : 'Warmest festive wishes to you and your family! Wishing you brightness, joy, and good health.',
      followUps: [],
    };
  }

  // Religion / personal identity questions (warm, inclusive, zero medical CTAs)
  if (/\b(are\s+you\s+(a\s+)?(muslim|hindu|christian|sikh|jewish|buddhist|religious)|what\s+is\s+your\s+religion|which\s+religion)\b/i.test(normLower)) {
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      isCasual: true,
      text: isHi
        ? 'हाहा, मेरा कोई धर्म नहीं है — मैं डर्मा ड्यू हूँ, आस्था स्किन सेंटर का छोटा सा डिजिटल दोस्त! यहाँ हर पृष्ठभूमि के सभी लोगों का दिल से स्वागत है। बताइए, आज मैं आपकी क्या मदद करूँ?'
        : "Haha, I don't have a religion — I'm Derma Dew, a friendly little digital droplet here to help everyone visiting Aastha Skin Centre! People of every background are warmly welcomed here. How can I help you today?",
      followUps: [],
    };
  }

  // Simple general knowledge fallback (e.g., "What is the capital of India?" when cloud AI is offline/quota-capped)
  if (/\bcapital\s+of\s+india\b/i.test(normLower)) {
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      isCasual: true,
      text: isHi ? 'भारत की राजधानी नई दिल्ली (New Delhi) है!' : 'The capital of India is New Delhi!',
      followUps: [],
    };
  }

  if (/^(hi+|hello+|hey+|namaste|good\s+(morning|afternoon|evening)|hola|hii+)(\s*,?\s*(how\s+are\s+you|how'?s\s+it\s+going|derma\s+dew|dew))?[!?\.\s]*$/i.test(normLower) || /^how\s+are\s+you\b/i.test(normLower)) {
    return {
      mood: 'celebrate',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi
        ? 'नमस्ते! मैं बिल्कुल बढ़िया हूँ और आपकी मदद के लिए तैयार हूँ। आज आप किस त्वचा या बाल समस्या, क्लिनिक समय या परामर्श शुल्क के बारे में जानना चाहेंगे?'
        : "Hello! I'm doing wonderfully, thank you for asking! Are you exploring a skin or hair topic today, checking Jammu clinic timings, or planning a visit?",
      followUps: isHi
        ? [
            { label: 'परामर्श शुल्क', query: 'परामर्श शुल्क कितना है' },
            { label: 'जम्मू क्लिनिक', query: 'क्लिनिक का समय क्या है' },
            { label: 'मुंहासे और दाग', query: 'मुंहासे और दाग' },
          ]
        : [
            { label: 'Acne & scars', query: 'acne scars' },
            { label: 'Hair fall care', query: 'hair fall' },
            { label: 'Jammu clinics & hours', intent: 'clinics' },
            { label: 'Consultation fees', intent: 'policy' },
          ],
    };
  }

  // Thank you
  if (/\b(thank\s*you|thanks|thx|shukriya|dhanyawad|appreciate|awesome|great\s+help|helpful)\b/i.test(normLower)) {
    return {
      mood: 'celebrate',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi
        ? 'आपका बहुत-बहुत स्वागत है! जब भी किसी गाइड या क्लिनिक जानकारी की ज़रूरत हो, मुझसे पूछ लीजिएगा।'
        : "You're very welcome! Happy to help anytime. Tap my portrait whenever you'd like a wave, or ask if anything else comes to mind.",
      followUps: [
        { label: 'Explore another concern', intent: 'concerns' },
        { label: 'Prepare a visit request', intent: 'booking' },
        { label: 'Read The Skin Journal', intent: 'journal' },
      ],
    };
  }

  // What's your name / who are you
  if (/\b(who\s+are\s+you|what\s+are\s+you|what'?s\s+your\s+name|your\s+name|about\s+you|are\s+you\s+(a\s+bot|ai|real|human)|cute|adorable)\b/i.test(normLower)) {
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi
        ? 'मेरा नाम डर्मा ड्यू है — मैं आस्था स्किन सेंटर की वेबसाइट का दोस्ताना सहायक हूँ! मैं आपको प्रकाशित गाइड, डॉ. चीना लंगर की जानकारी, क्लिनिक समय और अपॉइंटमेंट तैयारी में मदद करता हूँ। मैं मेडिकल सलाह या निदान नहीं देता।'
        : "I'm Derma Dew — Aastha Skin Centre's friendly website companion! I help you find verified treatment guides, Dr. Cheena Langer's profile, Jammu clinic timings, and even navigate by voice or enlarge text. I'm grounded in Aastha's published clinic pages rather than unrestricted AI, and I never diagnose or store private notes.",
      followUps: [
        { label: 'What can you do?', query: 'what can you do' },
        { label: 'Explore 52 treatments', intent: 'treatments' },
        { label: 'Accessibility & motion', intent: 'accessibility' },
      ],
    };
  }

  // What can you do / Can you help me?
  if (/\b(what\s+can\s+you\s+do|can\s+you\s+help(\s+me)?|how\s+can\s+you\s+help|your\s+features)\b/i.test(normLower)) {
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi
        ? 'मैं आपकी कई तरह से मदद कर सकता हूँ: त्वचा व बालों के 52 प्रकाशित गाइड खोजना, जम्मू के दोनों क्लिनिक का पता व समय बताना, ₹500 परामर्श शुल्क व 10 दिन के फॉलो-अप की जानकारी देना, हिंदी/अंग्रेज़ी वॉइस से पेज खोलना, और टेक्स्ट बड़ा या एनीमेशन बंद करना!'
        : 'I can help you find all 52 published dermatology guides, check Dr. Cheena Langer’s profile and Jammu clinic timings, explain the ₹500 consultation & 10-day follow-up policy, navigate pages by voice (“take me to Paloura”), read sections aloud, enlarge text, or pause animations!',
      followUps: [
        { label: 'Browse skin concerns', intent: 'concerns' },
        { label: 'Clinics & timings', intent: 'clinics' },
        { label: 'Consultation fees', intent: 'policy' },
        { label: 'Make text bigger', query: 'make the text bigger' },
      ],
    };
  }

  return null;
}

/**
 * Default local deterministic CMS + conversational provider.
 * Future local/authorized LLM adapters implement the exact same `respond({ query, intent, history, context, index, lang })` contract.
 */
export const DeterministicCmsProvider = {
  name: 'deterministic-wagtail-cms-multilingual-v2',

  async respond({ query = '', intent = '', history = [], context = {}, index, lang = 'en-IN', confidence = 1 }) {
    const replyLang = detectReplyLanguage(query, lang);
    const isHi = replyLang === 'hi-IN';

    if (!index) {
      return {
        mood: 'curious',
        lang: replyLang,
        text: isHi
          ? 'अभी क्लिनिक सूची लोड नहीं हो सकी — आप सीधे नीचे दिए मुख्य सेक्शन खोल सकते हैं।'
          : "I couldn't reach the clinic index just this second, sorry! You can still browse our main directories directly below.",
        cards: [
          { badge: 'Directory', title: 'Patient concerns (8 areas)', meta: 'Browse by what you notice', url: '/conditions/' },
          { badge: 'Directory', title: 'All 52 treatment guides', meta: 'Medical, laser, hair & aesthetic care', url: '/treatments/' },
          { badge: 'Clinics', title: 'Jammu clinics & hours', meta: 'Karan Nagar & Paloura', url: '/locations/' },
        ],
      };
    }

    if (intent) {
      return handleStructuredIntent(intent, context, index, isHi);
    }

    const trimmed = String(query || '').trim();
    if (!trimmed) {
      return buildOpeningMessage(context, replyLang);
    }

    // Low speech confidence gentle clarification
    if (confidence > 0 && confidence < 0.42 && trimmed.length < 18) {
      return {
        mood: 'curious',
        lang: replyLang,
        text: isHi
          ? `मुझे पूरा यकीन नहीं हुआ कि मैंने “${trimmed}” ठीक से सुना — क्या आप इनमें से कुछ जानना चाहते थे, या थोड़ा दोबारा बोलेंगे?`
          : `I wasn't completely sure I heard “${trimmed}” clearly — did you mean one of these, or would you like to try again?`,
        followUps: [
          { label: 'Browse concerns', intent: 'concerns' },
          { label: 'Clinics & timings', intent: 'clinics' },
          { label: 'Consultation fees', intent: 'policy' },
        ],
      };
    }

    const normalised = normaliseMultilingualText(trimmed);
    const normLower = normalised.toLowerCase();

    // 1. Safe allowlisted voice/website navigation commands
    const navRes = detectVoiceCommand(normLower, isHi, index);
    if (navRes) return navRes;

    // 2. Page navigation, chapters, Clinical Folio & accessibility (checked BEFORE generic "can you help me")
    if (/\b(navigate\s+this\s+page|help\s+me\s+navigate|what'?s\s+on\s+this\s+page|sections?\s+(on\s+this\s+page|here)|chapters?|table\s+of\s+contents)\b/i.test(normLower)) {
      return buildPageNavigationResponse(context, index, isHi);
    }

    // 3. Conversational intelligence layer (small talk, repeat, simplify, jokes, fun facts, recall)
    const convRes = detectConversationalIntent(normLower, history, isHi);
    if (convRes) return convRes;

    if (/\b(folio|reading\s+points|prepare\s+questions)\b/i.test(normLower) && context.hasFolio) {
      return handleStructuredIntent('folio', context, index, isHi);
    }
    if (/\b(how\s+(do\s+i|to)\s+use|where\s+do\s+i\s+start|site\s+tour|guide\s+me|i'?m\s+lost|how\s+this\s+works)\b/i.test(normLower)) {
      return handleStructuredIntent('how-to', context, index, isHi);
    }
    if (/\b(reduced\s+motion|accessibility|accessible|keyboard)\b/i.test(normLower)) {
      return handleStructuredIntent('accessibility', context, index, isHi);
    }

    const lastTurnWithTopic = [...history].reverse().find(m => m.topic);
    const lastTopic = lastTurnWithTopic?.topic || '';
    const lastGroup = lastTurnWithTopic?.group || '';

    // 4. Contextual follow-up without repeating topic ("any articles on this?")
    const isContextualFollowUp = /\b(on\s+this|about\s+this|for\s+this|about\s+it|for\s+it|for\s+that|related|more\s+articles?|any\s+articles?|any\s+blog|journal\s+on)\b/i.test(normLower);
    const wantsJournal = /\b(journal|article|articles|blog|read\s+more)\b/i.test(normLower);
    if (isContextualFollowUp && wantsJournal && lastTopic) {
      const topicWords = tokenize(lastTopic).filter(w => !STOP_WORDS.has(w) && w !== 'treatment');
      const matched = index.journal.filter(j => {
        const hay = `${j.title} ${j.summary}`.toLowerCase();
        return topicWords.some(w => hay.includes(w)) || (lastGroup && hay.includes(lastGroup));
      });
      if (matched.length) {
        return {
          mood: 'happy',
          lang: replyLang,
          text: isHi
            ? `हाँ! ${lastTopic} से जुड़े स्किन जर्नल के लेख यहाँ हैं:`
            : `Yes! Here ${matched.length === 1 ? 'is a Skin Journal article' : 'are Skin Journal articles'} connected to ${lastTopic}:`,
          topic: lastTopic,
          group: lastGroup,
          cards: matched.map(j => ({ badge: 'Journal', title: j.title, meta: j.summary, url: j.url })),
          followUps: [
            { label: 'All 10 journal articles', intent: 'journal' },
            { label: 'Fees & 10-day follow-up', intent: 'policy' },
            { label: 'Prepare a visit request', intent: 'booking' },
          ],
        };
      }
    }

    // 5. Ambiguous broad queries
    if (/^(skin|skin\s+problem|skin\s+issue|face|face\s+problem|help|not\s+sure|start)$/i.test(normLower)) {
      return {
        mood: 'curious',
        lang: replyLang,
        text: isHi
          ? 'मैं इसे आसान बनाता हूँ — क्या आप मुंहासे, झाइयां, बाल झड़ना या खुजली जैसे किसी विषय के बारे में देखना चाहते हैं, या क्लिनिक का समय?'
          : "I'd love to narrow that down with you! Are you looking for a specific concern like acne, pigmentation, hair fall, or itching — or checking Dr. Langer's clinic hours?",
        cards: index.concerns.slice(0, 4).map(c => ({ badge: 'Concern', title: c.title, meta: c.summary, url: c.url })),
        followUps: [
          { label: 'All 8 concern areas', intent: 'concerns' },
          { label: 'Popular treatments', intent: 'treatments' },
          { label: 'Clinics & timings', intent: 'clinics' },
          { label: 'Consultation fees', intent: 'policy' },
        ],
      };
    }

    // 6. Strict clinical safety guardrail
    const isGuardrail = CLINICAL_GUARDRAIL_RE.test(normLower);

    // 7. Word-boundary + phonetic + synonym + typo-tolerant CMS search
    const rawTokens = tokenize(normLower).filter(t => t.length >= 2 && !STOP_WORDS.has(t));
    const expanded = new Set(rawTokens);
    for (const tok of rawTokens) {
      for (const syn of SYNONYMS[tok] || []) {
        tokenize(syn).forEach(w => expanded.add(w));
      }
      if (tok.length >= 4 && !SYNONYMS[tok]) {
        const pkTok = phoneticKey(tok);
        for (const key of Object.keys(SYNONYMS)) {
          if (key.length >= 4 && (phoneticKey(key) === pkTok || editDistance(tok, key) <= 1)) {
            SYNONYMS[key].forEach(syn => tokenize(syn).forEach(w => expanded.add(w)));
          }
        }
      }
    }
    const tokens = [...expanded];

    const stripBoilerplate = text =>
      String(text || '').replace(/available at karan nagar and paloura chowk\.?/gi, '');

    // Handle common Hinglish compound phrases cleanly (e.g., safed daag = vitiligo)
    if (/\bsafed\s+daag\b/i.test(normLower)) {
      rawTokens.length = 0;
      rawTokens.push('vitiligo');
      expanded.clear();
      expanded.add('vitiligo');
    }

    const clinicalTokens = rawTokens.filter(
      t =>
        t.length >= 3 &&
        !ADMIN_TOKENS.has(t) &&
        phoneticKey(t) !== phoneticKey('paloura') &&
        phoneticKey(t) !== phoneticKey('amphalla') &&
        editDistance(t, 'paloura') > 2 &&
        editDistance(t, 'amphalla') > 2 &&
        editDistance(t, 'timings') > 1 &&
        editDistance(t, 'fees') > 1 &&
        editDistance(t, 'clinic') > 1 &&
        editDistance(t, 'consultation') > 2 &&
        editDistance(t, 'appointment') > 2
    );

    const clinicalPhrase = clinicalTokens.join(' ');
    const clinicalPhraseSingular = clinicalTokens.map(singularize).join(' ');

    const scoreItem = (title, body) => {
      const tLow = title.toLowerCase();
      const bLow = stripBoilerplate(body).toLowerCase();
      const tWords = tokenize(title);
      const bWords = tokenize(stripBoilerplate(body));
      let score = 0;

      if (clinicalPhrase.length >= 4 && (tLow.includes(clinicalPhrase) || tLow.includes(clinicalPhraseSingular))) {
        score += 62;
        if (tLow.startsWith(clinicalPhrase) || tLow.startsWith(clinicalPhraseSingular)) score += 16;
      }

      let matchedTitleCount = 0;
      for (const tok of clinicalTokens) {
        const sing = singularize(tok);
        if (tWords.includes(tok) || tWords.includes(sing)) {
          score += 24;
          matchedTitleCount++;
        } else if (fuzzyWordMatch(tWords, tok) || fuzzyWordMatch(tWords, sing)) {
          score += 24;
          matchedTitleCount++;
        } else if (bWords.includes(tok) || bWords.includes(sing) || (tok.length >= 5 && bLow.includes(tok))) {
          score += 6;
        } else if (fuzzyWordMatch(bWords, tok)) {
          score += 5;
        }
      }
      if (clinicalTokens.length >= 2 && matchedTitleCount === clinicalTokens.length) {
        score += 38;
      }

      for (const tok of tokens) {
        if (tok.length < 3 || rawTokens.includes(tok) || ADMIN_TOKENS.has(tok) || STOP_WORDS.has(tok)) continue;
        if (tWords.includes(tok) || fuzzyWordMatch(tWords, tok)) score += 9;
        else if (bWords.includes(tok)) score += 2;
      }
      return score;
    };

    const matchedTreatments = index.treatments
      .map(t => ({
        item: t,
        score: scoreItem(
          `${t.title} ${t.shortTitle}`,
          `${t.summary} ${(t.chapters || []).map(c => c.title).join(' ')}`
        ),
      }))
      .filter(x => x.score > 0)
      .sort((a, b) => b.score - a.score)
      .slice(0, 5);

    const matchedConcerns = index.concerns
      .map(c => ({ item: c, score: scoreItem(c.title, `${c.summary} ${c.keywords || ''}`) }))
      .filter(x => x.score > 0)
      .sort((a, b) => b.score - a.score)
      .slice(0, 3);

    const matchedJournal = index.journal
      .map(j => ({ item: j, score: scoreItem(j.title, j.summary) }))
      .filter(x => x.score > 0)
      .sort((a, b) => b.score - a.score)
      .slice(0, 3);

    const wantsFollowUp = /\bfollow[\s-]?up\b/i.test(normLower);
    const wantsFees =
      /\b(fee|fees|cost|charge|charges|price|500|how\s+much|kitna|kitni|kharcha|paisa)\b/i.test(normLower) ||
      rawTokens.some(t => editDistance(t, 'fees') <= 1);
    const wantsPolicy = wantsFees || wantsFollowUp || /\b(policy|bring|prepare|preparation)\b/i.test(normLower);
    const wantsBooking = /\b(book|booking|appointment|request|whatsapp|slot|schedule|visit\s+prep)\b/i.test(normLower);

    const mentionsPaloura =
      /\b(paloura|palora)\b/i.test(normLower) ||
      rawTokens.some(t => t.length >= 5 && (phoneticKey(t) === phoneticKey('paloura') || editDistance(t, 'paloura') <= 2));
    const mentionsKaran =
      /\b(karan|amphalla|amphala)\b/i.test(normLower) ||
      rawTokens.some(t => t.length >= 6 && (phoneticKey(t) === phoneticKey('amphalla') || editDistance(t, 'amphalla') <= 2));
    const wantsTimings =
      /\b(timing|timings|hours|open|khula|samay|kab|when)\b/i.test(normLower) ||
      rawTokens.some(t => editDistance(t, 'timings') <= 1);
    const wantsClinics =
      mentionsPaloura ||
      mentionsKaran ||
      wantsTimings ||
      /\b(clinic|clinics|branch|branches|address|direction|directions|map|nearest|near|phone|call|reception|contact|location|locations|kahan|pata|rasta)\b/i.test(normLower);
    const wantsDoctor =
      /\b(doctor|dr|cheena|langer|dermatologist|qualification|degree|md|publication|publications|talk|lecture|paper|pubmed)\b/i.test(normLower) ||
      rawTokens.some(t => editDistance(t, 'cheena') <= 1 || editDistance(t, 'langer') <= 1);

    const cards = [];
    matchedTreatments.forEach(({ item }) => {
      cards.push({ badge: 'Guide', title: item.shortTitle, meta: cleanSummary(item.summary, item.group), url: item.url });
    });
    matchedConcerns.forEach(({ item }) => {
      cards.push({ badge: 'Concern', title: item.title, meta: item.summary, url: item.url });
    });
    matchedJournal.forEach(({ item }) => {
      cards.push({ badge: 'Journal', title: item.title, meta: String(item.summary || '').trim(), url: item.url });
    });

    if (isGuardrail) {
      return {
        mood: 'reassure',
        lang: replyLang,
        text: isHi
          ? 'मैं समझता हूँ कि आप तुरंत सही सलाह चाहते हैं। मैं केवल वेबसाइट का सहायक हूँ, इसलिए मैं बीमारी का निदान नहीं कर सकता, कोई दवाई या क्रीम नहीं लिख सकता, फोटो नहीं देख सकता और न ही अपॉइंटमेंट कन्फर्म कर सकता हूँ। कृपया डॉ. चीना लंगर से परामर्श लें।'
          : cards.length > 0
            ? "I understand wanting a quick answer. Because I'm a website guide, I can't diagnose conditions, prescribe medicines, recommend whether a treatment suits you, review photos, or confirm an appointment. Here are our verified guides so you can read ahead and note questions for Dr. Cheena Langer:"
            : "I completely understand wanting clarity right away. As a website companion, I can't diagnose conditions, prescribe medicines, judge suitability, review clinical photos, or confirm appointments — that always needs an in-person assessment with Dr. Cheena Langer.",
        topic: matchedTreatments[0]?.item.shortTitle || lastTopic,
        group: matchedTreatments[0]?.item.group || lastGroup,
        guardrail: {
          title: isHi ? 'प्रत्यक्ष त्वचा विशेषज्ञ जांच आवश्यक है' : 'In-person dermatology assessment',
          body: isHi
            ? 'कृपया अपॉइंटमेंट अनुरोध फॉर्म भरें या रिसेप्शन पर कॉल करें। यहाँ निजी मेडिकल जानकारी न लिखें।'
            : 'Use the appointment request form or call reception directly. Do not enter private medical details here.',
          actions: [
            { label: isHi ? 'परामर्श का अनुरोध करें' : 'Request a consultation', url: '/book-appointment/', primary: true },
            { label: `Call ${index.reception.primaryMobile}`, url: index.reception.telHref },
          ],
        },
        cards: cards.slice(0, 4),
        followUps: [
          { label: 'Consultation fee & 10-day follow-up', intent: 'policy' },
          { label: 'Jammu clinic timings', intent: 'clinics' },
          { label: 'How booking works', intent: 'booking' },
        ],
      };
    }

    // Check live Wagtail CMS-managed DermaDewKnowledgeEntry & ClinicFAQ records first!
    if (Array.isArray(index.knowledgeEntries) && index.knowledgeEntries.length && normLower.length >= 3) {
      const matchedEntry = index.knowledgeEntries.find(entry => {
        const phrases = [entry.title, ...(entry.synonyms || [])].map(s => String(s || '').toLowerCase()).filter(s => s.length >= 3);
        return phrases.some(p => normLower.includes(p) || (p.length >= 5 && rawTokens.some(t => t.length >= 4 && p.includes(t))));
      });
      if (matchedEntry && !isGuardrail) {
        return {
          mood: 'happy',
          lang: replyLang,
          text: `${matchedEntry.answer} (Source: ${matchedEntry.citation || 'Aastha Skin Centre CMS'})`,
          cards: matchedEntry.url
            ? [{ badge: 'Verified CMS Source', title: matchedEntry.title, meta: matchedEntry.citation || 'Published Aastha page', url: matchedEntry.url }]
            : [],
          followUps: [
            { label: 'Prepare appointment request', query: 'Prepare my appointment request' },
            { label: 'Jammu clinic timings', intent: 'clinics' },
          ],
        };
      }
    }

    const hasResults = cards.length > 0 || wantsPolicy || wantsBooking || wantsClinics || wantsDoctor || wantsJournal;

    if (!hasResults) {
      return {
        mood: 'curious',
        lang: replyLang,
        text: isHi
          ? `मैंने आस्था की सभी प्रकाशित जानकारी देख ली, पर “${trimmed}” के लिए कोई सत्यापित पेज नहीं मिला — और मैं कभी अंदाज़ा नहीं लगाता! आप किसी त्वचा/बाल समस्या (जैसे मुंहासे, बाल झड़ना, झाइयां, लेजर), क्लिनिक समय या शुल्क के बारे में पूछ सकते हैं, या रिसेप्शन पर कॉल कर सकते हैं।`
          : `I checked all of Aastha's published guides and clinic pages, and I don't have verified information on “${trimmed}” — and I never want to guess! Try asking about a skin or hair concern (like acne scars, hair fall, melasma, or laser hair reduction), clinic timings, or consultation fees — or call reception directly.`,
        cards: [
          { badge: 'Search', title: `Search the full site for “${trimmed}”`, meta: 'Open Wagtail site search', url: `/search/?query=${encodeURIComponent(trimmed)}` },
          { badge: 'Directory', title: 'Browse all 8 patient concerns', meta: 'Start from what you notice', url: '/conditions/' },
          { badge: 'Reception', title: `Call reception (${index.reception.primaryMobile})`, meta: 'Speak directly with Aastha’s clinic team', url: index.reception.telHref },
        ],
        followUps: [
          { label: 'Clinics & timings', intent: 'clinics' },
          { label: 'Consultation fees', intent: 'policy' },
          { label: 'Explore 52 treatments', intent: 'treatments' },
        ],
      };
    }

    let clinicsToShow = wantsClinics ? index.clinics : null;
    if (wantsClinics && mentionsPaloura && !mentionsKaran) {
      const paloura = index.clinics.filter(c => /paloura/i.test(`${c.slug} ${c.name}`));
      if (paloura.length) clinicsToShow = paloura;
    } else if (wantsClinics && mentionsKaran && !mentionsPaloura) {
      const karan = index.clinics.filter(c => /karan/i.test(`${c.slug} ${c.name}`));
      if (karan.length) clinicsToShow = karan;
    }

    let reply = '';
    let mood = 'happy';
    const topic = matchedTreatments[0]?.item.shortTitle || matchedConcerns[0]?.item.title || lastTopic;
    const group = matchedTreatments[0]?.item.group || lastGroup;

    if (wantsFollowUp && !cards.length) {
      const feeDisp = index.policy?.feeDisplay || '₹500';
      const fuDays = index.policy?.followUpDays || 10;
      mood = 'acknowledge';
      reply = isHi
        ? `${feeDisp} के त्वचा विशेषज्ञ परामर्श के साथ उसी समस्या के लिए ${fuDays} दिनों के भीतर एक फॉलो-अप परामर्श शामिल है:`
        : lastTopic
          ? `One follow-up consultation for the same concern (including ${lastTopic}) is included within ${fuDays} days of your ${feeDisp} dermatologist consultation:`
          : `One follow-up consultation for the same concern is included within ${fuDays} days of your ${feeDisp} dermatologist consultation at either Jammu branch:`;
    } else if (wantsFees && !cards.length && !wantsClinics && !wantsDoctor) {
      const feeDisp = index.policy?.feeDisplay || '₹500';
      const fuDays = index.policy?.followUpDays || 10;
      mood = 'acknowledge';
      reply = isHi
        ? `डॉ. चीना लंगर के साथ किसी भी जम्मू क्लिनिक में परामर्श शुल्क ${feeDisp} है, जिसमें उसी समस्या के लिए ${fuDays} दिनों के भीतर एक फॉलो-अप शामिल है:`
        : lastTopic
          ? `A dermatologist consultation with Dr. Cheena Langer is ${feeDisp} at either Jammu clinic (with one ${fuDays}-day follow-up included). Specific ${lastTopic} options are discussed after in-person assessment:`
          : `A dermatologist consultation with Dr. Cheena Langer is ${feeDisp} at either Jammu clinic, and includes one follow-up consultation for the same concern within ${fuDays} days:`;
    } else if (wantsPolicy && !cards.length && !wantsClinics && !wantsDoctor && !wantsBooking) {
      const feeDisp = index.policy?.feeDisplay || '₹500';
      const fuDays = index.policy?.followUpDays || 10;
      mood = 'acknowledge';
      reply = isHi
        ? `परामर्श के लिए अपनी पुरानी प्रिस्क्रिप्शन, हाल की रिपोर्ट और जो क्रीम/दवाई आप अभी लगा रहे हैं उनकी जानकारी साथ लाएँ। शुल्क ${feeDisp} है और उसी समस्या के लिए ${fuDays} दिनों में एक फॉलो-अप शामिल है:`
        : `For your consultation, bring any recent prescriptions, lab reports, and a note of current creams or skincare products you use. The consultation fee is ${feeDisp} with one ${fuDays}-day follow-up included — use the checklist below to prepare:`;
    } else if (wantsClinics && !cards.length) {
      mood = 'happy';
      if (mentionsPaloura && !mentionsKaran) {
        reply = isHi
          ? 'हमारा पलौरा क्लिनिक पलौरा चौक (टॉप पलौरा, गवर्नमेंट सीनियर सेकेंडरी स्कूल के सामने) में है। क्लिनिक सुबह 10:00 से रात 8:00 बजे तक खुला रहता है और डॉ. चीना लंगर शाम 6:00 से 8:00 बजे तक परामर्श देती हैं (जाने से पहले रिसेप्शन से पुष्टि करें):'
          : "Our Paloura clinic is at Paloura Chowk (Top Paloura, opposite Government Senior Secondary School). Clinic hours are 10:00 AM–8:00 PM and Dr. Cheena Langer's consultation slot is 6:00 PM–8:00 PM (confirm same-day availability with reception):";
      } else if (mentionsKaran && !mentionsPaloura) {
        reply = isHi
          ? 'हमारा करण नगर / अम्फल्ला क्लिनिक लेन 2, करण नगर (अम्फल्ला चौक के पास) में है। क्लिनिक सुबह 10:00 से रात 8:00 बजे तक खुलता है और डॉ. चीना लंगर सुबह 11:00 से दोपहर 3:00 बजे तक उपलब्ध रहती हैं (जाने से पहले रिसेप्शन से पुष्टि करें):'
          : "Our Karan Nagar / Amphalla clinic is at Lane 2, Karan Nagar (near Amphalla Chowk). Clinic hours are 10:00 AM–8:00 PM and Dr. Cheena Langer's consultation slot is 11:00 AM–3:00 PM (confirm same-day availability with reception):";
      } else if (wantsTimings) {
        reply = isHi
          ? 'जम्मू के दोनों क्लिनिक सुबह 10:00 से रात 8:00 बजे तक खुले रहते हैं। डॉ. चीना लंगर करण नगर में सुबह 11:00 से दोपहर 3:00 बजे और पलौरा में शाम 6:00 से रात 8:00 बजे परामर्श देती हैं — आने से पहले रिसेप्शन से पुष्टि ज़रूर करें:'
          : "Both Jammu clinics are open 10:00 AM–8:00 PM. Dr. Cheena Langer consults at Karan Nagar / Amphalla (11:00 AM–3:00 PM) and Paloura Chowk (6:00 PM–8:00 PM) — please confirm same-day availability with reception before travelling:";
      } else {
        reply = isHi
          ? 'जम्मू में आस्था स्किन सेंटर के दो क्लिनिक हैं — करण नगर / अम्फल्ला और पलौरा चौक:'
          : 'Aastha Skin Centre has two Jammu clinics — Karan Nagar / Amphalla and Paloura Chowk. Here are addresses, timings, and Google Maps links:';
      }
    } else if (wantsBooking && !cards.length) {
      mood = 'acknowledge';
      reply = isHi
        ? 'अपॉइंटमेंट अनुरोध के लिए हमारे बुकिंग पेज पर क्लिनिक और तारीख चुनें — यह एक व्हाट्सऐप संदेश तैयार करता है जिसे आप स्वयं जांचकर भेजते हैं, फिर रिसेप्शन पुष्टि करता है:'
        : 'To request an appointment, choose your Jammu branch and preferred date on our booking page. It prepares a WhatsApp message for you to review and send, and reception confirms your slot:';
    } else if (wantsDoctor && !cards.length) {
      mood = 'happy';
      reply = isHi
        ? 'डॉ. चीना लंगर (एमडी डर्मेटोलॉजी, वेनेरियोलॉजी एवं लेप्रोलॉजी) की सत्यापित जानकारी और चयनित प्रकाशन यहाँ हैं:'
        : "Here's Dr. Cheena Langer's verified profile along with her published clinical work and lectures:";
    } else if (wantsJournal && !cards.length) {
      return handleStructuredIntent('journal', context, index, isHi);
    } else if (cards.length) {
      mood = cards.length >= 2 ? 'celebrate' : 'happy';
      const topTitle = cards[0].title;
      reply = isHi
        ? `यह रहा! आप “${topTitle}” से शुरुआत कर सकते हैं${cards.length > 1 ? ` और नीचे ${cards.length - 1} संबंधित गाइड भी हैं` : ''}:`
        : cards.length === 1
          ? `Found it! Here's the verified Aastha guide for ${topTitle}:`
          : `Right here! Start with ${topTitle}, plus ${cards.length - 1} related Aastha ${cards.length - 1 === 1 ? 'page' : 'pages'}:`;
    }

    const bookingCards =
      wantsBooking && !cards.some(c => c.url === '/book-appointment/')
        ? [{ badge: 'Booking', title: 'Open appointment request form', meta: 'Choose Karan Nagar or Paloura & prepare your WhatsApp request', url: '/book-appointment/' }]
        : [];

    const followUps = [];
    if (wantsClinics && (mentionsPaloura || mentionsKaran)) {
      followUps.push({ label: 'Compare both Jammu clinics', intent: 'clinics' });
    }
    if (!wantsPolicy) followUps.push({ label: 'Fees & 10-day follow-up', intent: 'policy' });
    if (!wantsClinics) followUps.push({ label: 'Jammu clinic timings', intent: 'clinics' });
    if (!wantsBooking) followUps.push({ label: 'How to book a visit', intent: 'booking' });
    if (matchedTreatments.length && !wantsJournal) {
      followUps.push({ label: 'Any articles on this?', query: 'any articles on this' });
    }

    // Add warm festive greeting prefix if user combined a seasonal wish with a clinic question
    if (/\b(happy\s+(diwali|holi|eid|christmas|new\s+year|navratri|lohri|baisakhi)|merry\s+christmas)\b/i.test(normLower) && reply) {
      reply = `Warmest festive wishes to you! ${reply}`;
    }

    return {
      mood,
      lang: replyLang,
      text: reply,
      topic,
      group,
      policy: wantsPolicy || wantsBooking ? index.policy : null,
      prepChecklist: /\b(bring|prepare|preparation|checklist)\b/i.test(normLower) ? index.policy?.preparationChecklist || null : null,
      reception: index.reception,
      clinics: clinicsToShow,
      doctor: wantsDoctor ? index.doctor : null,
      cards: [...bookingCards, ...cards].slice(0, 6),
      followUps: followUps.slice(0, 4),
    };
  },
};

function handleStructuredIntent(intent, context, index, isHi = false) {
  const lang = isHi ? 'hi-IN' : 'en-IN';
  switch (intent) {
    case 'navigate-page':
    case 'chapters':
      return buildPageNavigationResponse(context, index, isHi);

    case 'concerns':
      return {
        mood: 'happy',
        lang,
        text: isHi
          ? 'अपनी समस्या के अनुसार नीचे दिए गए 8 मुख्य क्षेत्रों में से चुनें:'
          : "Start with whatever you're noticing — here are all 8 patient-concern areas published on Aastha:",
        cards: index.concerns.map(c => ({ badge: 'Concern', title: c.title, meta: c.summary, url: c.url })),
        followUps: [
          { label: 'Popular treatments', intent: 'treatments' },
          { label: 'Fees & follow-up', intent: 'policy' },
          { label: 'Jammu clinics', intent: 'clinics' },
        ],
      };

    case 'treatments': {
      const featuredSlugs = [
        'acne-treatment', 'acne-scar-treatment', 'melasma-treatment', 'hair-fall-treatment',
        'prp-gfc-hair-treatment', 'laser-hair-reduction', 'botulinum-toxin-dermal-fillers',
        'hifu-treatment', 'hydrafacial-medifacial', 'fungal-infection-treatment', 'paediatric-dermatology',
      ];
      const picks = index.treatments.filter(t => featuredSlugs.includes(t.slug)).slice(0, 7);
      return {
        mood: 'happy',
        lang,
        text: isHi
          ? `हमारे पास ${index.treatments.length} प्रकाशित त्वचा व बाल उपचार गाइड हैं! प्रमुख गाइड नीचे हैं:`
          : `We have ${index.treatments.length} published dermatology guides! Here are popular starting points — or type/speak any treatment name below:`,
        cards: [
          ...picks.map(t => ({ badge: 'Guide', title: t.shortTitle, meta: cleanSummary(t.summary, t.group), url: t.url })),
          { badge: 'All 52', title: 'Open the full 52-guide treatment directory', meta: 'Filter by medical, laser, hair, aesthetic & surgical care', url: '/treatments/' },
        ],
        followUps: [
          { label: 'Browse by concern', intent: 'concerns' },
          { label: 'Consultation fees', intent: 'policy' },
        ],
      };
    }

    case 'clinics':
      return {
        mood: 'happy',
        lang,
        text: isHi
          ? 'दोनों जम्मू क्लिनिक सुबह 10:00 से रात 8:00 बजे तक खुले रहते हैं। डॉ. चीना लंगर करण नगर में 11:00–3:00 और पलौरा में 6:00–8:00 बजे परामर्श देती हैं:'
          : "Both Jammu clinics are open 10:00 AM–8:00 PM. Dr. Cheena Langer consults at Karan Nagar / Amphalla (11:00 AM–3:00 PM) and Paloura Chowk (6:00 PM–8:00 PM) — always confirm same-day availability with reception:",
        clinics: index.clinics,
        reception: index.reception,
        followUps: [
          { label: 'Fee & 10-day follow-up', intent: 'policy' },
          { label: 'Prepare a visit request', intent: 'booking' },
          { label: 'Meet Dr. Cheena Langer', intent: 'doctor' },
        ],
      };

    case 'policy':
      return {
        mood: 'acknowledge',
        lang,
        text: isHi
          ? 'दोनों जम्मू क्लिनिक में परामर्श शुल्क ₹500 है और उसी समस्या के लिए 10 दिनों के भीतर एक फॉलो-अप शामिल है:'
          : 'A dermatologist consultation is ₹500 at either Jammu clinic, and includes one follow-up for the same concern within 10 days:',
        policy: index.policy,
        reception: index.reception,
        followUps: [
          { label: 'How booking works', intent: 'booking' },
          { label: 'Compare Jammu clinics', intent: 'clinics' },
          { label: 'Browse concerns', intent: 'concerns' },
        ],
      };

    case 'booking':
      return {
        mood: 'acknowledge',
        lang,
        text: isHi
          ? 'हमारे अपॉइंटमेंट पेज पर क्लिनिक और तारीख चुनें, प्री-फिल्ड व्हाट्सऐप संदेश की समीक्षा करें और स्वयं भेजें। रिसेप्शन समय की पुष्टि करता है।'
          : 'Pick your Jammu branch and concern on our appointment page, consent to open a prefilled WhatsApp message, review it yourself, and send. Reception then confirms availability — nothing is stored in Derma Dew.',
        policy: index.policy,
        reception: index.reception,
        cards: [{ badge: 'Booking', title: 'Open appointment request form', meta: 'Choose Karan Nagar or Paloura and prepare your WhatsApp message', url: '/book-appointment/' }],
        followUps: [
          { label: 'Jammu clinic timings & maps', intent: 'clinics' },
          { label: 'Meet Dr. Cheena Langer', intent: 'doctor' },
        ],
      };

    case 'doctor':
      return {
        mood: 'happy',
        lang,
        text: isHi
          ? 'डॉ. चीना लंगर (एमडी डर्मेटोलॉजी, वेनेरियोलॉजी एवं लेप्रोलॉजी) जम्मू के दोनों क्लिनिक में मेडिकल, लेज़र और हेयर-ट्रांसप्लांट सेवाएं देती हैं:'
          : 'Dr. Cheena Langer (MD Dermatology, Venereology & Leprology) leads diagnosis-first medical, laser, hair, and dermato-cosmetic care across both Jammu clinics:',
        doctor: index.doctor,
        followUps: [
          { label: 'Clinic consultation slots', intent: 'clinics' },
          { label: 'Consultation fee & policy', intent: 'policy' },
          { label: 'Read Skin Journal', intent: 'journal' },
        ],
      };

    case 'journal':
      return {
        mood: 'happy',
        lang,
        text: isHi
          ? `द स्किन जर्नल में त्वचा और बालों पर ${index.journal.length} उपयोगी लेख हैं:`
          : `The Skin Journal has ${index.journal.length} patient-education articles to help you understand skin changes and prepare consultation questions:`,
        cards: index.journal.slice(0, 6).map(j => ({ badge: 'Article', title: j.title, meta: j.summary, url: j.url })),
        followUps: [
          { label: 'Open all 10 articles', intent: 'journal-all' },
          { label: 'Browse patient concerns', intent: 'concerns' },
        ],
      };

    case 'journal-all':
      return {
        mood: 'happy',
        lang,
        text: `Here are all ${index.journal.length} published Skin Journal articles:`,
        cards: index.journal.map(j => ({ badge: 'Article', title: j.title, meta: j.summary, url: j.url })),
        followUps: [{ label: 'Browse treatments', intent: 'treatments' }],
      };

    case 'folio':
      return {
        mood: 'celebrate',
        lang,
        text: "The Clinical Folio lets you tick reading points from this guide and copy your own shortlist of questions to bring into your consultation!",
        cards: [{ badge: 'Folio', title: 'Jump to the Clinical Folio on this page', meta: 'Inspect reading points and prepare your questions', url: '#guide-preparation', inPage: true }],
        followUps: [
          { label: 'Chapters on this page', intent: 'chapters' },
          { label: 'Prepare an appointment request', intent: 'booking' },
        ],
      };

    case 'related': {
      const current = index.treatments.find(t => t.slug === context.pageSlug);
      const related = index.treatments.filter(t => t.slug !== context.pageSlug && (!current || t.group === current.group)).slice(0, 6);
      return {
        mood: 'happy',
        lang,
        text: current ? `Here are related published guides in ${GROUP_LABELS[current.group] || 'this specialty'}:` : 'Here are related published guides you might find useful:',
        cards: related.map(t => ({ badge: 'Guide', title: t.shortTitle, meta: cleanSummary(t.summary, t.group), url: t.url })),
        followUps: [
          { label: 'Browse all concerns', intent: 'concerns' },
          { label: 'Consultation fees', intent: 'policy' },
        ],
      };
    }

    case 'accessibility':
      return {
        mood: 'acknowledge',
        lang,
        text: isHi
          ? 'आप नीचे से एनीमेशन रोक सकते हैं या टेक्स्ट का आकार बड़ा कर सकते हैं। वेबसाइट कीबोर्ड और स्क्रीन-रीडर के लिए भी तैयार है।'
          : "You can pause or resume animations, adjust reading text size, or have page sections read aloud right from here — Aastha also honours Reduced Motion and full keyboard navigation.",
        accessibilityToggle: true,
        followUps: [
          { label: 'Make the text bigger', query: 'make the text bigger' },
          { label: 'Reset text size', query: 'reset text size' },
          { label: 'Read this section aloud', query: 'read this section aloud' },
        ],
      };

    case 'how-to':
      return {
        mood: 'happy',
        lang,
        text: isHi
          ? 'शुरुआत करने का सबसे आसान तरीका: लक्षण देखने के लिए Patient Concerns, उपचार के लिए Treatments, और अपॉइंटमेंट के लिए Book Appointment चुनें।'
          : "Here's the easiest way around Aastha: start with Patient Concerns if you're describing symptoms, open Treatments to read about procedures, use the Clinical Folio inside guides to shortlist questions, and visit Book Appointment when ready to message reception.",
        cards: [
          { badge: 'Step 1', title: 'Patient concerns (8 areas)', meta: 'Browse by what you notice', url: '/conditions/' },
          { badge: 'Step 2', title: 'Treatment guides (52)', meta: 'Detailed dermatologist-led guides', url: '/treatments/' },
          { badge: 'Step 3', title: 'Jammu clinics & hours', meta: 'Compare Karan Nagar & Paloura', url: '/locations/' },
          { badge: 'Step 4', title: 'Request a consultation', meta: 'Consent-controlled WhatsApp draft', url: '/book-appointment/' },
        ],
        followUps: [
          { label: 'Accessibility & motion controls', intent: 'accessibility' },
          { label: 'Fees & 10-day follow-up', intent: 'policy' },
        ],
      };

    default:
      return buildOpeningMessage(context, lang);
  }
}

function handleUrgentOrOutOfScope(rawText, isHi) {
  const low = String(rawText || '').toLowerCase();
  if (!URGENT_OR_INJURY_RE.test(low)) return null;

  const isEmergencyRedFlag = /\b(chest\s+pain|can'?t\s+breathe|trouble\s+breathing|shortness\s+of\s+breath|swollen\s+(lips|tongue|throat)|anaphylaxis|unconscious|fainted|seizure|heavy\s+bleeding|won'?t\s+stop\s+bleeding|suicid\w*|emergency|खून\s*बह\s*रहा|सांस\s*लेने\s*में\s*तकलीफ)\b/i.test(low);
  const isLimbOrPhysicalInjury = /\b(hurt\s+(in\s+)?my\s+(leg|arm|hand|foot|knee|back|head|neck|ankle|shoulder)|injured|broke|fractur|sprain|twisted|deep\s+cut|severe\s+burn|dog\s+bite|snake\s+bite|पैर\s*में\s*चोट|चोट\s*लग\s*गई)\b/i.test(low);
  const isBleedingMole = /\b(bleeding\s+mole|rapidly\s+(growing|changing)\s+(mole|spot))\b/i.test(low);

  if (isEmergencyRedFlag) {
    return {
      mood: 'reassure',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi
        ? 'यह सुनकर चिंता हुई — कृपया देरी न करें। ऐसे लक्षणों के लिए तुरंत नज़दीकी अस्पताल या इमरजेंसी मेडिकल सेवा (108 / 112) से संपर्क करें। आपकी सुरक्षा सबसे पहले है।'
        : "That sounds urgent — please don't wait for a routine clinic booking. Please seek immediate medical attention at the nearest hospital emergency department or call local emergency services (108 / 112) right away.",
      guardrail: {
        title: isHi ? 'तुरंत चिकित्सीय सहायता लें' : 'Seek immediate medical care',
        body: isHi
          ? 'डर्मा ड्यू आपातकालीन जांच नहीं कर सकता। कृपया नज़दीकी अस्पताल या 108 / 112 पर संपर्क करें।'
          : 'Derma Dew cannot assess emergencies. Please go to the nearest emergency hospital or call 108 / 112 immediately.',
        actions: [],
      },
      followUps: [],
    };
  }

  if (isLimbOrPhysicalInjury) {
    return {
      mood: 'reassure',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi
        ? 'मुझे सुनकर दुख हुआ कि आपके पैर/शरीर में चोट लगी है — उम्मीद है दर्द ज़्यादा न हो। मैं त्वचा क्लिनिक का वेबसाइट सहायक हूँ, इसलिए चोट का आकलन नहीं कर सकता। यदि गिरने, मोच, सूजन, गहरे घाव या तेज़ दर्द की समस्या है, तो कृपया तुरंत जनरल फ़िज़ीशियन, ऑर्थोपेडिक डॉक्टर या नज़दीकी क्लिनिक को दिखाएँ। अगर यह केवल त्वचा की सतही खरोंच या रैश है और कोई आपात स्थिति नहीं है, तो मैं आपको हमारे त्वचा गाइड दिखा सकता हूँ।'
        : "I'm sorry to hear you're hurt — I hope it isn't too painful. Because I'm a dermatology website assistant, I can't assess physical injuries. If you have swelling, a sprain, deep cut, trouble putting weight on your leg, or strong pain, please see a general physician, orthopaedic doctor, or urgent care clinic promptly. Is this an injury to the bone/muscle, or a minor surface skin graze or rash?",
      guardrail: {
        title: isHi ? 'पहले सही डॉक्टर को दिखाएँ' : 'Safety-first medical guidance',
        body: isHi
          ? 'चोट, मोच, सूजन या गहरे घाव के लिए जनरल डॉक्टर, ऑर्थोपेडिक विशेषज्ञ या इमरजेंसी केयर सही विकल्प है। त्वचा की सतही समस्या के लिए ही त्वचा विशेषज्ञ से मिलें।'
          : 'For sprains, falls, deep cuts, or leg pain, a general physician, orthopaedic doctor, or urgent care clinic is the safest first step — rather than waiting for a routine dermatology visit.',
        actions: [],
      },
      followUps: [
        { label: "It's a surface skin rash or graze", query: 'I have a surface skin rash or irritation' },
        { label: 'General skin concerns', intent: 'concerns' },
      ],
    };
  }

  if (isBleedingMole) {
    return {
      mood: 'reassure',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: isHi
        ? 'किसी भी तेजी से बदलते या खून बहने वाले तिल/निशान की जल्द से जल्द त्वचा विशेषज्ञ द्वारा प्रत्यक्ष जांच कराना ज़रूरी है। कृपया आस्था रिसेप्शन पर कॉल करें ताकि वे जल्द परामर्श के बारे में मार्गदर्शन दे सकें।'
        : "A mole or spot that is bleeding or changing rapidly should be examined promptly in person by a dermatologist. I can't assess spots online, so please call Aastha's reception directly for guidance on being seen promptly (or visit urgent care if there is heavy bleeding).",
      guardrail: {
        title: 'Prompt in-person examination recommended',
        body: 'Changing or bleeding moles should be evaluated promptly by a qualified dermatologist rather than relying on online information.',
        actions: [
          { label: 'Call reception (70066 13362)', url: 'tel:+917006613362', primary: true },
        ],
      },
      followUps: [{ label: 'Jammu clinic timings', intent: 'clinics' }],
    };
  }

  return null;
}

function handleEmpatheticDermatologyConcern(rawText, index, isHi) {
  const low = String(rawText || '').toLowerCase();

  // Nervous about seeing a doctor / unsure what treatment they need
  if (/\b(nervous|scared|anxious|afraid|shy|embarrassed)\s+(about\s+)?(going\s+to\s+a\s+doctor|seeing\s+a\s+doctor|visiting|dermatologist|clinic)\b/i.test(low)) {
    return {
      mood: 'reassure',
      lang: isHi ? 'hi-IN' : 'en-IN',
      suggestBooking: true,
      text:
        "It's completely normal to feel nervous before seeing a doctor — many patients feel the exact same way at first. At Aastha Skin Centre, Dr. Cheena Langer starts with a calm, unhurried conversation and examination, explains what she sees in plain language, and never rushes you into any procedure. Would you like to read about Dr. Langer first, or prepare a simple consultation request whenever you feel ready?",
      cards: [
        { badge: 'Doctor', title: 'Meet Dr. Cheena Langer', meta: 'MD Dermatology, Venereology & Leprology', url: '/dr-cheena-langer/' },
      ],
      followUps: [
        { label: 'Prepare an appointment request', query: 'Prepare my appointment request' },
        { label: 'Consultation fee & what to expect', intent: 'policy' },
      ],
    };
  }

  if (/\b(don'?t\s+know\s+what\s+treatment|not\s+sure\s+what\s+treatment|unsure\s+what\s+i\s+need|confused\s+about\s+treatment)\b/i.test(low)) {
    return {
      mood: 'reassure',
      lang: isHi ? 'hi-IN' : 'en-IN',
      suggestBooking: true,
      text:
        "You don't need to figure out the treatment name beforehand — that's what a dermatologist consultation is for! If you tell me in everyday words what you're noticing (like hair shedding, dark patches, pimples, or itching), I can share the clearest Aastha guides, or help you prepare an appointment request with Dr. Cheena Langer.",
      cards: [
        { badge: 'Directory', title: 'Browse by what you notice (8 concern areas)', meta: 'Plain-language guide to skin, hair & nail concerns', url: '/conditions/' },
      ],
      followUps: [
        { label: 'Prepare an appointment request', query: 'Prepare my appointment request' },
        { label: 'Consultation fee (₹500)', intent: 'policy' },
      ],
    };
  }

  // Strange mark / worried about a spot
  if (/\b((strange|weird|new|unusual|dark|red)\s+(mark|spot|patch)|worried\s+about\s+(this|a|my)\s+(spot|mark|mole|patch|rash))\b/i.test(low)) {
    const spotGuides = (index?.treatments || [])
      .filter(t => /mole|pigmentation|vitiligo|fungal|eczema/i.test(`${t.slug} ${t.shortTitle}`))
      .slice(0, 3)
      .map(t => ({ badge: 'Guide', title: t.shortTitle, meta: cleanSummary(t.summary, t.group), url: t.url }));
    return {
      mood: 'reassure',
      lang: isHi ? 'hi-IN' : 'en-IN',
      suggestBooking: true,
      text:
        "It's completely understandable to feel concerned when you notice an unfamiliar mark or spot on your skin. I can't diagnose what it is, and having a dermatologist examine it in person is the safest way to get peace of mind. How long have you noticed it, and has it been itching or changing? If you'd like, I can help you prepare a consultation request with Dr. Cheena Langer.",
      cards: spotGuides,
      followUps: [
        { label: 'Prepare an appointment request', query: 'Prepare my appointment request for Wart, mole or skin growth' },
        { label: 'Jammu clinic timings', intent: 'clinics' },
      ],
    };
  }

  // Child's skin itching
  if (/\b(child'?s?|kid'?s?|baby'?s?|son'?s?|daughter'?s?)\s+skin\b/i.test(low)) {
    const childGuides = (index?.treatments || [])
      .filter(t => /paediatric|eczema|allergy|fungal/i.test(`${t.slug} ${t.shortTitle}`))
      .slice(0, 3)
      .map(t => ({ badge: 'Guide', title: t.shortTitle, meta: cleanSummary(t.summary, t.group), url: t.url }));
    return {
      mood: 'reassure',
      lang: isHi ? 'hi-IN' : 'en-IN',
      suggestBooking: true,
      text:
        "It's always stressful when a child is uncomfortable with itchy skin. Children's skin can react to dryness, allergies, eczema, or mild infections — and an in-person assessment with Dr. Cheena Langer helps find gentle, age-appropriate care (if there is fever, spreading swelling, or breathing trouble, please see a paediatrician or urgent care right away). How long has the itching been bothering them?",
      cards: childGuides,
      followUps: [
        { label: 'Prepare an appointment request', query: 'Prepare my appointment request for Allergy, eczema or itching' },
        { label: 'Jammu clinic timings', intent: 'clinics' },
      ],
    };
  }

  // Hair keeps falling out
  if (/\b(hair\s+keeps\s+falling|losing\s+a\s+lot\s+of\s+hair|hair\s+is\s+falling\s+out)\b/i.test(low)) {
    const hairGuides = (index?.treatments || [])
      .filter(t => /hair-fall|prp|alopecia/i.test(`${t.slug} ${t.shortTitle}`))
      .slice(0, 3)
      .map(t => ({ badge: 'Guide', title: t.shortTitle, meta: cleanSummary(t.summary, t.group), url: t.url }));
    return {
      mood: 'reassure',
      lang: isHi ? 'hi-IN' : 'en-IN',
      suggestBooking: true,
      text:
        "Persistent hair fall can feel really worrying, and you're definitely not alone. Shedding can have several everyday or medical triggers, which is why Dr. Cheena Langer checks scalp health and history carefully before suggesting a plan. Roughly how long have you noticed increased hair fall? You can read our published Hair Fall guide below, or I can prepare an appointment request for you.",
      cards: hairGuides,
      followUps: [
        { label: 'Prepare an appointment request', query: 'Prepare my appointment request for Hair fall or scalp concern' },
        { label: 'Consultation fee & follow-up', intent: 'policy' },
      ],
    };
  }

  return null;
}

function detectOperatorAction(rawText, index, isHi) {
  const norm = normaliseMultilingualText(rawText).toLowerCase();

  // Compare clinics side-by-side
  if (/\b(compare\s+(both\s+)?(jammu\s+)?(clinics?|branches?)|difference\s+between\s+karan|karan\s+nagar\s+vs\s+paloura)\b/i.test(norm) && index?.clinics?.length) {
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: 'Here is a side-by-side comparison of both Aastha Skin Centre Jammu branches from our published clinic schedule (confirm same-day doctor availability with reception before travelling):',
      clinics: index.clinics,
      reception: index.reception,
      followUps: [
        { label: 'Prepare an appointment request', query: 'Prepare my appointment request' },
        { label: 'Consultation fees & 10-day follow-up', intent: 'policy' },
      ],
    };
  }

  // Open clinic Google Maps directions or "Take me to Paloura / Karan Nagar"
  if (/(?:\b(?:open|show|get)\s+(?:google\s+maps?\s+)?directions?\s+(?:to\s+|for\s+)?|\btake\s+me\s+to\s+)(paloura|palora|karan\s*nagar|amphalla|amphala)\b/i.test(norm)) {
    const isPaloura = /paloura|palora/i.test(norm);
    const branchKey = isPaloura ? 'paloura' : 'karan-nagar';
    const label = isPaloura ? 'Paloura Chowk' : 'Karan Nagar / Amphalla';
    const clinic = (index?.clinics || []).find(c => (isPaloura ? /paloura/i.test(c.slug || c.name) : /karan/i.test(c.slug || c.name)));
    const wantsMaps = /\b(directions?|maps?|route|navigate)\b/i.test(norm);
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: wantsMaps
        ? `Opening Google Maps directions to our ${label} clinic! If your browser blocked the new tab, use the direct Directions button below.`
        : `Here is our ${label} branch — opening the clinic page or tap Directions below for Google Maps!`,
      action: wantsMaps
        ? { type: 'openDirections', branch: branchKey }
        : { type: 'navigate', url: clinic?.url || `/locations/${branchKey}/` },
      recommendedBranch: branchKey,
      clinics: clinic ? [clinic] : index?.clinics,
      reception: index?.reception,
    };
  }

  // Search website content explicitly ("Search the website for melasma" / "Search site for laser")
  const siteSearchMatch = norm.match(/\bsearch\s+(?:the\s+)?(?:site|website|aastha)\s+(?:for\s+)?(.+)/i);
  if (siteSearchMatch && siteSearchMatch[1].trim().length >= 2) {
    const q = siteSearchMatch[1].trim().slice(0, 80);
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: `Searching Aastha's published guides and articles for “${q}” — you can open the full search page directly:`,
      action: { type: 'searchSite', query: q },
      cards: [{ badge: 'Search', title: `Search Aastha for “${q}”`, meta: 'Open published site search results', url: `/search/?query=${encodeURIComponent(q)}` }],
    };
  }

  // Jump to a specific published guide chapter on the current page ("Go to risks section" / "Jump to FAQ")
  if (/\b(jump|go|scroll)\s+to\s+(?:the\s+)?(faq|frequently\s+asked|risks?|recovery|preparation|before\s+your\s+consultation|overview|causes?|treatment\s+options?)\s*(section|chapter|part)?\b/i.test(norm)) {
    const m = norm.match(/\b(faq|frequently\s+asked|risks?|recovery|preparation|before\s+your\s+consultation|overview|causes?|treatment\s+options?)\b/i);
    const wanted = (m?.[1] || '').toLowerCase();
    const anchor = /preparation|before/.test(wanted) ? 'guide-preparation' : /faq|frequently/.test(wanted) ? 'frequently-asked-questions' : wanted.replace(/\s+/g, '-');
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: `Jumping to the ${wanted} section on this page!`,
      action: { type: 'openSection', anchor },
    };
  }

  // Help with Clinical Folio OR patient consultation preparation checklist
  if (/\b(clinical\s+folio|reading[\s-]point\s+checklist|folio\s+help)\b/i.test(norm)) {
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: 'Each treatment guide includes a Clinical Folio where you can tick reading points and copy your own shortlist of consultation questions! If you are on a treatment guide, I can jump right to it now — otherwise pick any treatment guide to try it.',
      action: { type: 'folioHelp' },
      cards: [{ badge: 'Directory', title: 'Browse all 52 treatment guides', meta: 'Each guide includes a Clinical Folio checklist', url: '/treatments/' }],
    };
  }

  if (/\b(visit\s+checklist|consultation\s+(prep|preparation)\s*checklist|patient\s+checklist|how\s+to\s+prepare\s+for\s+(my\s+)?(visit|consultation))\b/i.test(norm)) {
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: 'Here is a simple checklist to help you get the most out of your consultation with Dr. Cheena Langer — tick items off as you get ready:',
      prepChecklist: index?.policy?.preparationChecklist || [
        'Bring previous prescriptions, biopsy/lab reports, or recent dermatology notes',
        'Note the names of creams, face washes, shampoos, or tablets you currently use',
        'Write down 2–3 main questions you want to ask the dermatologist',
        'Confirm same-day consultation hours with reception before travelling',
      ],
      policy: index?.policy || null,
      reception: index?.reception || null,
      followUps: [
        { label: 'Prepare appointment request', query: 'Prepare my appointment request' },
        { label: 'Compare Jammu clinics', query: 'Compare both Jammu clinics' },
      ],
    };
  }

  // Copy an approved educational link
  if (/\bcopy\s+(the\s+)?([a-z\s]+?)\s*(guide\s+|article\s+|page\s+)?link\b/i.test(norm)) {
    const m = norm.match(/\bcopy\s+(the\s+)?([a-z\s]+?)\s*(guide\s+|article\s+|page\s+)?link\b/i);
    const topic = (m?.[2] || '').trim();
    const match = (index?.treatments || []).find(t => `${t.shortTitle} ${t.slug}`.toLowerCase().includes(topic)) ||
      (index?.journal || []).find(j => j.title.toLowerCase().includes(topic));
    if (match) {
      return {
        mood: 'celebrate',
        lang: isHi ? 'hi-IN' : 'en-IN',
        text: `Copied the verified Aastha link for “${match.shortTitle || match.title}” to your clipboard!`,
        action: { type: 'copyLink', url: match.url },
        cards: [{ badge: 'Copied link', title: match.shortTitle || match.title, meta: match.url, url: match.url }],
      };
    }
  }

  // Search for specific Skin Journal articles
  if (/\b(search|find)\s+(skin\s+journal\s+)?articles?\s+(about|on|for)\s+(.+)/i.test(norm)) {
    const term = norm.match(/\b(?:about|on|for)\s+(.+)/i)?.[1]?.trim() || '';
    const hits = (index?.journal || []).filter(j => `${j.title} ${j.summary}`.toLowerCase().includes(term.toLowerCase())).slice(0, 4);
    return {
      mood: 'happy',
      lang: isHi ? 'hi-IN' : 'en-IN',
      text: hits.length
        ? `Here are Skin Journal articles matching “${term}”:`
        : `I didn't find an exact Skin Journal title for “${term}”, so here's the full site search plus our Skin Journal directory:`,
      cards: hits.length
        ? hits.map(j => ({ badge: 'Journal', title: j.title, meta: j.summary, url: j.url }))
        : [
            { badge: 'Search', title: `Search Aastha for “${term}”`, meta: 'Open Wagtail search', url: `/search/?query=${encodeURIComponent(term)}` },
            { badge: 'Journal', title: 'Open The Skin Journal', meta: 'Browse all 10 published articles', url: '/blog/' },
          ],
    };
  }

  return null;
}

const CLIENT_PII_RE = /\b(?:\+?91[\s\-]?)?[6-9]\d{9}\b|\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b|\b\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b|\b(my\s+name\s+is\s+[A-Za-z]|my\s+(phone|mobile|number|address|email)\s+is|mera\s+naam\s+[A-Za-z\u0900-\u097F])/i;

/**
 * Multi-provider engine with Hosted Free Cloud AI (/ __derma-dew/chat/) +
 * dedicated local deterministic booking state machine + unconditional Wagtail CMS fallback.
 *
 * - Personal booking details & PII NEVER leave the device.
 * - Acute injuries / urgent red flags receive calm local safety-first guidance (no false PII notice!).
 * - Casual questions stay natural without forced medical CTAs.
 */
export function createDewEngine({
  fetchIndex,
  chatUrl = '/__derma-dew/chat/',
  enableHosted = true,
  provider = DeterministicCmsProvider,
} = {}) {
  let cachedIndex = null;
  let pendingFetch = null;
  let lastMeta = { provider: provider.name || 'deterministic', fallbackReason: '', externalTransmitted: false };
  const sessionId = `dew-${Math.random().toString(36).slice(2, 10)}`;
  const history = [];
  const orchestrator = createConversationOrchestrator();
  const bookingMachine = createBookingStateMachine({
    onAnalytics: (eventName, params) => trackDewEvent(eventName, params),
  });
  // Restore carried clinic into orchestrator if logistics were persisted across same-tab navigation
  const _initSnap = bookingMachine.getSnapshot();
  if (_initSnap.state !== 'idle') {
    orchestrator.syncFromBookingSnapshot(_initSnap, 'restored_session_draft');
  }

  async function ensureIndex() {
    if (cachedIndex) return cachedIndex;
    if (!pendingFetch) {
      pendingFetch = Promise.resolve()
        .then(() => fetchIndex())
        .then(data => {
          cachedIndex = data;
          return data;
        })
        .catch(() => null);
    }
    return pendingFetch;
  }

  async function tryHostedCloudAI({ query, context, lang }) {
    if (!enableHosted || !chatUrl || !query) return null;
    // 1. Client-side PII barrier (ONLY actual personal identifiers!)
    if (CLIENT_PII_RE.test(query)) {
      lastMeta = {
        provider: 'deterministic-cms-privacy-local',
        fallbackReason: 'pii_blocked_locally',
        externalTransmitted: false,
        privacyNotice: 'For your privacy, I kept your personal contact details off external AI services. Please avoid sharing phone numbers or emails in open chat.',
      };
      return null;
    }
    // 2. Urgent physical injury / sensitive medical condition / clinical guardrail barrier
    //    (STRICTLY LOCAL — ZERO transmission of HIV, immunosuppression, pregnancy, cancer, diabetes, etc. to external AI!)
    if (URGENT_OR_INJURY_RE.test(query)) {
      lastMeta = { provider: 'deterministic-cms-safety-local', fallbackReason: 'urgent_or_out_of_scope_local', externalTransmitted: false, privacyNotice: '' };
      return null;
    }
    if (SENSITIVE_MEDICAL_CONDITION_RE.test(query)) {
      lastMeta = { provider: 'deterministic-cms-sensitive-local', fallbackReason: 'sensitive_medical_condition_local_only', externalTransmitted: false, privacyNotice: '' };
      return null;
    }
    if (CLINICAL_GUARDRAIL_RE.test(query)) {
      lastMeta = { provider: 'deterministic-cms-privacy-local', fallbackReason: 'clinical_local_only', externalTransmitted: false, privacyNotice: '' };
      return null;
    }
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 9500);
    try {
      const res = await fetch(chatUrl, {
        method: 'POST',
        credentials: 'same-origin',
        headers: {
          'Content-Type': 'application/json',
          'X-Dew-Session': sessionId,
        },
        body: JSON.stringify({
          query,
          lang,
          context: {
            pageFamily: context.pageFamily || 'home',
            pagePath: context.pagePath || '/',
            pageTitle: context.pageTitle || 'Aastha Skin Centre',
            activeTask: orchestrator.snapshot().activeTask,
            selectedClinic: orchestrator.snapshot().selectedClinic,
            startingLocation: orchestrator.snapshot().startingLocation,
            hasBookingDraft: bookingMachine.hasActiveDraft(),
          },
          memory: orchestrator.snapshot().patientMemory,
          history: history
            .slice(-6)
            .filter(h => h?.text && !CLIENT_PII_RE.test(h.text) && !SENSITIVE_MEDICAL_CONDITION_RE.test(h.text))
            .map(h => ({ role: h.role, text: h.text })),
        }),
        signal: ctrl.signal,
      });
      if (!res.ok) {
        lastMeta = { provider: 'deterministic-cms', fallbackReason: `http_${res.status}`, externalTransmitted: false };
        return null;
      }
      const data = await res.json();
      if (!data || data.fallbackToLocal || !data.reply) {
        lastMeta = {
          provider: data?.provider || 'deterministic-cms',
          fallbackReason: data?.reason || 'fallback_requested',
          externalTransmitted: false,
          privacyNotice: data?.privacyNotice || '',
        };
        return null;
      }
      lastMeta = {
        provider: data.provider || 'hosted-free-ai',
        model: data.model || '',
        fallbackReason: '',
        externalTransmitted: true,
        usage: data.usage || null,
        ragMeta: data.ragMeta || null,
        validationFlags: data.validationFlags || [],
      };
      if (data.ragMeta) {
        orchestrator.updatePatientMemory(query, data.ragMeta);
      }
      const memNow = orchestrator.snapshot().patientMemory;
      const cards = (Array.isArray(data.cards) ? data.cards : []).filter(c =>
        isClientCardCompatible(c.url, c.title, memNow.activeTopic, memNow.excludedTopics)
      );
      const suggestBooking = Boolean(data.suggestBooking);
      const followUps = [];
      if (suggestBooking) {
        const inferredConcern = extractConcern(query);
        followUps.push({
          label: 'Prepare appointment request',
          query: inferredConcern ? `Prepare my appointment request for ${inferredConcern}` : 'Prepare my appointment request',
        });
        followUps.push({ label: 'Jammu clinic timings', intent: 'clinics' });
      } else if (cards.length > 0) {
        followUps.push({ label: 'Consultation fee (₹500)', intent: 'policy' });
        followUps.push({ label: 'Prepare appointment request', query: 'Prepare my appointment request' });
      }
      // Strictly NO irrelevant medical CTAs on casual replies (e.g. "Merry Christmas", "Capital of India", "Are you a Muslim?")
      if (bookingMachine.hasActiveDraft() && !followUps.some(f => /appointment/i.test(f.label))) {
        followUps.push({ label: 'Resume appointment draft', query: 'Prepare that message for me' });
      }

      if (suggestBooking) {
        trackDewEvent('dew_consultation_interest', {
          page_family: context.pageFamily || 'home',
          source: 'hosted_ai_empathy',
        });
      }

      return {
        mood: data.mood || 'happy',
        lang: data.lang || lang,
        text: data.reply,
        cards,
        suggestBooking,
        action: data.action || null,
        provider: data.provider,
        model: data.model,
        followUps,
      };
    } catch {
      lastMeta = { provider: 'deterministic-cms', fallbackReason: 'network_or_timeout', externalTransmitted: false };
      return null;
    } finally {
      clearTimeout(timer);
    }
  }

  return {
    providerName: provider.name || 'custom',
    getCachedIndex: () => cachedIndex,
    getLastMeta: () => ({ ...lastMeta }),
    getHistory: () => [...history],
    getBookingSnapshot: () => bookingMachine.getSnapshot(),
    getOrchestratorState: () => orchestrator.snapshot(),
    hasActiveBookingDraft: () => bookingMachine.hasActiveDraft(),
    updateBookingField: patch => {
      const snap = bookingMachine.updateField(patch);
      orchestrator.syncFromBookingSnapshot(snap, 'field_edited');
      return snap;
    },
    updateSummaryField: patch => {
      const snap = bookingMachine.updateSummaryField(patch);
      orchestrator.syncFromBookingSnapshot(snap, 'summary_edited');
      return snap;
    },
    clearSummaryField: fieldName => {
      const snap = bookingMachine.clearSummaryField(fieldName);
      orchestrator.syncFromBookingSnapshot(snap, 'summary_field_removed');
      return snap;
    },
    clearEntireSummary: () => {
      const snap = bookingMachine.clearEntireSummary();
      orchestrator.syncFromBookingSnapshot(snap, 'summary_cleared');
      return snap;
    },
    addConsultationConcern: concern => {
      const snap = bookingMachine.addConsultationConcern(concern);
      orchestrator.syncFromBookingSnapshot(snap, 'concern_added');
      return snap;
    },
    removeConsultationConcern: concern => {
      const snap = bookingMachine.removeConsultationConcern(concern);
      orchestrator.syncFromBookingSnapshot(snap, 'concern_removed');
      return snap;
    },
    markDeliveryStatus: (status, meta) => bookingMachine.markDeliveryStatus(status, meta),
    startBookingDraft: opts => {
      const snap = bookingMachine.startFromContext(opts);
      orchestrator.syncFromBookingSnapshot(snap, 'started_from_context');
      return snap;
    },
    cancelBookingDraft: () => {
      bookingMachine.cancel();
      orchestrator.syncFromBookingSnapshot(bookingMachine.getSnapshot(), 'booking_cancelled');
    },
    reset({ clearBooking = true } = {}) {
      history.length = 0;
      if (clearBooking) bookingMachine.cancel();
      orchestrator.reset({ keepLanguage: true });
    },

    async routeByCoordinates({ lat, lon, mode = 'driving', timingPreference = '', preferredBranch = '', lang = 'en-IN' } = {}) {
      const index = await ensureIndex();
      const carried = preferredBranch || orchestrator.snapshot().selectedClinic || '';
      const prefSlug = /paloura/i.test(carried) ? 'paloura' : /karan/i.test(carried) ? 'karan-nagar' : '';
      try {
        const r = await fetch('/__derma-dew/route-clinic/', {
          method: 'POST',
          credentials: 'same-origin',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ lat, lon, mode, timingPreference, preferredBranch: prefSlug }),
        });
        if (r.ok) {
          const data = await r.json();
          orchestrator.recordRouteResult({
            origin: 'Shared device location',
            recommendedBranch: prefSlug || data.recommendedBranch || '',
            mode: data.mode || mode,
          });
          lastMeta = { provider: 'live-online-routing', fallbackReason: data.routingMode, externalTransmitted: false };
          return formatLiveRouteResponse(data, index, lang, '');
        }
      } catch {}
      return {
        mood: 'curious',
        lang,
        text: 'Live road routing is temporarily unavailable, so I will not estimate kilometres or travel times. Use Google Maps directions on either Jammu clinic card below:',
        clinics: index?.clinics || [],
        reception: index?.reception,
      };
    },

    async ask({ query = '', intent = '', label = '', context = {}, lang = 'en-IN', confidence = 1, fromVoice = false }) {
      const index = await ensureIndex();
      const userText = label || query;
      if (userText) {
        history.push({ role: 'user', text: userText });
      }

      const trimmed = String(query || '').trim();
      const langDetect = detectRegionalLanguage(trimmed, lang);
      const effectiveLang = langDetect.lang || lang || 'en-IN';
      orchestrator.recordLanguage(effectiveLang);
      const isHi = effectiveLang === 'hi-IN';

      // -1. Explicit language switch command ("Speak in Dogri", "Switch to Kashmiri", "हिंदी में बोलो", "Switch to English")
      // Preserves active task, selected clinic, starting location, and booking draft!
      if (trimmed && !intent) {
        const sw = detectLanguageSwitchCommand(trimmed);
        if (sw) {
          orchestrator.recordLanguage(sw.lang);
          lastMeta = { provider: 'deterministic-language-switch', fallbackReason: 'language_switch_local', externalTransmitted: false, privacyNotice: '' };
          const swResp = {
            mood: 'happy',
            lang: sw.lang,
            text: sw.reply,
            action: { type: 'switchLanguage', lang: sw.lang },
          };
          history.push({ role: 'dew', text: swResp.text });
          return swResp;
        }
      }

      // 0. Urgent physical injury / red-flag check FIRST (safety always precedes clinic conversion!)
      if (trimmed && !intent) {
        const urgentResp = handleUrgentOrOutOfScope(trimmed, isHi);
        if (urgentResp) {
          lastMeta = { provider: 'deterministic-cms-safety-local', fallbackReason: 'urgent_or_out_of_scope_local', externalTransmitted: false, privacyNotice: '' };
          history.push({ role: 'dew', text: urgentResp.text });
          return urgentResp;
        }
      }

      // 0b. Preserve voluntarily provided consultation context AND structured non-PII patient memory
      //     (active clinical topic, scalp/skin type, negations like "no allergy or sensitivity")!
      if (trimmed && !intent) {
        orchestrator.updatePatientMemory(trimmed);
      }
      const extractedCtx = trimmed && !intent ? extractConsultationContextFromUtterance(trimmed) : {};
      const mentionedRelation = trimmed && !intent ? extractPatientRelationship(trimmed) : null;
      const activeRel = bookingMachine.getSnapshot().patientRelation || 'myself';
      const isDifferentPatient = Boolean(mentionedRelation && bookingMachine.hasActiveDraft() && mentionedRelation.relation !== activeRel);
      if (Object.keys(extractedCtx).length && !isDifferentPatient) {
        orchestrator.recordConsultationContext(extractedCtx);
        // Never overwrite an existing primary concern silently when same patient mentions a second concern
        if (bookingMachine.hasActiveDraft() && bookingMachine.getSnapshot().draft.concern && extractedCtx.primaryReason) {
          const { primaryReason: _skipOverwrite, ...restCtx } = extractedCtx;
          bookingMachine.mergeConsultationContext(restCtx);
        } else {
          bookingMachine.mergeConsultationContext(extractedCtx);
        }
      }

      // 0c. Significant Underlying Medical Condition Handler (e.g. HIV, immune health, pregnancy, diabetes, chemotherapy)
      //     STRICTLY LOCAL: acknowledges respectfully, never ignores, never implies treatment suitability,
      //     never endorses skincare brands, never conducts an unqualified clinical interview, and NEVER falsely
      //     claims to have forwarded medical details to Dr. Cheena Langer!
      if (trimmed && !intent && SENSITIVE_MEDICAL_CONDITION_RE.test(trimmed)) {
        const carriedClinic = orchestrator.snapshot().selectedClinic || '';
        const matchingGuides = extractedCtx.primaryReason
          ? (index?.treatments || [])
              .filter(t => `${t.shortTitle} ${t.slug} ${t.group}`.toLowerCase().includes(extractedCtx.primaryReason.split(' ')[0].toLowerCase()))
              .slice(0, 2)
              .map(t => ({ badge: 'Guide', title: t.shortTitle, meta: cleanSummary(t.summary, t.group), url: t.url }))
          : [];
        const isCaptureOn = typeof document !== 'undefined' && document.body?.dataset?.receptionCaptureEnabled === 'true';

        lastMeta = {
          provider: 'deterministic-cms-sensitive-local',
          fallbackReason: 'sensitive_medical_condition_local_only',
          externalTransmitted: false,
          privacyNotice: '',
        };

        const branchBit = carriedClinic ? ` at our ${carriedClinic} clinic` : '';
        const handoffHonesty = isCaptureOn
          ? 'I have NOT forwarded anything on my own. If you choose to prepare an appointment draft, you can keep sensitive medical details strictly for private in-person discussion with Dr. Cheena Langer, or separately review and give explicit informed consent for a restricted doctor-only note (hidden from reception and excluded from WhatsApp).'
          : 'I cannot forward medical details directly to Dr. Cheena Langer on my own (and nothing has been sent). For your privacy, we recommend keeping sensitive medical details strictly for private in-person discussion with Dr. Cheena Langer — you can still prepare a non-sensitive appointment request and review/edit every line before sharing.';

        const resp = {
          mood: 'reassure',
          lang: effectiveLang,
          localBookingOnly: true,
          text:
            `Thank you for sharing that important medical context. Skin or hair concerns alongside an underlying medical condition or systemic medications need an in-person dermatological evaluation so Dr. Cheena Langer can consider safety and medication interactions directly — I cannot assess treatment suitability or recommend skincare products here. ` +
            `For your privacy, I kept this strictly on your device (never sent to external AI or saved in browser storage). ${handoffHonesty}`,
          cards: matchingGuides,
          followUps: [
            {
              label: carriedClinic ? `Review consultation summary (${carriedClinic})` : 'Review consultation summary',
              query: 'Review my consultation summary',
            },
            {
              label: carriedClinic ? `Prepare appointment at ${carriedClinic}` : 'Prepare an appointment request',
              query: carriedClinic ? `Prepare an appointment at ${carriedClinic}` : 'Prepare an appointment request',
            },
            { label: 'Jammu clinic timings', intent: 'clinics' },
          ],
        };
        history.push({ role: 'dew', text: resp.text });
        return resp;
      }

      // 0d. Intelligent Current-Location Handling ("MY LOCATION", "Where I am right now", "Near me", "Take me from here")
      //     NEVER submits literal strings like "MY LOCATION" to locality geocoding!
      if (trimmed && !intent && CURRENT_LOCATION_INTENT_RE.test(trimmed)) {
        const carried = orchestrator.snapshot().selectedClinic || '';
        const explicitBranch = /paloura/i.test(trimmed) ? 'Paloura Chowk' : /karan\s*nagar|amphalla/i.test(trimmed) ? 'Karan Nagar' : '';
        const targetBranch = explicitBranch || carried;
        lastMeta = {
          provider: 'deterministic-current-location-prompt',
          fallbackReason: 'consent_geolocation_requested',
          externalTransmitted: false,
          privacyNotice: '',
        };
        const targetNote = targetBranch
          ? ` to our ${targetBranch} clinic (plus comparison with the other Jammu branch)`
          : ' to both Aastha Jammu branches (Karan Nagar / Amphalla and Paloura Chowk)';
        const resp = {
          mood: 'happy',
          lang: effectiveLang,
          text:
            `I can calculate road directions from your current location${targetNote}. ` +
            `Tap “Use my current location” below to grant browser location permission — your coordinates are used once in memory for directions and are never stored. ` +
            `If you prefer not to share location access, just type your Jammu locality or landmark (e.g. Rupnagar, Gandhi Nagar, Narwal, Trikuta Nagar).`,
          requestCurrentLocation: {
            preferredBranch: targetBranch,
          },
          reception: index?.reception || null,
          followUps: [
            { label: 'Compare both Jammu clinics', query: 'Compare both Jammu clinics' },
            ...(targetBranch ? [{ label: `Prepare appointment at ${targetBranch}`, query: `Prepare an appointment request at ${targetBranch}` }] : []),
          ],
        };
        history.push({ role: 'dew', text: resp.text });
        return resp;
      }

      // 0e. Direct Communication Actions ("Can I call?", "Call reception", "Phone number", "WhatsApp reception")
      //     Returns functional Call Reception & WhatsApp Reception buttons with ZERO unrelated medical cards!
      if (trimmed && !intent && DIRECT_CONTACT_INTENT_RE.test(trimmed) && !/\b(book\s+an?\s+appointment|prepare\s+an?\s+appointment)\b/i.test(trimmed)) {
        const rec = index?.reception || {
          primaryMobile: '70066 13362',
          secondaryMobile: '97966 76541',
          telHref: 'tel:+917006613362',
          whatsappUrl: 'https://wa.me/917006613362',
          bookingUrl: '/book-appointment/',
        };
        lastMeta = {
          provider: 'deterministic-direct-contact',
          fallbackReason: 'direct_reception_contact',
          externalTransmitted: false,
          privacyNotice: '',
        };
        const resp = {
          mood: 'happy',
          lang: effectiveLang,
          text: isHi
            ? `हाँ, आप सीधे आस्था रिसेप्शन को ${rec.primaryMobile} या ${rec.secondaryMobile} पर कॉल कर सकते हैं, या नीचे दिए गए बटन से WhatsApp कर सकते हैं (क्लिनिक समय: 10:00 AM–8:00 PM)।`
            : `Yes — you can call Aastha Skin Centre reception directly on ${rec.primaryMobile} or ${rec.secondaryMobile}, or message reception on WhatsApp using the buttons below (clinic hours: 10:00 AM–8:00 PM).`,
          directContact: rec,
          cards: [],
          followUps: [
            { label: 'Compare Jammu clinics & timings', query: 'Compare both Jammu clinics' },
            { label: 'Consultation fee & 10-day follow-up', intent: 'policy' },
          ],
        };
        history.push({ role: 'dew', text: resp.text });
        return resp;
      }

      // 0f. Deterministic Consultation Fee & Follow-Up Policy Validation (verified directly from live Wagtail CMS!)
      //     Prevents AI paraphrasing or conflicting follow-up days (always uses live CMS followUpDays = 10 days).
      if (trimmed && !intent && DETERMINISTIC_POLICY_INTENT_RE.test(trimmed) && !/\b(book|schedule|tomorrow|today|paloura|karan\s*nagar)\b/i.test(trimmed)) {
        const pol = index?.policy || {
          feeAmount: 500,
          feeDisplay: '₹500',
          followUpDays: 10,
          followUpIncluded: true,
          fee: '₹500 dermatologist consultation at either Jammu branch.',
          followUp: 'One follow-up consultation for the same concern is included within 10 days.',
          confirmation: 'Reception confirms your branch, date and doctor availability.',
        };
        lastMeta = {
          provider: 'deterministic-cms-policy',
          fallbackReason: 'verified_cms_policy',
          externalTransmitted: false,
          privacyNotice: '',
        };
        const resp = {
          mood: 'happy',
          lang: effectiveLang,
          text: isHi
            ? `आस्था स्किन सेंटर में परामर्श शुल्क ${pol.feeDisplay} है (दोनों जम्मू शाखाओं में)। एक ही समस्या के लिए ${pol.followUpDays} दिनों के भीतर एक फ़ॉलो-अप परामर्श इसमें शामिल है।`
            : `A dermatologist consultation at either Jammu branch is ${pol.feeDisplay}. ${pol.followUp} ${pol.confirmation}`,
          policy: pol,
          reception: index?.reception || null,
          cards: [],
          followUps: [
            { label: 'Prepare an appointment request', query: 'Prepare an appointment request' },
            { label: 'Compare Jammu clinics', query: 'Compare both Jammu clinics' },
          ],
        };
        history.push({ role: 'dew', text: resp.text });
        return resp;
      }

      // 0g. Unspecified Clinic Selection ("Which clinic should I visit?") — NEVER default to Karan Nagar!
      if (
        trimmed &&
        !intent &&
        UNSPECIFIED_CLINIC_SELECTION_RE.test(trimmed) &&
        !extractLiveRoutingRequest(trimmed, index) &&
        !/\b(paloura|karan\s*nagar|amphalla|evening|morning|daytime|afternoon|6\s*pm|7\s*pm|11\s*am|12\s*pm|1\s*pm|2\s*pm)\b/i.test(trimmed)
      ) {
        const locResp = buildLocalityRecommendationResponse({ status: 'ask_area_or_compare', wantsDirections: false }, index, effectiveLang, trimmed);
        lastMeta = {
          provider: 'deterministic-clinic-selection',
          fallbackReason: 'ask_locality_or_timing_never_default',
          externalTransmitted: false,
          privacyNotice: '',
        };
        history.push({ role: 'dew', text: locResp.text });
        return locResp;
      }

      // 1. CENTRAL ORCHESTRATOR PRECEDENCE (Phase 10.1C)
      //    Normalises typos/elongations ("boook" -> "book") and resolves active-task follow-ups cleanly.
      const plan =
        trimmed && !intent
          ? orchestrator.classifyTurn(trimmed, { hasActiveBookingDraft: bookingMachine.hasActiveDraft() })
          : { kind: 'normal', normalisedText: trimmed, carriedClinic: orchestrator.snapshot().selectedClinic };

      // 1z. Consultation Summary Review / "Can you forward this to Dr. Cheena?"
      //     NEVER claims delivery occurred! Opens patient-approved editable consultation summary in booking card.
      if (plan.kind === 'consultation_summary') {
        if (!bookingMachine.hasActiveDraft()) {
          bookingMachine.startFromContext({
            clinic: plan.carriedClinic || orchestrator.snapshot().selectedClinic || '',
            concern: orchestrator.snapshot().consultationContext.primaryReason || '',
            inputMode: fromVoice ? 'voice' : 'chat',
          });
        } else if (plan.carriedClinic && !bookingMachine.getSnapshot().draft.clinic) {
          bookingMachine.updateField({ clinic: plan.carriedClinic });
        }
        const snap = bookingMachine.getSnapshot();
        orchestrator.syncFromBookingSnapshot(snap, 'consultation_summary_opened');
        const isCaptureOn = typeof document !== 'undefined' && document.body?.dataset?.receptionCaptureEnabled === 'true';

        lastMeta = {
          provider: 'deterministic-orchestrator-summary',
          fallbackReason: 'patient_approved_summary_draft',
          externalTransmitted: false,
          privacyNotice: '',
        };

        const honestyText = isCaptureOn
          ? 'I cannot forward details on my own — right now this is a prepared draft on your device only. Review, edit, or remove any item in the Consultation Summary below. Non-sensitive items are shared only if you approve them; any sensitive medical note stays excluded from WhatsApp and hidden from reception, and is sent strictly to the restricted physician desk only if you grant separate informed consent and submit.'
          : 'I cannot forward concerns directly to Dr. Cheena Langer on my own — right now this is a prepared draft on your device only (nothing has been sent to the clinic or doctor). You can review, edit, or remove any item in the Consultation Summary below and choose whether to attach the non-sensitive summary to your WhatsApp or booking-form request. Keep sensitive medical details (such as HIV status) for private in-person discussion with Dr. Cheena Langer.';

        const resp = {
          mood: 'reassure',
          lang: effectiveLang,
          localBookingOnly: true,
          text: honestyText,
          appointmentCard: { ...snap, editing: true, showSummaryEditor: true },
          followUps: [
            ...(snap.draft.clinic === 'Karan Nagar' && !snap.draft.time
              ? [
                  { label: 'Tomorrow at 11:30 AM', query: 'Tomorrow at 11:30 AM' },
                  { label: 'Tomorrow at 2:00 PM', query: 'Tomorrow at 2:00 PM' },
                ]
              : snap.draft.clinic === 'Paloura Chowk' && !snap.draft.time
                ? [
                    { label: 'Tomorrow at 6:30 PM', query: 'Tomorrow at 6:30 PM' },
                    { label: 'Tomorrow at 7:00 PM', query: 'Tomorrow at 7:00 PM' },
                  ]
                : []),
            { label: 'Fill & open full form', query: 'Can you fill the form?' },
          ].slice(0, 3),
        };
        history.push({ role: 'dew', text: resp.text });
        return resp;
      }

      // 1a. Form-Fill / Transfer Intent ("Can you not fill it?", "Fill the form for me", "Transfer my details")
      //     NEVER falls through to external AI, NEVER claims inability to fill!
      if (plan.kind === 'form_fill') {
        const preSnap = bookingMachine.hasActiveDraft()
          ? bookingMachine.getSnapshot()
          : bookingMachine.startFromContext({ clinic: plan.carriedClinic || '', inputMode: fromVoice ? 'voice' : 'chat' });
        if (plan.carriedClinic && !preSnap.draft.clinic) {
          bookingMachine.updateField({ clinic: plan.carriedClinic });
        }
        const snap = bookingMachine.getSnapshot();
        const d = snap.draft;
        const core = getSharedAppointmentCore();
        const onBookingPage = typeof document !== 'undefined' && Boolean(document.querySelector('[data-appointment-form]'));

        let fillResult = { found: false, filledFields: [], missingFields: [] };
        if (onBookingPage && typeof core.fillPageForm === 'function') {
          fillResult = core.fillPageForm(d, { scrollIntoView: true, showNotice: true });
        } else if (typeof core.stageFormTransfer === 'function') {
          core.stageFormTransfer(d);
        }

        const alreadyFilled = [];
        if (d.clinic) alreadyFilled.push(`Branch: ${d.clinic}`);
        if (snap.readableDate) alreadyFilled.push(`Date: ${snap.readableDate}`);
        if (d.time) alreadyFilled.push(`Time: ${d.time}`);
        if (d.concern) alreadyFilled.push(`Reason: ${d.concern}`);
        if (d.name) alreadyFilled.push(`Name: ${d.name}`);
        if (d.mobile) alreadyFilled.push(`Mobile: ${d.mobile}`);

        const missing = [];
        if (!d.clinic) missing.push('preferred clinic branch');
        if (!d.date) missing.push('preferred date');
        if (!d.time) missing.push('preferred timing');
        if (!d.name) missing.push('your full name');
        if (!/^\d{10}$/.test(String(d.mobile || '').replace(/\D/g, ''))) missing.push('your 10-digit mobile number');

        orchestrator.syncFromBookingSnapshot(snap, 'form_fill_ready');
        orchestrator.recordFormTransfer({ onBookingPage, filledFields: fillResult.filledFields.length ? fillResult.filledFields : alreadyFilled });
        lastMeta = {
          provider: 'deterministic-orchestrator-form-fill',
          fallbackReason: onBookingPage ? 'filled_live_page_form' : 'filled_inline_and_staged_transfer',
          externalTransmitted: false,
          privacyNotice: '',
        };

        const text = onBookingPage
          ? alreadyFilled.length
            ? `Yes, I can! I've just filled ${alreadyFilled.join(' · ')} straight into the appointment form on this page for you. ${missing.length ? `Just add ${missing.join(', ')} (or tell me here and I'll fill them too), review, and submit when ready — reception confirms every slot.` : 'Everything is filled — please review the form and submit when ready!'}`
            : `Yes, I can fill the appointment form on this page right now! Tell me your preferred Jammu branch (Karan Nagar 11 AM–3 PM or Paloura 6 PM–8 PM), date/time, name, and 10-digit mobile — or enter them in the card below and I'll populate the form immediately.`
          : alreadyFilled.length
            ? `Yes, I can! I've pre-filled what we already have (${alreadyFilled.join(' · ')}) into your booking card below and staged it for our full booking form. ${missing.length ? `Tell me ${missing.join(', ')} here (or type them below), then tap “Fill & open full form” to transfer everything into /book-appointment/ automatically — or tap “Continue to WhatsApp” directly!` : 'Tap “Fill & open full form” to transfer everything straight into /book-appointment/, or tap “Continue to WhatsApp” now!'}`
            : `Yes, I can fill it for you! I've opened your interactive booking card below — tell me your preferred branch (Karan Nagar or Paloura Chowk), date/time, name, and 10-digit mobile, and tap “Fill & open full form” to transfer everything automatically into /book-appointment/ (your personal details stay private on your device).`;

        const resp = {
          mood: 'happy',
          lang: effectiveLang,
          localBookingOnly: true,
          text,
          appointmentCard: { ...snap, editing: true },
          followUps: [
            ...(d.clinic === 'Karan Nagar' && !d.time
              ? [
                  { label: 'Tomorrow at 11:30 AM', query: 'Tomorrow at 11:30 AM' },
                  { label: 'Tomorrow at 2:00 PM', query: 'Tomorrow at 2:00 PM' },
                ]
              : d.clinic === 'Paloura Chowk' && !d.time
                ? [
                    { label: 'Tomorrow at 6:30 PM', query: 'Tomorrow at 6:30 PM' },
                    { label: 'Tomorrow at 7:00 PM', query: 'Tomorrow at 7:00 PM' },
                  ]
                : []),
            { label: 'Read my appointment request', query: 'read my appointment request' },
          ].slice(0, 3),
        };
        history.push({ role: 'dew', text: resp.text });
        return resp;
      }

      // 1b. Dedicated Deterministic Booking State Machine (STRICTLY LOCAL — personal booking data never leaves device!)
      //     Takes explicit precedence over geographical routing whenever `plan.kind` is 'booking' or 'resume_booking'
      //     OR when a booking draft is already active!
      const isPureLocalityQuestion = plan.kind === 'routing' && !bookingMachine.hasActiveDraft();
      if (trimmed && !intent && !isPureLocalityQuestion) {
        const bookingResp = bookingMachine.handleUtterance(plan.normalisedText || trimmed, {
          lang: effectiveLang,
          inputMode: fromVoice ? 'voice' : 'chat',
          fromVoice,
          cmsClinics: index?.clinics || null,
          carriedClinic: plan.carriedClinic || orchestrator.snapshot().selectedClinic || '',
          forceBooking: plan.kind === 'booking' || plan.kind === 'resume_booking',
        });
        if (bookingResp) {
          const snap = bookingMachine.getSnapshot();
          orchestrator.syncFromBookingSnapshot(snap, plan.kind === 'resume_booking' ? 'booking_resumed' : 'booking_updated');
          // If already on /book-appointment/, keep the live DOM form synced automatically!
          if (typeof document !== 'undefined' && document.querySelector('[data-appointment-form]')) {
            const core = getSharedAppointmentCore();
            if (typeof core.fillPageForm === 'function' && snap.state !== 'idle') {
              core.fillPageForm(snap.draft, { scrollIntoView: false, showNotice: true });
            }
          }
          lastMeta = {
            provider: 'deterministic-booking-state-machine',
            fallbackReason: 'booking_local_only',
            externalTransmitted: false,
            privacyNotice: '',
          };
          history.push({ role: 'dew', text: bookingResp.text });
          return bookingResp;
        }
      }

      // 1c. Live Online Geographical Routing & CMS Offline Fallback
      if (trimmed && !intent) {
        const liveReq = extractLiveRoutingRequest(plan.normalisedText || trimmed, index);
        if (liveReq && liveReq.place) {
          try {
            const ctrl = new AbortController();
            const timer = setTimeout(() => ctrl.abort(), 7500);
            const r = await fetch('/__derma-dew/route-clinic/', {
              method: 'POST',
              credentials: 'same-origin',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({
                place: liveReq.place,
                mode: liveReq.mode,
                timingPreference: liveReq.timingPreference,
              }),
              signal: ctrl.signal,
            });
            clearTimeout(timer);
            if (r.ok) {
              const routeData = await r.json();
              const routeResp = formatLiveRouteResponse(routeData, index, effectiveLang, trimmed);
              orchestrator.recordRouteResult({
                origin: routeData?.origin?.query || liveReq.place,
                recommendedBranch: routeResp.recommendedBranch || routeData?.recommendedBranch || '',
                mode: routeData?.mode || liveReq.mode,
              });
              if (liveReq.wantsDirections && routeResp.recommendedBranch) {
                routeResp.action = { type: 'openDirections', branch: routeResp.recommendedBranch };
              }
              lastMeta = {
                provider: routeData.routingMode === 'live_road_routing' ? 'live-online-routing' : 'offline-cms-locality-fallback',
                fallbackReason: routeData.routingMode || '',
                externalTransmitted: false,
                privacyNotice: '',
              };
              history.push({ role: 'dew', text: routeResp.text });
              return routeResp;
            }
          } catch {}
        }

        const locMatch = matchJammuLocality(plan.normalisedText || trimmed, index);
        if (locMatch) {
          const locResp = buildLocalityRecommendationResponse(locMatch, index, effectiveLang, trimmed);
          orchestrator.recordRouteResult({
            origin: locMatch.locality?.name || locMatch.rawOrigin || '',
            recommendedBranch: locResp.recommendedBranch || '',
          });
          lastMeta = {
            provider: 'deterministic-jammu-locality-cms',
            fallbackReason: 'verified_locality_cms',
            externalTransmitted: false,
            privacyNotice: '',
          };
          history.push({ role: 'dew', text: locResp.text });
          return locResp;
        }
      }

      // 2. Allowlisted local website operator actions (compare clinics, directions, folio help, copy link, article search, site search, chapters)
      if (trimmed && !intent) {
        const opResp = detectOperatorAction(trimmed, index, isHi);
        if (opResp) {
          lastMeta = { provider: 'deterministic-operator-action', fallbackReason: 'local_operator_action', externalTransmitted: false, privacyNotice: '' };
          history.push({ role: 'dew', text: opResp.text });
          return opResp;
        }
      }

      // 3. Fast deterministic local path for structured chip intents, low-confidence speech,
      // direct local UI commands (scroll/textSize/pause/close/stop), and repeat/recall.
      const normLower = normaliseMultilingualText(trimmed).toLowerCase();
      const isDirectLocalControl =
        !!intent ||
        (confidence > 0 && confidence < 0.42) ||
        /\b(scroll\s+(down|up|to\s+top)|pause\s+animations?|resume\s+animations?|make\s+(the\s+)?text\s+(bigger|smaller)|reset\s+text|stop\s+speaking|close\s+(the\s+)?assistant|read\s+(this|the)?\s*section\s*aloud|repeat\s+(your\s+)?answer|what\s+did\s+i\s+ask\s+earlier)\b/i.test(
          normLower
        );

      let response = null;
      if (!isDirectLocalControl && trimmed) {
        response = await tryHostedCloudAI({ query: trimmed, context, lang: effectiveLang });
      }

      if (!response) {
        // Check CMS regional glossary (Dogri / Kashmiri / regional terms) for accurate offline/fallback clinical guidance
        const regTerm = !intent && trimmed ? matchRegionalGlossaryTerm(trimmed, index) : null;
        if (regTerm && ['acne', 'pigmentation', 'hair-fall', 'itching-allergy', 'fungal-infection', 'laser-hair', 'paediatric', 'moles-warts', 'scars'].includes(regTerm.intent)) {
          const regCards = cardsForRegionalIntent(regTerm.intent, index);
          const regHint = regTerm.hint || `We can share Aastha's published guides on ${regTerm.meaning} and help you prepare an appointment request with Dr. Cheena Langer.`;
          response = {
            mood: 'reassure',
            lang: effectiveLang,
            text: regHint,
            cards: regCards,
            followUps: [
              { label: 'Prepare appointment request', query: 'Prepare my appointment request' },
              { label: 'Jammu clinics & timings', intent: 'clinics' },
              { label: 'Consultation fee (₹500)', intent: 'policy' },
            ],
          };
        } else if (regTerm && regTerm.intent === 'fees-policy') {
          response = {
            mood: 'happy',
            lang: effectiveLang,
            text: regTerm.hint || index?.policy?.fee || 'Consultation fee is ₹500 with one same-concern follow-up included within 10 days.',
            policy: index?.policy,
            reception: index?.reception,
          };
        } else if (regTerm && regTerm.intent === 'clinic-directions') {
          response = {
            mood: 'happy',
            lang: effectiveLang,
            text: regTerm.hint || 'Aastha Skin Centre has two Jammu clinics: Karan Nagar / Amphalla (Dr. Langer 11:00 AM–3:00 PM) and Paloura Chowk (Dr. Langer 6:00 PM–8:00 PM).',
            clinics: index?.clinics,
            reception: index?.reception,
          };
        }

        // Check Education Library (Wagtail-managed + clinically reviewable general education) on active topic
        // BEFORE falling back to generic keyword search — guarantees topic continuity & zero irrelevant cards!
        const memSnap = orchestrator.snapshot().patientMemory;
        const isAdminOrCasualQuery = /\b(fee|fees|cost|500|follow[\s-]?up|timing|timings|hours|open|phone|call|address|dr\.?\s*cheena|cheena|langer|publication|christmas|diwali|holi|joke|capital|thank|thanks|bye|hello|hi)\b/i.test(trimmed);
        if (!response && !intent && !isAdminOrCasualQuery && memSnap.activeTopic && Array.isArray(index?.knowledgeEntries)) {
          const topicEdu = index.knowledgeEntries.find(e => e.topic === memSnap.activeTopic);
          if (topicEdu && topicEdu.answer) {
            const onTopicCards = [];
            if (topicEdu.url && topicEdu.url.startsWith('/') && isClientCardCompatible(topicEdu.url, topicEdu.title, memSnap.activeTopic, memSnap.excludedTopics)) {
              const matchedGuide = (index.treatments || []).find(t => t.url === topicEdu.url) ||
                (index.journal || []).find(j => j.url === topicEdu.url);
              if (matchedGuide) {
                onTopicCards.push({
                  badge: matchedGuide.shortTitle ? 'Guide' : 'Journal',
                  title: matchedGuide.shortTitle || matchedGuide.title,
                  meta: matchedGuide.summary || '',
                  url: matchedGuide.url,
                });
              }
            }
            const factAckBits = [];
            if (memSnap.patientFacts?.scalpType) factAckBits.push(`${memSnap.patientFacts.scalpType} scalp`);
            if (memSnap.patientFacts?.skinType) factAckBits.push(`${memSnap.patientFacts.skinType} skin`);
            if (memSnap.patientFacts?.noAllergy || memSnap.patientFacts?.noSensitivity) {
              factAckBits.push('no known allergy or sensitivity');
            }
            const ackPrefix = factAckBits.length
              ? `Noted (${factAckBits.join(', ')}) — `
              : '';
            response = {
              mood: 'happy',
              lang: effectiveLang,
              text: `${ackPrefix}${topicEdu.answer}`,
              cards: onTopicCards,
              followUps: [
                { label: 'When to see a dermatologist', query: 'When should I see a dermatologist?' },
                { label: 'Prepare an appointment request', query: 'Prepare an appointment request' },
              ],
            };
          }
        }

        // Check empathetic vague dermatology expressions before generic search
        const empathetic = !response && !intent && trimmed ? handleEmpatheticDermatologyConcern(trimmed, index, isHi) : null;
        if (empathetic) {
          response = empathetic;
          trackDewEvent('dew_consultation_interest', {
            page_family: context.pageFamily || 'home',
            source: 'local_empathy',
          });
        } else if (!response) {
          response = await provider.respond({
            query,
            intent,
            history,
            context,
            index,
            lang: effectiveLang,
            confidence,
          });
          // Apply strict client-side topic & negation card filter on generic search results too!
          if (response && Array.isArray(response.cards) && (memSnap.activeTopic || memSnap.excludedTopics.length)) {
            response = {
              ...response,
              cards: response.cards.filter(c =>
                isClientCardCompatible(c.url, c.title, memSnap.activeTopic, memSnap.excludedTopics)
              ),
            };
          }
        }
        if (lastMeta.privacyNotice && !response.guardrail) {
          response = {
            ...response,
            mood: 'reassure',
            text: `${lastMeta.privacyNotice} ${response.text}`,
          };
        }
        if (bookingMachine.hasActiveDraft() && !response.appointmentCard && !response.isCasual) {
          const existingFups = Array.isArray(response.followUps) ? response.followUps : [];
          response = {
            ...response,
            followUps: [{ label: 'Resume appointment draft', query: 'Prepare that message for me' }, ...existingFups].slice(0, 4),
          };
        }
      }

      // Offer to add a newly mentioned concern to the same patient's active consultation request (without silently overwriting!)
      if (
        response &&
        !response.appointmentCard &&
        bookingMachine.hasActiveDraft() &&
        !isDifferentPatient &&
        extractedCtx.primaryReason
      ) {
        const activeSnap = bookingMachine.getSnapshot();
        const existingConcerns = activeSnap.draft?.concerns || [];
        const newC = extractedCtx.primaryReason;
        if (existingConcerns.length >= 1 && !existingConcerns.some(c => c.toLowerCase() === newC.toLowerCase())) {
          const fups = Array.isArray(response.followUps) ? [...response.followUps] : [];
          fups.unshift({
            label: `Add “${newC}” to this consultation request`,
            query: `Add ${newC} to this consultation request`,
          });
          response = { ...response, followUps: fups.slice(0, 4) };
        }
      }

      history.push({
        role: 'dew',
        text: response.text,
        topic: response.topic || '',
        group: response.group || '',
      });
      if (history.length > 24) history.splice(0, history.length - 24);
      return response;
    },
  };
}
