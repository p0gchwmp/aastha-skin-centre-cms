/**
 * Derma Dew — CMS-Grounded Jammu Locality Recommender & Regional Multilingual Intelligence
 * (Phase 10.1A: English, Hindi, Hinglish, Dogri & Kashmiri)
 *
 * Truth & Safety Rules:
 * - Uses live Wagtail CMS `cmsIndex.localities` and `cmsIndex.regionalTerms` as source of truth.
 * - NEVER invents distances (km), travel times (minutes), or traffic claims.
 * - Roop Nagar / Rupnagar, Janipur, Bantalab, Muthi, Barnai, Domana, Akhnoor Road, Bohri,
 *   Talab Tillo -> Paloura Chowk (with honest note about daytime vs evening doctor windows).
 * - Unknown or out-of-city locations -> offer BOTH clinics + Google Maps directions and ask
 *   about travel route or preferred daytime/evening slot.
 */

export const SUPPORTED_LANGUAGES = [
  { code: 'en-IN', label: 'English (IN)', shortLabel: 'English', nativeName: 'English (IN)', dir: 'ltr' },
  { code: 'hi-IN', label: 'हिन्दी', shortLabel: 'हिन्दी', nativeName: 'हिन्दी (Hindi)', dir: 'ltr' },
  { code: 'doi-IN', label: 'डोगरी', shortLabel: 'डोगरी', nativeName: 'डोगरी (Dogri)', dir: 'ltr' },
  { code: 'ks-IN', label: 'کٲشُر', shortLabel: 'کٲشُر', nativeName: 'کٲشُر (Kashmiri)', dir: 'rtl' },
];

export function isSupportedLang(code) {
  return SUPPORTED_LANGUAGES.some(l => l.code === code);
}

export function getLangMeta(code) {
  return SUPPORTED_LANGUAGES.find(l => l.code === code) || SUPPORTED_LANGUAGES[0];
}

// ---------------------------------------------------------------------------
// Multilingual Language Detection (English, Hindi, Hinglish, Dogri, Kashmiri)
// ---------------------------------------------------------------------------

const ARABIC_SCRIPT_RE = /[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]/;
const DEVANAGARI_RE = /[\u0900-\u097F]/;

const DOGRI_SCRIPT_CUES =
  /(डोगरी|तौह्|तुंदी|तुंदा|तुंदे|अस\s+|कन्नै|कियां|कित्थे|खुरक|किन्नी|किन्ना|नेड़े|बखत|दस्सो|होआ\s*दी|करौना|ऐ\b|न\b|वास्ते|बंदे|निक्के|मूँह\s*ते|चमड़ी\s*ते|बाल\s*झड़दे|गल्ल)/;

const DOGRI_ROMAN_CUES =
  /\b(dogri|kiyan|kithe|khurak|kinni|kinna|tundi|tunda|tunde|kanne|dasso|daso|nedde|changa|kado|karona|hoai|hoya|chamdi|nikke|gall|tuhanu|as\s+jammu|jammui|paise\s+kinne|fees\s+kinni|clinic\s+kithe|kiyan\s+jana)\b/i;

const KASHMIRI_ROMAN_CUES =
  /\b(kashmiri|koshur|kashur|kati\s*chhu|kat\s*chhu|kootah|koota|pagah|kaalketh|mulaqat|wal\s*tshun|mas\s*tshun|baal\s*tshun|kharish|zild|zildas|shuryn|shuris|buthas|buth|tohi|toh|mye|chhu|chhi|wath|assalam|salam\s*alaikum|meharbani|shukriya\s*tohi|waqt\s*kya\s*chhu|be\s*chhus|be\s*chhas|yi\s*kya|karun\s*chhu|gasan|peth)\b/i;

const HINGLISH_CUES =
  /\b(namaste|namaskar|shukriya|dhanyavaad|kaise|kaisa|kya|kitna|kitni|kab|kahan|kaha|kidhar|batao|dikhao|dikhaiye|chahiye|karna|karwana|muhase|daane|khujli|jhaiya|baal|jhadna|daad|ilaj|dawai|kal|parso|shaam|subah|din|raat|paas|nazdeek|rasta|fees\s+kitni|samay|waqt)\b/i;

export function detectRegionalLanguage(rawText, currentLang = 'en-IN') {
  const text = String(rawText || '').trim();
  if (!text) return { lang: currentLang, script: 'latin', detected: false, isHinglish: false };

  // 1. Perso-Arabic Kashmiri script
  if (ARABIC_SCRIPT_RE.test(text)) {
    return { lang: 'ks-IN', script: 'arabic', detected: true, isHinglish: false };
  }

  // 2. Explicit Dogri (Devanagari or Roman)
  if (DEVANAGARI_RE.test(text) && DOGRI_SCRIPT_CUES.test(text)) {
    return { lang: 'doi-IN', script: 'devanagari', detected: true, isHinglish: false };
  }
  if (DOGRI_ROMAN_CUES.test(text)) {
    return { lang: 'doi-IN', script: 'latin', detected: true, isHinglish: false };
  }

  // 3. Roman Kashmiri
  if (KASHMIRI_ROMAN_CUES.test(text)) {
    return { lang: 'ks-IN', script: 'latin', detected: true, isHinglish: false };
  }

  // 4. Devanagari Hindi (or Dogri if user explicitly chose Dogri)
  if (DEVANAGARI_RE.test(text)) {
    if (currentLang === 'doi-IN') {
      return { lang: 'doi-IN', script: 'devanagari', detected: true, isHinglish: false };
    }
    return { lang: 'hi-IN', script: 'devanagari', detected: true, isHinglish: false };
  }

  // 5. Hinglish cues (keep current regional language if Dogri/Kashmiri already selected, else mark Hinglish)
  if (HINGLISH_CUES.test(text)) {
    return { lang: currentLang, script: 'latin', detected: true, isHinglish: true };
  }

  return { lang: currentLang, script: 'latin', detected: false, isHinglish: false };
}

export function detectLanguageSwitchCommand(rawText) {
  const text = String(rawText || '').trim();
  if (
    /\b(switch\s+to|change\s+(language\s+)?to|speak\s+(in\s+)?|talk\s+(in\s+)?|reply\s+(in\s+)?|use)\s+(dogri)\b|\bdogri\s+(vich|ch|mein|me|main|vch)\s+(gal|gall|baat|bat|bolo|karo)\b|\bdogri\s+(bolo|gal\s+karo|gall\s+karo)\b|डोगरी\s*(में|च)\s*(बोलो|बात|गल्ल|दस्सो)/i.test(
      text
    )
  ) {
    const useRoman = !DEVANAGARI_RE.test(text);
    return {
      lang: 'doi-IN',
      reply: useRoman
        ? 'Zaroor ji! Hun as Dogri ch gall karge. Tus Jammu de clinic, chamdi jaan baalen di dikkat, fees (₹500) jaan Dr. Cheena Langer di appointment bare aaram kanne puchhi sakde o!'
        : 'ज़रूर जी! हुन अस डोगरी च गल्ल करगे। तुस जम्मू दे क्लिनिक, त्वचा जां बालें दी परेशानी, फीस (₹500) जां डॉ. चीना लांगर दी अपॉइंटमेंट बारे आराम कन्नै पुच्छी सकदे ओ!',
    };
  }
  if (
    /\b(switch\s+to|change\s+(language\s+)?to|speak\s+(in\s+)?|talk\s+(in\s+)?|reply\s+(in\s+)?|use)\s+(kashmiri|koshur|kashur)\b|\b(kashmiri|koshur|kashur)\s+(manz|mein|me|vich)\s+(wan|wun|baat|gal|kath|karo|kariv)\b|کٲشُر\s*(منز|مَنٛز)\s*(ؤنِو|کتھ)/i.test(
      text
    )
  ) {
    const useRoman = !ARABIC_SCRIPT_RE.test(text);
    return {
      lang: 'ks-IN',
      reply: useRoman
        ? 'Zaroor! Woni karo as Koshur manz kath. Tohi heko clinic, ilaaj guide, fees (₹500) ya Dr. Cheena Langer seth mulaqat baras manz prizhith.'
        : 'ضرور! وۄنۍ کرو اسہِ کٲشُر منز کتھ۔ توہہِ ہٮ۪کو کلینک، علاج گائیڈ، فیس (₹500) یا ڈاکٹر چینا لانگر سۭتۍ ملاقات بارس منز پرژھتھ۔',
    };
  }
  if (
    /\b(switch\s+to|change\s+(language\s+)?to|speak\s+(in\s+)?|talk\s+(in\s+)?|reply\s+(in\s+)?|use)\s+(hindi|हिन्दी|हिंदी)\b|\bhindi\s+(mein|me|vich)\s+(baat|bolo|karo)\b|(हिंदी|हिन्दी)\s*में\s*(बोलो|बात|बताओ)/i.test(
      text
    )
  ) {
    return {
      lang: 'hi-IN',
      reply: 'बिल्कुल! अब हम हिन्दी में बात करेंगे। आप त्वचा/बाल की समस्या, क्लिनिक समय, फीस (₹500) या अपॉइंटमेंट के बारे में पूछ सकते हैं।',
    };
  }
  if (
    /\b(switch\s+to|change\s+(language\s+)?to|speak\s+(in\s+)?|talk\s+(in\s+)?|reply\s+(in\s+)?|use)\s+(english|angrezi)\b|\benglish\s+(mein|me|vich)\s+(baat|bolo|karo)\b|(अंग्रेज़ी|इंग्लिश)\s*में\s*(बोलो|बात)/i.test(
      text
    )
  ) {
    return {
      lang: 'en-IN',
      reply: "Sure! I've switched to Indian English. How can I help you explore Aastha Skin Centre today?",
    };
  }
  return null;
}

export const CURRENT_LOCATION_INTENT_RE =
  /\b(my\s+(?:current\s+)?location|current\s+location|where\s+i\s+am(?:\s+right\s+now)?|from\s+where\s+i\s+am|near\s+me|closest\s+to\s+me|nearest\s+to\s+me|from\s+here\s+to\s+(?:the\s+)?(?:clinic|branch|aastha|paloura|karan\s*nagar)|take\s+me\s+from\s+here|directions?\s+from\s+here|use\s+my\s+location|share\s+my\s+location)\b/i;

export const UNSPECIFIED_CLINIC_SELECTION_RE =
  /\b(which\s+(?:clinic|branch)\s+(?:should\s+i\s+(?:visit|go\s+to|choose|pick|book)|would\s+(?:suit|be\s+best|work)|is\s+(?:closer|nearer|better|best|right)|to\s+(?:visit|go\s+to|choose))|nearest\s+clinic|closer\s+branch|which\s+one\s+should\s+i\s+visit|compare\s+(?:both\s+)?(?:clinics|locations|branches))\b|कौन\s*सा\s*क्लिनिक|नेड़े\s*केह्ड़ा\s*क्लिनिक|نزدیک\s*کُوس\s*کلینک/i;

const LITERAL_CURRENT_LOC_PLACE_RE =
  /^(?:my\s+(?:current\s+)?location|current\s+location|where\s+i\s+am(?:\s+right\s+now)?|near\s+me|me|here|from\s+here|right\s+here)$/i;

/**
 * Extracts ANY place/locality/town/village/landmark for live online geocoding & road routing,
 * covering Narwal, Rupnagar, Channi Himmat, Sidhra, Bari Brahmana, Samba, Kathua, Akhnoor,
 * Udhampur, Rajouri, Poonch, and arbitrary J&K / India locations.
 */
export function extractLiveRoutingRequest(rawText, cmsIndex = null) {
  const text = String(rawText || '').trim();
  if (!text) return null;

  // NEVER send literal current-location phrases ("MY LOCATION", "near me", "where I am right now")
  // to the geocoding/locality search engine!
  if (CURRENT_LOCATION_INTENT_RE.test(text)) return null;

  // Defensive Precedence Guard (Phase 10.1C):
  // NEVER interpret a booking destination ("Boook a slot at Karan Nagar", "Prepare appointment at Paloura")
  // as a travel origin unless the visitor explicitly states a travel origin ("coming from X", "live in X", "which clinic is closer").
  const deElongated = text.replace(/([a-zA-Z])\1{2,}/g, '$1$1');
  const looksLikeBookingDest =
    /\b(bo+k|booking|slot|slots|appointment|schedule|reserve|prepare\s+(?:an?\s+|my\s+)?appointment|fill\s+(?:it|the\s+form))\b/i.test(deElongated) &&
    !/\b(coming\s+from|come\s+from|travelling\s+from|traveling\s+from|live\s+in|living\s+in|staying\s+in|how\s+far\s+from|which\s+(?:clinic|branch)\s+(?:is\s+)?(?:closer|nearer|nearest|suits?))\b/i.test(deElongated);
  if (looksLikeBookingDest) return null;

  const prefersEvening = /\b(evening|sham|shaam|6\s*pm|7\s*pm|8\s*pm|after\s*work)\b|शाम|شام/i.test(text);
  const prefersDaytime = /\b(morning|afternoon|daytime|day\s*time|noon|11\s*am|12\s*pm|1\s*pm|2\s*pm|3\s*pm)\b|सुबह|दोपहर|सवेरे|صُبح/i.test(text);
  const timingPreference = prefersEvening ? 'evening' : prefersDaytime ? 'daytime' : '';
  const mode = /\b(walk|walking|on\s+foot|paidal)\b/i.test(text)
    ? 'walking'
    : /\b(cycl|bicycle|bike\s+ride)\b/i.test(text)
      ? 'cycling'
      : 'driving';

  const wantsLocationHelp = CLINIC_LOCATION_INTENT_RE.test(text);
  const wantsDirections = EXPLICIT_DIRECTIONS_RE.test(text);

  // 1. Direct travel-origin extraction ("coming from Narwal", "from Bari Brahmana", "Narwal se aa raha", "near Samba")
  const originFromPattern = extractUnknownOrigin(text);
  if (originFromPattern && (wantsLocationHelp || wantsDirections || /\b(from|near|in|se\s+aa|तों\s+औ|پٮ۪ٹھ)\b/i.test(text))) {
    return { place: originFromPattern, mode, timingPreference, wantsDirections };
  }

  // 2. Match known CMS locality aliases anywhere in a clinic/location query
  const staticMatch = matchJammuLocality(text, cmsIndex);
  if (staticMatch && staticMatch.status === 'matched') {
    const cleanName = String(staticMatch.locality.name || '').split('/')[0].trim();
    // For out-of-city grouped entry, pull exact town name mentioned by user (e.g. Kathua, Samba, Udhampur, Rajouri, Poonch)
    let specificPlace = cleanName;
    if (staticMatch.locality.branch === 'both') {
      const low = text.toLowerCase();
      const hitAlias = (staticMatch.locality.aliases || []).find(a => a.length >= 3 && low.includes(a.toLowerCase()));
      if (hitAlias) specificPlace = hitAlias;
    }
    return { place: specificPlace, mode, timingPreference, wantsDirections, staticFallback: staticMatch };
  }

  // 3. Fallback extraction for "<Place> to clinic" or "<Place> which clinic"
  const leadPlace = text.match(/^\s*([A-Za-z\u0900-\u097F\u0600-\u06FF][A-Za-z\u0900-\u097F\u0600-\u06FF\s]{2,32}?)\s+(?:to\s+(?:aastha|clinic|branch)|which\s+(?:clinic|branch)|se\s+konsa|ton\s+kehda|peth\s+kus)\b/i);
  if (leadPlace && leadPlace[1]) {
    const p = leadPlace[1].trim();
    if (!/^(i\s+am|i|we|hello|hi|please|which|where|what)$/i.test(p)) {
      return { place: p, mode, timingPreference, wantsDirections };
    }
  }

  return null;
}

export function formatLiveRouteResponse(routeData, cmsIndex, lang = 'en-IN', rawText = '') {
  const isHi = lang === 'hi-IN';
  const isDoi = lang === 'doi-IN';
  const isKs = lang === 'ks-IN';
  const useLatinRegional = (isDoi || isKs) && !DEVANAGARI_RE.test(rawText) && !ARABIC_SCRIPT_RE.test(rawText);

  const alts = routeData?.alternatives || [];
  const prefSlug = routeData?.preferredBranch || '';
  const recSlug = prefSlug || routeData?.recommendedBranch || '';
  const rec = alts.find(a => a.slug === recSlug) || alts[0];
  const other = alts.find(a => a.slug !== rec?.slug);
  const placeLabel = routeData?.origin?.query || routeData?.origin?.displayName || 'your location';

  const clinicsForCards = alts.map(a => ({
    name: a.name,
    slug: a.slug,
    url: a.url,
    address: a.address,
    clinicHours: a.clinicHours,
    doctorHours: a.doctorHours,
    mapsUrl: a.directionsUrl || a.mapsUrl,
    distanceKm: a.distanceKm,
    durationMin: a.durationMin,
    routeMode: routeData?.mode || 'driving',
  }));

  let text = '';
  if (routeData?.routingMode === 'live_road_routing' && rec && rec.distanceKm != null) {
    const recMetrics = `${rec.distanceKm} km (~${rec.durationMin} min ${routeData.mode === 'walking' ? 'walk' : routeData.mode === 'cycling' ? 'cycle' : 'drive'})`;
    const otherMetrics = other && other.distanceKm != null ? `${other.distanceKm} km (~${other.durationMin} min)` : '';
    const modeNote = routeData.timingNote ? ` ${routeData.timingNote}` : '';

    if (isDoi) {
      text = useLatinRegional
        ? `${placeLabel} ton sarak raste mutabik ${rec.name} sabton nedde branch ae — lagbhag ${recMetrics}${otherMetrics ? ` (dujja branch ${other.name}: ${otherMetrics})` : ''}. Clinic 10:00 AM–8:00 PM khulla rehnda ae; Dr. Cheena Langer da consultation time ${rec.doctorHours} ae.${modeNote}`
        : `${placeLabel} तों सड़क रस्ते मुताबिक ${rec.name} सबतों नेड़े क्लिनिक ऐ — लगभग ${recMetrics}${otherMetrics ? ` (दूजा क्लिनिक ${other.name}: ${otherMetrics})` : ''}। क्लिनिक 10:00 AM–8:00 PM खुल्ला रौंह्‌दा ऐ; डॉ. चीना लांगर दा समय ${rec.doctorHours} ऐ।${modeNote}`;
    } else if (isKs) {
      text = useLatinRegional
        ? `${placeLabel} peth road route mutabik ${rec.name} sabav khota nazdeek clinic chhu — taqreeban ${recMetrics}${otherMetrics ? ` (byakh clinic ${other.name}: ${otherMetrics})` : ''}. Clinic 10:00 AM–8:00 PM khula rozaan chhu; Dr. Cheena Langer hund consultation waqt ${rec.doctorHours} chhu.${modeNote}`
        : `${placeLabel} پٮ۪ٹھ سڑک راستہٕ مطابق ${rec.name} زیادہ نزدیک کلینک چھُ — تقریباً ${recMetrics}${otherMetrics ? ` (بیٚیہِ کلینک ${other.name}: ${otherMetrics})` : ''}۔ کلینک 10:00 AM–8:00 PM کھُلہٕ روزان چھُ؛ ڈاکٹر چینا لانگر ہُنٛد وقت ${rec.doctorHours} چھُ۔${modeNote}`;
    } else if (isHi) {
      text = `${placeLabel} से सड़क मार्ग के अनुसार ${rec.name} शाखा अधिक नज़दीक है — लगभग ${recMetrics}${otherMetrics ? ` (${other.name}: ${otherMetrics})` : ''}। क्लिनिक 10:00 AM–8:00 PM खुला रहता है, जबकि डॉ. चीना लांगर का परामर्श समय ${rec.doctorHours} है (यात्रा से पहले रिसेप्शन से पुष्टि करें)।${modeNote}`;
    } else {
      text =
        `Based on live road routing from ${placeLabel}, ${rec.name} is the closer Aastha branch at ${recMetrics}` +
        `${otherMetrics ? ` (compared with ${other.name} at ${otherMetrics})` : ''}. ` +
        `Both clinics are open 10:00 AM–8:00 PM; Dr. Cheena Langer's consultation window at ${rec.name} is ${rec.doctorHours}` +
        `${other ? ` and at ${other.name} is ${other.doctorHours}` : ''}.${modeNote}`;
    }
  } else {
    text =
      (routeData?.cmsNote ? `${routeData.cmsNote} ` : '') +
      (routeData?.disclosure ||
        `Live road routing is temporarily unavailable for “${placeLabel}”, so I won't guess distances. Here are verified Google Maps directions and published consultation hours for both Jammu branches.`);
  }

  return {
    mood: 'happy',
    lang,
    text,
    recommendedBranch: recSlug === 'paloura' || recSlug === 'karan-nagar' ? recSlug : '',
    clinics: clinicsForCards,
    routeMeta: {
      routingMode: routeData?.routingMode || 'offline_cms_fallback',
      originQuery: placeLabel,
      originDisplay: routeData?.origin?.displayName || placeLabel,
      mode: routeData?.mode || 'driving',
      attribution: routeData?.attribution || '',
      disclosure: routeData?.disclosure || '',
    },
    reception: cmsIndex?.reception,
    followUps: [
      { label: `Prepare appointment at ${rec?.name || 'Paloura Chowk'}`, query: `Prepare an appointment request at ${rec?.name || 'Paloura Chowk'}` },
      { label: 'Switch to evening slot (Paloura)', query: 'I prefer an evening appointment' },
      { label: 'Compare both Jammu clinics', query: 'Compare both Jammu clinics' },
    ],
  };
}

// ---------------------------------------------------------------------------
// Fuzzy Matching & Jammu Locality Engine (CMS-Grounded)
// ---------------------------------------------------------------------------

function levenshtein(a, b) {
  if (a === b) return 0;
  if (!a.length) return b.length;
  if (!b.length) return a.length;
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

function normAlpha(s) {
  return String(s || '')
    .toLowerCase()
    .replace(/[^\p{L}\p{N}\s]/gu, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

function aliasMatchesQuery(normQuery, queryTokens, alias) {
  const normAlias = normAlpha(alias);
  if (!normAlias || normAlias.length < 3) return 0;

  // Exact substring match with word/script boundaries
  if (normQuery === normAlias) return 100 + normAlias.length;
  const padded = ` ${normQuery} `;
  if (padded.includes(` ${normAlias} `)) return 85 + normAlias.length;

  // Space-collapsed match (e.g. "roopnagar" vs "roop nagar", "trikutanagar" vs "trikuta nagar")
  const compactAlias = normAlias.replace(/\s+/g, '');
  if (compactAlias.length >= 6) {
    const compactQuery = normQuery.replace(/\s+/g, '');
    if (compactQuery.includes(compactAlias)) return 75 + compactAlias.length;
  }

  // Fuzzy single-token / bigram typo tolerance for Latin locality names (e.g. "rupnagr", "janipr", "bantlab", "palora", "amphala")
  if (/^[a-z0-9\s]+$/.test(normAlias)) {
    const aliasTokens = normAlias.split(' ');
    if (aliasTokens.length === 1 && normAlias.length >= 5) {
      const maxDist = normAlias.length >= 8 ? 2 : 1;
      for (const qt of queryTokens) {
        if (Math.abs(qt.length - normAlias.length) <= maxDist && qt[0] === normAlias[0]) {
          if (levenshtein(qt, normAlias) <= maxDist) return 60 + normAlias.length;
        }
      }
    } else if (aliasTokens.length === 2 && compactAlias.length >= 7) {
      // Check joined or 2-word sliding window
      const maxDist = compactAlias.length >= 9 ? 2 : 1;
      for (const qt of queryTokens) {
        if (Math.abs(qt.length - compactAlias.length) <= maxDist && qt[0] === compactAlias[0]) {
          if (levenshtein(qt, compactAlias) <= maxDist) return 58 + compactAlias.length;
        }
      }
      for (let i = 0; i < queryTokens.length - 1; i++) {
        const pair = `${queryTokens[i]}${queryTokens[i + 1]}`;
        if (Math.abs(pair.length - compactAlias.length) <= maxDist && pair[0] === compactAlias[0]) {
          if (levenshtein(pair, compactAlias) <= maxDist) return 62 + compactAlias.length;
        }
      }
    }
  }
  return 0;
}

const TRAVEL_ORIGIN_RE =
  /(?:\b(?:coming\s+from|come\s+from|travelling\s+from|traveling\s+from|live\s+in|living\s+in|staying\s+in|stay\s+in|based\s+in|near|from)\s+([a-zA-Z0-9\u0900-\u097F\u0600-\u06FF][a-zA-Z0-9\u0900-\u097F\u0600-\u06FF\s]{1,36})|([a-zA-Z\u0900-\u097F\u0600-\u06FF]{3,28})\s+(?:se\s+aa|से\s+आ|तों\s+औ|پٮ۪ٹھ\s+یِ|منز\s+روزان))/i;

const CLINIC_LOCATION_INTENT_RE =
  /\b(which\s+(clinic|branch)|closer|nearer|nearest|suits?\s+me|convenient|coming\s+from|come\s+from|travelling\s+from|live\s+in|stay\s+in|directions?|route|google\s*maps?|open\s+maps?|take\s+me\s+to|how\s+to\s+reach|location|address|branch|clinic\s+near)\b|कित्थे|कियां\s*जाणा|नेड़े|रास्ता|मैप|नज़दीक|नजदीक|पास\s*वाला|कौन\s*सा\s*क्लिनिक|کتہِ\s*چھُ|نزدیک|وَتھ|پتہ/i;

const EXPLICIT_DIRECTIONS_RE =
  /\b(open\s+(google\s+)?maps?|show\s+(me\s+)?(the\s+)?(route|directions?)|get\s+directions?|directions?\s+(to|for)|take\s+me\s+to\s+(paloura|palora|karan\s*nagar|amphalla|amphala)|navigate\s+to|google\s+maps?\s+for)\b|रास्ता\s*(दस्सो|दिखाओ|बताओ)|मैप\s*(खोलो|दिखाओ)|कियां\s*जाणा|وَتھ\s*ہٲوِو|میپ/i;

export function extractUnknownOrigin(rawText) {
  if (CURRENT_LOCATION_INTENT_RE.test(String(rawText || ''))) return '';
  const m = String(rawText || '').match(TRAVEL_ORIGIN_RE);
  if (!m) return '';
  const candidate = String(m[1] || m[2] || '')
    .replace(/\b(which|clinic|branch|would|suit|suits|is|closer|nearer|best|for|me|please|and|to|a|the|jammu|side|area|colony|today|tomorrow)\b.*$/i, '')
    .trim();
  if (!candidate || candidate.length < 3) return '';
  if (LITERAL_CURRENT_LOC_PLACE_RE.test(candidate)) return '';
  // Ignore time/date phrases mistakenly captured after "from" (e.g. "from tomorrow", "from 6 pm")
  if (/^(today|tomorrow|evening|morning|afternoon|monday|tuesday|wednesday|thursday|friday|saturday|sunday|\d+)/i.test(candidate)) {
    return '';
  }
  return candidate;
}

export function matchJammuLocality(rawText, cmsIndex) {
  const normQuery = normAlpha(rawText);
  const queryTokens = normQuery.split(' ').filter(Boolean);
  const localities = cmsIndex?.localities || [];
  let best = null;
  let bestScore = 0;

  for (const loc of localities) {
    const candidates = [loc.name, ...(loc.aliases || [])];
    for (const alias of candidates) {
      const score = aliasMatchesQuery(normQuery, queryTokens, alias);
      if (score > bestScore) {
        bestScore = score;
        best = loc;
      }
    }
  }

  const wantsDirections = EXPLICIT_DIRECTIONS_RE.test(rawText);
  const wantsLocationHelp = CLINIC_LOCATION_INTENT_RE.test(rawText);
  const prefersEvening = /\b(evening|sham|shaam|6\s*pm|7\s*pm|8\s*pm|after\s*work)\b|शाम|شام/i.test(rawText);
  const prefersDaytime = /\b(morning|afternoon|daytime|day\s*time|noon|11\s*am|12\s*pm|1\s*pm|2\s*pm|3\s*pm)\b|सुबह|दोपहर|सवेरे|صُبح/i.test(rawText);

  if (best && (wantsLocationHelp || wantsDirections || best.branch === 'paloura' || best.branch === 'karan-nagar' || best.branch === 'both')) {
    return {
      status: 'matched',
      locality: best,
      wantsDirections,
      wantsLocationHelp,
      prefersEvening,
      prefersDaytime,
    };
  }

  // Timing-preference clinic recommendation ("I prefer an evening appointment" / "daytime slot")
  if (wantsLocationHelp && (prefersEvening || prefersDaytime)) {
    return {
      status: 'timing_preference',
      recommendedBranch: prefersEvening ? 'paloura' : 'karan-nagar',
      wantsDirections,
      prefersEvening,
      prefersDaytime,
    };
  }

  // Explicit directions without a specified branch ("Show me the route" / "Open Maps")
  if (wantsDirections) {
    return {
      status: 'directions_choose_branch',
      wantsDirections: true,
    };
  }

  // Unknown locality explicitly mentioned ("I'm coming from Sector 42" / "from Chandigarh")
  const unknownArea = extractUnknownOrigin(rawText);
  if (unknownArea && wantsLocationHelp) {
    return {
      status: 'unknown_locality',
      unknownArea,
      wantsDirections,
      prefersEvening,
      prefersDaytime,
    };
  }

  // Generic "Which clinic should I visit?" / "Which clinic is closer?" without naming an area — NEVER default to Karan Nagar!
  if (UNSPECIFIED_CLINIC_SELECTION_RE.test(rawText)) {
    return {
      status: 'ask_area_or_compare',
      wantsDirections: false,
    };
  }

  return null;
}

export function buildLocalityRecommendationResponse(match, cmsIndex, lang = 'en-IN', rawText = '') {
  const clinics = cmsIndex?.clinics || [];
  const paloura = clinics.find(c => /paloura/i.test(c.slug || c.name));
  const karan = clinics.find(c => /karan/i.test(c.slug || c.name));
  const bySlug = slug => (slug === 'paloura' ? paloura : karan);

  const isHi = lang === 'hi-IN';
  const isDoi = lang === 'doi-IN';
  const isKs = lang === 'ks-IN';
  const useLatinRegional = (isDoi || isKs) && !DEVANAGARI_RE.test(rawText) && !ARABIC_SCRIPT_RE.test(rawText);

  if (match.status === 'matched') {
    const loc = match.locality;
    if (loc.branch === 'both') {
      const text = isDoi
        ? useLatinRegional
          ? `${loc.name} ton aunde hoye tuhanu dono Jammu branches suit kari sakdiyan n: din de doctor slot (11:00 AM–3:00 PM) layi Karan Nagar / Amphalla te shaam de slot (6:00 PM–8:00 PM) layi Paloura Chowk. Aune ton pehle reception naal availability zaroor confirm karo.`
          : `${loc.name} तों औंदे होए तौह्‌नूं दोनो जम्मू क्लिनिक ठीक रौंह्‌गे: दिन दे डॉक्टर समय (11:00 AM–3:00 PM) वास्ते करण नगर / अम्फल्ला ते शाम दे समय (6:00 PM–8:00 PM) वास्ते पलौरा चौक। औने तों पैह्‌ले रिसेप्शन कन्नै समय पक्का करो।`
        : isKs
          ? useLatinRegional
            ? `${loc.name} peth yiwun walyn khatir Jammu manz donwayi clinics thik chhi: dophan Dr. Cheena Langer slot (11:00 AM–3:00 PM) khatir Karan Nagar / Amphalla, te sham slot (6:00 PM–8:00 PM) khatir Paloura Chowk. Yine bronth reception seth time confirm kariv.`
            : `${loc.name} پٮ۪ٹھ یِون والٮ۪ن خاطرٕ جموں منز دۄنوے کلینک ٹھیک چھِ: دۄپہر ڈاکٹر چینا لانگر (11:00 AM–3:00 PM) خاطرٕ کرن نگر / امپھلہ، تہٕ شام (6:00 PM–8:00 PM) خاطرٕ پلورا چوک۔ یِنہٕ برونٛٹھ ریسیپشن سۭتۍ وقت پکہٕ کٔرِو۔`
          : isHi
            ? `${loc.name} से आने पर आप अपनी सुविधा के समय के अनुसार दोनों जम्मू शाखाओं में से चुन सकते हैं: दिन के समय (11:00 AM–3:00 PM) के लिए करण नगर / अम्फल्ला, या शाम (6:00 PM–8:00 PM) के लिए पलौरा चौक। आने से पहले रिसेप्शन से उपलब्धता की पुष्टि ज़रूर करें।`
            : loc.note ||
              `Since you're travelling from ${loc.name}, either Jammu branch could work depending on your preferred consultation time: Karan Nagar / Amphalla for daytime doctor slots (11:00 AM–3:00 PM) or Paloura Chowk for evening slots (6:00 PM–8:00 PM). Please confirm same-day availability with reception before travelling.`;

      return {
        mood: 'happy',
        lang,
        text,
        clinics,
        reception: cmsIndex?.reception,
        followUps: [
          { label: 'Book at Karan Nagar (11 AM–3 PM)', query: 'Prepare an appointment request at Karan Nagar' },
          { label: 'Book at Paloura (6 PM–8 PM)', query: 'Prepare an appointment request at Paloura Chowk' },
          { label: 'Consultation fees & follow-up', intent: 'policy' },
        ],
      };
    }

    const recClinic = bySlug(loc.branch);
    const otherClinic = bySlug(loc.branch === 'paloura' ? 'karan-nagar' : 'paloura');
    const branchLabel = loc.branch === 'paloura' ? 'Paloura Chowk' : 'Karan Nagar / Amphalla';
    const docWindow = recClinic?.doctorHours || (loc.branch === 'paloura' ? '6:00 PM–8:00 PM' : '11:00 AM–3:00 PM');
    const altLabel = loc.branch === 'paloura' ? 'Karan Nagar / Amphalla (11:00 AM–3:00 PM)' : 'Paloura Chowk (6:00 PM–8:00 PM)';

    let text = '';
    if (isDoi) {
      text = useLatinRegional
        ? `${loc.name} ton aune layi ${branchLabel} Aastha da sabton nedde te convenient branch ae! Clinic 10:00 AM–8:00 PM khulla rehnda ae te Dr. Cheena Langer da published consultation time ${docWindow} ae. Je tuhanu dujja slot chahida hove ta ${altLabel} vi available ae.`
        : `${loc.name} तों औने वास्ते ${branchLabel} आस्था दा सबतों नेड़े ते सुविधाजनक क्लिनिक ऐ! क्लिनिक 10:00 AM–8:00 PM खुल्ला रौंह्‌दा ऐ ते डॉ. चीना लांगर दा प्रकाशित समय ${docWindow} ऐ। जे तौह्‌नूं दूजा समय चाहिदा होए तां ${altLabel} बी उपलब्ध ऐ।`;
    } else if (isKs) {
      text = useLatinRegional
        ? `${loc.name} peth yiwun khatir ${branchLabel} Aastha huk nazdeek clinic chhu! Clinic 10:00 AM–8:00 PM khula rozaan chhu te Dr. Cheena Langer hund published waqt ${docWindow} chhu. Agar tohi beyi waqt chhu pasand, ta ${altLabel} ti chhu.`
        : `${loc.name} پٮ۪ٹھ یِون خاطرٕ ${branchLabel} آستھا ہُک نزدیک کلینک چھُ! کلینک 10:00 AM–8:00 PM کھُلہٕ روزان چھُ تہٕ ڈاکٹر چینا لانگر ہُنٛد شائع وقت ${docWindow} چھُ۔ اگر توہہِ بیٚیہِ وقت پسند چھُ تہٕ ${altLabel} تہِ موجود چھُ۔`;
    } else if (isHi) {
      text = `${loc.name} से आने के लिए ${branchLabel} शाखा आपके लिए अधिक नज़दीक और सुविधाजनक है। क्लिनिक 10:00 AM–8:00 PM खुला रहता है और डॉ. चीना लांगर का प्रकाशित परामर्श समय ${docWindow} है। यदि आपको दूसरा समय चाहिए, तो ${altLabel} भी उपलब्ध है।`;
    } else {
      text =
        loc.note ||
        `For visitors coming from ${loc.name}, our ${branchLabel} branch is the closer Aastha clinic. Published clinic hours are 10:00 AM–8:00 PM and Dr. Cheena Langer consults here ${docWindow} (please confirm same-day availability with reception). If another slot suits you better, ${altLabel} is also available.`;
    }

    // ONLY auto-open Google Maps if visitor EXPLICITLY asked for directions/route/maps!
    const action = match.wantsDirections ? { type: 'openDirections', branch: loc.branch } : null;

    return {
      mood: 'happy',
      lang,
      text,
      action,
      recommendedBranch: loc.branch,
      localityMatched: loc.name,
      clinics: recClinic ? (otherClinic ? [recClinic, otherClinic] : [recClinic]) : clinics,
      reception: cmsIndex?.reception,
      followUps: [
        { label: `Prepare appointment at ${branchLabel}`, query: `Prepare an appointment request at ${branchLabel}` },
        { label: `Open ${branchLabel} in Google Maps`, query: `Open Google Maps directions to ${branchLabel}` },
        { label: 'Compare both Jammu clinics', query: 'Compare both Jammu clinics' },
      ],
    };
  }

  if (match.status === 'timing_preference') {
    const branchSlug = match.recommendedBranch;
    const recClinic = bySlug(branchSlug);
    const otherClinic = bySlug(branchSlug === 'paloura' ? 'karan-nagar' : 'paloura');
    const isEve = branchSlug === 'paloura';
    const text = isEve
      ? isDoi
        ? 'शाम दे समय वास्ते पलौरा चौक क्लिनिक सबतों बढ़िया ऐ — इत्थे डॉ. चीना लांगर दा प्रकाशित समय 6:00 PM–8:00 PM ऐ। आने तों पैह्‌ले रिसेप्शन कन्नै पुष्टि करो।'
        : isKs
          ? 'شامس خاطرٕ پلورا چوک کلینک بہتر چھُ — ییتہِ ڈاکٹر چینا لانگر ہُنٛد شائع وقت 6:00 PM–8:00 PM چھُ۔ ریسیپشن سۭتۍ وقت پکہٕ کٔرِو۔'
          : isHi
            ? 'शाम की अपॉइंटमेंट के लिए पलौरा चौक शाखा सबसे उपयुक्त है — यहाँ डॉ. चीना लांगर का प्रकाशित समय 6:00 PM–8:00 PM है (कृपया रिसेप्शन से पुष्टि करें)।'
            : 'For an evening consultation with Dr. Cheena Langer, our Paloura Chowk branch is the right match — her published evening slot there is 6:00 PM–8:00 PM (clinic open 10:00 AM–8:00 PM; please confirm same-day availability with reception).'
      : isHi
        ? 'दिन की अपॉइंटमेंट के लिए करण नगर / अम्फल्ला शाखा सबसे उपयुक्त है — यहाँ डॉ. चीना लांगर का प्रकाशित समय 11:00 AM–3:00 PM है (कृपया रिसेप्शन से पुष्टि करें)।'
        : 'For a daytime consultation with Dr. Cheena Langer, our Karan Nagar / Amphalla branch is the right match — her published daytime slot there is 11:00 AM–3:00 PM (clinic open 10:00 AM–8:00 PM; please confirm same-day availability with reception).';

    return {
      mood: 'happy',
      lang,
      text,
      recommendedBranch: branchSlug,
      clinics: recClinic ? (otherClinic ? [recClinic, otherClinic] : [recClinic]) : clinics,
      reception: cmsIndex?.reception,
      followUps: [
        { label: isEve ? 'Book Paloura evening (6:30 PM)' : 'Book Karan Nagar daytime (11:30 AM)', query: isEve ? 'Book an appointment tomorrow at 6:30 PM in Paloura' : 'Book an appointment tomorrow at 11:30 AM in Karan Nagar' },
        { label: 'Compare both Jammu clinics', query: 'Compare both Jammu clinics' },
      ],
    };
  }

  if (match.status === 'directions_choose_branch') {
    const text = isDoi
      ? 'तुस केह्‌ड़े आस्था क्लिनिक दा रास्ता ते Google Maps खोलना चाहुंदे ओ? थल्ले दोनों क्लिनिकें दे सीधे Directions बटन न:'
      : isKs
        ? 'توہہِ کُس آستھا کلینک ہٕنٛز وَتھ تہٕ Google Maps کھولن ژھارو؟ بۄنہٕ چھِ دۄشوٕن کلینکن ہٕنٛدۍ Directions بٹن:'
        : isHi
          ? 'आप किस आस्था क्लिनिक का रास्ता (Google Maps) देखना चाहते हैं? नीचे दोनों जम्मू शाखाओं के सीधे Directions बटन हैं:'
          : 'Which Aastha Jammu branch would you like Google Maps directions to? Tap Directions on either verified clinic card below, or tell me which neighbourhood you are coming from:';
    return {
      mood: 'curious',
      lang,
      text,
      clinics,
      reception: cmsIndex?.reception,
      followUps: [
        { label: 'Directions to Paloura Chowk', query: 'Open Google Maps directions to Paloura' },
        { label: 'Directions to Karan Nagar', query: 'Open Google Maps directions to Karan Nagar' },
        { label: 'Prepare an appointment request', query: 'Prepare my appointment request' },
      ],
    };
  }

  if (match.status === 'unknown_locality') {
    const area = match.unknownArea;
    const text = isHi
      ? `मेरे पास “${area}” के लिए सटीक नजदीकी दूरी दर्ज नहीं है — मैं गलत रास्ता नहीं बताना चाहता! नीचे दोनों जम्मू क्लिनिक के पते, समय और Google Maps लिंक हैं। क्या आप दिन (11:00 AM–3:00 PM, करण नगर) या शाम (6:00 PM–8:00 PM, पलौरा) का समय पसंद करेंगे?`
      : isDoi
        ? `मेरे कोल “${area}” दी पक्की दूरी दर्ज नेईं ऐ, इस करी मैं गलत अंदाज़ा नेईं लांगा। थल्ले दोनों जम्मू क्लिनिकें दे पते ते Google Maps न — दस्सो तुस दिन (करण नगर, 11–3) जां शाम (पलौरा, 6–8) आउना चाहुंदे ओ?`
        : isKs
          ? `میہ نِش چھُنہٕ “${area}” ہُک پکہٕ فاصلہٕ درج — بہٕ غلط اندازٕ نہٕ لاگہٕ۔ بۄنہٕ چھِ دۄشوٕن جموں کلینکن ہٕنٛدۍ پتے تہٕ Google Maps۔ توہہِ دۄپہر (کرن نگر 11–3) کِنہٕ شام (پلورا 6–8) پسند چھُ؟`
          : `I don't have “${area}” verified in our Jammu neighbourhood directory yet, so I won't guess distances or travel times. Here are Google Maps links and published doctor timings for both Jammu branches — would a daytime slot at Karan Nagar (11:00 AM–3:00 PM) or an evening slot at Paloura Chowk (6:00 PM–8:00 PM) suit your travel better?`;

    return {
      mood: 'curious',
      lang,
      text,
      unknownLocality: area,
      clinics,
      reception: cmsIndex?.reception,
      followUps: [
        { label: 'Directions to Paloura Chowk', query: 'Open Google Maps directions to Paloura' },
        { label: 'Directions to Karan Nagar', query: 'Open Google Maps directions to Karan Nagar' },
        { label: 'I prefer an evening slot', query: 'I prefer an evening appointment' },
      ],
    };
  }

  // ask_area_or_compare
  const text = isDoi
    ? 'दस्सो तुस जम्मू दे केह्‌ड़े इलाके तों आ रहे ओ (जियां रूपनगर, जानीपुर, गांधी नगर, त्रिकुटा नगर) जां केह्‌ड़ा वक्त ठीक रौंह्‌गा — मैं सही क्लिनिक दस्सी देआंगा!'
    : isKs
      ? 'ؤنِو توہہِ جموں کِس علاقس پیٹھ یِوان چھِو (مثلاً روپ نگر، جانی پور، گاندھی نگر، کرن نگر) یا کُس وقت بہتر روزِ — بہٕ صٔحیح کلینک ونان چھُس!'
      : isHi
        ? 'बताइए आप जम्मू के किस इलाके से आ रहे हैं (जैसे रूपनगर, जानीपुर, गांधी नगर, त्रिकुटा नगर) या आपको दिन/शाम का कौन सा समय पसंद है — मैं सही क्लिनिक बता दूँगा!'
        : 'Tell me which Jammu neighbourhood you are coming from (for example Roop Nagar, Janipur, Gandhi Nagar, Trikuta Nagar, or Amphalla) — or whether you prefer a daytime (11:00 AM–3:00 PM) or evening (6:00 PM–8:00 PM) slot — and I will suggest the best Aastha branch!';

  return {
    mood: 'curious',
    lang,
    text,
    clinics,
    reception: cmsIndex?.reception,
    followUps: [
      { label: 'Coming from Rupnagar', query: 'I am coming from Rupnagar, which clinic suits me?' },
      { label: 'Coming from Gandhi Nagar', query: 'I am coming from Gandhi Nagar, which clinic suits me?' },
      { label: 'I prefer an evening slot', query: 'I prefer an evening appointment' },
    ],
  };
}

// ---------------------------------------------------------------------------
// CMS Regional Glossary Matcher (Dogri, Kashmiri, Hindi, Hinglish)
// ---------------------------------------------------------------------------

export function matchRegionalGlossaryTerm(rawText, cmsIndex) {
  const norm = normAlpha(rawText);
  const terms = cmsIndex?.regionalTerms || [];
  let best = null;
  let bestLen = 0;

  for (const item of terms) {
    const candidates = [item.term, ...(item.aliases || [])];
    for (const alias of candidates) {
      const na = normAlpha(alias);
      if (na.length >= 3 && (` ${norm} `.includes(` ${na} `) || (na.length >= 5 && norm.includes(na)))) {
        if (na.length > bestLen) {
          bestLen = na.length;
          best = item;
        }
      }
    }
  }
  return best;
}

const INTENT_TO_GUIDE_SLUGS = {
  acne: ['acne-treatment', 'acne-scar-treatment'],
  pigmentation: ['melasma-treatment', 'pigmentation-treatment'],
  'hair-fall': ['hair-fall-treatment', 'alopecia-areata-treatment', 'prp-hair-treatment'],
  'itching-allergy': ['eczema-atopic-dermatitis-treatment', 'skin-allergy-urticaria-treatment'],
  'fungal-infection': ['fungal-infection-treatment', 'scabies-treatment'],
  'laser-hair': ['laser-hair-reduction'],
  paediatric: ['eczema-atopic-dermatitis-treatment', 'molluscum-contagiosum-treatment', 'scabies-treatment'],
  'moles-warts': ['wart-removal-treatment', 'mole-removal-treatment', 'skin-tag-removal'],
  scars: ['acne-scar-treatment', 'keloid-treatment'],
};

export function cardsForRegionalIntent(intent, cmsIndex) {
  const slugs = INTENT_TO_GUIDE_SLUGS[intent] || [];
  const treatments = cmsIndex?.treatments || [];
  const matched = [];
  for (const s of slugs) {
    const found = treatments.find(t => t.slug === s);
    if (found) {
      matched.push({
        badge: 'Guide',
        title: found.shortTitle || found.title,
        meta: found.summary,
        url: found.url,
      });
    }
  }
  if (!matched.length && intent === 'paediatric') {
    matched.push({
      badge: 'Concern',
      title: "Children's dermatology",
      meta: 'Age-appropriate skin, hair and scalp care for children.',
      url: '/conditions/#childrens-dermatology',
    });
  }
  return matched;
}
