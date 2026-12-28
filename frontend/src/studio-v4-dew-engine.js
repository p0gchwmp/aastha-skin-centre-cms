/**
 * Derma Dew — Modular Conversational CMS Companion Engine (Phase 6.3)
 *
 * Architecture:
 * - Grounded 100% in live verified Wagtail CMS data (/__derma-dew/index.json).
 * - Zero paid AI APIs, zero external transmission, zero persistent storage of queries.
 * - Pluggable `provider` contract so an optional future LLM adapter can answer broader
 *   natural-language questions without rebuilding Derma Dew's UI, character rig, or guardrails.
 * - Strict clinical safety: never diagnoses, prescribes, recommends individualized procedures,
 *   assesses suitability, accepts photos, or confirms appointments.
 */

const CLINICAL_GUARDRAIL_RE =
  /\b(diagnos\w*|prescrib\w*|medicine|medicines|tablet|tablets|capsule|antibiotic|steroid|dawai|dawa|goli|malham|ilaj\s+batao|cream\s+(should|can|for\s+my)|ointment\s+for|what\s+should\s+i\s+(use|apply|take)|which\s+(laser|peel|treatment|cream|shampoo|serum)\s+is\s+best\s+for\s+me|best\s+for\s+my|am\s+i\s+(a\s+candidate|suitable)|suitab\w*|can\s+i\s+send\s+(a\s+)?(photo|pic|picture|image)|upload\s+(a\s+)?(photo|pic|image)|look\s+at\s+my\s+(photo|skin|rash)|confirm\s+(my\s+)?(appointment|slot|booking)|book\s+my\s+slot|is\s+this\s+(cancer|fungal|ringworm|eczema|psoriasis|melasma|vitiligo|herpes|infection)|cure\s+my|dosage|side\s+effects?\s+for\s+me)\b/i;

const SYNONYMS = {
  // English & Hinglish everyday patient terms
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
  holes: ['acne scar', 'mnrf'],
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
  // Admin / clinic terms (English + Hinglish)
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
]);

const ADMIN_TOKENS = new Set([
  'clinic', 'clinics', 'branch', 'branches', 'karan', 'nagar', 'amphalla', 'paloura', 'chowk',
  'address', 'direction', 'directions', 'map', 'maps', 'timing', 'timings', 'hours', 'open',
  'nearest', 'near', 'phone', 'call', 'reception', 'contact', 'location', 'locations',
  'fee', 'fees', 'cost', 'charge', 'charges', 'price', '500', 'follow', 'followup', 'policy',
  'book', 'booking', 'appointment', 'request', 'whatsapp', 'slot', 'schedule', 'visit',
  'doctor', 'dr', 'cheena', 'langer', 'dermatologist', 'qualification', 'publications',
  'consultation', 'consult', 'kitna', 'kitni', 'kharcha', 'samay', 'kab', 'khula', 'kahan', 'pata', 'rasta',
]);

function cleanSummary(summary, group) {
  const text = String(summary || '').trim();
  if (!text || /^Dermatologist-led assessment and personalised care for /i.test(text)) {
    return GROUP_LABELS[group] || 'Published dermatology guide';
  }
  return text;
}

function editDistance(a, b) {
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

function fuzzyIncludes(haystackWords, token) {
  if (token.length < 4) return false;
  const maxDist = token.length >= 7 ? 2 : 1;
  for (const w of haystackWords) {
    if (Math.abs(w.length - token.length) > maxDist) continue;
    if (w[0] !== token[0] && editDistance(w, token) > 1) continue;
    if (editDistance(w, token) <= maxDist) return true;
  }
  return false;
}

function tokenize(str) {
  return String(str || '')
    .toLowerCase()
    .split(/[^a-z0-9₹]+/)
    .filter(Boolean);
}

/**
 * Context-aware opening greeting and suggested starters for each page family.
 */
export function buildOpeningMessage(context) {
  const { pageFamily, pageTitle, clinicSlug, is404, isSearch, chapters = [], hasFolio = false } = context;

  if (is404) {
    return {
      mood: 'curious',
      text: "Oops — this page seems to have wandered off! Tell me what you were looking for and I'll lead you straight to the right Aastha guide or clinic.",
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
      text: "Hi! Ask me in your own words — even everyday terms like “acne scars”, “baal jhadna”, “jhaiya”, or “fees” — and I'll gather the matching published guides for you.",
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
      text: `You're reading “${pageTitle}”. Want to jump to a chapter on this page, open the Clinical Folio, or check consultation fees?`,
      followUps: [
        { label: 'Chapters on this page', intent: 'chapters' },
        ...folioChip,
        { label: 'Related guides', intent: 'related' },
        { label: 'Fees & 10-day follow-up', intent: 'policy' },
      ],
    };
  }

  if (pageFamily === 'doctor') {
    return {
      mood: 'greeting',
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
      text: "Not sure where to start? Tell me what you're noticing in plain language, or pick a quick path below and we'll explore together.",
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
    text: "Hi! I'm Derma Dew, Aastha's site companion. Ask me about a skin or hair concern, Dr. Langer, Jammu clinics, consultation fees, or how to navigate this page!",
    followUps: [
      { label: 'Browse skin & hair concerns', intent: 'concerns' },
      { label: 'Popular treatments', intent: 'treatments' },
      { label: 'Clinics & timings', intent: 'clinics' },
      { label: 'Consultation fees', intent: 'policy' },
      { label: 'Meet Dr. Cheena Langer', intent: 'doctor' },
    ],
  };
}

function buildPageNavigationResponse(context, index) {
  const { pageFamily, pageTitle, chapters = [], hasFolio = false } = context;

  if ((pageFamily === 'treatment' || pageFamily === 'article') && chapters.length) {
    return {
      mood: 'happy',
      text: `Here are the sections inside “${pageTitle}” — click any chapter to jump straight there:`,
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
        { label: 'Related guides', intent: 'related' },
        { label: 'Fees & 10-day follow-up', intent: 'policy' },
        { label: 'Prepare an appointment', intent: 'booking' },
      ],
    };
  }

  if (pageFamily === 'doctor') {
    return {
      mood: 'happy',
      text: "Here's what's on Dr. Cheena Langer's profile page — click any section to jump straight there:",
      cards: [
        { badge: 'Section', title: 'Clinical focus', meta: 'Medical, laser, hair & procedural care', url: '#clinical-focus', inPage: true },
        { badge: 'Section', title: 'Selected work & publications', meta: 'PubMed reports, conferences & articles', url: '#selected-work', inPage: true },
        { badge: 'Section', title: 'Meet in Jammu', meta: 'Karan Nagar & Paloura consultation slots', url: '#jammu-clinics', inPage: true },
        { badge: 'Section', title: 'Common questions', meta: 'Consultation & clinic guidance', url: '#visit-questions', inPage: true },
      ],
      followUps: [
        { label: 'Fees & 10-day follow-up', intent: 'policy' },
        { label: 'Request a consultation', intent: 'booking' },
      ],
    };
  }

  if (pageFamily === 'home') {
    return {
      mood: 'happy',
      text: "Here's how to jump quickly around the homepage — or open one of our main directories:",
      cards: [
        { badge: 'On page', title: 'Concerns & treatments Atlas', meta: 'Explore skin & hair categories interactively', url: '#skin-atlas', inPage: true },
        { badge: 'On page', title: 'Featured treatment collection', meta: 'Interactive 6-pathway guide showcase', url: '#treatment-collection', inPage: true },
        { badge: 'On page', title: 'Jammu clinics & timings', meta: 'Compare Karan Nagar / Amphalla & Paloura', url: '#jammu-clinics', inPage: true },
        { badge: 'Directory', title: 'All 52 treatment guides', meta: 'Filter by medical, laser, hair & aesthetic care', url: '/treatments/' },
      ],
      followUps: [
        { label: 'Browse 8 patient concerns', intent: 'concerns' },
        { label: 'Fees & 10-day follow-up', intent: 'policy' },
        { label: 'Accessibility & motion', intent: 'accessibility' },
      ],
    };
  }

  if (pageFamily === 'booking') {
    return {
      mood: 'happy',
      text: "Here's what you'll find on the appointment page:",
      cards: [
        { badge: 'On page', title: 'Consultation request form', meta: 'Choose your branch, date & consent for WhatsApp draft', url: '#request-title', inPage: true },
        { badge: 'On page', title: 'Common appointment questions', meta: 'How confirmation & follow-up work', url: '#request-questions', inPage: true },
        { badge: 'Clinics', title: 'Compare Jammu branches', meta: 'Karan Nagar / Amphalla & Paloura addresses & maps', url: '/locations/' },
      ],
      followUps: [
        { label: 'Fee & 10-day follow-up', intent: 'policy' },
        { label: 'Branch hours & maps', intent: 'clinics' },
      ],
    };
  }

  if (pageFamily === 'locations' || pageFamily === 'location') {
    return {
      mood: 'happy',
      text: "Here's what's on this clinics page:",
      cards: [
        { badge: 'On page', title: 'Jammu branch addresses & hours', meta: 'Directions, consultation slots & phone', url: '#jammu-clinics', inPage: true },
        { badge: 'On page', title: 'Before you travel checklist', meta: 'Quick arrival preparation checklist', url: '#visit-checklist', inPage: true },
        { badge: 'Booking', title: 'Request an appointment', meta: 'Prepare a WhatsApp request for reception', url: '/book-appointment/' },
      ],
      followUps: [
        { label: 'Fee & 10-day follow-up', intent: 'policy' },
        { label: 'Meet Dr. Cheena Langer', intent: 'doctor' },
      ],
    };
  }

  return handleStructuredIntent('how-to', context, index);
}

/**
 * Default local deterministic CMS provider (grounded strictly in Wagtail CMS JSON).
 * Future LLM providers implement the exact same `respond({ query, intent, history, context, index })` signature.
 */
export const DeterministicCmsProvider = {
  name: 'deterministic-wagtail-cms',

  async respond({ query = '', intent = '', history = [], context = {}, index }) {
    if (!index) {
      return {
        mood: 'curious',
        text: "I couldn't reach the clinic index just this second, sorry! You can still browse our main directories directly below.",
        cards: [
          { badge: 'Directory', title: 'Patient concerns (8 areas)', meta: 'Browse by what you notice', url: '/conditions/' },
          { badge: 'Directory', title: 'All 52 treatment guides', meta: 'Medical, laser, hair & aesthetic care', url: '/treatments/' },
          { badge: 'Clinics', title: 'Jammu clinics & hours', meta: 'Karan Nagar & Paloura', url: '/locations/' },
        ],
        followUps: [{ label: 'Try again', intent: 'home' }],
      };
    }

    if (intent) {
      return handleStructuredIntent(intent, context, index);
    }

    const trimmed = String(query || '').trim();
    if (!trimmed) {
      return buildOpeningMessage(context);
    }

    const lower = trimmed.toLowerCase();
    const lastTurnWithTopic = [...history].reverse().find(m => m.topic);
    const lastTopic = lastTurnWithTopic?.topic || '';
    const lastGroup = lastTurnWithTopic?.group || '';

    // 1. Conversational greetings, thanks & personality
    if (/^(hi+|hello+|hey+|namaste|good\s+(morning|afternoon|evening)|hola|hii+)\b[!.\s]*$/i.test(lower)) {
      return {
        mood: 'celebrate',
        text: "Hello there! So glad you popped in. Are you exploring a skin or hair topic today, checking Dr. Langer's clinic timings, or planning a visit?",
        followUps: [
          { label: 'Acne & scars', query: 'acne scars' },
          { label: 'Hair fall care', query: 'hair fall' },
          { label: 'Jammu clinics & hours', intent: 'clinics' },
          { label: 'Consultation fees', intent: 'policy' },
        ],
      };
    }

    if (/\b(thank\s*you|thanks|thx|shukriya|dhanyawad|appreciate|awesome|great\s+help|helpful)\b/i.test(lower)) {
      return {
        mood: 'celebrate',
        text: "You're very welcome! Happy to help anytime. Tap my portrait whenever you'd like a smile, or ask if anything else comes to mind.",
        followUps: [
          { label: 'Explore another concern', intent: 'concerns' },
          { label: 'Prepare a visit request', intent: 'booking' },
          { label: 'Read The Skin Journal', intent: 'journal' },
        ],
      };
    }

    if (/\b(who\s+are\s+you|what\s+are\s+you|your\s+name|about\s+you|are\s+you\s+(a\s+bot|ai|real|human)|cute|adorable)\b/i.test(lower)) {
      return {
        mood: 'happy',
        text: "I'm Derma Dew — Aastha Skin Centre's website companion! I keep track of every published guide, Dr. Cheena Langer's profile, Jammu clinic timings, and visit prep so you don't have to hunt around. I don't diagnose or store your notes — I'm strictly your friendly wayfinder.",
        followUps: [
          { label: 'Help me navigate this page', intent: 'navigate-page' },
          { label: 'Explore 52 treatments', intent: 'treatments' },
          { label: 'Accessibility & motion', intent: 'accessibility' },
        ],
      };
    }

    // 2. Page navigation, chapters, Clinical Folio & accessibility
    if (/\b(navigate\s+this\s+page|help\s+me\s+navigate|what'?s\s+on\s+this\s+page|sections?\s+(on\s+this\s+page|here)|chapters?|table\s+of\s+contents)\b/i.test(lower)) {
      return buildPageNavigationResponse(context, index);
    }

    if (/\b(folio|reading\s+points|prepare\s+questions)\b/i.test(lower) && context.hasFolio) {
      return handleStructuredIntent('folio', context, index);
    }

    if (/\b(how\s+(do\s+i|to)\s+use|where\s+do\s+i\s+start|site\s+tour|guide\s+me|i'?m\s+lost|how\s+this\s+works)\b/i.test(lower)) {
      return handleStructuredIntent('how-to', context, index);
    }

    if (/\b(pause\s+motion|stop\s+(motion|animation|animations|moving)|reduced\s+motion|accessibility|accessible|text\s+size|zoom|keyboard)\b/i.test(lower)) {
      return handleStructuredIntent('accessibility', context, index);
    }

    // 3. Follow-up awareness without repeating context ("any articles on this?", "related to this?", "more about this")
    const isContextualFollowUp = /\b(on\s+this|about\s+this|for\s+this|about\s+it|for\s+it|for\s+that|related|more\s+articles?|any\s+articles?|any\s+blog|journal\s+on)\b/i.test(lower);
    const wantsJournal = /\b(journal|article|articles|blog|read\s+more)\b/i.test(lower);
    if (isContextualFollowUp && wantsJournal && lastTopic) {
      const topicWords = tokenize(lastTopic).filter(w => !STOP_WORDS.has(w) && w !== 'treatment');
      const matched = index.journal.filter(j => {
        const hay = `${j.title} ${j.summary}`.toLowerCase();
        return topicWords.some(w => hay.includes(w)) || (lastGroup && hay.includes(lastGroup));
      });
      if (matched.length) {
        return {
          mood: 'happy',
          text: `Yes! Here ${matched.length === 1 ? 'is a Skin Journal article' : 'are Skin Journal articles'} connected to ${lastTopic}:`,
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
      return {
        mood: 'acknowledge',
        text: `We don't have a separate Skin Journal article specifically titled for ${lastTopic}, but here are our latest dermatology articles you may enjoy:`,
        topic: lastTopic,
        group: lastGroup,
        cards: index.journal.slice(0, 4).map(j => ({ badge: 'Journal', title: j.title, meta: j.summary, url: j.url })),
        followUps: [
          { label: 'Fees & 10-day follow-up', intent: 'policy' },
          { label: 'Jammu clinics & hours', intent: 'clinics' },
        ],
      };
    }

    // 4. Ambiguous broad queries ("skin problem", "hair", "face", "help", "laser")
    if (/^(skin|skin\s+problem|skin\s+issue|face|face\s+problem|help|not\s+sure|start)$/i.test(lower)) {
      return {
        mood: 'curious',
        text: "I'd love to narrow that down with you! Are you looking for a specific concern like acne, pigmentation, hair fall, or itching — or checking Dr. Langer's clinic hours?",
        cards: index.concerns.slice(0, 4).map(c => ({ badge: 'Concern', title: c.title, meta: c.summary, url: c.url })),
        followUps: [
          { label: 'All 8 concern areas', intent: 'concerns' },
          { label: 'Popular treatments', intent: 'treatments' },
          { label: 'Clinics & timings', intent: 'clinics' },
          { label: 'Consultation fees', intent: 'policy' },
        ],
      };
    }

    // 5. Clinical safety guardrail
    const isGuardrail = CLINICAL_GUARDRAIL_RE.test(trimmed);

    // 6. Tokenization + synonym expansion + fuzzy Levenshtein matching
    const rawTokens = tokenize(trimmed).filter(t => t.length >= 2 && !STOP_WORDS.has(t));
    const expanded = new Set(rawTokens);
    for (const tok of rawTokens) {
      for (const syn of SYNONYMS[tok] || []) {
        tokenize(syn).forEach(w => expanded.add(w));
      }
      if (tok.length >= 4 && !SYNONYMS[tok]) {
        for (const key of Object.keys(SYNONYMS)) {
          if (key.length >= 4 && editDistance(tok, key) <= 1) {
            SYNONYMS[key].forEach(syn => tokenize(syn).forEach(w => expanded.add(w)));
          }
        }
      }
    }
    const tokens = [...expanded];

    const stripBoilerplate = text =>
      String(text || '').replace(/available at karan nagar and paloura chowk\.?/gi, '');

    const clinicalTokens = rawTokens.filter(
      t =>
        !ADMIN_TOKENS.has(t) &&
        editDistance(t, 'paloura') > 2 &&
        editDistance(t, 'amphalla') > 2 &&
        editDistance(t, 'timings') > 1 &&
        editDistance(t, 'clinic') > 1 &&
        editDistance(t, 'consultation') > 2 &&
        editDistance(t, 'appointment') > 2
    );

    const singularize = w => (w.length >= 4 && w.endsWith('s') && !w.endsWith('ss') && !w.endsWith('is') ? w.slice(0, -1) : w);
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

      let matchedTitleClinicalCount = 0;
      for (const tok of clinicalTokens) {
        if (tok.length < 3) continue;
        const sing = singularize(tok);
        if (tLow.includes(tok) || tLow.includes(sing)) {
          score += 22;
          matchedTitleClinicalCount++;
        } else if (fuzzyIncludes(tWords, tok)) {
          score += 24;
          matchedTitleClinicalCount++;
        } else if (bLow.includes(tok) || bLow.includes(sing)) {
          score += 6;
        } else if (fuzzyIncludes(bWords, tok)) {
          score += 5;
        }
      }
      if (clinicalTokens.length >= 2 && matchedTitleClinicalCount === clinicalTokens.length) {
        score += 36;
      }

      for (const tok of tokens) {
        if (tok.length < 3 || rawTokens.includes(tok) || ADMIN_TOKENS.has(tok) || STOP_WORDS.has(tok)) continue;
        if (tLow.includes(tok)) score += 8;
        else if (bLow.includes(tok)) score += 2;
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

    const wantsFollowUp = /\bfollow[\s-]?up\b/i.test(lower);
    const wantsFees =
      /\b(fee|fees|cost|charge|charges|price|500|how\s+much|kitna|kitni|kharcha|paisa)\b/i.test(lower) ||
      rawTokens.some(t => editDistance(t, 'fees') <= 1);
    const wantsPolicy = wantsFees || wantsFollowUp || /\b(policy|bring|prepare|preparation)\b/i.test(lower);
    const wantsBooking = /\b(book|booking|appointment|request|whatsapp|slot|schedule|visit\s+prep)\b/i.test(lower);

    const mentionsPaloura =
      /\bpaloura\b/i.test(lower) || rawTokens.some(t => t.length >= 5 && editDistance(t, 'paloura') <= 2);
    const mentionsKaran =
      /\b(karan|amphalla)\b/i.test(lower) || rawTokens.some(t => t.length >= 6 && editDistance(t, 'amphalla') <= 2);
    const wantsTimings = /\b(timing|timings|hours|open|khula|samay|kab|when)\b/i.test(lower) || rawTokens.some(t => editDistance(t, 'timings') <= 1);
    const wantsClinics =
      mentionsPaloura ||
      mentionsKaran ||
      wantsTimings ||
      /\b(clinic|clinics|branch|branches|address|direction|directions|map|nearest|near|phone|call|reception|contact|location|locations|kahan|pata|rasta)\b/i.test(lower);
    const wantsDoctor =
      /\b(doctor|dr|cheena|langer|dermatologist|qualification|degree|md|publication|publications|talk|lecture|paper|pubmed)\b/i.test(lower) ||
      rawTokens.some(t => editDistance(t, 'cheena') <= 1 || editDistance(t, 'langer') <= 1);

    const cards = [];
    matchedTreatments.forEach(({ item }) => {
      cards.push({
        badge: 'Guide',
        title: item.shortTitle,
        meta: cleanSummary(item.summary, item.group),
        url: item.url,
      });
    });
    matchedConcerns.forEach(({ item }) => {
      cards.push({
        badge: 'Concern',
        title: item.title,
        meta: item.summary,
        url: item.url,
      });
    });
    matchedJournal.forEach(({ item }) => {
      cards.push({
        badge: 'Journal',
        title: item.title,
        meta: jSummary(item.summary),
        url: item.url,
      });
    });

    // Clinical guardrail response (always empathetic, reassuring, non-diagnostic)
    if (isGuardrail) {
      return {
        mood: 'reassure',
        text:
          cards.length > 0
            ? "I understand wanting a quick answer. Because I'm a website guide, I can't diagnose conditions, prescribe medicines, recommend whether a treatment suits you, review photos, or confirm an appointment. Here are our verified guides so you can read ahead and note questions for Dr. Cheena Langer:"
            : "I completely understand wanting clarity right away. As a website companion, I can't diagnose conditions, prescribe medicines, judge suitability, review clinical photos, or confirm appointments — that always needs an in-person assessment with Dr. Cheena Langer.",
        topic: matchedTreatments[0]?.item.shortTitle || lastTopic,
        group: matchedTreatments[0]?.item.group || lastGroup,
        guardrail: {
          title: 'In-person dermatology assessment',
          body: 'Use the appointment request form or call reception directly. Do not enter private medical details here.',
          actions: [
            { label: 'Request a consultation', url: '/book-appointment/', primary: true },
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

    const hasResults = cards.length > 0 || wantsPolicy || wantsBooking || wantsClinics || wantsDoctor || wantsJournal;

    if (!hasResults) {
      return {
        mood: 'curious',
        text: `I checked all of Aastha's published guides and clinic pages, and I don't have verified information on “${trimmed}” — and I never want to guess! Try asking about a skin or hair concern (like acne scars, hair fall, melasma, or laser hair reduction), clinic timings, or consultation fees — or call reception directly.`,
        cards: [
          {
            badge: 'Search',
            title: `Search the full site for “${trimmed}”`,
            meta: 'Open Wagtail site search',
            url: `/search/?query=${encodeURIComponent(trimmed)}`,
          },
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

    // Prioritize specific branch if the visitor specifically asked about Paloura or Karan Nagar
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
      mood = 'acknowledge';
      reply = lastTopic
        ? `One follow-up consultation for the same concern (including ${lastTopic}) is included within 10 days of your ₹500 dermatologist consultation:`
        : 'One follow-up consultation for the same concern is included within 10 days of your ₹500 dermatologist consultation at either Jammu branch:';
    } else if (wantsFees && !cards.length && !wantsClinics && !wantsDoctor) {
      mood = 'acknowledge';
      reply = lastTopic
        ? `A dermatologist consultation with Dr. Cheena Langer is ₹500 at either Jammu clinic (with one 10-day follow-up included). Specific ${lastTopic} options are discussed after in-person assessment:`
        : 'A dermatologist consultation with Dr. Cheena Langer is ₹500 at either Jammu clinic, and includes one follow-up consultation for the same concern within 10 days:';
    } else if (wantsClinics && !cards.length) {
      mood = 'happy';
      if (mentionsPaloura && !mentionsKaran) {
        reply =
          "Our Paloura clinic is at Paloura Chowk (Top Paloura, opposite Government Senior Secondary School). Clinic hours are 10:00 AM–8:00 PM and Dr. Cheena Langer's consultation slot is 6:00 PM–8:00 PM (confirm same-day availability with reception):";
      } else if (mentionsKaran && !mentionsPaloura) {
        reply =
          "Our Karan Nagar / Amphalla clinic is at Lane 2, Karan Nagar (near Amphalla Chowk). Clinic hours are 10:00 AM–8:00 PM and Dr. Cheena Langer's consultation slot is 11:00 AM–3:00 PM (confirm same-day availability with reception):";
      } else if (wantsTimings) {
        reply =
          "Both Jammu clinics are open 10:00 AM–8:00 PM. Dr. Cheena Langer consults at Karan Nagar / Amphalla (11:00 AM–3:00 PM) and Paloura Chowk (6:00 PM–8:00 PM) — please confirm same-day availability with reception before travelling:";
      } else {
        reply = lastTopic
          ? `Dr. Cheena Langer consults at both Jammu clinics for ${lastTopic} — here are both addresses, timings, and Google Maps links:`
          : 'Aastha Skin Centre has two Jammu clinics — Karan Nagar / Amphalla and Paloura Chowk. Here are addresses, timings, and Google Maps links:';
      }
    } else if (wantsBooking && !cards.length) {
      mood = 'acknowledge';
      reply = lastTopic
        ? `To book for ${lastTopic}, choose your Jammu branch and preferred date on our appointment page — it prepares a WhatsApp message for you to review and send, and reception confirms your slot:`
        : 'To request an appointment, choose your Jammu branch and preferred date on our booking page. It prepares a WhatsApp message for you to review and send, and reception confirms your slot:';
    } else if (wantsDoctor && !cards.length) {
      mood = 'happy';
      reply = "Here's Dr. Cheena Langer's verified profile along with her published clinical work and lectures:";
    } else if (wantsJournal && !cards.length) {
      return handleStructuredIntent('journal', context, index);
    } else if (cards.length) {
      mood = cards.length >= 2 ? 'celebrate' : 'happy';
      const topTitle = cards[0].title;
      reply =
        cards.length === 1
          ? `Found it! Here's the verified Aastha guide for ${topTitle}:`
          : `Right here! Start with ${topTitle}, plus ${cards.length - 1} related Aastha ${cards.length - 1 === 1 ? 'page' : 'pages'}:`;
    }

    const bookingCards =
      wantsBooking && !cards.some(c => c.url === '/book-appointment/')
        ? [
            {
              badge: 'Booking',
              title: 'Open appointment request form',
              meta: 'Choose Karan Nagar or Paloura & prepare your WhatsApp request',
              url: '/book-appointment/',
            },
          ]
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

    return {
      mood,
      text: reply,
      topic,
      group,
      policy: wantsPolicy || wantsBooking ? index.policy : null,
      reception: index.reception,
      clinics: clinicsToShow,
      doctor: wantsDoctor ? index.doctor : null,
      cards: [...bookingCards, ...cards].slice(0, 6),
      followUps: followUps.slice(0, 4),
    };
  },
};

function jSummary(text) {
  return String(text || '').trim();
}

function handleStructuredIntent(intent, context, index) {
  switch (intent) {
    case 'navigate-page':
    case 'chapters':
      return buildPageNavigationResponse(context, index);

    case 'concerns':
      return {
        mood: 'happy',
        text: "Start with whatever you're noticing — here are all 8 patient-concern areas published on Aastha:",
        cards: index.concerns.map(c => ({
          badge: 'Concern',
          title: c.title,
          meta: c.summary,
          url: c.url,
        })),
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
        text: `We have ${index.treatments.length} published dermatology guides! Here are popular starting points — or type any treatment name below:`,
        cards: [
          ...picks.map(t => ({
            badge: 'Guide',
            title: t.shortTitle,
            meta: cleanSummary(t.summary, t.group),
            url: t.url,
          })),
          {
            badge: 'All 52',
            title: 'Open the full 52-guide treatment directory',
            meta: 'Filter by medical, laser, hair, aesthetic & surgical care',
            url: '/treatments/',
          },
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
        text: "Both Jammu clinics are open 10:00 AM–8:00 PM. Dr. Cheena Langer consults at Karan Nagar / Amphalla (11:00 AM–3:00 PM) and Paloura Chowk (6:00 PM–8:00 PM) — always confirm same-day availability with reception:",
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
        text: "A dermatologist consultation is ₹500 at either Jammu clinic, and includes one follow-up for the same concern within 10 days:",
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
        text: "Pick your Jammu branch and concern on our appointment page, consent to open a prefilled WhatsApp message, review it yourself, and send. Reception then confirms availability — nothing is stored in Derma Dew.",
        policy: index.policy,
        reception: index.reception,
        cards: [
          {
            badge: 'Booking',
            title: 'Open appointment request form',
            meta: 'Choose Karan Nagar or Paloura and prepare your WhatsApp message',
            url: '/book-appointment/',
          },
        ],
        followUps: [
          { label: 'Jammu clinic timings & maps', intent: 'clinics' },
          { label: 'Meet Dr. Cheena Langer', intent: 'doctor' },
        ],
      };

    case 'doctor':
      return {
        mood: 'happy',
        text: "Dr. Cheena Langer (MD Dermatology, Venereology & Leprology) leads diagnosis-first medical, laser, hair, and dermato-cosmetic care across both Jammu clinics:",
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
        text: `The Skin Journal has ${index.journal.length} patient-education articles to help you understand skin changes and prepare consultation questions:`,
        cards: index.journal.slice(0, 6).map(j => ({
          badge: 'Article',
          title: j.title,
          meta: j.summary,
          url: j.url,
        })),
        followUps: [
          { label: 'Open all 10 articles', intent: 'journal-all' },
          { label: 'Browse patient concerns', intent: 'concerns' },
          { label: 'Popular treatments', intent: 'treatments' },
        ],
      };

    case 'journal-all':
      return {
        mood: 'happy',
        text: `Here are all ${index.journal.length} published Skin Journal articles:`,
        cards: index.journal.map(j => ({
          badge: 'Article',
          title: j.title,
          meta: j.summary,
          url: j.url,
        })),
        followUps: [{ label: 'Browse treatments', intent: 'treatments' }],
      };

    case 'folio':
      return {
        mood: 'celebrate',
        text: "The Clinical Folio lets you tick reading points from this guide and copy your own shortlist of questions to bring into your consultation!",
        cards: [
          {
            badge: 'Folio',
            title: 'Jump to the Clinical Folio on this page',
            meta: 'Inspect reading points and prepare your questions',
            url: '#guide-preparation',
            inPage: true,
          },
        ],
        followUps: [
          { label: 'Chapters on this page', intent: 'chapters' },
          { label: 'Prepare an appointment request', intent: 'booking' },
        ],
      };

    case 'related': {
      const current = index.treatments.find(t => t.slug === context.pageSlug);
      const related = index.treatments
        .filter(t => t.slug !== context.pageSlug && (!current || t.group === current.group))
        .slice(0, 6);
      return {
        mood: 'happy',
        text: current
          ? `Here are related published guides in ${GROUP_LABELS[current.group] || 'this specialty'}:`
          : 'Here are related published guides you might find useful:',
        cards: related.map(t => ({
          badge: 'Guide',
          title: t.shortTitle,
          meta: cleanSummary(t.summary, t.group),
          url: t.url,
        })),
        followUps: [
          { label: 'Browse all concerns', intent: 'concerns' },
          { label: 'Consultation fees', intent: 'policy' },
        ],
      };
    }

    case 'accessibility':
      return {
        mood: 'acknowledge',
        text: "You can pause or resume all page motion and character animations right below — Aastha also respects your device's Reduced Motion setting, supports full keyboard navigation (Tab, Enter, Escape), and scales cleanly up to 200% browser zoom.",
        accessibilityToggle: true,
        followUps: [
          { label: 'Help me navigate this page', intent: 'navigate-page' },
          { label: 'Browse patient concerns', intent: 'concerns' },
        ],
      };

    case 'how-to':
      return {
        mood: 'happy',
        text: "Here's the easiest way around Aastha Skin Centre: start with Patient Concerns if you're describing symptoms, open Treatments to read about specific procedures, use the Clinical Folio inside guides to shortlist questions, and visit Book Appointment when you're ready to message reception.",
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
      return buildOpeningMessage(context);
  }
}

export function createDewEngine({ fetchIndex, provider = DeterministicCmsProvider } = {}) {
  let cachedIndex = null;
  let pendingFetch = null;
  const history = [];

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

  return {
    providerName: provider.name || 'custom',

    getHistory() {
      return [...history];
    },

    reset() {
      history.length = 0;
    },

    async ask({ query = '', intent = '', label = '', context = {} }) {
      const index = await ensureIndex();
      const userText = label || query;
      if (userText) {
        history.push({ role: 'user', text: userText });
      }
      const response = await provider.respond({
        query,
        intent,
        history,
        context,
        index,
      });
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
