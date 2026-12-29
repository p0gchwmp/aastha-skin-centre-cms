/**
 * Sitewide Conversational & Voice-Enabled Derma Dew Companion (Phase 6.4)
 *
 * - Exact restored original Derma Dew character (`dew.webp` + `avatar-rig.html`) with synchronized mouth cadence.
 * - Optional browser-native SpeechRecognition & SpeechSynthesis (explicit mic activation only, zero background listening).
 * - Multilingual Indian English, Devanagari Hindi, and Hinglish support.
 * - Safe allowlisted voice navigation & accessibility commands (never auto-submits forms or sends WhatsApp).
 * - Strict clinical, privacy, reduced-motion, Pause-motion, and WCAG 2.1 AA accessibility safeguards.
 */

import { mountDewRig } from './studio-v4-dew-rig.js';
import { createDewEngine, buildOpeningMessage } from './studio-v4-dew-engine.js';
import { createDewVoice } from './studio-v4-dew-voice.js';
import { createDewActionExecutor } from './studio-v4-dew-actions.js';
import {
  CANONICAL_CONCERNS,
  PATIENT_RELATIONS,
  getSharedAppointmentCore,
  getNowIST,
  getBranchTimeOptions,
} from './studio-v4-dew-booking.js';
import { trackDewEvent } from './studio-v4-dew-analytics.js';

function esc(value) {
  return String(value || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function stripRawMarkdown(value) {
  return String(value || '')
    .replace(/\[([^\]]+)\]\((?:https?:\/\/|\/)[^)]+\)/g, '$1')
    .replace(/^\s{0,3}#{1,6}\s+/gm, '')
    .replace(/\*\*([^*\n]+)\*\*/g, '$1')
    .replace(/__([^_\n]+)__/g, '$1')
    .replace(/(^|[^\w])\*([^*\n]+)\*(?=[^\w]|$)/g, '$1$2')
    .replace(/`([^`\n]+)`/g, '$1')
    .replace(/\*\*/g, '')
    .replace(/[ \t]{2,}/g, ' ')
    .trim();
}

function getPageChapters() {
  const article = document.querySelector('#published-guide article, main article');
  if (!article) return [];
  return [...article.querySelectorAll('h2[id]')]
    .map(h => ({ title: h.textContent.trim(), anchor: h.id }))
    .filter(item => item.title && item.anchor)
    .slice(0, 8);
}

const MOOD_CAPTIONS = {
  idle: 'Here to help',
  greeting: 'Happy to see you!',
  curious: 'Thinking with you',
  listening: 'Listening…',
  thinking: 'Checking clinic guides…',
  speaking: 'Speaking…',
  happy: 'Found something helpful',
  celebrate: 'Yay — right here!',
  acknowledge: 'Got it',
  reassure: 'Calm guidance',
  sleepy: 'Resting quietly…',
};

const VOICE_PILL_LABELS = {
  idle: 'Ready',
  listening: 'Listening',
  processing: 'Review & edit',
  speaking: 'Speaking',
  stopped: 'Stopped',
  error: 'Voice notice',
};

export function mountDermaDewAssistant(root) {
  const host = root.querySelector('[data-derma-assistant]');
  if (!host || host.dataset.dewMounted) return;
  host.dataset.dewMounted = 'true';

  const openTriggers = [...root.querySelectorAll('[data-dew-open]')];
  const closeBtn = host.querySelector('[data-dew-close]');
  const backdrop = host.querySelector('[data-dew-backdrop]');
  const sheet = host.querySelector('[data-dew-sheet]');
  const stagePortrait = host.querySelector('[data-dew-stage-portrait]');
  const moodBadge = host.querySelector('[data-dew-mood-badge]');
  const tapHint = host.querySelector('.v29-dew-tap-hint');
  const quipBar = host.querySelector('[data-dew-quip]');
  const backBtn = host.querySelector('[data-dew-back]');
  const resetBtn = host.querySelector('[data-dew-reset]');
  const threadWrap = host.querySelector('[data-dew-thread]');
  const bodyEl = host.querySelector('[data-dew-body]');
  const form = host.querySelector('[data-dew-form]');
  const input = host.querySelector('[data-dew-input]');
  const quickNav = host.querySelector('[data-dew-quick-nav]');

  // Voice & accessibility controls
  const micBtn = host.querySelector('[data-dew-mic]');
  const langButtons = [...host.querySelectorAll('[data-dew-lang]')];
  const speakToggleBtn = host.querySelector('[data-dew-speak-toggle]');
  const speakLabelEl = host.querySelector('[data-dew-speak-label]');
  const stopSpeechBtn = host.querySelector('[data-dew-stop-speech]');
  const textResetBtn = host.querySelector('[data-dew-text-reset]');
  const voiceBar = host.querySelector('[data-dew-voice-bar]');
  const voicePill = host.querySelector('[data-dew-voice-state-pill]');
  const voiceMsg = host.querySelector('[data-dew-voice-msg]');
  const voiceSendBtn = host.querySelector('[data-dew-voice-send]');
  const voiceStopBtn = host.querySelector('[data-dew-voice-stop]');
  const voiceRetryBtn = host.querySelector('[data-dew-voice-retry]');
  const voiceDismissBtn = host.querySelector('[data-dew-voice-dismiss]');
  const voicePrivacyEl = host.querySelector('[data-dew-voice-privacy]');

  // Phase 6.5: explicit mic consent & lighter voice selector controls
  const consentBox = host.querySelector('[data-dew-mic-consent]');
  const consentPrivacyEl = host.querySelector('[data-dew-consent-privacy]');
  const consentOnlineWrap = host.querySelector('[data-dew-consent-online-wrap]');
  const consentOnlineCheck = host.querySelector('[data-dew-consent-online-check]');
  const consentAllowBtn = host.querySelector('[data-dew-consent-allow]');
  const consentDeclineBtn = host.querySelector('[data-dew-consent-decline]');
  const voiceSettingsToggle = host.querySelector('[data-dew-voice-settings-toggle]');
  const voiceSettingsRow = host.querySelector('[data-dew-voice-settings]');
  const voiceSelect = host.querySelector('[data-dew-voice-select]');
  const voiceSpeedSelect = host.querySelector('[data-dew-voice-speed]');
  const voicePreviewBtn = host.querySelector('[data-dew-voice-preview]');
  const langVoiceNoteEl = host.querySelector('[data-dew-lang-voice-note]');

  const pageFamily = host.dataset.pageFamily || 'home';
  const pagePath = host.dataset.pagePath || location.pathname;
  const pageTitle = host.dataset.pageTitle || document.title;
  const pageSlug = host.dataset.pageSlug || '';
  const clinicSlug = host.dataset.clinicSlug || '';
  const indexUrl = host.dataset.indexUrl || '/__derma-dew/index.json';

  const context = {
    pageFamily,
    pagePath,
    pageTitle,
    pageSlug,
    clinicSlug,
    is404: document.querySelector('.v4-missing') !== null,
    isSearch: pagePath.startsWith('/search'),
    chapters: getPageChapters(),
    hasFolio: document.querySelector('#guide-preparation, [data-v7-folio]') !== null,
  };

  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const moving = () => !reduced.matches && !root.classList.contains('is-paused');

  let activeLang = 'en-IN';
  let speakReplies = false;
  let userManuallyMuted = false;
  let micSessionConsent = false;
  let pendingConfidence = 1;
  let lastTrigger = null;
  let thinkingTimer = 0;
  let turns = [];

  const engine = createDewEngine({
    fetchIndex: () =>
      fetch(indexUrl, { credentials: 'same-origin' }).then(r => {
        if (!r.ok) throw new Error('Index unavailable');
        return r.json();
      }),
  });

  // 1. Character Rigs (Exact Original Derma Dew)
  let quipTimer = 0;
  function showQuip(text) {
    if (!quipBar) return;
    quipBar.textContent = text;
    quipBar.hidden = false;
    clearTimeout(quipTimer);
    quipTimer = setTimeout(() => {
      if (quipBar) quipBar.hidden = true;
    }, 4200);
  }

  function setMoodLabel(stateName) {
    if (moodBadge) {
      moodBadge.textContent = MOOD_CAPTIONS[stateName] || MOOD_CAPTIONS.idle;
    }
  }

  const drawerRig = mountDewRig(stagePortrait, {
    canMove: moving,
    enableSleepy: true,
    onPlayfulTap: (quip, state) => {
      if (tapHint) tapHint.hidden = true;
      setMoodLabel(state);
      showQuip(quip);
    },
  });

  if (stagePortrait && drawerRig) {
    stagePortrait.addEventListener('keydown', event => {
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        drawerRig.triggerPlayfulTap();
      }
    });
  }

  const fabEl = host.querySelector('.v22-dew-fab');
  const fabRig = fabEl ? mountDewRig(fabEl, { canMove: moving, enableSleepy: false }) : null;
  if (fabEl && fabRig) {
    fabEl.addEventListener('mouseenter', () => {
      if (sheet.hidden) fabRig.setState('greeting', { autoReturnMs: 1800 });
    });
    fabEl.addEventListener('focus', () => {
      if (sheet.hidden) fabRig.setState('curious', { autoReturnMs: 1500 });
    });
  }

  root.querySelectorAll('[data-dew-companion]').forEach(banner => {
    const rigWrap = banner.querySelector('[data-dew-companion-rig]');
    const rig = rigWrap
      ? mountDewRig(rigWrap, {
          canMove: moving,
          enableSleepy: false,
          onPlayfulTap: () => {},
        })
      : null;
    if (rig) {
      banner.addEventListener('mouseenter', () => rig.setState('greeting', { autoReturnMs: 1700 }));
    }
    const dismissBtn = banner.querySelector('[data-dew-dismiss]');
    if (dismissBtn) {
      dismissBtn.addEventListener('click', () => {
        banner.hidden = true;
      });
    }
  });

  // 2. Voice Input / Output Adapter (explicit user trigger only)
  function updateVoiceUi(vState, detail = '') {
    if (micBtn) {
      const active = vState === 'listening';
      micBtn.setAttribute('aria-pressed', active ? 'true' : 'false');
      micBtn.classList.toggle('is-listening', active);
      micBtn.setAttribute('aria-label', active ? 'Stop listening' : 'Speak your question');
    }
    if (stopSpeechBtn) {
      stopSpeechBtn.hidden = vState !== 'speaking';
    }
    if (voiceBar) {
      const showBar = vState !== 'idle';
      voiceBar.hidden = !showBar;
      voiceBar.dataset.voiceState = vState;
    }
    if (voicePill) voicePill.textContent = VOICE_PILL_LABELS[vState] || 'Ready';
    if (voiceMsg && detail) voiceMsg.textContent = detail;
    if (voiceStopBtn) voiceStopBtn.hidden = vState !== 'listening';
    if (voiceRetryBtn) {
      const diag = voice?.getLastDiagnostic ? voice.getLastDiagnostic() : null;
      voiceRetryBtn.hidden = !(vState === 'error' && (!diag || diag.canRetry !== false));
    }
    if (voiceSendBtn) voiceSendBtn.hidden = !(vState === 'processing' && input && input.value.trim());

    if (vState === 'listening') {
      drawerRig?.wake();
      drawerRig?.setState('listening');
      setMoodLabel('listening');
    } else if (vState === 'speaking') {
      drawerRig?.wake();
      drawerRig?.setState('speaking');
      setMoodLabel('speaking');
    } else if (vState === 'error') {
      drawerRig?.setState('curious', { autoReturnMs: 2600 });
      setMoodLabel('curious');
    } else if (vState === 'stopped') {
      drawerRig?.pulseMouth(false, 0);
      drawerRig?.setState('idle');
      setMoodLabel('idle');
    } else if (vState === 'idle') {
      drawerRig?.pulseMouth(false, 0);
    }
  }

  const voice = createDewVoice({
    initialLang: activeLang,
    onStateChange: updateVoiceUi,
    onTranscript: ({ transcript, confidence }) => {
      pendingConfidence = confidence || 1;
      if (input) input.value = transcript;
      if (voiceMsg) {
        voiceMsg.textContent = transcript
          ? `Heard: “${transcript}” — edit below or tap Send`
          : activeLang === 'hi-IN'
            ? 'सुन रहा हूँ… बोलिए'
            : 'Listening… speak naturally';
      }
      if (voiceSendBtn) voiceSendBtn.hidden = !transcript.trim();
    },
    onFinalTranscript: finalText => {
      if (input) {
        input.value = finalText;
        input.focus({ preventScroll: true });
      }
      if (voiceMsg) {
        voiceMsg.textContent =
          activeLang === 'hi-IN'
            ? `सुना गया: “${finalText}” — सुधारें या भेजें दबाएं`
            : `Transcript ready: “${finalText}” — edit if needed, then press Send`;
      }
      if (voiceSendBtn) voiceSendBtn.hidden = !finalText.trim();
    },
    onError: (_code, message) => {
      if (voiceMsg) voiceMsg.textContent = message;
    },
    onSpeechCadence: (active, openness) => {
      drawerRig?.pulseMouth(active, openness);
    },
    onVoicesReady: (rankedVoices, selectedURI) => {
      if (!voiceSelect) return;
      if (!rankedVoices.length) {
        voiceSelect.innerHTML = '<option value="">Default browser voice</option>';
        return;
      }
      voiceSelect.innerHTML = rankedVoices
        .slice(0, 10)
        .map(v => {
          const localTag = v.localService ? ' · Local' : '';
          return `<option value="${esc(v.voiceURI)}"${v.voiceURI === selectedURI ? ' selected' : ''}>${esc(v.name)} (${esc(v.lang)})${localTag}</option>`;
        })
        .join('');
    },
  });

  if (voicePrivacyEl) {
    voicePrivacyEl.textContent = voice.capabilities.privacySummary;
  }
  if (consentPrivacyEl) {
    consentPrivacyEl.textContent = voice.capabilities.privacySummary;
  }
  if (consentOnlineWrap && consentOnlineCheck && voice.capabilities.requiresOnlineProcessing) {
    consentOnlineWrap.hidden = false;
    if (consentAllowBtn) consentAllowBtn.disabled = true;
    consentOnlineCheck.addEventListener('change', () => {
      if (consentAllowBtn) consentAllowBtn.disabled = !consentOnlineCheck.checked;
    });
  }

  // Hide spoken-reply toggle & voice selector if browser has no SpeechSynthesis
  if (!voice.capabilities.ttsSupported) {
    if (speakToggleBtn) speakToggleBtn.hidden = true;
    if (voiceSettingsToggle) voiceSettingsToggle.hidden = true;
  }

  voiceSettingsToggle?.addEventListener('click', () => {
    if (!voiceSettingsRow) return;
    const opening = voiceSettingsRow.hidden;
    voiceSettingsRow.hidden = !opening;
    voiceSettingsToggle.setAttribute('aria-expanded', opening ? 'true' : 'false');
  });

  voiceSelect?.addEventListener('change', () => {
    voice.setSelectedVoiceURI(voiceSelect.value);
  });

  voiceSpeedSelect?.addEventListener('change', () => {
    voice.setSpeed(voiceSpeedSelect.value);
  });

  voicePreviewBtn?.addEventListener('click', () => {
    drawerRig?.wake();
    voice.previewVoice();
  });

  function syncSpeakToggleUi() {
    if (!speakToggleBtn) return;
    speakToggleBtn.setAttribute('aria-pressed', speakReplies ? 'true' : 'false');
    if (speakLabelEl) {
      speakLabelEl.textContent = speakReplies ? 'Voice: On' : 'Voice: Off';
    }
  }

  function syncLangUi() {
    langButtons.forEach(btn => {
      btn.setAttribute('aria-pressed', btn.dataset.dewLang === activeLang ? 'true' : 'false');
    });
    if (input) {
      const placeholders = {
        'hi-IN': 'लिखें या माइक दबाएं — फीस, पलौरा, मुंहासे…',
        'doi-IN': 'डोगरी जां Roman च लिखो — रूपनगर, पलौरा, खुरक, फीस…',
        'ks-IN': 'کٲشُر یا Roman منز لیکھِو — پلورا، خارش، فیس، ملاقات…',
        'en-IN': 'Type or tap mic — Rupnagar, Paloura, fees, acne…',
      };
      input.placeholder = placeholders[activeLang] || placeholders['en-IN'];
      input.dir = activeLang === 'ks-IN' ? 'auto' : 'ltr';
    }
    voice.setLang(activeLang);
    if (langVoiceNoteEl && typeof voice.getLanguageSupport === 'function') {
      const sup = voice.getLanguageSupport(activeLang);
      if (sup.textFallbackNote) {
        langVoiceNoteEl.textContent = sup.textFallbackNote;
        langVoiceNoteEl.hidden = false;
      } else {
        langVoiceNoteEl.textContent = '';
        langVoiceNoteEl.hidden = true;
      }
    }
  }

  // 3. Safe Allowlisted Website Action Executor
  const actionExecutor = createDewActionExecutor({
    root,
    voice,
    onClose: () => closeSheet(),
    onTextScaleChange: scale => {
      if (textResetBtn) textResetBtn.hidden = scale === 1;
    },
    onSwitchLanguage: nextLang => {
      if (['en-IN', 'hi-IN', 'doi-IN', 'ks-IN'].includes(nextLang)) {
        activeLang = nextLang;
        syncLangUi();
      }
    },
  });

  const pauseBtn = root.querySelector('[data-st-pause]');
  if (pauseBtn) {
    pauseBtn.addEventListener('click', () => {
      setTimeout(() => {
        if (!moving()) {
          drawerRig?.pulseMouth(false, 0);
          drawerRig?.setState('idle');
          fabRig?.setState('idle');
        }
        syncMotionToggleButtons();
      }, 20);
    });
  }

  // 4. Thread Rendering
  function renderCardsHtml(cards) {
    if (!cards || !cards.length) return '';
    return `<ul class="v29-dew-cards">${cards
      .map(
        it =>
          `<li><a class="v29-dew-card-link" href="${esc(it.url)}"${it.external ? ' target="_blank" rel="noopener"' : ''}${
            it.inPage ? ' data-dew-inpage' : ''
          }><span class="v29-dew-card-body">${
            it.badge ? `<span class="v29-dew-badge">${esc(it.badge)}</span>` : ''
          }<strong>${esc(it.title)}</strong>${it.meta ? `<small>${esc(it.meta)}</small>` : ''}</span><span class="v29-dew-arrow" aria-hidden="true">&rarr;</span></a></li>`
      )
      .join('')}</ul>`;
  }

  function renderPolicyHtml(policy, reception) {
    if (!policy) return '';
    return `
      <div class="v29-dew-info-card">
        <h3>Consultation fee &amp; follow-up policy</h3>
        <ul class="v29-dew-facts">
          <li><strong>Fee:</strong> ${esc(policy.fee)}</li>
          <li><strong>Follow-up:</strong> ${esc(policy.followUp)}</li>
          <li><strong>Confirmation:</strong> ${esc(policy.confirmation)}</li>
          <li><strong>What to bring:</strong> ${esc(policy.preparation)}</li>
        </ul>
        ${
          reception
            ? `<div class="v29-dew-actions">
                <a class="v21-dew-pill" href="${esc(reception.bookingUrl)}">Prepare appointment request</a>
                <a class="v21-dew-pill v21-dew-pill--ghost" href="${esc(reception.telHref)}">Call ${esc(reception.primaryMobile)}</a>
               </div>`
            : ''
        }
      </div>`;
  }

  function renderClinicsHtml(clinics, reception, recommendedBranch = '', routeMeta = null) {
    if (!clinics || !clinics.length) return '';
    return `
      <div class="v29-dew-clinics">
        ${clinics
          .map(c => {
            const isRec =
              recommendedBranch &&
              ((recommendedBranch === 'paloura' && /paloura/i.test(c.slug || c.name)) ||
                (recommendedBranch === 'karan-nagar' && /karan/i.test(c.slug || c.name)));
            const branchLabel = /paloura/i.test(c.slug || c.name) ? 'Paloura Chowk' : 'Karan Nagar';
            const modeWord = c.routeMode === 'walking' ? 'walk' : c.routeMode === 'cycling' ? 'cycle' : 'drive';
            const distBadge =
              c.distanceKm != null && c.durationMin != null
                ? `<span class="v29-dew-badge" style="margin-left:6px;background:#e6f0ec;color:#17473a;">${esc(String(c.distanceKm))} km · ~${esc(String(c.durationMin))} min ${modeWord}</span>`
                : '';
            return `
          <article class="v29-dew-clinic${isRec ? ' is-recommended' : ''}"${isRec ? ' style="border-color:#17473a;background:#f4f8f5;"' : ''}>
            ${isRec || distBadge ? `<div style="margin-bottom:4px;display:flex;flex-wrap:wrap;gap:4px;align-items:center;">${isRec ? '<span class="v29-dew-badge">Recommended for your route</span>' : ''}${distBadge}</div>` : ''}
            <h4><a href="${esc(c.url)}">${esc(c.name)}</a></h4>
            <p class="v29-dew-addr">${esc(c.address)}</p>
            <p class="v29-dew-hours"><span><strong>Clinic open:</strong> ${esc(c.clinicHours)}</span><br><span><strong>Dr. Cheena Langer:</strong> ${esc(c.doctorHours)}</span></p>
            <div class="v29-dew-actions">
              ${c.mapsUrl ? `<a class="v21-dew-pill" href="${esc(c.mapsUrl)}" target="_blank" rel="noopener">Open in Google Maps</a>` : ''}
              <button type="button" class="v21-dew-pill v21-dew-pill--ghost" data-dew-query="Prepare an appointment request at ${esc(branchLabel)}">Book here</button>
              <a class="v21-dew-pill v21-dew-pill--ghost" href="${esc(c.url)}">Branch page</a>
            </div>
          </article>`;
          })
          .join('')}
        <div class="v29-dew-actions" style="margin-top:6px;">
          <button type="button" class="v21-dew-pill v21-dew-pill--ghost" data-dew-share-location>Use my current location</button>
        </div>
        ${
          routeMeta?.attribution
            ? `<p style="margin:4px 0 0;font-size:11px;color:#5a6360;">${esc(routeMeta.attribution)}</p>`
            : ''
        }
        ${
          reception
            ? `<p class="v29-dew-note">Reception: <a href="${esc(reception.telHref)}">Call ${esc(reception.primaryMobile)}</a> / ${esc(
                reception.secondaryMobile
              )} · <a href="${esc(reception.whatsappUrl)}" target="_blank" rel="noopener">WhatsApp reception</a></p>`
            : ''
        }
      </div>`;
  }

  function renderDoctorHtml(doctor) {
    if (!doctor) return '';
    const pubs = (doctor.publications || []).map(w => ({
      badge: w.date || 'Work',
      title: w.title,
      meta: w.label || w.publisher || '',
      url: w.url,
      external: /^https?:/i.test(w.url || ''),
    }));
    return `
      <div class="v29-dew-info-card">
        <h3>${esc(doctor.name)}</h3>
        <p class="v29-dew-lead"><strong>${esc(doctor.qualifications)}</strong> — ${esc(doctor.specialty)}</p>
        ${doctor.shortBio ? `<p class="v29-dew-copy">${esc(doctor.shortBio)}</p>` : ''}
        <div class="v29-dew-actions">
          <a class="v21-dew-pill" href="${esc(doctor.url)}">Full profile</a>
          <a class="v21-dew-pill v21-dew-pill--ghost" href="/book-appointment/">Request consultation</a>
        </div>
      </div>
      ${pubs.length ? renderCardsHtml(pubs) : ''}`;
  }

  function renderDirectContactHtml(reception) {
    if (!reception) return '';
    const secondaryDigits = String(reception.secondaryMobile || '97966 76541').replace(/\D/g, '').slice(-10);
    return `
      <div class="v29-dew-info-card" data-dew-direct-contact>
        <h3>Contact Aastha reception directly</h3>
        <p class="v29-dew-copy" style="margin:0 0 8px;font-size:13px;">Clinic hours: 10:00 AM–8:00 PM · Reception confirms same-day doctor availability and appointments.</p>
        <div class="v29-dew-actions">
          <a class="v21-dew-pill" href="${esc(reception.telHref)}">Call ${esc(reception.primaryMobile)}</a>
          <a class="v21-dew-pill v21-dew-pill--ghost" href="tel:+91${esc(secondaryDigits)}">Call ${esc(reception.secondaryMobile)}</a>
          <a class="v21-dew-pill v21-dew-pill--ghost" href="${esc(reception.whatsappUrl)}" target="_blank" rel="noopener">WhatsApp reception</a>
        </div>
      </div>`;
  }

  function renderCurrentLocationPromptHtml(locReq, reception) {
    if (!locReq) return '';
    const prefBranch = String(locReq.preferredBranch || '');
    return `
      <div class="v29-dew-info-card" data-dew-current-location-card>
        <h3>Directions from your current location</h3>
        <p class="v29-dew-copy" style="margin:0 0 8px;font-size:13px;">
          ${prefBranch ? `Target branch: <strong>${esc(prefBranch)}</strong> (plus comparison with the other Jammu clinic). ` : ''}Coordinates are requested only when you tap the button below and are never stored.
        </p>
        <div class="v29-dew-actions">
          <button type="button" class="v21-dew-pill" data-dew-share-location data-dew-pref-branch="${esc(prefBranch)}">Use my current location</button>
          <button type="button" class="v21-dew-pill v21-dew-pill--ghost" data-dew-query="Compare both Jammu clinics">Compare Jammu clinics</button>
        </div>
        ${
          reception
            ? `<p class="v29-dew-note" style="margin-top:8px;">Prefer to call? <a href="${esc(reception.telHref)}">Call ${esc(reception.primaryMobile)}</a></p>`
            : ''
        }
      </div>`;
  }

  function renderGuardrailHtml(guardrail) {
    if (!guardrail) return '';
    return `
      <div class="v29-dew-guardrail-card" role="note">
        <h3>${esc(guardrail.title)}</h3>
        <p>${esc(guardrail.body)}</p>
        <div class="v29-dew-actions">
          ${(guardrail.actions || [])
            .map(
              a =>
                `<a class="v21-dew-pill${a.primary ? '' : ' v21-dew-pill--ghost'}" href="${esc(a.url)}">${esc(a.label)}</a>`
            )
            .join('')}
        </div>
      </div>`;
  }

  function renderAppointmentCardHtml(card, turnIdx, { isLatestBooking = true } = {}) {
    if (!card) return '';
    // Prevent stacked duplicate appointment cards in multi-turn conversations!
    if (!isLatestBooking) {
      return `
        <div class="v31-dew-booking-superseded" data-dew-booking-superseded="${turnIdx}" role="note" style="font-size:12px;color:#545c59;background:#f4efe6;border:1px solid #dfd6c7;border-radius:10px;padding:8px 12px;margin-top:8px;">
          Appointment request draft updated below ↓
        </div>`;
    }
    const d = card.draft || {};
    const sum = card.consultationSummary || d.consultationSummary || {};
    const sched = card.scheduleCheck || { status: 'ok', message: '' };
    const isEditing = Boolean(card.editing) || !card.readyForWhatsApp;
    const minDate = getNowIST().isoDate;
    const previewText = (card.previewLines || []).join('\n');
    const waHref = card.whatsappUrl || '';
    const isCaptureActive = document.body?.dataset?.receptionCaptureEnabled === 'true';

    const concernOptions = CANONICAL_CONCERNS.map(
      opt => `<option value="${esc(opt)}"${d.concern === opt ? ' selected' : ''}>${esc(opt)}</option>`
    ).join('');

    const branchSlots = Array.isArray(card.branchTimeOptions) && card.branchTimeOptions.length
      ? card.branchTimeOptions
      : getBranchTimeOptions(d.clinic, engine.getCachedIndex()?.clinics || null);
    const timeList = d.time && !branchSlots.includes(d.time) ? [...branchSlots, d.time] : branchSlots;
    const timeOptions = timeList
      .map(t => `<option value="${esc(t)}"${(d.time || 'Any available time') === t ? ' selected' : ''}>${esc(t)}</option>`)
      .join('');

    const statusBadgeText = card.deliveryReferenceCode
      ? `${card.deliveryStatusLabel || 'Received by clinic'} · Ref ${card.deliveryReferenceCode}`
      : card.deliveryStatusLabel || 'Prepared draft · On your device only';

    const relationOptions = PATIENT_RELATIONS.map(
      r => `<option value="${esc(r.id)}"${(d.patientRelation || 'myself') === r.id ? ' selected' : ''}>${esc(r.label)}</option>`
    ).join('');
    const additionalConcerns = Array.isArray(d.additionalConcerns) ? d.additionalConcerns : [];
    const savedNote = card.savedDraftsCount > 0 ? ` · ${card.savedDraftsCount} separate request kept` : '';

    const openSummaryDetails = Boolean(card.showSummaryEditor || card.hasSummaryContent);

    return `
      <div class="v31-dew-booking-card" data-dew-booking-card="${turnIdx}" data-dew-delivery-status="${esc(card.deliveryStatus || 'prepared_draft')}" role="region" aria-label="Appointment request and consultation summary">
        <div class="v31-dew-booking-head">
          <span class="v31-dew-booking-badge" data-dew-delivery-badge="${turnIdx}">${esc(statusBadgeText)}${esc(savedNote)}</span>
          <button type="button" class="v31-dew-booking-edit-btn" data-dew-booking-toggle-edit="${turnIdx}">
            ${isEditing ? 'Summary view' : 'Edit request'}
          </button>
        </div>

        ${
          sched.status !== 'ok' && sched.message
            ? `<p class="v31-dew-booking-warn" role="alert">${esc(sched.message)}</p>`
            : ''
        }

        ${
          isEditing
            ? `<div class="v31-dew-booking-grid">
                <label>
                  <span>Booking for</span>
                  <select data-dew-bk-field="patientRelation">${relationOptions}</select>
                </label>
                <label>
                  <span>Patient full name *</span>
                  <input type="text" data-dew-bk-field="name" value="${esc(d.name || '')}" autocomplete="name" placeholder="Intended patient's full name">
                </label>
                <label>
                  <span>10-digit mobile *</span>
                  <input type="tel" data-dew-bk-field="mobile" value="${esc(d.mobile || '')}" inputmode="numeric" maxlength="10" placeholder="10-digit mobile">
                </label>
                <label>
                  <span>Preferred Jammu branch *</span>
                  <select data-dew-bk-field="clinic">
                    <option value=""${!d.clinic ? ' selected' : ''}>Select a clinic</option>
                    <option value="Karan Nagar"${d.clinic === 'Karan Nagar' ? ' selected' : ''}>Karan Nagar (Dr. Langer 11 AM–3 PM)</option>
                    <option value="Paloura Chowk"${d.clinic === 'Paloura Chowk' ? ' selected' : ''}>Paloura Chowk (Dr. Langer 6 PM–8 PM)</option>
                    <option value="No preference"${d.clinic === 'No preference' ? ' selected' : ''}>No preference</option>
                  </select>
                </label>
                <label>
                  <span>Preferred date</span>
                  <input type="date" data-dew-bk-field="date" min="${esc(minDate)}" value="${esc(d.date || '')}">
                </label>
                <label>
                  <span>Preferred time</span>
                  <select data-dew-bk-field="time">${timeOptions}</select>
                </label>
                <label>
                  <span>Primary consultation reason</span>
                  <select data-dew-bk-field="concern">
                    <option value=""${!d.concern ? ' selected' : ''}>Select closest option</option>
                    ${concernOptions}
                  </select>
                </label>
              </div>`
            : `<dl class="v31-dew-booking-summary">
                <div><dt>Booking for</dt><dd>${esc(card.patientRelationLabel || 'Myself')}</dd></div>
                <div><dt>Patient name</dt><dd>${esc(d.name || 'Not added')}</dd></div>
                <div><dt>Mobile</dt><dd>${esc(d.mobile || 'Not added')}</dd></div>
                <div><dt>Branch</dt><dd>${esc(d.clinic || 'Not chosen')}</dd></div>
                <div><dt>Date</dt><dd>${esc(card.readableDate || d.date || 'Flexible')}</dd></div>
                <div><dt>Time</dt><dd>${esc(d.time || 'Any available time')}</dd></div>
                <div><dt>Concerns</dt><dd>${esc((d.concerns || []).join(' · ') || d.concern || 'Dermatologist assessment')}</dd></div>
              </dl>`
        }
        ${
          additionalConcerns.length
            ? `<div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:6px 0;font-size:12px;">
                <strong>Additional concerns:</strong>
                ${additionalConcerns
                  .map(
                    c =>
                      `<span style="display:inline-flex;align-items:center;gap:4px;padding:2px 8px;border-radius:999px;background:#eef4f1;border:1px solid #c5d9cf;color:#173b32;">${esc(c)} <button type="button" data-dew-remove-concern="${esc(c)}" aria-label="Remove ${esc(c)}" style="border:none;background:none;color:#6a253d;cursor:pointer;font-weight:700;padding:0 2px;">×</button></span>`
                  )
                  .join('')}
              </div>`
            : ''
        }
        <p style="margin:4px 0 8px;font-size:11px;color:#545c59;">
          Consultation request only (not a confirmed procedure session). Suitability and whether multiple treatments can be combined are decided by Dr. Cheena Langer in person.
        </p>

        <details class="v31-dew-summary-box" data-dew-summary-box="${turnIdx}"${openSummaryDetails ? ' open' : ''} style="margin:10px 0;padding:10px 12px;background:#faf7f1;border:1px solid #dfd6c7;border-radius:10px;">
          <summary style="font-weight:700;font-size:13px;cursor:pointer;color:#173b32;">
            Consultation summary (review, edit, remove or approve before sharing)
          </summary>
          <p style="margin:6px 0 8px;font-size:12px;color:#4a5350;">
            Nothing here is sent until you explicitly approve and submit. Edit or remove any field freely.
          </p>
          <div style="display:grid;gap:8px;">
            <label style="display:grid;gap:3px;font-size:12px;">
              <span style="display:flex;justify-content:space-between;align-items:center;">
                <strong>Primary reason for consultation</strong>
                ${sum.primaryReason ? `<button type="button" data-dew-sum-clear="primaryReason" style="font-size:11px;background:none;border:none;color:#6a253d;cursor:pointer;text-decoration:underline;">Remove</button>` : ''}
              </span>
              <input type="text" data-dew-sum-field="primaryReason" value="${esc(sum.primaryReason || '')}" placeholder="e.g. Recurring acne or skin rash">
            </label>
            <label style="display:grid;gap:3px;font-size:12px;">
              <span style="display:flex;justify-content:space-between;align-items:center;">
                <strong>Symptoms &amp; duration (optional)</strong>
                ${sum.symptomsAndDuration ? `<button type="button" data-dew-sum-clear="symptomsAndDuration" style="font-size:11px;background:none;border:none;color:#6a253d;cursor:pointer;text-decoration:underline;">Remove</button>` : ''}
              </span>
              <textarea rows="2" data-dew-sum-field="symptomsAndDuration" placeholder="Only what you choose to share">${esc(sum.symptomsAndDuration || '')}</textarea>
            </label>
            <label style="display:grid;gap:3px;font-size:12px;">
              <span style="display:flex;justify-content:space-between;align-items:center;">
                <strong>Previously tried products or treatments (optional)</strong>
                ${sum.priorTreatments ? `<button type="button" data-dew-sum-clear="priorTreatments" style="font-size:11px;background:none;border:none;color:#6a253d;cursor:pointer;text-decoration:underline;">Remove</button>` : ''}
              </span>
              <input type="text" data-dew-sum-field="priorTreatments" value="${esc(sum.priorTreatments || '')}" placeholder="e.g. OTC cleanser or prior prescription">
            </label>
            <label style="display:grid;gap:3px;font-size:12px;">
              <span style="display:flex;justify-content:space-between;align-items:center;">
                <strong>Optional questions for Dr. Cheena Langer</strong>
                ${sum.questionsForDoctor ? `<button type="button" data-dew-sum-clear="questionsForDoctor" style="font-size:11px;background:none;border:none;color:#6a253d;cursor:pointer;text-decoration:underline;">Remove</button>` : ''}
              </span>
              <input type="text" data-dew-sum-field="questionsForDoctor" value="${esc(sum.questionsForDoctor || '')}" placeholder="Any question you'd like to discuss in person">
            </label>
            <label style="display:flex;gap:8px;align-items:flex-start;font-size:12px;margin-top:2px;">
              <input type="checkbox" data-dew-sum-field="includeSummaryInWhatsApp"${sum.includeSummaryInWhatsApp ? ' checked' : ''}>
              <span>I reviewed this non-sensitive summary and approve attaching it to my appointment request / WhatsApp message.</span>
            </label>

            ${
              sum.sensitiveNote
                ? `<div class="v31-dew-sensitive-panel" data-dew-sensitive-panel style="padding:10px;background:#fdf3f6;border:1px solid #dfb6c4;border-radius:8px;display:grid;gap:6px;">
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
                      <strong style="font-size:12px;color:#6a253d;">Private sensitive medical note (RAM-only)</strong>
                      <button type="button" data-dew-sum-clear="sensitiveNote" style="font-size:11px;background:none;border:none;color:#6a253d;cursor:pointer;text-decoration:underline;">Remove note</button>
                    </div>
                    <p style="margin:0;font-size:11px;color:#461928;">
                      Excluded from WhatsApp, hidden from reception staff, never sent to external AI, and never stored in browser storage.
                    </p>
                    <textarea rows="2" data-dew-sum-field="sensitiveNote">${esc(sum.sensitiveNote)}</textarea>
                    <label style="display:flex;gap:8px;align-items:flex-start;font-size:11.5px;color:#461928;">
                      <input type="checkbox" data-dew-sum-field="sensitiveClinicalConsent"${sum.sensitiveClinicalConsent ? ' checked' : ''}>
                      <span><strong>Separate informed consent:</strong> ${
                        isCaptureActive
                          ? 'Attach this private note strictly to the restricted doctor-only clinical desk (hidden from reception; excluded from WhatsApp).'
                          : 'Direct digital doctor handoff is currently OFF — please share this detail privately in person with Dr. Cheena Langer (it will NOT be forwarded digitally).'
                      }</span>
                    </label>
                  </div>`
                : ''
            }
            <div style="display:flex;justify-content:flex-end;">
              <button type="button" data-dew-sum-clear-all="${turnIdx}" style="font-size:11.5px;background:none;border:none;color:#545c59;cursor:pointer;text-decoration:underline;">Clear entire summary</button>
            </div>
          </div>
        </details>

        <label class="v31-dew-booking-consent">
          <input type="checkbox" data-dew-bk-field="consent"${d.consent ? ' checked' : ''}>
          <span>I agree that Aastha Skin Centre reception may contact me about this appointment request.</span>
        </label>

        <details class="v31-dew-booking-preview">
          <summary>Preview prepared WhatsApp message</summary>
          <pre>${esc(previewText)}</pre>
        </details>

        <p class="v31-dew-booking-disclaimer">
          This prepares a WhatsApp <strong>request</strong> — it is not a confirmed booking. Your details stay on your device and are never sent to external AI.
        </p>

        <p class="v31-dew-booking-status" data-dew-booking-status="${turnIdx}" role="status" aria-live="polite" hidden></p>

        <div class="v29-dew-actions v31-dew-booking-actions">
          <button type="button" class="v21-dew-pill" data-dew-booking-whatsapp="${turnIdx}">
            Continue to WhatsApp
          </button>
          <button type="button" class="v21-dew-pill v21-dew-pill--ghost" data-dew-booking-copy="${turnIdx}">
            Copy message
          </button>
          <a class="v21-dew-pill v21-dew-pill--ghost" href="${esc(card.prefilledFormUrl || '/book-appointment/')}" data-dew-open-full-form="${turnIdx}">
            Fill &amp; open full form
          </a>
          <button type="button" class="v21-dew-pill v21-dew-pill--ghost" data-dew-booking-cancel="${turnIdx}">
            Cancel request
          </button>
        </div>
        ${
          waHref && card.highlightWhatsApp
            ? `<p class="v31-dew-booking-direct"><a href="${esc(waHref)}" target="_blank" rel="noopener noreferrer" data-dew-direct-wa>Open official Aastha WhatsApp chat directly &rarr;</a></p>`
            : ''
        }
      </div>`;
  }

  function renderPrepChecklistHtml(items) {
    if (!Array.isArray(items) || !items.length) return '';
    return `
      <div class="v29-dew-info-card v32-dew-checklist" data-dew-prep-checklist role="region" aria-label="Consultation preparation checklist">
        <h3>Before your consultation</h3>
        <ul class="v32-dew-checklist-items">
          ${items
            .map(
              (item, i) =>
                `<li><label><input type="checkbox" data-dew-check-item="${i}"><span>${esc(item)}</span></label></li>`
            )
            .join('')}
        </ul>
        <p class="v32-dew-checklist-status" data-dew-check-status role="status" aria-live="polite">0 of ${items.length} steps checked (stays private on your device).</p>
      </div>`;
  }

  function renderAccessibilityControlHtml() {
    const isPaused = root.classList.contains('is-paused');
    return `
      <div class="v29-dew-info-card">
        <h3>Website comfort controls</h3>
        <p class="v29-dew-copy">Toggle animations or adjust reading text size right here.</p>
        <div class="v29-dew-actions">
          <button type="button" class="v21-dew-pill" data-dew-toggle-motion aria-pressed="${isPaused ? 'true' : 'false'}">
            ${isPaused ? 'Resume site motion' : 'Pause site motion'}
          </button>
          <button type="button" class="v21-dew-pill v21-dew-pill--ghost" data-dew-text-bigger>Bigger text (A+)</button>
          <a class="v21-dew-pill v21-dew-pill--ghost" href="#main-content" data-dew-inpage>Skip to main content</a>
        </div>
      </div>`;
  }

  function syncMotionToggleButtons() {
    const isPaused = root.classList.contains('is-paused');
    threadWrap?.querySelectorAll('[data-dew-toggle-motion]').forEach(btn => {
      btn.setAttribute('aria-pressed', isPaused ? 'true' : 'false');
      btn.textContent = isPaused ? 'Resume site motion' : 'Pause site motion';
    });
  }

  function syncNavControls() {
    const hasConversation = turns.length > 1;
    if (backBtn) backBtn.hidden = !hasConversation;
    if (resetBtn) resetBtn.hidden = !hasConversation;
  }

  function renderThread({ scrollToLatest = true } = {}) {
    if (!threadWrap) return;
    let lastBookingTurnIdx = -1;
    for (let i = turns.length - 1; i >= 0; i--) {
      if (turns[i]?.type === 'dew' && turns[i]?.response?.appointmentCard) {
        lastBookingTurnIdx = i;
        break;
      }
    }
    threadWrap.innerHTML = turns
      .map((turn, idx) => {
        const isLast = idx === turns.length - 1;
        if (turn.type === 'user') {
          return `<div class="v29-msg v29-msg--user"><p>${esc(turn.text)}</p></div>`;
        }
        const r = turn.response || {};
        const followUpsHtml =
          isLast && r.followUps && r.followUps.length
            ? `<div class="v29-dew-followups" role="group" aria-label="Suggested next steps">
                ${r.followUps
                  .map(
                    f =>
                      `<button type="button" class="v29-dew-chip" ${
                        f.intent ? `data-dew-intent="${esc(f.intent)}"` : ''
                      } ${f.query ? `data-dew-query="${esc(f.query)}"` : ''}>${esc(f.label)}</button>`
                  )
                  .join('')}
              </div>`
            : '';

        const bubbleLang = r.lang || activeLang;
        const langVoiceOk = typeof voice.getLanguageSupport === 'function'
          ? voice.getLanguageSupport(bubbleLang).nativeTtsAvailable
          : voice.capabilities.ttsSupported;
        const speakReplayBtn = voice.capabilities.ttsSupported && langVoiceOk && r.text
          ? `<button type="button" class="v30-dew-listen-btn" data-dew-speak-turn="${idx}" aria-label="Listen to this answer">Listen</button>`
          : '';

        const isRtlText = /[\u0600-\u06FF]/.test(String(r.text || ''));
        const cleanReplyText = stripRawMarkdown(r.text);
        return `
          <div class="v29-msg v29-msg--dew${r.mood === 'reassure' ? ' v29-msg--reassure' : ''}">
            <div class="v29-dew-bubble" style="max-width:100%;overflow-x:hidden;">
              <div class="v30-dew-bubble-top" style="min-width:0;max-width:100%;">
                <p class="v29-dew-reply-text"${isRtlText ? ' dir="rtl" lang="ks"' : ''} style="min-width:0;max-width:100%;overflow-wrap:anywhere;word-break:break-word;unicode-bidi:isolate;">${esc(cleanReplyText)}</p>
                ${speakReplayBtn}
              </div>
              ${renderGuardrailHtml(r.guardrail)}
              ${renderDirectContactHtml(r.directContact)}
              ${renderCurrentLocationPromptHtml(r.requestCurrentLocation, r.reception)}
              ${renderAppointmentCardHtml(r.appointmentCard, idx, { isLatestBooking: idx === lastBookingTurnIdx })}
              ${renderPrepChecklistHtml(r.prepChecklist)}
              ${renderPolicyHtml(r.policy, r.reception)}
              ${renderClinicsHtml(r.clinics, r.reception, r.recommendedBranch || '', r.routeMeta || null)}
              ${renderDoctorHtml(r.doctor)}
              ${r.accessibilityToggle ? renderAccessibilityControlHtml() : ''}
              ${renderCardsHtml(r.cards)}
            </div>
            ${followUpsHtml}
          </div>`;
      })
      .join('');

    syncNavControls();

    const latestEl = threadWrap.lastElementChild;
    if (latestEl && moving()) {
      latestEl.animate(
        [
          { opacity: 0.01, transform: 'translate3d(0, 8px, 0)' },
          { opacity: 1, transform: 'translate3d(0, 0, 0)' },
        ],
        { duration: 220, easing: 'cubic-bezier(0.22, 1, 0.36, 1)', fill: 'backwards' }
      );
    }

    if (scrollToLatest && bodyEl && latestEl) {
      requestAnimationFrame(() => {
        latestEl.scrollIntoView({ block: 'start', behavior: moving() ? 'smooth' : 'auto' });
      });
    }
  }

  function initOpeningConversation({ clearBooking = false } = {}) {
    voice.stopAll();
    engine.reset({ clearBooking });
    const opening = buildOpeningMessage(context, activeLang);
    if (!clearBooking && engine.hasActiveBookingDraft()) {
      const fups = Array.isArray(opening.followUps) ? opening.followUps : [];
      if (!fups.some(f => /appointment/i.test(f.label))) {
        opening.followUps = [{ label: 'Resume appointment draft', query: 'Can you prepare that message for me?' }, ...fups].slice(0, 4);
      }
    }
    turns = [{ type: 'dew', response: opening }];
    renderThread({ scrollToLatest: false });
    if (bodyEl) bodyEl.scrollTop = 0;
    drawerRig?.setState(opening.mood || 'greeting', { autoReturnMs: 2200 });
    setMoodLabel(opening.mood || 'greeting');
  }

  async function submitConversation({ query = '', intent = '', label = '', fromVoice = false, confidence = 1 }) {
    const userDisplay = label || query.trim();
    if (!userDisplay && !intent) return;

    // Interrupt any currently playing speech and stop mic cleanly before processing
    voice.stopAll();
    if (quipBar) quipBar.hidden = true;
    if (tapHint) tapHint.hidden = true;
    if (voiceBar) voiceBar.hidden = true;

    drawerRig?.wake();
    drawerRig?.setState('thinking');
    setMoodLabel('thinking');

    if (userDisplay) {
      turns.push({ type: 'user', text: userDisplay });
      renderThread({ scrollToLatest: true });
    }

    clearTimeout(thinkingTimer);
    const minBeat = moving() ? 160 : 0;
    const [response] = await Promise.all([
      engine.ask({ query, intent, label: userDisplay, context, lang: activeLang, confidence, fromVoice }),
      minBeat ? new Promise(resolve => { thinkingTimer = setTimeout(resolve, minBeat); }) : Promise.resolve(),
    ]);

    turns.push({ type: 'dew', response });
    renderThread({ scrollToLatest: true });

    // Execute allowlisted website action safely (scroll, navigate, text size, pause motion, read section, stop, close)
    if (response.action) {
      actionExecutor.execute(response.action, {
        cmsIndex: engine.getCachedIndex(),
        moving: moving(),
        lang: response.lang || activeLang,
      });
    }

    const mood = response.mood || 'happy';
    drawerRig?.setState(mood, { autoReturnMs: mood === 'reassure' ? 0 : 2800 });
    setMoodLabel(mood);

    // Speak reply if voice replies are enabled (or automatically when user spoke via mic and didn't mute)
    const shouldSpeak =
      !response.silentReply &&
      voice.capabilities.ttsSupported &&
      (speakReplies || (fromVoice && !userManuallyMuted) || response.speakAgain);
    if (shouldSpeak) {
      if (fromVoice && !userManuallyMuted && !speakReplies) {
        speakReplies = true;
        syncSpeakToggleUi();
      }
      voice.speak(response.text, { overrideLang: response.lang || activeLang });
    }
  }

  // Mobile virtual keyboard height sync
  const syncVisualViewport = () => {
    const vv = window.visualViewport;
    if (vv && sheet && !sheet.hidden) {
      sheet.style.setProperty('--dew-vvh', `${Math.round(vv.height)}px`);
    } else if (sheet) {
      sheet.style.removeProperty('--dew-vvh');
    }
  };
  if (window.visualViewport) {
    window.visualViewport.addEventListener('resize', syncVisualViewport);
  }

  let suppressFocusMood = false;

  async function openSheet(trigger, presetIntent = '') {
    lastTrigger = trigger || document.activeElement;
    trackDewEvent('dew_assistant_opened', {
      page_family: pageFamily,
      trigger_source: trigger?.classList?.contains('v28-dock-dew')
        ? 'mobile_dock'
        : trigger?.closest?.('[data-dew-companion]')
          ? 'contextual_banner'
          : 'desktop_launcher',
    });
    openTriggers.forEach(btn => btn.setAttribute('aria-expanded', 'true'));
    backdrop.hidden = false;
    sheet.hidden = false;
    syncVisualViewport();
    requestAnimationFrame(() => {
      backdrop.classList.add('is-open');
      sheet.classList.add('is-open');
    });

    if (!turns.length) {
      initOpeningConversation();
    } else {
      drawerRig?.wake();
      drawerRig?.setState('greeting', { autoReturnMs: 1800 });
      setMoodLabel('greeting');
    }

    if (presetIntent) {
      const intentLabels = {
        concerns: 'Explore patient concerns',
        treatments: 'Show treatment guides',
        clinics: 'Find a Jammu clinic',
        policy: 'Check consultation fees & follow-up',
        booking: 'Help me prepare my visit',
        journal: 'Suggest something to read',
        doctor: 'Tell me about Dr. Cheena Langer',
        chapters: 'Show chapters on this page',
      };
      await submitConversation({ intent: presetIntent, label: intentLabels[presetIntent] || '' });
    }

    suppressFocusMood = true;
    input?.focus({ preventScroll: true });
    setTimeout(() => { suppressFocusMood = false; }, 120);
  }

  function closeSheet() {
    if (sheet.hidden) return;
    // Always stop mic & spoken playback immediately on close!
    voice.stopAll();
    backdrop.classList.remove('is-open');
    sheet.classList.remove('is-open');
    openTriggers.forEach(btn => btn.setAttribute('aria-expanded', 'false'));
    const finish = () => {
      backdrop.hidden = true;
      sheet.hidden = true;
      if (lastTrigger && lastTrigger.isConnected) lastTrigger.focus({ preventScroll: true });
    };
    if (moving()) setTimeout(finish, 240);
    else finish();
  }

  // Stop voice cleanly on page navigation / unload
  window.addEventListener('pagehide', () => voice.stopAll());

  openTriggers.forEach(btn => {
    btn.addEventListener('click', () => {
      const preset = btn.dataset.dewIntent || '';
      if (sheet.hidden || preset) openSheet(btn, preset);
      else closeSheet();
    });
  });

  closeBtn?.addEventListener('click', closeSheet);
  backdrop?.addEventListener('click', closeSheet);

  backBtn?.addEventListener('click', () => {
    voice.stopSpeaking({ silentState: true });
    if (turns.length <= 1) return;
    if (turns.length >= 3 && turns[turns.length - 1].type === 'dew' && turns[turns.length - 2].type === 'user') {
      turns = turns.slice(0, -2);
    } else {
      turns = turns.slice(0, -1);
    }
    renderThread({ scrollToLatest: true });
    drawerRig?.setState('acknowledge', { autoReturnMs: 1400 });
    setMoodLabel('acknowledge');
  });

  resetBtn?.addEventListener('click', () => {
    initOpeningConversation({ clearBooking: true });
    input?.focus({ preventScroll: true });
  });

  // Language switcher (English, Hindi, Dogri, Kashmiri)
  langButtons.forEach(btn => {
    btn.addEventListener('click', () => {
      const next = btn.dataset.dewLang;
      activeLang = ['en-IN', 'hi-IN', 'doi-IN', 'ks-IN'].includes(next) ? next : 'en-IN';
      syncLangUi();
      if (turns.length <= 1) initOpeningConversation();
    });
  });

  // Spoken replies toggle & Stop speaking
  speakToggleBtn?.addEventListener('click', () => {
    speakReplies = !speakReplies;
    userManuallyMuted = !speakReplies;
    if (!speakReplies) voice.stopSpeaking();
    syncSpeakToggleUi();
  });

  stopSpeechBtn?.addEventListener('click', () => {
    voice.stopSpeaking();
  });

  textResetBtn?.addEventListener('click', () => {
    actionExecutor.resetTextScale();
  });

  // Explicit microphone button (always requires explicit in-session app consent first!)
  let lastInputWasVoice = false;
  micBtn?.addEventListener('click', () => {
    if (voice.isListening()) {
      voice.stopListening({ abort: false });
      return;
    }
    if (!micSessionConsent && consentBox) {
      consentBox.hidden = false;
      drawerRig?.setState('curious', { autoReturnMs: 2200 });
      (consentOnlineWrap && !consentOnlineWrap.hidden ? consentOnlineCheck : consentAllowBtn)?.focus({ preventScroll: true });
      return;
    }
    lastInputWasVoice = true;
    pendingConfidence = 1;
    voice.startListening();
  });

  consentAllowBtn?.addEventListener('click', () => {
    if (consentOnlineWrap && !consentOnlineWrap.hidden && consentOnlineCheck && !consentOnlineCheck.checked) {
      consentOnlineCheck.focus();
      return;
    }
    micSessionConsent = true;
    if (consentBox) consentBox.hidden = true;
    lastInputWasVoice = true;
    pendingConfidence = 1;
    voice.startListening();
  });

  consentDeclineBtn?.addEventListener('click', () => {
    if (consentBox) consentBox.hidden = true;
    input?.focus({ preventScroll: true });
  });

  voiceStopBtn?.addEventListener('click', () => voice.stopListening({ abort: false }));
  voiceRetryBtn?.addEventListener('click', () => {
    lastInputWasVoice = true;
    pendingConfidence = 1;
    voice.startListening();
  });
  voiceDismissBtn?.addEventListener('click', () => {
    voice.stopListening({ abort: true, silentState: true });
    if (voiceBar) voiceBar.hidden = true;
  });
  voiceSendBtn?.addEventListener('click', () => {
    const val = input?.value.trim() || '';
    if (!val) return;
    input.value = '';
    submitConversation({ query: val, label: val, fromVoice: true, confidence: pendingConfidence });
    lastInputWasVoice = false;
    pendingConfidence = 1;
  });

  sheet.addEventListener('keydown', event => {
    if (event.key === 'Escape') {
      event.preventDefault();
      closeSheet();
    }
  });

  quickNav?.addEventListener('click', event => {
    const btn = event.target.closest('[data-dew-intent]');
    if (!btn) return;
    submitConversation({ intent: btn.dataset.dewIntent, label: btn.textContent.trim() });
  });

  threadWrap?.addEventListener('change', event => {
    const chk = event.target.closest('[data-dew-check-item]');
    if (chk) {
      const box = chk.closest('[data-dew-prep-checklist]');
      if (box) {
        const all = [...box.querySelectorAll('[data-dew-check-item]')];
        const done = all.filter(c => c.checked).length;
        const status = box.querySelector('[data-dew-check-status]');
        if (status) {
          status.textContent =
            done === all.length
              ? 'All preparation steps checked — ready whenever reception confirms your slot!'
              : `${done} of ${all.length} steps checked (stays private on your device).`;
        }
      }
      return;
    }

    const sumFieldEl = event.target.closest('[data-dew-sum-field]');
    if (sumFieldEl) {
      const cardWrap = sumFieldEl.closest('[data-dew-booking-card]');
      const turnIdx = Number(cardWrap?.dataset.dewBookingCard);
      const key = sumFieldEl.dataset.dewSumField;
      const val = sumFieldEl.type === 'checkbox' ? sumFieldEl.checked : sumFieldEl.value;
      const updatedSnap = engine.updateSummaryField({ [key]: val });
      if (turns[turnIdx]?.response?.appointmentCard) {
        turns[turnIdx].response.appointmentCard = {
          ...updatedSnap,
          editing: turns[turnIdx].response.appointmentCard.editing,
          showSummaryEditor: true,
        };
        const pre = cardWrap.querySelector('.v31-dew-booking-preview pre');
        if (pre) pre.textContent = (updatedSnap.previewLines || []).join('\n');
      }
      return;
    }

    const fieldEl = event.target.closest('[data-dew-bk-field]');
    if (!fieldEl) return;
    const cardWrap = fieldEl.closest('[data-dew-booking-card]');
    const turnIdx = Number(cardWrap?.dataset.dewBookingCard);
    const key = fieldEl.dataset.dewBkField;
    let val = fieldEl.type === 'checkbox' ? fieldEl.checked : fieldEl.value;
    if (key === 'mobile') {
      val = String(val || '').replace(/\D/g, '').slice(0, 10);
      fieldEl.value = val;
    }
    const updatedSnap = engine.updateBookingField({ [key]: val });
    if (turns[turnIdx]?.response?.appointmentCard) {
      turns[turnIdx].response.appointmentCard = {
        ...updatedSnap,
        editing: turns[turnIdx].response.appointmentCard.editing,
        showSummaryEditor: Boolean(cardWrap.querySelector('[data-dew-summary-box]')?.open),
      };
      // Dynamically re-filter preferred time options when branch changes!
      if (key === 'clinic') {
        const timeSel = cardWrap.querySelector('select[data-dew-bk-field="time"]');
        if (timeSel && Array.isArray(updatedSnap.branchTimeOptions)) {
          const curTime = updatedSnap.draft.time || 'Any available time';
          timeSel.innerHTML = updatedSnap.branchTimeOptions
            .map(t => `<option value="${esc(t)}"${curTime === t ? ' selected' : ''}>${esc(t)}</option>`)
            .join('');
        }
      }
      // Refresh preview text & schedule warning live without losing focus
      const pre = cardWrap.querySelector('.v31-dew-booking-preview pre');
      if (pre) pre.textContent = (updatedSnap.previewLines || []).join('\n');
      const existingWarn = cardWrap.querySelector('.v31-dew-booking-warn');
      if (updatedSnap.scheduleCheck?.status !== 'ok' && updatedSnap.scheduleCheck?.message) {
        if (existingWarn) existingWarn.textContent = updatedSnap.scheduleCheck.message;
        else {
          const p = document.createElement('p');
          p.className = 'v31-dew-booking-warn';
          p.setAttribute('role', 'alert');
          p.textContent = updatedSnap.scheduleCheck.message;
          cardWrap.querySelector('.v31-dew-booking-head')?.after(p);
        }
      } else if (existingWarn) {
        existingWarn.remove();
      }
    }
  });

  threadWrap?.addEventListener('input', event => {
    const sumInp = event.target.closest('[data-dew-sum-field]');
    if (sumInp && sumInp.type !== 'checkbox') {
      const cardWrap = sumInp.closest('[data-dew-booking-card]');
      const turnIdx = Number(cardWrap?.dataset.dewBookingCard);
      const updatedSnap = engine.updateSummaryField({ [sumInp.dataset.dewSumField]: sumInp.value });
      if (turns[turnIdx]?.response?.appointmentCard) {
        turns[turnIdx].response.appointmentCard = {
          ...updatedSnap,
          editing: turns[turnIdx].response.appointmentCard.editing,
          showSummaryEditor: true,
        };
        const pre = cardWrap.querySelector('.v31-dew-booking-preview pre');
        if (pre) pre.textContent = (updatedSnap.previewLines || []).join('\n');
      }
      return;
    }

    const fieldEl = event.target.closest('input[data-dew-bk-field]');
    if (!fieldEl || fieldEl.type === 'checkbox' || fieldEl.type === 'date') return;
    const cardWrap = fieldEl.closest('[data-dew-booking-card]');
    const turnIdx = Number(cardWrap?.dataset.dewBookingCard);
    const key = fieldEl.dataset.dewBkField;
    let val = fieldEl.value;
    if (key === 'mobile') {
      val = String(val || '').replace(/\D/g, '').slice(0, 10);
      fieldEl.value = val;
    }
    const updatedSnap = engine.updateBookingField({ [key]: val });
    if (turns[turnIdx]?.response?.appointmentCard) {
      turns[turnIdx].response.appointmentCard = {
        ...updatedSnap,
        editing: turns[turnIdx].response.appointmentCard.editing,
      };
      const pre = cardWrap.querySelector('.v31-dew-booking-preview pre');
      if (pre) pre.textContent = (updatedSnap.previewLines || []).join('\n');
    }
  });

  threadWrap?.addEventListener('click', event => {
    const clearSumFieldBtn = event.target.closest('[data-dew-sum-clear]');
    if (clearSumFieldBtn) {
      const cardWrap = clearSumFieldBtn.closest('[data-dew-booking-card]');
      const idx = Number(cardWrap?.dataset.dewBookingCard);
      const snap = engine.clearSummaryField(clearSumFieldBtn.dataset.dewSumClear);
      if (turns[idx]?.response?.appointmentCard) {
        turns[idx].response.appointmentCard = { ...snap, editing: true, showSummaryEditor: true };
        renderThread({ scrollToLatest: false });
      }
      return;
    }

    const clearAllSumBtn = event.target.closest('[data-dew-sum-clear-all]');
    if (clearAllSumBtn) {
      const idx = Number(clearAllSumBtn.dataset.dewSumClearAll);
      const snap = engine.clearEntireSummary();
      if (turns[idx]?.response?.appointmentCard) {
        turns[idx].response.appointmentCard = { ...snap, editing: true, showSummaryEditor: true };
        renderThread({ scrollToLatest: false });
      }
      return;
    }

    const toggleEditBtn = event.target.closest('[data-dew-booking-toggle-edit]');
    if (toggleEditBtn) {
      const idx = Number(toggleEditBtn.dataset.dewBookingToggleEdit);
      const card = turns[idx]?.response?.appointmentCard;
      if (card) {
        const snap = engine.getBookingSnapshot();
        turns[idx].response.appointmentCard = { ...snap, editing: !card.editing };
        renderThread({ scrollToLatest: false });
      }
      return;
    }

    const removeConcernBtn = event.target.closest('[data-dew-remove-concern]');
    if (removeConcernBtn) {
      const cardWrap = removeConcernBtn.closest('[data-dew-booking-card]');
      const idx = Number(cardWrap?.dataset.dewBookingCard);
      const snap = engine.removeConsultationConcern(removeConcernBtn.dataset.dewRemoveConcern);
      if (turns[idx]?.response?.appointmentCard) {
        turns[idx].response.appointmentCard = { ...snap, editing: true };
        renderThread({ scrollToLatest: false });
      }
      return;
    }

    const shareLocBtn = event.target.closest('[data-dew-share-location]');
    if (shareLocBtn) {
      const prefBranch = shareLocBtn.dataset.dewPrefBranch || '';
      if (!navigator.geolocation) {
        turns.push({
          type: 'dew',
          response: {
            mood: 'curious',
            lang: activeLang,
            text: 'Your browser does not support location sharing. Simply type your neighbourhood, village, or town (e.g. Narwal, Rupnagar, Bari Brahmana, Samba) and I will calculate live road distances!',
          },
        });
        renderThread({ scrollToLatest: true });
        return;
      }
      shareLocBtn.disabled = true;
      shareLocBtn.textContent = 'Locating…';
      navigator.geolocation.getCurrentPosition(
        async pos => {
          const lat = pos.coords.latitude;
          const lon = pos.coords.longitude;
          const resp = await engine.routeByCoordinates({
            lat,
            lon,
            preferredBranch: prefBranch,
            lang: activeLang,
          });
          turns.push({ type: 'user', text: 'Shared my current location (opt-in)' });
          turns.push({ type: 'dew', response: resp });
          renderThread({ scrollToLatest: true });
        },
        () => {
          shareLocBtn.disabled = false;
          shareLocBtn.textContent = 'Use my current location';
          turns.push({
            type: 'dew',
            response: {
              mood: 'curious',
              lang: activeLang,
              text: 'Location permission was declined — no worries! Just type your Jammu locality or landmark (e.g. Narwal, Rupnagar, Sidhra, Gandhi Nagar, Trikuta Nagar) and I will route from there.',
            },
          });
          renderThread({ scrollToLatest: true });
        },
        { enableHighAccuracy: false, timeout: 8000, maximumAge: 60000 }
      );
      return;
    }

    const fullFormLink = event.target.closest('[data-dew-open-full-form]');
    if (fullFormLink) {
      const snap = engine.getBookingSnapshot();
      const core = getSharedAppointmentCore();
      const existingForm = document.querySelector('[data-appointment-form]');
      if (existingForm && typeof core.fillPageForm === 'function') {
        event.preventDefault();
        core.fillPageForm(snap.draft, { scrollIntoView: true, showNotice: true });
        closeSheet();
        return;
      }
      // Stage strictly ephemeral same-tab transfer (deleted on read; ZERO PII in URL!)
      if (typeof core.stageFormTransfer === 'function') {
        core.stageFormTransfer(snap.draft);
      }
      const freshUrl = snap.prefilledFormUrl || '/book-appointment/';
      fullFormLink.setAttribute('href', freshUrl);
      return;
    }

    const cancelBkBtn = event.target.closest('[data-dew-booking-cancel]');
    if (cancelBkBtn) {
      submitConversation({ query: 'Cancel my appointment request', label: 'Cancel request' });
      return;
    }

    const copyBkBtn = event.target.closest('[data-dew-booking-copy]');
    if (copyBkBtn) {
      const idx = Number(copyBkBtn.dataset.dewBookingCopy);
      const cardWrap = copyBkBtn.closest('[data-dew-booking-card]');
      const statusEl = cardWrap?.querySelector(`[data-dew-booking-status="${idx}"]`);
      const snap = engine.getBookingSnapshot();
      const textToCopy = (snap.previewLines || []).join('\n');
      if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
        navigator.clipboard.writeText(textToCopy).catch(() => {});
      }
      if (statusEl) {
        statusEl.hidden = false;
        statusEl.textContent = 'Prepared appointment request message copied to clipboard (remember: reception confirms every appointment).';
      }
      return;
    }

    const waBtn = event.target.closest('[data-dew-booking-whatsapp]');
    if (waBtn) {
      const idx = Number(waBtn.dataset.dewBookingWhatsapp);
      const cardWrap = waBtn.closest('[data-dew-booking-card]');
      const statusEl = cardWrap?.querySelector(`[data-dew-booking-status="${idx}"]`);
      const snap = engine.getBookingSnapshot();
      const core = getSharedAppointmentCore();
      const check = core.validateDraft({ ...snap.draft, requireConsent: true });

      if (snap.scheduleCheck?.status !== 'ok') {
        if (statusEl) {
          statusEl.hidden = false;
          statusEl.textContent = snap.scheduleCheck.message;
        }
        return;
      }
      if (!check.valid) {
        const firstErr = Object.values(check.errors)[0] || 'Please complete the required fields and consent checkbox.';
        if (statusEl) {
          statusEl.hidden = false;
          statusEl.textContent = firstErr;
        }
        if (turns[idx]?.response?.appointmentCard && !turns[idx].response.appointmentCard.editing) {
          turns[idx].response.appointmentCard = { ...snap, editing: true };
          renderThread({ scrollToLatest: false });
        }
        return;
      }

      trackDewEvent('dew_whatsapp_handoff_initiated', {
        clinic_branch: check.normalised.clinic,
        has_preferred_date: Boolean(check.normalised.date),
        has_preferred_time: Boolean(check.normalised.time && check.normalised.time !== 'Any available time'),
        handoff_status: 'prepared_not_confirmed',
      });

      const res = core.openWhatsAppRequest(
        { ...check.normalised, consultationSummary: snap.consultationSummary },
        'derma_dew_concierge'
      );
      if (res.debounced) return;
      const submittedSnap = engine.markDeliveryStatus('submitted_request');
      const badgeEl = cardWrap?.querySelector(`[data-dew-delivery-badge="${idx}"]`);
      if (badgeEl) badgeEl.textContent = submittedSnap.deliveryStatusLabel;
      if (cardWrap) cardWrap.dataset.dewDeliveryStatus = 'submitted_request';

      if (statusEl) {
        statusEl.hidden = false;
        statusEl.innerHTML = res.opened
          ? `<strong>Submitted via WhatsApp (not yet confirmed):</strong> WhatsApp opened with your prepared appointment request. <strong>Please review and tap Send in WhatsApp</strong> — reception will confirm availability. <a href="${esc(res.url)}" target="_blank" rel="noopener noreferrer">Open WhatsApp link again</a>`
          : `Your browser blocked the new tab — tap here to continue: <a href="${esc(res.url)}" target="_blank" rel="noopener noreferrer"><strong>Open official WhatsApp chat with prepared message</strong></a>. Sending the message requests an appointment; reception confirms it.`;
      }
      if (res.receptionPromise && typeof res.receptionPromise.then === 'function') {
        res.receptionPromise.then(serverData => {
          if (!serverData || !serverData.referenceCode) return;
          const recSnap = engine.markDeliveryStatus('received_request', {
            referenceCode: serverData.referenceCode,
            doctorHandoff: serverData.doctorHandoffStatus || 'none',
          });
          if (badgeEl) badgeEl.textContent = `${recSnap.deliveryStatusLabel} · Ref ${serverData.referenceCode}`;
          if (cardWrap) cardWrap.dataset.dewDeliveryStatus = 'received_request';
          if (statusEl) {
            const handoffLine = serverData.doctorHandoffReceived
              ? ' Restricted patient-approved consultation summary received (awaiting physician review — not yet doctor-reviewed).'
              : '';
            statusEl.innerHTML = `<strong>Received by clinic (Ref ${esc(serverData.referenceCode)}):</strong> Request recorded as pending reception confirmation.${handoffLine} <a href="${esc(res.url)}" target="_blank" rel="noopener noreferrer">Open WhatsApp chat</a>`;
          }
        });
      }
      drawerRig?.setState('celebrate', { autoReturnMs: 2600 });
      setMoodLabel('celebrate');
      return;
    }

    // Track privacy-safe guide & clinic contact clicks inside chat
    const cardLink = event.target.closest('a.v29-dew-card-link');
    if (cardLink) {
      const href = cardLink.getAttribute('href') || '';
      if (href.startsWith('/treatments/') || href.startsWith('/conditions/') || href.startsWith('/blog/')) {
        trackDewEvent('dew_guide_opened', {
          page_family: pageFamily,
          guide_category: href.startsWith('/treatments/') ? 'treatment' : href.startsWith('/blog/') ? 'journal' : 'concern',
        });
      }
    }

    const contactLink = event.target.closest('a[href^="tel:"], a[href*="wa.me"], a[href*="maps"]');
    if (contactLink) {
      const href = contactLink.getAttribute('href') || '';
      trackDewEvent('dew_clinic_contact_clicked', {
        contact_method: href.startsWith('tel:') ? 'phone' : href.includes('wa.me') ? 'whatsapp' : 'directions',
        clinic_branch: /paloura/i.test(contactLink.closest('.v29-dew-clinic')?.textContent || '') ? 'paloura' : 'karan_nagar',
      });
    }

    const listenBtn = event.target.closest('[data-dew-speak-turn]');
    if (listenBtn) {
      const idx = Number(listenBtn.dataset.dewSpeakTurn);
      const t = turns[idx];
      if (t?.response?.text) {
        voice.speak(t.response.text, { overrideLang: t.response.lang || activeLang });
      }
      return;
    }

    const biggerBtn = event.target.closest('[data-dew-text-bigger]');
    if (biggerBtn) {
      actionExecutor.execute({ type: 'textSize', mode: 'bigger' }, { moving: moving() });
      return;
    }

    const chip = event.target.closest('.v29-dew-chip');
    if (chip) {
      submitConversation({
        intent: chip.dataset.dewIntent || '',
        query: chip.dataset.dewQuery || '',
        label: chip.textContent.trim(),
      });
      return;
    }

    const motionBtn = event.target.closest('[data-dew-toggle-motion]');
    if (motionBtn) {
      const sitePauseBtn = root.querySelector('[data-st-pause]');
      if (sitePauseBtn) sitePauseBtn.click();
      else root.classList.toggle('is-paused');
      setTimeout(syncMotionToggleButtons, 30);
      return;
    }

    const inPage = event.target.closest('a[data-dew-inpage]');
    if (inPage) {
      const targetId = (inPage.getAttribute('href') || '').replace(/^#/, '');
      const targetEl = targetId ? document.getElementById(targetId) : null;
      closeSheet();
      if (targetEl) {
        event.preventDefault();
        setTimeout(() => {
          targetEl.scrollIntoView({ behavior: moving() ? 'smooth' : 'auto', block: 'start' });
        }, 250);
      }
    }
  });

  input?.addEventListener('focus', () => {
    drawerRig?.wake();
    if (!suppressFocusMood && !voice.isListening() && !voice.isSpeaking()) {
      drawerRig?.setState('listening');
      setMoodLabel('listening');
    }
  });

  input?.addEventListener('input', () => {
    drawerRig?.wake();
    // Typing interrupts spoken playback so user is always in control
    if (voice.isSpeaking()) voice.stopSpeaking({ silentState: true });
    if (voiceSendBtn && voiceBar && !voiceBar.hidden) {
      voiceSendBtn.hidden = !input.value.trim();
    }
    if (!voice.isListening()) {
      if (input.value.trim()) {
        drawerRig?.setState('listening');
        setMoodLabel('listening');
      } else {
        drawerRig?.setState('idle');
        setMoodLabel('idle');
      }
    }
  });

  form?.addEventListener('submit', event => {
    event.preventDefault();
    const val = input.value.trim();
    if (!val) return;
    input.value = '';
    const wasVoice = lastInputWasVoice;
    const conf = pendingConfidence;
    lastInputWasVoice = false;
    pendingConfidence = 1;
    submitConversation({ query: val, label: val, fromVoice: wasVoice, confidence: conf });
  });

  syncLangUi();
  syncSpeakToggleUi();

  host._dewApi = {
    open: (intent = '') => openSheet(fabEl || openTriggers[0], intent),
    close: closeSheet,
    setState: s => drawerRig?.setState(s),
    getState: () => drawerRig?.getState() || 'idle',
    tap: () => drawerRig?.triggerPlayfulTap(),
    providerName: engine.providerName,
    getVoiceState: () => voice.getState(),
    getVoiceCapabilities: () => voice.capabilities,
    diagnoseVoiceError: code => voice.diagnoseError(code),
    getLastVoiceDiagnostic: () => voice.getLastDiagnostic(),
    getSelectedVoiceName: () => voice.getSelectedVoice()?.name || '',
    getSpeechTuning: () => voice.getSpeechTuning(),
    hasMicConsent: () => micSessionConsent,
    getLastEngineMeta: () => engine.getLastMeta(),
    getBookingSnapshot: () => engine.getBookingSnapshot(),
    getOrchestratorState: () => engine.getOrchestratorState(),
    resetChat: () => initOpeningConversation({ clearBooking: true }),
    getAnalyticsLog: () => (Array.isArray(window.__aasthaDewAnalyticsLog) ? [...window.__aasthaDewAnalyticsLog] : []),
    setLang: l => {
      activeLang = ['en-IN', 'hi-IN', 'doi-IN', 'ks-IN'].includes(l) ? l : 'en-IN';
      syncLangUi();
    },
    setSpeakReplies: val => {
      speakReplies = !!val;
      userManuallyMuted = !speakReplies;
      syncSpeakToggleUi();
    },
    getTextScale: () => actionExecutor.getTextScale(),
    isMotionPaused: () => root.classList.contains('is-paused'),
  };
}
