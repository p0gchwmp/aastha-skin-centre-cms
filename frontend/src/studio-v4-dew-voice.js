/**
 * Derma Dew — Browser-Native Voice Input & Lighter Friendly Spoken Output (Phase 6.5)
 *
 * Refinements:
 * - Explicit application-level microphone consent gate (per session, even if browser mic is allowed).
 * - Smart lighter/warmer voice ranking (prefers Indian English & lighter friendly local voices over
 *   deep default male voices like David/Mark/Ravi), pitch 1.15 (within 1.10–1.20), calm speed 0.98.
 * - Handles delayed browser speechSynthesis voice-list loading reliably.
 * - Compact voice selector + Preview voice helper + Hindi voice preservation.
 * - Zero self-pickup, zero background listening, full teardown on close/pagehide.
 */

export function getVoiceCapabilities() {
  const SR = typeof window !== 'undefined' ? window.SpeechRecognition || window.webkitSpeechRecognition : null;
  const synth = typeof window !== 'undefined' && 'speechSynthesis' in window ? window.speechSynthesis : null;
  const supportsLocalHint = !!(SR && SR.prototype && 'processLocally' in SR.prototype);
  return {
    sttSupported: !!SR,
    ttsSupported: !!synth,
    supportsLocalHint,
    requiresOnlineProcessing: !supportsLocalHint,
    privacySummary: supportsLocalHint
      ? 'Mic runs only after your consent and tap. On-device speech recognition is requested when supported; Aastha never stores audio.'
      : 'Mic runs only after your consent and tap. Your browser’s online speech service may process voice audio; Aastha never records or stores audio.',
  };
}

const LIGHT_WARM_VOICE_RE = /\b(neerja|heera|veena|swara|kavya|aditi|raveena|zira|aria|jenny|samantha|victoria|karen|tessa|moira|natasha|sonia|female|ava|emma|allison|google\s+uk\s+english\s+female|google\s+हिन्दी)\b/i;
const DEEP_HEAVY_VOICE_RE = /\b(david|mark|george|ravi|prabhat|madhur|daniel|guy|ryan|james|richard|male|rishi|alex)\b/i;

function scoreVoice(voice, langCode) {
  const vLang = (voice.lang || '').toLowerCase();
  const vName = voice.name || '';
  const want = (langCode || 'en-IN').toLowerCase();
  const base = want.split('-')[0];

  let score = 0;
  if (vLang === want) score += 60;
  else if (vLang.startsWith(`${base}-`)) score += 36;
  else if (vLang === base) score += 30;
  else return -100;

  if (voice.localService) score += 22;
  if (LIGHT_WARM_VOICE_RE.test(vName)) score += 45;
  if (DEEP_HEAVY_VOICE_RE.test(vName)) score -= 42;
  if (/natural|neural|online/i.test(vName) && LIGHT_WARM_VOICE_RE.test(vName)) score += 12;
  return score;
}

export function getLanguageVoiceSupport(langCode = 'en-IN') {
  const synth = typeof window !== 'undefined' && 'speechSynthesis' in window ? window.speechSynthesis : null;
  const SR = typeof window !== 'undefined' ? window.SpeechRecognition || window.webkitSpeechRecognition : null;
  const voices = synth && typeof synth.getVoices === 'function' ? synth.getVoices() || [] : [];
  const norm = String(langCode || 'en-IN').toLowerCase();
  const base = norm.split('-')[0];
  const exactTts = voices.some(v => (v.lang || '').toLowerCase() === norm || (v.lang || '').toLowerCase().startsWith(`${base}-`) || (v.lang || '').toLowerCase() === base);

  // Honest capability reporting: Web Speech API rarely ships native Dogri (doi-IN) or Kashmiri (ks-IN)
  // browser STT/TTS engines across desktop/mobile browsers. Never falsely advertise native voice!
  if (norm === 'doi-in' || norm === 'ks-in') {
    const langName = norm === 'doi-in' ? 'Dogri' : 'Kashmiri';
    return {
      lang: langCode,
      nativeSttVerified: false,
      nativeTtsAvailable: exactTts,
      textFallbackNote: exactTts
        ? `Text chat works fully in ${langName}. Browser voice recognition for ${langName} is limited on most devices — typing in native script or Roman ${langName} is most reliable.`
        : `Text chat works fully in ${langName} (native script or Roman). Your browser does not provide a native ${langName} speech voice, so spoken replies are unavailable for ${langName} — switch to English or Hindi for voice.`,
    };
  }
  return {
    lang: langCode,
    nativeSttVerified: !!SR,
    nativeTtsAvailable: exactTts || !!synth,
    textFallbackNote: '',
  };
}

export function getRankedVoices(synth, langCode = 'en-IN') {
  if (!synth || typeof synth.getVoices !== 'function') return [];
  const all = synth.getVoices() || [];
  return all
    .map(v => ({ voice: v, score: scoreVoice(v, langCode) }))
    .filter(x => x.score > -50)
    .sort((a, b) => b.score - a.score)
    .map(x => x.voice);
}

export function cleanTextForSpeech(text) {
  return String(text || '')
    .replace(/₹\s*(\d+)/g, '$1 rupees')
    .replace(/(\d{1,2}):00\s*(AM|PM)/gi, '$1 $2')
    .replace(/[•·→←×]/g, ', ')
    .replace(/https?:\/\/\S+/g, '')
    .replace(/\s+/g, ' ')
    .trim();
}

export function createDewVoice({
  initialLang = 'en-IN',
  onStateChange = () => {},
  onTranscript = () => {},
  onFinalTranscript = () => {},
  onError = () => {},
  onSpeechCadence = () => {},
  onVoicesReady = () => {},
} = {}) {
  const caps = getVoiceCapabilities();
  const SR = typeof window !== 'undefined' ? window.SpeechRecognition || window.webkitSpeechRecognition : null;
  const synth = typeof window !== 'undefined' && 'speechSynthesis' in window ? window.speechSynthesis : null;

  let lang = initialLang;
  let state = 'idle';
  let recognition = null;
  let speaking = false;
  let listening = false;
  let cadenceTimer = 0;
  let finalTextBuffer = '';
  let selectedVoiceURI = '';
  let speechRateMultiplier = 1.0; // Adjustable speed: 0.85 (Slow), 1.0 (Normal), 1.15 (Brisk)

  function notifyVoices() {
    if (!synth) return;
    const ranked = getRankedVoices(synth, lang);
    if (ranked.length && !ranked.some(v => v.voiceURI === selectedVoiceURI)) {
      selectedVoiceURI = ranked[0].voiceURI;
    }
    onVoicesReady(ranked, selectedVoiceURI);
  }

  // Handle delayed browser voice loading reliably (Chrome/Edge load voices asynchronously)
  if (synth) {
    if (typeof synth.addEventListener === 'function') {
      synth.addEventListener('voiceschanged', notifyVoices, { passive: true });
    }
    notifyVoices();
    setTimeout(notifyVoices, 250);
    setTimeout(notifyVoices, 1000);
  }

  function setState(nextState, detail = '') {
    state = nextState;
    onStateChange(nextState, detail);
  }

  function stopCadence() {
    clearInterval(cadenceTimer);
    cadenceTimer = 0;
    onSpeechCadence(false, 0);
  }

  function startCadence() {
    stopCadence();
    let step = 0;
    cadenceTimer = setInterval(() => {
      if (!speaking) {
        stopCadence();
        return;
      }
      step++;
      const openness = step % 3 === 0 ? 0.85 : step % 2 === 0 ? 0.45 : 0.65;
      onSpeechCadence(true, openness);
    }, 150);
  }

  function stopSpeaking({ silentState = false } = {}) {
    stopCadence();
    speaking = false;
    if (synth) {
      try {
        synth.cancel();
      } catch {}
    }
    if (!silentState && !listening) {
      setState('stopped', 'Speech stopped');
    }
  }

  function stopListening({ abort = false, silentState = false } = {}) {
    listening = false;
    if (recognition) {
      const rec = recognition;
      recognition = null;
      try {
        if (abort) rec.abort();
        else rec.stop();
      } catch {}
    }
    if (!silentState && !speaking) {
      setState('stopped', 'Microphone stopped');
    }
  }

  function stopAll() {
    stopListening({ abort: true, silentState: true });
    stopSpeaking({ silentState: true });
    setState('idle', '');
  }

  function mapSpeechError(errCode, isHindi) {
    switch (errCode) {
      case 'not-allowed':
      case 'service-not-allowed':
        return isHindi
          ? 'माइक्रोफ़ोन की अनुमति नहीं मिली। आप ब्राउज़र सेटिंग में अनुमति दे सकते हैं या नीचे टाइप करके पूछ सकते हैं।'
          : 'Microphone permission was denied. You can enable mic access in your browser settings, or simply type your question below.';
      case 'no-speech':
        return isHindi
          ? 'कोई आवाज़ सुनाई नहीं दी। कृपया फिर से माइक दबाएं और स्पष्ट बोलें, या नीचे टाइप करें।'
          : "I didn't hear speech just then. Tap the mic to try again, or type your question below.";
      case 'network':
        return isHindi
          ? 'वॉइस सेवा के लिए नेटवर्क संपर्क टूट गया। कृपया फिर कोशिश करें या नीचे टाइप करें — टेक्स्ट चैट बिना वॉइस सेवा के भी काम करती है।'
          : 'Voice recognition hit a network issue. Try again in a moment, or type below — text chat works without the speech service.';
      case 'audio-capture':
        return isHindi
          ? 'कोई माइक्रोफ़ोन नहीं मिला। कृपया अपना माइक जांचें या नीचे टाइप करके पूछें।'
          : 'No microphone was detected on this device. You can type your question below anytime.';
      default:
        return isHindi
          ? 'आवाज़ समझने में दिक्कत आई। कृपया दोबारा कोशिश करें या नीचे टाइप करें।'
          : 'Voice input could not complete right now. Please try again or type your question below.';
    }
  }

  function startListening() {
    const isHindi = lang.toLowerCase().startsWith('hi');
    if (!SR) {
      const msg = isHindi
        ? 'इस ब्राउज़र में वॉइस इनपुट उपलब्ध नहीं है। आप नीचे हिंदी या अंग्रेज़ी में टाइप कर सकते हैं।'
        : 'Voice input is not supported in this browser. You can type naturally in English, Hindi, or Hinglish below.';
      setState('error', msg);
      onError('unsupported', msg);
      return false;
    }

    if (speaking) stopSpeaking({ silentState: true });
    if (listening) {
      stopListening({ abort: false });
      return false;
    }

    finalTextBuffer = '';
    const rec = new SR();
    rec.lang = lang;
    rec.continuous = false;
    rec.interimResults = true;
    rec.maxAlternatives = 1;
    if ('processLocally' in rec) {
      try {
        rec.processLocally = true;
      } catch {}
    }

    rec.onstart = () => {
      listening = true;
      setState('listening', isHindi ? 'सुन रहा हूँ… बोलिए' : 'Listening… speak naturally');
    };

    rec.onresult = event => {
      let interim = '';
      let finalChunk = '';
      let minConfidence = 1;
      for (let i = event.resultIndex; i < event.results.length; i++) {
        const res = event.results[i];
        const alt = res[0];
        if (!alt) continue;
        if (typeof alt.confidence === 'number' && alt.confidence > 0) {
          minConfidence = Math.min(minConfidence, alt.confidence);
        }
        if (res.isFinal) finalChunk += `${alt.transcript} `;
        else interim += alt.transcript;
      }
      if (finalChunk.trim()) {
        finalTextBuffer = `${finalTextBuffer} ${finalChunk}`.trim();
      }
      const combined = `${finalTextBuffer} ${interim}`.trim();
      onTranscript({
        transcript: combined,
        isFinal: !interim && !!finalTextBuffer,
        confidence: minConfidence,
      });
    };

    rec.onerror = event => {
      listening = false;
      recognition = null;
      const code = event?.error || 'unknown';
      if (code === 'aborted') {
        setState('stopped', '');
        return;
      }
      const msg = mapSpeechError(code, isHindi);
      setState('error', msg);
      onError(code, msg);
    };

    rec.onend = () => {
      const hadText = finalTextBuffer.trim();
      listening = false;
      recognition = null;
      if (hadText) {
        setState('processing', isHindi ? 'टेक्स्ट तैयार है — जांचें या भेजें' : 'Transcript ready — review or send');
        onFinalTranscript(hadText);
      } else if (state === 'listening') {
        setState('stopped', '');
      }
    };

    recognition = rec;
    try {
      rec.start();
      return true;
    } catch {
      recognition = null;
      listening = false;
      const msg = mapSpeechError('audio-capture', isHindi);
      setState('error', msg);
      onError('start-failed', msg);
      return false;
    }
  }

  function resolveVoiceForLang(speakLang) {
    const ranked = getRankedVoices(synth, speakLang);
    if (!ranked.length) return null;
    if (selectedVoiceURI) {
      const explicit = ranked.find(v => v.voiceURI === selectedVoiceURI);
      if (explicit) return explicit;
    }
    return ranked[0];
  }

  function speak(rawText, { overrideLang = '' } = {}) {
    if (!synth || typeof SpeechSynthesisUtterance === 'undefined') return false;
    const text = cleanTextForSpeech(rawText);
    if (!text) return false;

    if (listening) stopListening({ abort: true, silentState: true });
    stopSpeaking({ silentState: true });

    const speakLang = overrideLang || lang;
    const low = speakLang.toLowerCase();
    // Honest guard: if user is in Dogri/Kashmiri and browser has NO matching voice, do NOT read Devanagari/Arabic in an English voice!
    if ((low.startsWith('doi') || low.startsWith('ks')) && !getRankedVoices(synth, speakLang).length) {
      setState('stopped', low.startsWith('doi') ? 'Native Dogri voice not available in this browser — showing text reply.' : 'Native Kashmiri voice not available in this browser — showing text reply.');
      return false;
    }
    const isHi = low.startsWith('hi');
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = speakLang;
    // Lighter, warmer, friendly pitch (1.15 English within 1.10-1.20) & user-adjustable speed
    utterance.pitch = isHi ? 1.10 : 1.15;
    utterance.rate = Math.max(0.75, Math.min(1.3, (isHi ? 0.96 : 0.98) * speechRateMultiplier));
    const chosen = resolveVoiceForLang(speakLang);
    if (chosen) utterance.voice = chosen;

    utterance.onstart = () => {
      speaking = true;
      setState('speaking', isHi ? 'बोल रहा हूँ…' : 'Speaking…');
      startCadence();
    };
    utterance.onboundary = () => {
      if (speaking) onSpeechCadence(true, 0.9);
    };
    utterance.onend = () => {
      speaking = false;
      stopCadence();
      if (!listening) setState('idle', '');
    };
    utterance.onerror = () => {
      speaking = false;
      stopCadence();
      if (!listening) setState('idle', '');
    };

    try {
      synth.speak(utterance);
      return true;
    } catch {
      speaking = false;
      stopCadence();
      return false;
    }
  }

  function previewVoice() {
    const isHi = lang.toLowerCase().startsWith('hi');
    const sample = isHi
      ? 'नमस्ते! मैं डर्मा ड्यू हूँ — आस्था स्किन सेंटर में आपका स्वागत है!'
      : "Hi! I'm Derma Dew, your warm and friendly guide at Aastha Skin Centre!";
    return speak(sample, { overrideLang: lang });
  }

  return {
    capabilities: caps,
    getLang: () => lang,
    getLanguageSupport: (code = lang) => getLanguageVoiceSupport(code),
    setLang: next => {
      lang = ['en-IN', 'hi-IN', 'doi-IN', 'ks-IN'].includes(next) ? next : 'en-IN';
      selectedVoiceURI = '';
      notifyVoices();
    },
    getSpeed: () => speechRateMultiplier,
    setSpeed: val => {
      const n = Number(val);
      if (Number.isFinite(n)) speechRateMultiplier = Math.max(0.8, Math.min(1.25, n));
    },
    getVoices: () => getRankedVoices(synth, lang),
    getSelectedVoice: () => resolveVoiceForLang(lang),
    setSelectedVoiceURI: uri => {
      selectedVoiceURI = String(uri || '');
    },
    getSpeechTuning: () => {
      const isHi = lang.toLowerCase().startsWith('hi');
      return { pitch: isHi ? 1.10 : 1.15, rate: Number(((isHi ? 0.96 : 0.98) * speechRateMultiplier).toFixed(2)) };
    },
    getState: () => state,
    isListening: () => listening,
    isSpeaking: () => speaking,
    startListening,
    stopListening,
    speak,
    previewVoice,
    stopSpeaking,
    stopAll,
  };
}
