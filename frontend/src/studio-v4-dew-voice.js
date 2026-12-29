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

export function diagnoseVoiceError(errCode, langCode = 'en-IN') {
  const isHi = String(langCode || '').toLowerCase().startsWith('hi');
  const isDoi = String(langCode || '').toLowerCase().startsWith('doi');
  const isKs = String(langCode || '').toLowerCase().startsWith('ks');
  const langLabel = isDoi ? 'Dogri' : isKs ? 'Kashmiri' : isHi ? 'Hindi' : 'English';

  switch (errCode) {
    case 'not-allowed':
    case 'service-not-allowed':
    case 'permission-denied':
      return {
        code: 'permission-denied',
        canRetry: false,
        message: isHi
          ? 'माइक्रोफ़ोन की अनुमति अवरुद्ध है। ब्राउज़र के पैडलॉक आइकन से अनुमति दें या नीचे टाइप करें।'
          : 'Microphone permission is blocked in your browser. Allow mic access in site settings, or type below.',
      };
    case 'permission-granted-ready':
      return {
        code: 'permission-granted-ready',
        canRetry: true,
        message: 'Browser microphone permission is already enabled — tap Allow above once to start voice input for this session.',
      };
    case 'audio-capture':
    case 'missing-microphone':
      return {
        code: 'missing-microphone',
        canRetry: true,
        message: isHi
          ? 'इस डिवाइस पर कोई माइक्रोफ़ोन नहीं मिला। कृपया माइक जोड़ें या नीचे टाइप करें।'
          : 'No microphone hardware was detected on this device. Connect a mic or type your question below.',
      };
    case 'network':
    case 'network-error':
      return {
        code: 'network-error',
        canRetry: true,
        message: isHi
          ? 'ब्राउज़र वॉइस सेवा के लिए नेटवर्क उपलब्ध नहीं है। दोबारा कोशिश करें या नीचे टाइप करें।'
          : 'Browser speech service could not reach the network. Check your connection, tap Retry, or type below.',
      };
    case 'language-not-supported':
    case 'unsupported-language':
      return {
        code: 'unsupported-language',
        canRetry: false,
        message:
          isDoi || isKs
            ? `${langLabel} speech recognition is not supported by your browser and no external regional ASR provider is activated yet. Type in native script or Roman ${langLabel}, or switch to English/Hindi for voice.`
            : `Your browser does not support voice recognition for ${langLabel}. You can type below anytime.`,
      };
    case 'unsupported-voice':
      return {
        code: 'unsupported-voice',
        canRetry: false,
        message: `No native ${langLabel} voice is installed in this browser (we never silently swap in Hindi or Urdu). Text replies remain fully active.`,
      };
    case 'no-speech':
      return {
        code: 'no-speech',
        canRetry: true,
        message: isHi
          ? 'कोई आवाज़ सुनाई नहीं दी। Retry दबाएं और स्पष्ट बोलें।'
          : 'No speech detected. Tap Retry and speak closer to your microphone, or type below.',
      };
    case 'recognition-timeout':
      return {
        code: 'recognition-timeout',
        canRetry: true,
        message: isHi
          ? 'वॉइस सुनने का समय समाप्त हो गया। कृपया Retry दबाएं या टाइप करें।'
          : 'Voice listening timed out after silence. Tap Retry to speak again, or type below.',
      };
    case 'provider-unavailable':
      return {
        code: 'provider-unavailable',
        canRetry: true,
        message: `Dedicated regional speech provider for ${langLabel} is not active right now. Type below or switch to English/Hindi voice.`,
      };
    case 'audio-format-error':
      return {
        code: 'audio-format-error',
        canRetry: true,
        message: 'Recorded audio format was not readable. Please tap Retry or type your question below.',
      };
    default:
      return {
        code: 'speech-error',
        canRetry: true,
        message: isHi
          ? 'वॉइस इनपुट पूरा नहीं हो सका। Retry दबाएं या नीचे टाइप करें।'
          : `Voice input stopped unexpectedly (${errCode || 'unknown'}). Tap Retry or type below.`,
      };
  }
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
  let listenTimeoutTimer = 0;
  let finalTextBuffer = '';
  let selectedVoiceURI = '';
  let speechRateMultiplier = 1.0; // Adjustable speed: 0.85 (Slow), 1.0 (Normal), 1.15 (Brisk)
  let lastDiagnostic = null;
  let serverCapabilities = null;
  let mediaRecorder = null;
  let mediaStream = null;
  let audioChunks = [];
  let remoteAudioEl = null;

  // Lazily check modular regional speech backend (BHASHINI / AI4Bharat) without blocking page load
  if (typeof fetch === 'function' && typeof window !== 'undefined') {
    fetch('/__derma-dew/speech/capabilities/', { credentials: 'same-origin' })
      .then(r => (r.ok ? r.json() : null))
      .then(data => {
        if (data) serverCapabilities = data;
      })
      .catch(() => {});
  }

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
    if (remoteAudioEl) {
      try {
        remoteAudioEl.pause();
        remoteAudioEl.src = '';
      } catch {}
      remoteAudioEl = null;
    }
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
    clearTimeout(listenTimeoutTimer);
    listenTimeoutTimer = 0;
    listening = false;
    if (mediaRecorder) {
      const mr = mediaRecorder;
      mediaRecorder = null;
      try {
        if (mr.state !== 'inactive') mr.stop();
      } catch {}
    }
    if (mediaStream) {
      try {
        mediaStream.getTracks().forEach(t => t.stop());
      } catch {}
      mediaStream = null;
    }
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

  async function inspectMicPreflight() {
    let permissionState = 'prompt';
    try {
      if (navigator.permissions && typeof navigator.permissions.query === 'function') {
        const res = await navigator.permissions.query({ name: 'microphone' });
        permissionState = res.state || 'prompt';
      }
    } catch {}
    let hasAudioInput = true;
    try {
      if (navigator.mediaDevices && typeof navigator.mediaDevices.enumerateDevices === 'function') {
        const devs = await navigator.mediaDevices.enumerateDevices();
        if (Array.isArray(devs) && devs.length > 0) {
          hasAudioInput = devs.some(d => d.kind === 'audioinput');
        }
      }
    } catch {}
    return { permissionState, hasAudioInput };
  }

  function emitDiagnostic(code) {
    const diag = diagnoseVoiceError(code, lang);
    lastDiagnostic = diag;
    setState('error', diag.message);
    onError(diag.code, diag.message, diag);
    return diag;
  }

  function startListening() {
    const low = lang.toLowerCase();
    const isHindi = low.startsWith('hi');

    // 1. Check offline network immediately before invoking browser online speech
    if (typeof navigator !== 'undefined' && navigator.onLine === false && caps.requiresOnlineProcessing) {
      emitDiagnostic('network-error');
      return false;
    }

    // 2. Dogri / Kashmiri regional speech path:
    //    - If a hosted regional ASR provider (Modal/AI4Bharat or BHASHINI) is active, capture audio via
    //      MediaRecorder after explicit user mic consent and transcribe through /__derma-dew/speech/asr/.
    //    - Otherwise emit the honest unsupported-language diagnostic immediately!
    if (low.startsWith('doi') || low.startsWith('ks')) {
      const hasRegionalAsr = Boolean(serverCapabilities?.activeRegionalProvider);
      if (!hasRegionalAsr) {
        emitDiagnostic('unsupported-language');
        return false;
      }
      if (typeof MediaRecorder === 'undefined' || !navigator.mediaDevices?.getUserMedia) {
        emitDiagnostic('audio-format-error');
        return false;
      }
      if (speaking) stopSpeaking({ silentState: true });
      if (listening) {
        stopListening({ abort: false });
        return false;
      }
      navigator.mediaDevices
        .getUserMedia({ audio: true })
        .then(stream => {
          mediaStream = stream;
          audioChunks = [];
          const mime = MediaRecorder.isTypeSupported('audio/webm') ? 'audio/webm' : 'audio/ogg';
          const mr = new MediaRecorder(stream, { mimeType: mime });
          mediaRecorder = mr;
          listening = true;
          setState('listening', low.startsWith('doi') ? 'Listening (Dogri)… tap Stop when done' : 'Listening (Kashmiri)… tap Stop when done');
          mr.ondataavailable = ev => {
            if (ev.data && ev.data.size > 0) audioChunks.push(ev.data);
          };
          mr.onstop = async () => {
            listening = false;
            clearTimeout(listenTimeoutTimer);
            const blob = new Blob(audioChunks, { type: mime });
            audioChunks = [];
            if (mediaStream) {
              mediaStream.getTracks().forEach(t => t.stop());
              mediaStream = null;
            }
            if (blob.size < 64) {
              emitDiagnostic('no-speech');
              return;
            }
            setState('processing', 'Transcribing regional speech…');
            try {
              const buf = await blob.arrayBuffer();
              const bytes = new Uint8Array(buf);
              let bin = '';
              for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
              const b64 = btoa(bin);
              const res = await fetch('/__derma-dew/speech/asr/', {
                method: 'POST',
                credentials: 'same-origin',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                  lang,
                  mime,
                  audioBase64: b64,
                  externalAudioConsent: true,
                }),
              });
              if (!res.ok) {
                emitDiagnostic(res.status === 503 ? 'provider-unavailable' : 'audio-format-error');
                return;
              }
              const data = await res.json();
              const text = String(data?.transcript || '').trim();
              if (!text) {
                emitDiagnostic('no-speech');
                return;
              }
              onTranscript({ transcript: text, isFinal: true, confidence: 0.9 });
              onFinalTranscript(text);
              setState('processing', 'Transcript ready — review or send');
            } catch {
              emitDiagnostic('provider-unavailable');
            }
          };
          mr.start();
          listenTimeoutTimer = setTimeout(() => {
            if (mediaRecorder && mediaRecorder.state === 'recording') {
              mediaRecorder.stop();
            }
          }, 10000);
        })
        .catch(err => {
          emitDiagnostic(err?.name === 'NotAllowedError' ? 'permission-denied' : 'missing-microphone');
        });
      return true;
    }

    if (!SR) {
      emitDiagnostic('unsupported-language');
      return false;
    }

    if (speaking) stopSpeaking({ silentState: true });
    if (listening) {
      stopListening({ abort: false });
      return false;
    }

    // Async hardware/permission check without blocking synchronous browser gesture activation
    inspectMicPreflight().then(({ permissionState, hasAudioInput }) => {
      if (permissionState === 'denied' && listening) {
        stopListening({ abort: true, silentState: true });
        emitDiagnostic('permission-denied');
      } else if (!hasAudioInput && listening) {
        stopListening({ abort: true, silentState: true });
        emitDiagnostic('missing-microphone');
      }
    });

    finalTextBuffer = '';
    lastDiagnostic = null;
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
      clearTimeout(listenTimeoutTimer);
      listenTimeoutTimer = setTimeout(() => {
        if (listening && !finalTextBuffer.trim()) {
          stopListening({ abort: true, silentState: true });
          emitDiagnostic('recognition-timeout');
        }
      }, 10000);
    };

    rec.onresult = event => {
      clearTimeout(listenTimeoutTimer);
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
      clearTimeout(listenTimeoutTimer);
      listening = false;
      recognition = null;
      const code = event?.error || 'unknown';
      if (code === 'aborted') {
        setState('stopped', '');
        return;
      }
      emitDiagnostic(code);
    };

    rec.onend = () => {
      clearTimeout(listenTimeoutTimer);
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
      emitDiagnostic('missing-microphone');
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
    // Regional TTS path: use hosted regional TTS provider when active, otherwise never read Dogri/Kashmiri in an English voice!
    if ((low.startsWith('doi') || low.startsWith('ks')) && !getRankedVoices(synth, speakLang).length) {
      if (serverCapabilities?.activeRegionalProvider && typeof fetch === 'function') {
        setState('speaking', 'Synthesising regional voice…');
        fetch('/__derma-dew/speech/tts/', {
          method: 'POST',
          credentials: 'same-origin',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ lang: speakLang, text }),
        })
          .then(r => (r.ok ? r.json() : null))
          .then(data => {
            if (!data || !data.audioBase64) {
              setState('stopped', 'Regional voice synthesis unavailable right now — showing text reply.');
              return;
            }
            const audio = new Audio(`data:${data.mime || 'audio/wav'};base64,${data.audioBase64}`);
            remoteAudioEl = audio;
            speaking = true;
            setState('speaking', 'Speaking…');
            startCadence();
            audio.onended = () => {
              speaking = false;
              stopCadence();
              remoteAudioEl = null;
              if (!listening) setState('idle', '');
            };
            audio.onerror = () => {
              speaking = false;
              stopCadence();
              remoteAudioEl = null;
              if (!listening) setState('idle', '');
            };
            audio.play().catch(() => {
              speaking = false;
              stopCadence();
              setState('stopped', '');
            });
          })
          .catch(() => setState('stopped', ''));
        return true;
      }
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
    diagnoseError: code => diagnoseVoiceError(code, lang),
    getLastDiagnostic: () => lastDiagnostic,
    inspectMicPreflight,
    getServerCapabilities: () => serverCapabilities,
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
