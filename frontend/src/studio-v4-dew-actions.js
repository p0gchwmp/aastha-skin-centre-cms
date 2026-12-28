/**
 * Derma Dew — Safe Allowlisted Website Action & Accessibility Executor (Phase 6.4)
 *
 * Safety Rules:
 * - Strictly allowlists internal Aastha routes (`^\/[a-z0-9\-\/]*$`) and safe DOM actions.
 * - NEVER submits forms, opens external WhatsApp URLs, or places phone calls automatically.
 * - Always leaves appointment submission and external communication to explicit user clicks.
 */

const ALLOWED_STATIC_PATHS = new Set([
  '/',
  '/conditions/',
  '/treatments/',
  '/dr-cheena-langer/',
  '/locations/',
  '/locations/karan-nagar/',
  '/locations/paloura/',
  '/book-appointment/',
  '/blog/',
  '/about/',
  '/contact/',
  '/search/',
]);

const TEXT_SCALES = [1, 1.12, 1.24];

export function isSafeInternalPath(url, cmsIndex = null) {
  if (typeof url !== 'string') return false;
  const clean = url.split('#')[0].split('?')[0];
  if (!/^\/[a-z0-9\-\/]*$/i.test(clean)) return false;
  if (ALLOWED_STATIC_PATHS.has(clean)) return true;
  if (!cmsIndex) return false;
  const pool = [
    ...(cmsIndex.treatments || []),
    ...(cmsIndex.concerns || []),
    ...(cmsIndex.journal || []),
    ...(cmsIndex.clinics || []),
  ];
  return pool.some(item => item && item.url === clean);
}

/**
 * Extracts a clean, concise passage from the currently visible main section for "Read this section aloud".
 */
export function extractVisibleSectionText() {
  const main = document.querySelector('main, #main-content');
  if (!main) return '';
  const candidates = [...main.querySelectorAll('section, article, header')].filter(el => {
    const r = el.getBoundingClientRect();
    return r.height > 60 && r.bottom > 100 && r.top < window.innerHeight * 0.85;
  });
  const target = candidates[0] || main;
  const heading = target.querySelector('h1, h2, h3')?.textContent.trim() || '';
  const paras = [...target.querySelectorAll('p, li')]
    .map(p => p.textContent.replace(/\s+/g, ' ').trim())
    .filter(t => t.length >= 18)
    .slice(0, 3);
  const combined = [heading, ...paras].filter(Boolean).join('. ');
  return combined.slice(0, 620);
}

export function createDewActionExecutor({ root, voice, onClose, onTextScaleChange = () => {} }) {
  let scaleIndex = 0;

  function applyTextScale(nextIdx) {
    scaleIndex = Math.max(0, Math.min(TEXT_SCALES.length - 1, nextIdx));
    const scale = TEXT_SCALES[scaleIndex];
    if (scale === 1) {
      document.documentElement.style.removeProperty('font-size');
      root.dataset.dewTextScale = '100%';
    } else {
      document.documentElement.style.fontSize = `${Math.round(scale * 100)}%`;
      root.dataset.dewTextScale = `${Math.round(scale * 100)}%`;
    }
    onTextScaleChange(scale);
    return scale;
  }

  return {
    getTextScale: () => TEXT_SCALES[scaleIndex],
    resetTextScale: () => applyTextScale(0),

    execute(action, { cmsIndex = null, moving = true, lang = 'en-IN' } = {}) {
      if (!action || !action.type) return { executed: false };

      switch (action.type) {
        case 'navigate': {
          if (!isSafeInternalPath(action.url, cmsIndex)) {
            return { executed: false, reason: 'disallowed-path' };
          }
          // Stop any active mic or speech cleanly before leaving the page
          voice?.stopAll();
          setTimeout(() => {
            window.location.assign(action.url);
          }, action.delayMs || 650);
          return { executed: true, target: action.url };
        }

        case 'scroll': {
          const delta = action.direction === 'up' ? -Math.round(window.innerHeight * 0.72) : Math.round(window.innerHeight * 0.72);
          if (action.direction === 'top') {
            window.scrollTo({ top: 0, behavior: moving ? 'smooth' : 'auto' });
          } else {
            window.scrollBy({ top: delta, behavior: moving ? 'smooth' : 'auto' });
          }
          return { executed: true, direction: action.direction };
        }

        case 'historyBack': {
          voice?.stopAll();
          if (window.history.length > 1) {
            setTimeout(() => window.history.back(), 450);
            return { executed: true };
          }
          return { executed: false, reason: 'no-history' };
        }

        case 'motion': {
          const currentlyPaused = root.classList.contains('is-paused');
          const wantPause = action.mode === 'pause';
          if (currentlyPaused !== wantPause) {
            const pauseBtn = root.querySelector('[data-st-pause]');
            if (pauseBtn) pauseBtn.click();
            else root.classList.toggle('is-paused', wantPause);
          }
          return { executed: true, paused: wantPause };
        }

        case 'textSize': {
          let scale = TEXT_SCALES[scaleIndex];
          if (action.mode === 'bigger') scale = applyTextScale(scaleIndex + 1);
          else if (action.mode === 'smaller') scale = applyTextScale(scaleIndex - 1);
          else scale = applyTextScale(0);
          return { executed: true, scale };
        }

        case 'readSection': {
          const passage = extractVisibleSectionText();
          if (!passage) return { executed: false, reason: 'empty-section' };
          const started = voice?.speak(passage, { overrideLang: lang });
          return { executed: !!started, passage };
        }

        case 'stopSpeaking': {
          voice?.stopSpeaking();
          return { executed: true };
        }

        case 'closeAssistant': {
          voice?.stopAll();
          setTimeout(() => onClose?.(), 350);
          return { executed: true };
        }

        default:
          return { executed: false };
      }
    },
  };
}
