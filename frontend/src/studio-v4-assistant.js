/**
 * Sitewide Conversational Derma Dew Companion (Phase 6.2)
 *
 * - Expressive Frosted Celadon Glass character rig (10 lightweight states + playful tap reactions).
 * - Modular CMS-backed conversational engine (future-LLM-ready provider contract, zero paid APIs).
 * - Persistent desktop floating companion + dedicated mobile dock slot + dismissible page companions.
 * - Strict clinical, privacy, reduced-motion, Pause-motion, and WCAG 2.1 AA accessibility safeguards.
 */

import { mountDewRig } from './studio-v4-dew-rig.js';
import { createDewEngine, buildOpeningMessage } from './studio-v4-dew-engine.js';

function esc(value) {
  return String(value || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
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
  happy: 'Found something helpful',
  celebrate: 'Yay — right here!',
  acknowledge: 'Got it',
  reassure: 'Calm guidance',
  sleepy: 'Resting quietly…',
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

  const engine = createDewEngine({
    fetchIndex: () =>
      fetch(indexUrl, { credentials: 'same-origin' }).then(r => {
        if (!r.ok) throw new Error('Index unavailable');
        return r.json();
      }),
  });

  // 1. Mount expressive Frosted Celadon Glass rigs across page placements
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

  // Keyboard support for playful character portrait tap
  if (stagePortrait && drawerRig) {
    stagePortrait.addEventListener('keydown', event => {
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        drawerRig.triggerPlayfulTap();
      }
    });
  }

  // Mount live character on desktop floating launcher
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

  // Mount live character on contextual page companions & wire dismiss
  const companionRigs = [];
  root.querySelectorAll('[data-dew-companion]').forEach(banner => {
    const rigWrap = banner.querySelector('[data-dew-companion-rig]');
    const rig = rigWrap
      ? mountDewRig(rigWrap, {
          canMove: moving,
          enableSleepy: false,
          onPlayfulTap: () => {
            // Tapping the inline companion smiles/waves warmly
          },
        })
      : null;
    if (rig) {
      companionRigs.push(rig);
      banner.addEventListener('mouseenter', () => rig.setState('greeting', { autoReturnMs: 1700 }));
    }
    const dismissBtn = banner.querySelector('[data-dew-dismiss]');
    if (dismissBtn) {
      dismissBtn.addEventListener('click', () => {
        banner.hidden = true;
      });
    }
  });

  // Mount live character on booking companion(s) and react gently to appointment form activity
  const bookingRigs = [];
  root.querySelectorAll('[data-dew-booking-rig]').forEach(el => {
    const rig = mountDewRig(el, { canMove: moving, enableSleepy: false });
    if (rig) bookingRigs.push(rig);
  });
  const bookingForm = root.querySelector('[data-appointment-form]');
  if (bookingForm && bookingRigs.length) {
    bookingForm.addEventListener('focusin', () => {
      bookingRigs.forEach(r => r.setState('listening', { autoReturnMs: 2600 }));
    });
    bookingForm.addEventListener('change', event => {
      const target = event.target;
      if (target && (target.name === 'preferred_clinic' || target.type === 'checkbox')) {
        bookingRigs.forEach(r => r.setState(target.checked ? 'happy' : 'acknowledge', { autoReturnMs: 2000 }));
      }
    });
  }

  // Keep character expressions calm when Pause motion is toggled
  const pauseBtn = root.querySelector('[data-st-pause]');
  if (pauseBtn) {
    pauseBtn.addEventListener('click', () => {
      setTimeout(() => {
        if (!moving()) {
          drawerRig?.setState('idle');
          fabRig?.setState('idle');
        }
        syncMotionToggleButtons();
      }, 20);
    });
  }

  // 2. Conversation state & rich editorial rendering
  let turns = []; // Array of { type: 'user'|'dew', text?, response? }
  let lastTrigger = null;
  let thinkingTimer = 0;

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

  function renderClinicsHtml(clinics, reception) {
    if (!clinics || !clinics.length) return '';
    return `
      <div class="v29-dew-clinics">
        ${clinics
          .map(
            c => `
          <article class="v29-dew-clinic">
            <h4><a href="${esc(c.url)}">${esc(c.name)}</a></h4>
            <p class="v29-dew-addr">${esc(c.address)}</p>
            <p class="v29-dew-hours"><span>Clinic: ${esc(c.clinicHours)}</span> · <span>Dr. Langer: ${esc(c.doctorHours)}</span></p>
            <div class="v29-dew-actions">
              ${c.mapsUrl ? `<a class="v21-dew-pill" href="${esc(c.mapsUrl)}" target="_blank" rel="noopener">Directions</a>` : ''}
              <a class="v21-dew-pill v21-dew-pill--ghost" href="${esc(c.url)}">Branch page</a>
            </div>
          </article>`
          )
          .join('')}
        ${
          reception
            ? `<p class="v29-dew-note">Reception: <a href="${esc(reception.telHref)}">${esc(reception.primaryMobile)}</a> / ${esc(
                reception.secondaryMobile
              )} · <a href="${esc(reception.whatsappUrl)}" target="_blank" rel="noopener">WhatsApp</a></p>`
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

  function renderAccessibilityControlHtml() {
    const isPaused = root.classList.contains('is-paused');
    return `
      <div class="v29-dew-info-card">
        <h3>Website comfort controls</h3>
        <p class="v29-dew-copy">Toggle animations across the site right now without leaving this page.</p>
        <div class="v29-dew-actions">
          <button type="button" class="v21-dew-pill" data-dew-toggle-motion aria-pressed="${isPaused ? 'true' : 'false'}">
            ${isPaused ? 'Resume site motion' : 'Pause site motion'}
          </button>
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

        return `
          <div class="v29-msg v29-msg--dew${r.mood === 'reassure' ? ' v29-msg--reassure' : ''}">
            <div class="v29-dew-bubble">
              <p class="v29-dew-reply-text">${esc(r.text)}</p>
              ${renderGuardrailHtml(r.guardrail)}
              ${renderPolicyHtml(r.policy, r.reception)}
              ${renderClinicsHtml(r.clinics, r.reception)}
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

  function initOpeningConversation() {
    engine.reset();
    const opening = buildOpeningMessage(context);
    turns = [{ type: 'dew', response: opening }];
    renderThread({ scrollToLatest: false });
    if (bodyEl) bodyEl.scrollTop = 0;
    drawerRig?.setState(opening.mood || 'greeting', { autoReturnMs: 2200 });
    setMoodLabel(opening.mood || 'greeting');
  }

  async function submitConversation({ query = '', intent = '', label = '' }) {
    const userDisplay = label || query.trim();
    if (!userDisplay && !intent) return;

    if (quipBar) quipBar.hidden = true;
    drawerRig?.wake();
    drawerRig?.setState('thinking');
    setMoodLabel('thinking');

    if (userDisplay) {
      turns.push({ type: 'user', text: userDisplay });
      renderThread({ scrollToLatest: true });
    }

    // Brief natural beat when motion is enabled so the character visibly thinks before replying (zero lag)
    clearTimeout(thinkingTimer);
    const minBeat = moving() ? 160 : 0;
    const [response] = await Promise.all([
      engine.ask({ query, intent, label: userDisplay, context }),
      minBeat ? new Promise(resolve => { thinkingTimer = setTimeout(resolve, minBeat); }) : Promise.resolve(),
    ]);

    turns.push({ type: 'dew', response });
    renderThread({ scrollToLatest: true });

    const mood = response.mood || 'happy';
    drawerRig?.setState(mood, { autoReturnMs: mood === 'reassure' ? 0 : 2800 });
    setMoodLabel(mood);
  }

  // Keep mobile sheet comfortably sized when the on-screen virtual keyboard opens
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

  // Wire all open triggers (FAB, utility bar, mobile dock, booking companion, contextual banners)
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
    if (turns.length <= 1) return;
    // Step back one full Q&A pair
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
    initOpeningConversation();
    input?.focus({ preventScroll: true });
  });

  sheet.addEventListener('keydown', event => {
    if (event.key === 'Escape') {
      event.preventDefault();
      closeSheet();
    }
  });

  // Quick topic bar at top of drawer
  quickNav?.addEventListener('click', event => {
    const btn = event.target.closest('[data-dew-intent]');
    if (!btn) return;
    submitConversation({ intent: btn.dataset.dewIntent, label: btn.textContent.trim() });
  });

  // Thread interactions: follow-up chips, in-page chapter links, and inline Pause motion toggle
  threadWrap?.addEventListener('click', event => {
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
      if (sitePauseBtn) {
        sitePauseBtn.click();
      } else {
        root.classList.toggle('is-paused');
      }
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

  // Conversational composer input & submit
  input?.addEventListener('focus', () => {
    drawerRig?.wake();
    if (!suppressFocusMood) {
      drawerRig?.setState('listening');
      setMoodLabel('listening');
    }
  });

  input?.addEventListener('input', () => {
    drawerRig?.wake();
    if (input.value.trim()) {
      drawerRig?.setState('listening');
      setMoodLabel('listening');
    } else {
      drawerRig?.setState('idle');
      setMoodLabel('idle');
    }
  });

  form?.addEventListener('submit', event => {
    event.preventDefault();
    const val = input.value.trim();
    if (!val) return;
    input.value = '';
    submitConversation({ query: val, label: val });
  });

  // Expose lightweight debug/test hook for verification scripts without leaking private data
  host._dewApi = {
    open: (intent = '') => openSheet(fabEl || openTriggers[0], intent),
    close: closeSheet,
    setState: s => drawerRig?.setState(s),
    getState: () => drawerRig?.getState() || 'idle',
    tap: () => drawerRig?.triggerPlayfulTap(),
    providerName: engine.providerName,
  };
}
