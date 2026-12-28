/**
 * Derma Dew — Browser-Native Voice Input & Spoken Output Adapter (Phase 6.4)
 *
 * Privacy & Safety Contract:
 * - NEVER activates the microphone automatically or listens in the background.
 * - Activates speech recognition ONLY on explicit user click/tap.
 * - Cancels any active speech synthesis BEFORE opening the mic, and stops mic capture
 *   BEFORE speaking (zero microphone self-pickup).
 * - Automatically stops both mic and speech synthesis on drawer close or pagehide.
 * - Prefers on-device recognition (`processLocally`) when supported by the browser, and
 *   transparently reports whether the browser's speech service may process audio remotely.
 * - Never stores audio recordings or transmits voice data to any Aastha or third-party API.
 */

export function getVoiceCapabilities() {
  const SR = typeof window !== 'undefined' ? window.SpeechRecognition || window.webkitSpeechRecognition : null;
  const synth = typeof window !== 'undefined' && 'speechSynthesis' in window ? window.speechSynthesis : null;
  const supportsLocalHint = !!(SR && SR.prototype && 'processLocally' in SR.prototype);
  return {
    sttSupported: !!SR,
    ttsSupported: !!synth,
    supportsLocalHint,
    privacySummary: supportsLocalHint
      ? 'Mic runs only when tapped. On-device recognition is requested when supported; Aastha never stores audio.'
      : 'Mic runs only when tapped. Your browser’s speech service may process voice remotely; Aastha never records or stores audio.',
  };
}

function pickVoice(synth, langCode) {
  const voices = synth.getVoices ? synth.getVoices() : [];
  if (!voices.length) return null;
  const want = (langCode || 'en-IN').toLowerCase();
  const base = want.split('-')[0];
  return (
    voices.find(v => v.lang.toLowerCase() === want && v.localService) ||
    voices.find(v => v.lang.toLowerCase() === want) ||
    voices.find(v => v.lang.toLowerCase().startsWith(`${base}-`) && v.localService) ||
    voices.find(v => v.lang.toLowerCase().startsWith(`${base}-`)) ||
    voices.find(v => v.lang.toLowerCase() === base) ||
    voices[0]
  );
}

/**
 * Strips extra symbols so spoken answers sound natural and calm for patients.
 */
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
} = {}) {
  const caps = getVoiceCapabilities();
  const SR = typeof window !== 'undefined' ? window.SpeechRecognition || window.webkitSpeechRecognition : null;
  const synth = typeof window !== 'undefined' && 'speechSynthesis' in window ? window.speechSynthesis : null;

  let lang = initialLang;
  let state = 'idle'; // idle | listening | processing | speaking | stopped | error
  let recognition = null;
  let speaking = false;
  let listening = false;
  let cadenceTimer = 0;
  let finalTextBuffer = '';

  // Warm voice list on browsers that load voices asynchronously (Chrome/Edge)
  if (synth && typeof synth.addEventListener === 'function') {
    synth.addEventListener('voiceschanged', () => {}, { passive: true });
    synth.getVoices();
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

    // Never allow mic to pick up Derma Dew's own spoken audio!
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

  function speak(rawText, { overrideLang = '' } = {}) {
    if (!synth || typeof SpeechSynthesisUtterance === 'undefined') return false;
    const text = cleanTextForSpeech(rawText);
    if (!text) return false;

    // Stop mic first so Derma Dew never records its own voice
    if (listening) stopListening({ abort: true, silentState: true });
    stopSpeaking({ silentState: true });

    const speakLang = overrideLang || lang;
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = speakLang;
    utterance.rate = 0.96; // slightly calmer, clearer pace for elderly/non-technical listeners
    utterance.pitch = 1.04;
    const chosen = pickVoice(synth, speakLang);
    if (chosen) utterance.voice = chosen;

    utterance.onstart = () => {
      speaking = true;
      setState('speaking', speakLang.toLowerCase().startsWith('hi') ? 'बोल रहा हूँ…' : 'Speaking…');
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

  return {
    capabilities: caps,
    getLang: () => lang,
    setLang: next => {
      lang = next === 'hi-IN' ? 'hi-IN' : 'en-IN';
    },
    getState: () => state,
    isListening: () => listening,
    isSpeaking: () => speaking,
    startListening,
    stopListening,
    speak,
    stopSpeaking,
    stopAll,
  };
}
