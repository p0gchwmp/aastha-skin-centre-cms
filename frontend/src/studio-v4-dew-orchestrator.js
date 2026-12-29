/**
 * Derma Dew — Central Conversation & Action Orchestrator (Phase 10.1C)
 *
 * Unifies:
 *  - Live Geographical Routing
 *  - Deterministic Appointment Booking State Machine
 *  - Functional Form-Fill & Transfer Integration (AasthaAppointmentCore)
 *  - Website Operator Actions
 *  - Regional Language Preference & Persistence
 *  - Hosted Cloud AI Fallback
 *
 * Design guarantees:
 *  1. Structured conversational state persisted cleanly per session (non-PII logistics only in sessionStorage).
 *  2. Explicit intent precedence:
 *       Language Switch > Urgent Safety > Form-Fill / Active-Task Resolution >
 *       Explicit Booking (even when naming a clinic!) > Geographical Routing >
 *       Operator Actions > Hosted AI / Deterministic CMS.
 *  3. Fuzzy typo & elongation normalisation ("boook" -> "book", "apointment" -> "appointment",
 *     "palora" -> "paloura", "preapre" -> "prepare") BEFORE intent classification.
 *  4. Short follow-ups ("yes", "yeah", "prepare it", "fill it", "do that", "change it to tomorrow",
 *     "send it") resolve deterministically against the active/previous task.
 */

const ACTION_VOCAB = [
  'book',
  'booking',
  'slot',
  'slots',
  'appointment',
  'consultation',
  'consult',
  'prepare',
  'schedule',
  'request',
  'fill',
  'form',
  'prefill',
  'transfer',
  'whatsapp',
  'message',
  'confirm',
  'cancel',
  'change',
  'switch',
  'reschedule',
  'tomorrow',
  'today',
  'evening',
  'morning',
  'afternoon',
  'karan',
  'nagar',
  'paloura',
  'amphalla',
  'clinic',
  'branch',
  'doctor',
  'cheena',
  'langer',
  'directions',
  'route',
  'compare',
  'resume',
];

function editDistance(a, b) {
  if (a === b) return 0;
  if (!a.length) return b.length;
  if (!b.length) return a.length;
  if (Math.abs(a.length - b.length) > 2) return 3;
  const dp = Array.from({ length: a.length + 1 }, (_, i) => i);
  for (let j = 1; j <= b.length; j++) {
    let prev = dp[0];
    dp[0] = j;
    for (let i = 1; i <= a.length; i++) {
      const tmp = dp[i];
      const cost = a[i - 1] === b[j - 1] ? 0 : 1;
      dp[i] = Math.min(dp[i] + 1, dp[i - 1] + 1, prev + cost);
      prev = tmp;
    }
  }
  return dp[a.length];
}

const REGIONAL_KEEP_WORDS = new Set([
  'karun', 'karo', 'karna', 'karni', 'chhu', 'chhi', 'seth', 'mainu', 'menu',
  'tundi', 'tunda', 'tunde', 'chaidi', 'chahidi', 'chahiye', 'hegi', 'haigi',
  'bharo', 'dasso', 'gall', 'kado', 'kahan', 'kithe', 'kati', 'pagah', 'vadiya',
  'dogri', 'koshur', 'kashur', 'mulaqat', 'khurak', 'baal', 'chamdi', 'shail',
  'haan', 'hanji', 'theek', 'zaroor', 'bilkul', 'sham', 'shaam', 'subah',
]);

const SHORT_TYPO_MAP = {
  bok: 'book',
  fil: 'fill',
  frm: 'form',
  slt: 'slot',
  apnt: 'appointment',
  appt: 'appointment',
};

/**
 * Normalises character elongations ("boook" -> "book", "yesss" -> "yes", "plsss" -> "pls")
 * and fuzzy action-word typos ("bok" -> "book", "fil" -> "fill", "apointment" -> "appointment",
 * "preapre" -> "prepare", "palora" -> "paloura") while preserving regional words & non-Latin scripts.
 */
export function normaliseOrchestrationText(rawText) {
  const raw = String(rawText || '').trim();
  if (!raw) return '';

  // 1. Collapse 3+ repeated Latin characters (e.g. "boook" -> "book", "slooot" -> "slot", "yessss" -> "yes")
  const deElongated = raw
    .replace(/([a-zA-Z])\1{2,}/g, (_, ch) => `${ch}${ch}`)
    .replace(/\b(yess+|noo+|okk+|plss+|pleasee+|heyy+|hii+)\b/gi, m => m.replace(/([a-zA-Z])\1+/g, '$1'));

  // 2. Fuzzy token correction for English action/branch words (preserving Hindi/Dogri/Kashmiri tokens!)
  return deElongated.replace(/\b[a-zA-Z]{3,16}\b/g, token => {
    const low = token.toLowerCase();
    if (SHORT_TYPO_MAP[low]) return SHORT_TYPO_MAP[low];
    if (low.length < 4 || ACTION_VOCAB.includes(low) || REGIONAL_KEEP_WORDS.has(low)) return token;
    const collapsed = low.replace(/([a-z])\1+/g, '$1');
    if (ACTION_VOCAB.includes(collapsed)) return collapsed;

    let best = '';
    let bestDist = 99;
    for (const target of ACTION_VOCAB) {
      if (target[0] !== low[0]) continue;
      const maxD = target.length >= 7 ? 2 : 1;
      const d = Math.min(editDistance(low, target), editDistance(collapsed, target));
      if (d <= maxD && d < bestDist) {
        best = target;
        bestDist = d;
      }
    }
    return best || token;
  });
}

// ---------------------------------------------------------------------------
// Intent Classifiers (explicit precedence & disambiguation)
// ---------------------------------------------------------------------------

const CLIENT_TOPIC_RULES = [
  {
    id: 'dandruff_scalp',
    re: /\b(dandruff|seborrh(?:oe|e)ic\s+dermatitis|flaky\s+scalp|scalp\s+flakes?|oily\s+scalp|itchy\s+scalp|dry\s+scalp|anti[\s-]?dandruff|dandruff\s+shampoo|medicated\s+shampoo|ketoconazole|zinc\s+pyrithione|selenium\s+sulfide|piroctone\s+olamine|rusi|roosi)\b|रूसी|डैंड्रफ/i,
    allowed: ['dandruff', 'seborrheic-dermatitis', 'scalp', 'hair-scalp'],
    blocked: ['acne', 'scar', 'acanthosis', 'black-neck', 'skin-cancer', 'cancer', 'melasma', 'vitiligo', 'dpn', 'keratosis', 'skin-allergy', 'child'],
  },
  {
    id: 'hair_fall',
    re: /\b(hair\s*fall|hair\s*loss|alopecia|balding|thinning\s+hair|hair\s+shedding|hair\s+transplant|prp\s+hair|gfc\s+hair|baal\s+jhad|wal\s*tshun)\b|बाल\s*झड़/i,
    allowed: ['hair-fall', 'hair-loss', 'alopecia', 'prp', 'gfc', 'hair-transplant', 'hair-scalp'],
    blocked: ['acne', 'acanthosis', 'skin-cancer', 'melasma', 'vitiligo', 'skin-allergy', 'dandruff'],
  },
  {
    id: 'acne_scars',
    re: /\b(acne|pimples?|zits?|breakouts?|blackheads?|whiteheads?|acne\s+scars?|post[\s-]?acne|mnrf|muhase|daane)\b|मुंहासे|पिंपल्स/i,
    allowed: ['acne', 'scar', 'mnrf', 'co2', 'peel', 'oily-skin'],
    blocked: ['dandruff', 'skin-cancer', 'vitiligo', 'hair-transplant', 'skin-allergy'],
  },
  {
    id: 'oily_dry_skin',
    re: /\b(oily\s+skin|dry\s+skin|combination\s+skin|skin\s+barrier|face\s+wash|cleanser|flaky\s+skin)\b|रूखी\s*त्वचा|तैलीय\s*त्वचा/i,
    allowed: ['oily-skin', 'dry-skin', 'eczema', 'acne', 'moistur', 'skincare'],
    blocked: ['skin-cancer', 'acanthosis', 'hair-transplant', 'dandruff', 'wart'],
  },
  {
    id: 'sunscreen_moisturizer',
    re: /\b(sunscreen|sunblock|spf\s*\d*|pa\+|sun\s+protection|moisturis\w*|moisturiz\w*|ceramides?|hyaluronic\s+acid)\b|सनस्क्रीन|मॉइस्चराइजर/i,
    allowed: ['sun', 'melasma', 'pigment', 'oily-skin', 'eczema', 'moistur'],
    blocked: ['skin-cancer', 'acanthosis', 'hair-transplant', 'dandruff', 'wart'],
  },
  {
    id: 'pigmentation_melasma',
    re: /\b(melasma|melazma|pigmentation|hyperpigmentation|dark\s+spots?|dark\s+circles?|black\s+neck|acanthosis|freckles?|tanning|jhaiya|dhabbe)\b|झाइयां|पिगमेंटेशन/i,
    allowed: ['melasma', 'pigment', 'freckle', 'sun-damage', 'dark-circle', 'dark-lip', 'black-neck', 'acanthosis', 'peel', 'q-switched'],
    blocked: ['dandruff', 'hair-transplant', 'skin-cancer', 'skin-allergy', 'wart'],
  },
  {
    id: 'itching_allergy_eczema',
    re: /\b(eczema|atopic\s+dermatitis|contact\s+dermatitis|skin\s+allergy|allergic\s+rash|hives|urticaria|itching|itchy\s+skin|rosacea|lichen\s+planus|khujli|khurak|kharish)\b|खुजली|एलर्जी|एक्जिमा/i,
    allowed: ['allergy', 'eczema', 'urticaria', 'itching', 'rosacea', 'lichen'],
    blocked: ['dandruff', 'hair-transplant', 'acanthosis', 'skin-cancer', 'botulinum'],
  },
  {
    id: 'fungal_infections',
    re: /\b(fungal|ringworm|tinea|jock\s+itch|athlete'?s?\s+foot|scabies|molluscum|daad|dad\b)\b|दाद|फंगल/i,
    allowed: ['fungal', 'ringworm', 'tinea', 'scabies', 'molluscum', 'infection'],
    blocked: ['dandruff', 'acne', 'melasma', 'hair-transplant', 'skin-cancer'],
  },
  {
    id: 'ingredients_education',
    re: /\b(niacinamide|salicylic\s+acid|retinol|retinoid|adapalene|tretinoin|azelaic\s+acid|glycolic\s+acid|vitamin\s+c\s+serum|benzoyl\s+peroxide|kojic\s+acid|aha\b|bha\b|active\s+ingredients?)\b/i,
    allowed: ['acne', 'melasma', 'pigment', 'oily-skin', 'peel', 'dandruff'],
    blocked: ['skin-cancer', 'hair-transplant', 'acanthosis', 'wart'],
  },
  {
    id: 'prep_aftercare_myths',
    re: /\b(aftercare|post[\s-]?treatment|before\s+(?:my\s+)?(?:laser|peel)|myth|myths|misconception|lemon\s+on\s+face|toothpaste\s+on\s+pimple|shaving\s+make\s+hair\s+thicker|when\s+should\s+i\s+see\s+a\s+dermatologist)\b/i,
    allowed: ['laser', 'peel', 'acne', 'melasma', 'book-appointment', 'blog'],
    blocked: ['skin-cancer', 'acanthosis'],
  },
];

const CLIENT_NEGATION_STRIP_RE =
  /\b(?:no|not|without|never\s+had|don'?t\s+have|do\s+not\s+have)\s+(?:any\s+)?(?:known\s+)?[a-z]+(?:\s+[a-z]+){0,2}(?:\s+(?:or|and)\s+[a-z]+(?:\s+[a-z]+){0,2})?\b/gi;

export function extractNegationsAndMemory(rawText, prevMemory = {}) {
  const text = String(rawText || '').trim();
  const facts = { ...(prevMemory.patientFacts || {}) };
  const excluded = new Set(prevMemory.excludedTopics || []);

  if (/\b(?:no|not|without|never\s+had|don'?t\s+have|do\s+not\s+have)\s+(?:any\s+)?(?:known\s+)?(?:(?:[a-z]+\s+){1,3}(?:or|and)\s+)?(?:skin\s+|scalp\s+|facial\s+)?allerg(?:y|ies)\b/i.test(text)) {
    facts.noAllergy = true;
    excluded.add('itching_allergy_eczema');
  }
  if (/\b(?:no|not|without|don'?t\s+have|do\s+not\s+have)\s+(?:any\s+)?(?:known\s+)?(?:(?:[a-z]+\s+){1,3}(?:or|and)\s+)?(?:scalp\s+|skin\s+|facial\s+)?sensitiv(?:ity|ities|e)\b|\bnot\s+sensitive\b|\bno\s+(?:known\s+)?(?:scalp\s+|skin\s+)?allerg(?:y|ies)\s+(?:or|and)\s+(?:scalp\s+|skin\s+)?sensitivit(?:y|ies)\b/i.test(text)) {
    facts.noSensitivity = true;
    excluded.add('itching_allergy_eczema');
  }
  if (/\b(?:no|not|without|don'?t\s+have|do\s+not\s+have)\s+(?:any\s+)?(?:(?:[a-z]+\s+){1,3}(?:or|and)\s+)?(?:scalp\s+|skin\s+|facial\s+)?(?:itching|itch|itchiness|irritation|redness|rashes?)\b/i.test(text)) {
    facts.noItching = true;
    excluded.add('itching_allergy_eczema');
  }
  if (/\b(?:no|not|without|don'?t\s+have|do\s+not\s+have)\s+(?:any\s+)?(?:(?:[a-z]+\s+){1,3}(?:or|and)\s+)?(?:facial\s+|skin\s+)?(?:acne|pimples?|breakouts?)\b/i.test(text)) {
    facts.noAcne = true;
    excluded.add('acne_scars');
  }
  if (/\b(?:no|not|without|don'?t\s+have|do\s+not\s+have)\s+(?:any\s+)?(?:(?:[a-z]+\s+){1,3}(?:or|and)\s+)?(?:hair\s*fall|hair\s*loss|shedding)\b/i.test(text)) {
    facts.noHairFall = true;
    excluded.add('hair_fall');
  }
  if (/\b(?:no|not|without|don'?t\s+have|do\s+not\s+have)\s+(?:any\s+)?(?:(?:[a-z]+\s+){1,3}(?:or|and)\s+)?(?:scalp\s+)?(?:dandruff|flakes?|flaking)\b/i.test(text)) {
    facts.noDandruff = true;
    excluded.add('dandruff_scalp');
  }
  if (/\boily\s+scalp\b/i.test(text)) facts.scalpType = 'oily';
  else if (/\bdry\s+scalp\b/i.test(text)) facts.scalpType = 'dry';
  if (/\boily\s+skin\b/i.test(text) && !/\bnot\s+oily\b/i.test(text)) facts.skinType = 'oily';
  else if (/\bdry\s+skin\b/i.test(text) && !/\bnot\s+dry\b/i.test(text)) facts.skinType = 'dry';
  else if (/\bcombination\s+skin\b/i.test(text)) facts.skinType = 'combination';

  const positiveText = text.replace(CLIENT_NEGATION_STRIP_RE, ' ').replace(/\s+/g, ' ').trim();
  const prevTopic = prevMemory.activeTopic || '';
  let activeTopic = prevTopic;
  const wordCount = positiveText ? positiveText.split(/\s+/).length : 0;
  const isShortAttrOnly = wordCount <= 3 && /^(?:oily|dry|normal|sensitive)\s+(?:scalp|skin)$/i.test(positiveText);
  if (!(prevTopic && isShortAttrOnly)) {
    for (const rule of CLIENT_TOPIC_RULES) {
      if (excluded.has(rule.id)) continue;
      if (rule.re.test(positiveText)) {
        if (prevTopic && rule.id === 'ingredients_education' && wordCount <= 6) break;
        activeTopic = rule.id;
        break;
      }
    }
  }
  return {
    activeTopic,
    patientFacts: facts,
    excludedTopics: [...excluded],
    positiveText,
  };
}

export function isClientCardCompatible(url, title, activeTopic, excludedTopics = []) {
  const hay = `${url || ''} ${title || ''}`.toLowerCase();
  for (const ex of excludedTopics || []) {
    const rule = CLIENT_TOPIC_RULES.find(r => r.id === ex);
    if (rule && rule.allowed.some(s => hay.includes(s))) return false;
  }
  if (!activeTopic) return true;
  const rule = CLIENT_TOPIC_RULES.find(r => r.id === activeTopic);
  if (!rule) return true;
  if (rule.blocked.some(s => hay.includes(s))) return false;
  if (String(url || '').startsWith('/treatments/') || String(url || '').startsWith('/blog/') || String(url || '').startsWith('/conditions/')) {
    return rule.allowed.some(s => hay.includes(s));
  }
  return true;
}

export const SUMMARY_OR_FORWARD_INTENT_RE =
  /\b(?:(?:can\s+you\s+|please\s+)?(?:forward|pass\s+on|send|relay|share)\s+(?:this|my\s+(?:concerns?|details?|symptoms?|history|summary|notes?|condition|status)|it)\s+(?:directly\s+)?to\s+(?:the\s+)?(?:doctor|dr\.?\s*cheena|dermatologist)|(?:review|edit|attach|prepare|show|open|remove|clear)\s+(?:my\s+|the\s+)?(?:consultation\s+|clinical\s+)?summary|what\s+will\s+(?:be\s+)?(?:sent|shared)\s+(?:with|to)\s+(?:the\s+)?(?:doctor|clinic|reception))\b/i;

export const FORM_FILL_INTENT_RE =
  /\b(?:can\s+you\s+(?:not\s+)?(?:pre-?)?fill(?:\s+it|\s+the\s+form|\s+this|\s+my\s+(?:details|appointment|form))?|could\s+you\s+(?:not\s+)?(?:pre-?)?fill|why\s+(?:can'?t|cant|don'?t)\s+you\s+fill|please\s+(?:pre-?)?fill(?:\s+it|\s+the\s+form)?|(?:pre-?)?fill\s+(?:it|this|the\s+(?:booking\s+|appointment\s+)?form|my\s+(?:details|form))(?:\s+for\s+me)?|put\s+(?:my\s+|these\s+)?details\s+(?:in|into)\s+(?:the\s+)?form|transfer\s+(?:my\s+|these\s+)?(?:details|draft)\s+(?:to|into)\s+(?:the\s+)?form|open\s+and\s+fill(?:\s+the\s+form)?|fill\s+it\s+for\s+me|auto[\s-]?fill\s+(?:the\s+)?form)\b/i;

export const EXPLICIT_BOOKING_INTENT_RE =
  /(?:\b(?:(?:book|schedule|reserve|fix|set\s+up|make|create|start|open|prepare|draft|request)\s+(?:me\s+)?(?:an?\s+|my\s+|the\s+|this\s+|that\s+)?(?:appointment|slot|consultation|visit|booking|checkup|request|message)|book\s+(?:at|in|for)\s+(?:karan\s*nagar|paloura(?:\s+chowk)?|amphalla|clinic|branch)|(?:appointment|slot|consultation|visit|booking)\s+(?:book|at|in|for|with|tomorrow|today|next|please|chaidi|chahidi|chahiye|chahida|karun|karna|lena|chhu|chhi)|(?:need|want|would\s+like)\s+(?:an?\s+|to\s+book\s+(?:an?\s+)?)?(?:appointment|slot|consultation|visit|to\s+see\s+(?:the\s+)?(?:doctor|dr\.?\s*cheena|dermatologist))|(?:dr\.?|doctor)\s*(?:cheena|langer)?\s*(?:di|da|se|nal|naal|kanne|kannai|nish|seth)?\s*(?:appointment|milna|mulaqat|visit|checkup|slot)|when\s+(?:can\s+i\s+see|is)\s+(?:the\s+)?(?:doctor|dr\.?\s*cheena)(?:\s+available)?|number\s+lana|mulaqat\s+karun|doctor\s+nish\s+gasun|checkup\s+karwana|dikhana\s+hai|book\s+it|book\s+there|prepare\s+it)\b|अपॉइंटमेंट\s*(?:बुक|लेना|बनाओ|तैयार|चाहिदा|चाहिदी|चाहिए)|डॉक्टर\s*(?:चीना\s*)?(?:कन्नै|से)\s*मिलना|नंबर\s*लाना|ملاقات|اپائنٹمنٹ|ڈاکٹر\s*(?:صٲبس|چینا)?\s*نِش\s*گژھُن)/i;

export const SHORT_AFFIRMATIVE_RE =
  /^(?:yes|yeah|yep|yup|sure|ok|okay|alright|go\s+ahead|do\s+(?:that|it)|please\s+do|sounds\s+good|haan|han|hanji|haan\s*ji|ji|theek\s*hai|zaroor|bilkul|prepare\s+it|book\s+it|let'?s\s+do\s+it|start\s+it|continue|resume(?:\s+(?:it|my\s+appointment|the\s+draft))?)[.!?\s]*$/i;

export const EXPLICIT_TRAVEL_ORIGIN_RE =
  /\b(?:where\s+to\s+come\s+from|coming\s+from|come\s+from|travelling\s+from|traveling\s+from|live\s+in|living\s+in|staying\s+in|stay\s+in|based\s+in|how\s+far\s+from|distance\s+from|route\s+from|directions?\s+from|which\s+(?:clinic|branch)\s+(?:is\s+)?(?:closer|nearer|nearest|better|suits?))\b|(?:se\s+aa|से\s+आ|तों\s+औ|پٮ۪ٹھ\s+یِ)/i;

export function extractClinicDestination(normText) {
  const s = String(normText || '');
  if (/\b(karan\s*nagar|amphalla|amphala)\b/i.test(s)) return 'Karan Nagar';
  if (/\b(paloura|palora|ploura)\b/i.test(s)) return 'Paloura Chowk';
  return '';
}

export function clinicSlugToLabel(slugOrName) {
  const low = String(slugOrName || '').toLowerCase();
  if (low.includes('paloura')) return 'Paloura Chowk';
  if (low.includes('karan') || low.includes('amphalla')) return 'Karan Nagar';
  return '';
}

export function createConversationOrchestrator() {
  const state = {
    currentIntent: '',
    activeTask: 'idle', // 'idle' | 'routing' | 'booking_draft' | 'form_handoff' | 'concern_exploration'
    previousTask: 'idle',
    startingLocation: '',
    selectedClinic: '',
    preferredDoctor: 'Dr. Cheena Langer',
    appointmentDate: '',
    appointmentTime: '',
    consultationContext: {
      primaryReason: '',
      symptomsAndDuration: '',
      priorTreatments: '',
      questionsForDoctor: '',
      hasSensitiveDisclosure: false,
    },
    patientMemory: {
      activeTopic: '',
      patientFacts: {},
      excludedTopics: [],
    },
    pendingClarification: null,
    languagePreference: 'en-IN',
    lastCompletedAction: null,
  };

  function setActiveTask(nextTask) {
    if (nextTask && nextTask !== state.activeTask) {
      if (state.activeTask !== 'idle') {
        state.previousTask = state.activeTask;
      }
      state.activeTask = nextTask;
    }
  }

  function snapshot() {
    return {
      ...state,
      consultationContext: { ...state.consultationContext },
      patientMemory: {
        activeTopic: state.patientMemory.activeTopic,
        patientFacts: { ...(state.patientMemory.patientFacts || {}) },
        excludedTopics: [...(state.patientMemory.excludedTopics || [])],
      },
      pendingClarification: state.pendingClarification ? { ...state.pendingClarification } : null,
      lastCompletedAction: state.lastCompletedAction ? { ...state.lastCompletedAction } : null,
    };
  }

  function updatePatientMemory(rawText, serverRagMeta = null) {
    const next = extractNegationsAndMemory(rawText, state.patientMemory);
    state.patientMemory = {
      activeTopic: serverRagMeta?.activeTopic || next.activeTopic || state.patientMemory.activeTopic,
      patientFacts: {
        ...(state.patientMemory.patientFacts || {}),
        ...(next.patientFacts || {}),
        ...(serverRagMeta?.patientFacts || {}),
      },
      excludedTopics: [
        ...new Set([
          ...(next.excludedTopics || []),
          ...(serverRagMeta?.excludedTopics || []),
        ]),
      ],
    };
    return snapshot().patientMemory;
  }

  function recordConsultationContext(ctx = {}) {
    if (!ctx || typeof ctx !== 'object') return;
    if (ctx.primaryReason && !state.consultationContext.primaryReason) {
      state.consultationContext.primaryReason = ctx.primaryReason;
    }
    if (ctx.symptomsAndDuration) {
      state.consultationContext.symptomsAndDuration = ctx.symptomsAndDuration;
    }
    if (ctx.priorTreatments) {
      state.consultationContext.priorTreatments = ctx.priorTreatments;
    }
    if (ctx.questionsForDoctor) {
      state.consultationContext.questionsForDoctor = ctx.questionsForDoctor;
    }
    if (ctx.hasSensitiveDisclosure) {
      state.consultationContext.hasSensitiveDisclosure = true;
    }
  }

  function reset({ keepLanguage = true } = {}) {
    const lang = keepLanguage ? state.languagePreference : 'en-IN';
    state.currentIntent = '';
    state.activeTask = 'idle';
    state.previousTask = 'idle';
    state.startingLocation = '';
    state.selectedClinic = '';
    state.preferredDoctor = 'Dr. Cheena Langer';
    state.appointmentDate = '';
    state.appointmentTime = '';
    state.consultationContext = {
      primaryReason: '',
      symptomsAndDuration: '',
      priorTreatments: '',
      questionsForDoctor: '',
      hasSensitiveDisclosure: false,
    };
    state.patientMemory = {
      activeTopic: '',
      patientFacts: {},
      excludedTopics: [],
    };
    state.pendingClarification = null;
    state.languagePreference = lang;
    state.lastCompletedAction = null;
  }

  function recordLanguage(lang) {
    if (['en-IN', 'hi-IN', 'doi-IN', 'ks-IN'].includes(lang)) {
      state.languagePreference = lang;
    }
  }

  function recordRouteResult({ origin = '', recommendedBranch = '', mode = 'driving' } = {}) {
    const branchLabel = clinicSlugToLabel(recommendedBranch);
    if (origin) state.startingLocation = origin;
    if (branchLabel) state.selectedClinic = branchLabel;
    state.currentIntent = 'routing';
    setActiveTask('routing');
    state.pendingClarification = branchLabel
      ? { type: 'confirm_booking_for_branch', branch: branchLabel }
      : { type: 'choose_branch' };
    state.lastCompletedAction = {
      type: 'live_route',
      origin: state.startingLocation,
      branch: branchLabel || recommendedBranch,
      mode,
    };
  }

  function syncFromBookingSnapshot(bookingSnap, actionType = 'booking_update') {
    const d = bookingSnap?.draft || {};
    if (d.clinic && d.clinic !== 'No preference') state.selectedClinic = d.clinic;
    if (d.date) state.appointmentDate = d.date;
    if (d.time) state.appointmentTime = d.time;

    if (bookingSnap?.state === 'idle') {
      state.activeTask = 'idle';
      state.pendingClarification = null;
      state.lastCompletedAction = { type: 'booking_cancelled' };
      return;
    }

    state.currentIntent = 'booking';
    setActiveTask('booking_draft');
    state.lastCompletedAction = {
      type: actionType,
      branch: state.selectedClinic,
      date: state.appointmentDate,
      time: state.appointmentTime,
      readyForWhatsApp: Boolean(bookingSnap?.readyForWhatsApp),
    };
    const errs = bookingSnap?.validation?.errors || {};
    const missing = Object.keys(errs);
    state.pendingClarification = missing.length
      ? { type: 'missing_booking_fields', fields: missing }
      : { type: 'ready_for_whatsapp_or_form' };
  }

  function recordFormTransfer({ onBookingPage = false, filledFields = [] } = {}) {
    state.currentIntent = 'form_fill';
    setActiveTask('form_handoff');
    state.lastCompletedAction = {
      type: onBookingPage ? 'filled_page_form_dom' : 'prepared_form_transfer',
      branch: state.selectedClinic,
      filledFields,
    };
  }

  /**
   * Central intent precedence & contextual disambiguation classifier.
   * Returns a structured routing plan for `engine.ask()`:
   *   - `kind`: 'form_fill' | 'booking' | 'routing' | 'resume_booking' | 'normal'
   *   - `normalisedText`: typo/elongation-cleaned text
   *   - `carriedClinic`: preserved clinic branch from earlier turns if not re-stated
   */
  function classifyTurn(rawText, { hasActiveBookingDraft = false } = {}) {
    const normalised = normaliseOrchestrationText(rawText);
    const explicitDest = extractClinicDestination(normalised);
    const hasBookingIntent = EXPLICIT_BOOKING_INTENT_RE.test(normalised);
    const hasTravelOrigin = EXPLICIT_TRAVEL_ORIGIN_RE.test(normalised);
    const hasFormFillIntent = FORM_FILL_INTENT_RE.test(normalised);
    const hasSummaryForwardIntent = SUMMARY_OR_FORWARD_INTENT_RE.test(normalised);
    const isShortYes = SHORT_AFFIRMATIVE_RE.test(normalised);

    // 0. Explicit "forward to Dr. Cheena" / "review consultation summary" -> NEVER goes to external LLM!
    if (hasSummaryForwardIntent) {
      return {
        kind: 'consultation_summary',
        normalisedText: normalised,
        carriedClinic: explicitDest || state.selectedClinic || '',
      };
    }

    // 1. Form-fill / "Can you not fill it?" / "Fill the form for me" ALWAYS resolves locally!
    if (hasFormFillIntent) {
      return {
        kind: 'form_fill',
        normalisedText: normalised,
        carriedClinic: explicitDest || state.selectedClinic || '',
      };
    }

    // 2. Explicit booking intent ALWAYS beats geographical routing (even if a clinic name appears!).
    //    Example: "Boook a slot at Karan Nagar please." -> booking destination = Karan Nagar!
    //    Only yield to routing if the user explicitly asks "coming from X which clinic is closer" WITHOUT booking verb.
    if (hasBookingIntent) {
      return {
        kind: 'booking',
        normalisedText: normalised,
        carriedClinic: explicitDest || state.selectedClinic || '',
      };
    }

    // 3. Short affirmative / continuation resolves against active or pending task!
    //    Example: Turn 1 routed Narwal -> Karan Nagar, Turn 2 says "Yes" / "Do that" / "Prepare it" ->
    //    automatically opens booking card with Karan Nagar pre-selected!
    if (isShortYes) {
      if (hasActiveBookingDraft || state.activeTask === 'booking_draft' || state.previousTask === 'booking_draft') {
        return {
          kind: 'resume_booking',
          normalisedText: 'Prepare my appointment request',
          carriedClinic: state.selectedClinic || '',
        };
      }
      if (state.activeTask === 'routing' || state.pendingClarification?.type === 'confirm_booking_for_branch') {
        const targetBranch = state.pendingClarification?.branch || state.selectedClinic || '';
        return {
          kind: 'booking',
          normalisedText: targetBranch
            ? `Prepare an appointment at ${targetBranch}`
            : 'Prepare an appointment request',
          carriedClinic: targetBranch,
        };
      }
    }

    // 4. Explicit travel origin ("Where to come from Narwal?", "I'm coming from Rupnagar") -> Routing
    if (hasTravelOrigin) {
      return {
        kind: 'routing',
        normalisedText: normalised,
        carriedClinic: '',
      };
    }

    return {
      kind: 'normal',
      normalisedText: normalised,
      carriedClinic: state.selectedClinic || '',
    };
  }

  return {
    snapshot,
    reset,
    recordLanguage,
    recordConsultationContext,
    updatePatientMemory,
    recordRouteResult,
    syncFromBookingSnapshot,
    recordFormTransfer,
    classifyTurn,
    setActiveTask,
  };
}
