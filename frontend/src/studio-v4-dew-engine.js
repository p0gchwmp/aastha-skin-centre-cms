/**
 * Derma Dew — Modular Conversational CMS Companion Engine (Phase 6.2)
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
  /\b(diagnos\w*|prescrib\w*|medicine|medicines|tablet|tablets|capsule|antibiotic|steroid|cream\s+(should|can|for\s+my)|ointment\s+for|what\s+should\s+i\s+(use|apply|take)|which\s+(laser|peel|treatment|cream|shampoo|serum)\s+is\s+best\s+for\s+me|best\s+for\s+my|am\s+i\s+(a\s+candidate|suitable)|suitab\w*|can\s+i\s+send\s+(a\s+)?(photo|pic|picture|image)|upload\s+(a\s+)?(photo|pic|image)|look\s+at\s+my\s+(photo|skin|rash)|confirm\s+(my\s+)?(appointment|slot|booking)|book\s+my\s+slot|is\s+this\s+(cancer|fungal|ringworm|eczema|psoriasis|melasma|vitiligo|herpes|infection)|cure\s+my|dosage|side\s+effects?\s+for\s+me)\b/i;

const SYNONYMS = {
  pimple: ['acne', 'papules', 'pustules', 'blackheads', 'whiteheads'],
  pimples: ['acne', 'papules', 'pustules'],
  zit: ['acne'],
  zits: ['acne'],
  breakout: ['acne'],
  breakouts: ['acne'],
  jhaiya: ['melasma', 'pigmentation'],
  jhaiyan: ['melasma', 'pigmentation'],
  spots: ['pigmentation', 'freckles', 'sun damage', 'melasma'],
  dark: ['pigmentation', 'melasma', 'post-acne', 'dark circles'],
  marks: ['acne scar', 'post-acne', 'pigmentation'],
  scars: ['acne scar', 'keloid', 'mnrf', 'fractional co2'],
  pits: ['acne scar', 'mnrf', 'fractional co2'],
  holes: ['acne scar', 'mnrf'],
  balding: ['hair fall', 'hair transplant', 'alopecia'],
  bald: ['hair fall', 'hair transplant', 'alopecia'],
  thinning: ['hair fall', 'prp', 'gfc'],
  shedding: ['hair fall'],
  dandruff: ['dandruff', 'seborrhoeic', 'scalp'],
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
  warts: ['wart', 'molluscum'],
  tags: ['skin tag'],
  child: ['paediatric', 'children'],
  children: ['paediatric'],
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
  cost: ['policy', 'consultation', '500'],
  charges: ['policy', 'consultation', '500'],
  price: ['policy', 'consultation', '500'],
  followup: ['policy', 'follow-up', '10 days'],
  timings: ['clinic', 'hours', 'karan nagar', 'paloura'],
  timing: ['clinic', 'hours', 'karan nagar', 'paloura'],
  hours: ['clinic', 'karan nagar', 'paloura'],
  open: ['clinic', 'hours'],
  nearest: ['clinic', 'karan nagar', 'paloura', 'directions'],
  near: ['clinic', 'karan nagar', 'paloura', 'directions'],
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
  'aastha', 'skin', 'centre', 'center', 'jammu',
]);

function cleanSummary(summary, group) {
  const text = String(summary || '').trim();
  if (!text || /^Dermatologist-led assessment and personalised care for /i.test(text)) {
    return GROUP_LABELS[group] || 'Published dermatology guide';
  }
  return text;
}

/** Fast bounded Levenshtein distance for typo tolerance (handles common patient spellings). */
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
      text: "Hi! You can ask me in your own words — even with everyday terms like “pimples”, “jhaiya”, or “fees” — and I'll gather the matching published guides for you.",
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
      text: `You're reading “${pageTitle}”. Want to jump to a section, browse related guides, or check visit fees before booking?`,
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
      text: "Hi! Need a little help preparing your visit? I can share the consultation fee, 10-day follow-up policy, clinic timings, or what to bring along.",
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
    text: "Hi! I'm Derma Dew, Aastha's little site companion. Ask me about a skin or hair concern, Dr. Langer, Jammu clinics, fees, or anything on this site!",
    followUps: [
      { label: 'Browse skin & hair concerns', intent: 'concerns' },
      { label: 'Popular treatments', intent: 'treatments' },
      { label: 'Clinics & timings', intent: 'clinics' },
      { label: 'Consultation fees', intent: 'policy' },
      { label: 'Meet Dr. Cheena Langer', intent: 'doctor' },
    ],
  };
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
          { title: 'Patient concerns (8 areas)', meta: 'Browse by what you notice', url: '/conditions/' },
          { title: 'All 52 treatment guides', meta: 'Medical, laser, hair & aesthetic care', url: '/treatments/' },
          { title: 'Jammu clinics & hours', meta: 'Karan Nagar & Paloura', url: '/locations/' },
        ],
        followUps: [{ label: 'Try again', intent: 'home' }],
      };
    }

    // 1. Direct structured intents (from quick-reply chips or contextual companions)
    if (intent) {
      return handleStructuredIntent(intent, context, index);
    }

    const trimmed = String(query || '').trim();
    if (!trimmed) {
      return buildOpeningMessage(context);
    }

    const lower = trimmed.toLowerCase();

    // 2. Conversational personality & meta-intents (before medical/CMS lookup)
    if (/^(hi+|hello+|hey+|namaste|good\s+(morning|afternoon|evening)|hola|hii+)\b[!.\s]*$/i.test(lower)) {
      return {
        mood: 'celebrate',
        text: "Hello there! So glad you popped in. Are you exploring a skin or hair topic today, checking Dr. Langer's clinic timings, or planning a visit?",
        followUps: [
          { label: 'Acne & scars', query: 'acne' },
          { label: 'Hair fall care', query: 'hair fall' },
          { label: 'Jammu clinics & hours', intent: 'clinics' },
          { label: 'Consultation fees', intent: 'policy' },
        ],
      };
    }

    if (/\b(thank\s*you|thanks|thx|shukriya|appreciate|awesome|great\s+help|helpful)\b/i.test(lower)) {
      return {
        mood: 'celebrate',
        text: "You're very welcome! Happy to help anytime. Tap my little portrait whenever you'd like a smile, or ask if anything else comes to mind.",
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
        text: "I'm Derma Dew — Aastha Skin Centre's frosted-celadon little site companion! I keep track of every published guide, Dr. Cheena Langer's profile, clinic hours, and visit prep so you don't have to hunt around. I don't diagnose or save your notes — I'm strictly your friendly wayfinder.",
        followUps: [
          { label: 'How do I use this site?', intent: 'how-to' },
          { label: 'Explore 52 treatments', intent: 'treatments' },
          { label: 'Accessibility & motion', intent: 'accessibility' },
        ],
      };
    }

    if (/\b(how\s+(do\s+i|to)\s+use|where\s+do\s+i\s+start|site\s+tour|guide\s+me|i'?m\s+lost|navigate|how\s+this\s+works)\b/i.test(lower)) {
      return handleStructuredIntent('how-to', context, index);
    }

    if (/\b(pause\s+motion|stop\s+(motion|animation|animations|moving)|reduced\s+motion|accessibility|accessible|text\s+size|zoom|keyboard)\b/i.test(lower)) {
      return handleStructuredIntent('accessibility', context, index);
    }

    if (/\b(chapter|chapters|section|sections|on\s+this\s+page|table\s+of\s+contents|folio|reading\s+points)\b/i.test(lower)) {
      if ((context.chapters || []).length || context.hasFolio) {
        return handleStructuredIntent(/\bfolio|reading\s+points\b/i.test(lower) ? 'folio' : 'chapters', context, index);
      }
    }

    // 3. Clinical safety guardrail (always calm, empathetic, reassuring — never goofy!)
    const isGuardrail = CLINICAL_GUARDRAIL_RE.test(trimmed);

    // 4. Tokenization + synonym expansion + fuzzy Levenshtein matching across Wagtail CMS
    const rawTokens = tokenize(trimmed).filter(t => t.length >= 2 && !STOP_WORDS.has(t));
    const expanded = new Set(rawTokens);
    for (const tok of rawTokens) {
      for (const syn of SYNONYMS[tok] || []) {
        tokenize(syn).forEach(w => expanded.add(w));
      }
      // Fuzzy match against synonym keys for misspellings (e.g. "jhaiyaa", "pimples", "botx", "feess")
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

    const ADMIN_TOKENS = new Set([
      'clinic', 'clinics', 'branch', 'branches', 'karan', 'nagar', 'amphalla', 'paloura', 'chowk',
      'address', 'direction', 'directions', 'map', 'maps', 'timing', 'timings', 'hours', 'open',
      'nearest', 'near', 'phone', 'call', 'reception', 'contact', 'location', 'locations',
      'fee', 'fees', 'cost', 'charge', 'charges', 'price', '500', 'follow', 'followup', 'policy',
      'book', 'booking', 'appointment', 'request', 'whatsapp', 'slot', 'schedule', 'visit',
      'doctor', 'dr', 'cheena', 'langer', 'dermatologist', 'qualification', 'publications',
    ]);

    const clinicalTokens = rawTokens.filter(
      t =>
        !ADMIN_TOKENS.has(t) &&
        editDistance(t, 'paloura') > 2 &&
        editDistance(t, 'amphalla') > 2 &&
        editDistance(t, 'timings') > 1 &&
        editDistance(t, 'clinic') > 1
    );

    const scoreItem = (title, body) => {
      const tLow = title.toLowerCase();
      const bLow = stripBoilerplate(body).toLowerCase();
      const tWords = tokenize(title);
      const bWords = tokenize(stripBoilerplate(body));
      let score = 0;

      if (trimmed.length >= 3 && tLow.includes(lower)) score += 40;
      for (const tok of clinicalTokens) {
        if (tLow.includes(tok)) score += 20;
        else if (fuzzyIncludes(tWords, tok)) score += 26;
        else if (bLow.includes(tok)) score += 6;
        else if (fuzzyIncludes(bWords, tok)) score += 5;
      }
      for (const tok of tokens) {
        if (rawTokens.includes(tok) || ADMIN_TOKENS.has(tok)) continue;
        if (tLow.includes(tok)) score += 7;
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

    const wantsPolicy =
      /\b(fee|fees|cost|charge|charges|price|500|follow[\s-]?up|policy|bring|prepare|preparation)\b/i.test(lower) ||
      rawTokens.some(t => editDistance(t, 'fees') <= 1 || editDistance(t, 'policy') <= 1);
    const wantsBooking =
      /\b(book|booking|appointment|request|whatsapp|slot|schedule|visit\s+prep)\b/i.test(lower);
    const wantsClinics =
      /\b(clinic|clinics|branch|branches|karan|amphalla|paloura|address|direction|directions|map|timing|timings|hours|open|nearest|near|phone|call|reception|contact|location|locations)\b/i.test(lower) ||
      rawTokens.some(t => editDistance(t, 'paloura') <= 2 || editDistance(t, 'amphalla') <= 2 || editDistance(t, 'timings') <= 1);
    const wantsDoctor =
      /\b(doctor|dr|cheena|langer|dermatologist|qualification|degree|md|publication|publications|talk|lecture|paper|pubmed)\b/i.test(lower) ||
      rawTokens.some(t => editDistance(t, 'cheena') <= 1 || editDistance(t, 'langer') <= 1);
    const wantsJournal = /\b(journal|article|articles|blog|read|reading)\b/i.test(lower);

    // Contextual memory: check if visitor is following up on a recent topic in this session
    const lastTopic = [...history].reverse().find(m => m.topic)?.topic || '';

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
        meta: item.summary,
        url: item.url,
      });
    });

    // If clinical guardrail fired, keep tone calm, warm, reassuring, and medically responsible
    if (isGuardrail) {
      return {
        mood: 'reassure',
        text:
          cards.length > 0
            ? "I hear you — it's completely natural to want a clear answer. Because I'm only a website guide, I can't diagnose, prescribe, recommend a specific treatment for you, review photos, or confirm an appointment. Here are our verified guides so you can read ahead and note questions for Dr. Cheena Langer:"
            : "I completely understand wanting clarity right away. As a website companion, I can't diagnose conditions, prescribe medicines, judge suitability, review clinical photos, or confirm appointments — that always needs an in-person check with Dr. Cheena Langer.",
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
          { label: 'Jammu clinic hours', intent: 'clinics' },
          { label: 'What to bring to your visit', intent: 'booking' },
        ],
      };
    }

    // Build natural conversational response combining verified CMS blocks
    const hasResults = cards.length > 0 || wantsPolicy || wantsBooking || wantsClinics || wantsDoctor || wantsJournal;

    if (!hasResults) {
      return {
        mood: 'curious',
        text: `Hmm, I looked through all of Aastha's published guides and couldn't find a direct match for “${trimmed}” — and I never want to guess or make anything up! Try a simpler word like acne, hair fall, melasma, HIFU, fees, or Paloura, or open full site search.`,
        cards: [
          {
            badge: 'Search',
            title: `Search the full site for “${trimmed}”`,
            meta: 'Open Wagtail site search',
            url: `/search/?query=${encodeURIComponent(trimmed)}`,
          },
          { badge: 'Directory', title: 'Browse all 8 patient concerns', meta: 'Start from what you notice', url: '/conditions/' },
          { badge: 'Directory', title: 'Explore all 52 treatment guides', meta: 'Medical, laser, hair & aesthetic care', url: '/treatments/' },
        ],
        followUps: [
          { label: 'Clinics & timings', intent: 'clinics' },
          { label: 'Consultation fees', intent: 'policy' },
          { label: 'Call reception', intent: 'booking' },
        ],
      };
    }

    let reply = '';
    let mood = 'happy';
    let topic = matchedTreatments[0]?.item.shortTitle || matchedConcerns[0]?.item.title || lastTopic;

    if (wantsPolicy && !cards.length && !wantsClinics && !wantsDoctor) {
      mood = 'acknowledge';
      reply = lastTopic
        ? `Here's Aastha's consultation fee and 10-day follow-up policy (applicable to ${lastTopic} visits too):`
        : "Here's Aastha's verified consultation fee, 10-day follow-up policy, and what helps to bring along:";
    } else if (wantsClinics && !cards.length) {
      mood = 'happy';
      reply =
        "Aastha has two Jammu clinics — Karan Nagar / Amphalla (morning–afternoon doctor slot) and Paloura Chowk (evening doctor slot). Here are both addresses, timings, and Google Maps links:";
    } else if (wantsDoctor && !cards.length) {
      mood = 'happy';
      reply = "Here's Dr. Cheena Langer's verified profile along with her published clinical work and lectures:";
    } else if (wantsBooking && !cards.length) {
      mood = 'acknowledge';
      reply =
        "You can prepare a brief WhatsApp consultation request on our booking page — you review and send it yourself, and reception confirms your slot. Here are the key details:";
    } else if (wantsJournal && !cards.length) {
      return handleStructuredIntent('journal', context, index);
    } else if (cards.length) {
      mood = cards.length >= 2 ? 'celebrate' : 'happy';
      const topTitle = cards[0].title;
      reply =
        cards.length === 1
          ? `Found it! Here's the verified Aastha guide for ${topTitle}:`
          : `I found ${cards.length} helpful Aastha pages starting with ${topTitle}:`;
    }

    const followUps = [];
    if (!wantsPolicy) followUps.push({ label: 'Fees & 10-day follow-up', intent: 'policy' });
    if (!wantsClinics) followUps.push({ label: 'Jammu clinic timings', intent: 'clinics' });
    if (!wantsBooking) followUps.push({ label: 'Prepare a visit request', intent: 'booking' });
    if (matchedTreatments.length && !matchedJournal.length) {
      followUps.push({ label: 'Browse Skin Journal', intent: 'journal' });
    }

    return {
      mood,
      text: reply,
      topic,
      policy: wantsPolicy || wantsBooking ? index.policy : null,
      reception: index.reception,
      clinics: wantsClinics ? index.clinics : null,
      doctor: wantsDoctor ? index.doctor : null,
      cards: cards.slice(0, 6),
      followUps: followUps.slice(0, 4),
    };
  },
};

function handleStructuredIntent(intent, context, index) {
  switch (intent) {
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
        text: `We have ${index.treatments.length} published dermatology guides! Here are some frequently visited starting points — or just type any treatment name below:`,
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
        text: "Aastha Skin Centre operates two clinics in Jammu. Dr. Cheena Langer consults at Karan Nagar / Amphalla (11:00 AM–3:00 PM) and Paloura Chowk (6:00 PM–8:00 PM) — always confirm same-day availability with reception before travelling:",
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
        text: "Here's Aastha's verified consultation fee, 10-day follow-up inclusion, and arrival checklist:",
        policy: index.policy,
        reception: index.reception,
        followUps: [
          { label: 'How WhatsApp request works', intent: 'booking' },
          { label: 'Compare Jammu clinics', intent: 'clinics' },
          { label: 'Browse concerns', intent: 'concerns' },
        ],
      };

    case 'booking':
      return {
        mood: 'acknowledge',
        text: "Getting ready for a visit is simple: pick your Jammu branch and concern on our appointment page, consent to open a prefilled WhatsApp message, review it yourself, and send. Reception then confirms availability with you — nothing is stored in Derma Dew.",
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
          { label: 'Open full Skin Journal', intent: 'journal-all' },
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

    case 'chapters': {
      const chapters = context.chapters || [];
      if (!chapters.length) {
        return {
          mood: 'curious',
          text: "This page doesn't have long chapter headings, so here are the main sections of Aastha you can hop to:",
          cards: [
            { badge: 'Directory', title: 'Patient concerns', meta: '8 concern areas', url: '/conditions/' },
            { badge: 'Directory', title: 'Treatment guides', meta: '52 published guides', url: '/treatments/' },
            { badge: 'Clinics', title: 'Jammu clinics', meta: 'Karan Nagar & Paloura', url: '/locations/' },
          ],
          followUps: [{ label: 'Consultation fees', intent: 'policy' }],
        };
      }
      return {
        mood: 'happy',
        text: `Here are the sections inside “${context.pageTitle}” — click any chapter to jump right there:`,
        cards: chapters.map((c, idx) => ({
          badge: String(idx + 1).padStart(2, '0'),
          title: c.title,
          meta: 'Jump to section on this page',
          url: `#${c.anchor}`,
          inPage: true,
        })),
        followUps: [
          ...(context.hasFolio ? [{ label: 'Open Clinical Folio', intent: 'folio' }] : []),
          { label: 'Related guides', intent: 'related' },
          { label: 'Fees & follow-up', intent: 'policy' },
        ],
      };
    }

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
          { label: 'How to use this site', intent: 'how-to' },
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

/**
 * Factory creating a Derma Dew engine instance.
 * Pass a custom `provider` in the future to route open-ended queries to an authorized LLM
 * while keeping CMS grounding, session-only history, and clinical guardrails intact.
 */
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
      history.push({ role: 'dew', text: response.text, topic: response.topic || '' });
      // Keep session memory compact and purely ephemeral
      if (history.length > 24) history.splice(0, history.length - 24);
      return response;
    },
  };
}
