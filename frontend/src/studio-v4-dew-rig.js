/**
 * Derma Dew — Frosted Celadon Glass Expressive Character Rig (Phase 6.2)
 *
 * Pure inline SVG + GPU transform/opacity rig (0 KB raster download).
 * Supports 10 lightweight, charming animation states + playful tap reactions,
 * honoring prefers-reduced-motion and Aastha's Pause motion toggle.
 */

export const DEW_SILHOUETTE_PATH =
  'M 19 6 C 35 6 54 19 66 36 C 72 44 82 47 84 55 C 86 62 84 67 85 73 C 86 85 74 96 52 96 C 27 96 11 85 11 67 C 11 50 22 39 27 28 C 31 19 29 11 19 6 Z';

let uidSeq = 0;

/**
 * Returns crisp Frosted Celadon Glass Derma Dew SVG markup with unique gradient IDs
 * so multiple instances (launcher, mobile dock, contextual banner, drawer portrait)
 * render cleanly on the same page without SVG ID collisions.
 */
export function createDewSvg({ size = 64, interactive = false, compact = false } = {}) {
  const id = `dew-${++uidSeq}`;
  const waveLayer = compact
    ? ''
    : `<g class="dew-wave" data-dew-wave aria-hidden="true">
        <path d="M 19 72 Q 9 68 7 58" fill="none" stroke="#85a88e" stroke-width="5.2" stroke-linecap="round"/>
        <path d="M 19 72 Q 9 68 7 58" fill="none" stroke="#dceadd" stroke-width="1.8" stroke-linecap="round" opacity="0.7"/>
       </g>`;
  const sparkleLayer = compact
    ? ''
    : `<g class="dew-sparkles" data-dew-sparkles aria-hidden="true">
        <path d="M 82 22 L 83.6 26.4 L 88 28 L 83.6 29.6 L 82 34 L 80.4 29.6 L 76 28 L 80.4 26.4 Z" fill="#c9975b"/>
        <circle cx="72" cy="18" r="1.9" fill="#d9b27c"/>
        <circle cx="90" cy="39" r="1.5" fill="#7a324b" opacity="0.7"/>
       </g>
       <g class="dew-thoughts" data-dew-thoughts aria-hidden="true">
        <circle cx="78" cy="32" r="2.2" fill="#6b8f77" opacity="0.72"/>
        <circle cx="84" cy="24" r="3.1" fill="#89ab93" opacity="0.65"/>
        <circle cx="91" cy="15" r="4.0" fill="#b7ceb9" opacity="0.55"/>
       </g>`;

  return `<svg class="dew-rig${compact ? ' dew-rig--compact' : ''}${interactive ? ' dew-rig--interactive' : ''}" viewBox="0 0 100 100" width="${size}" height="${size}" aria-hidden="true" focusable="false">
    <defs>
      <radialGradient id="${id}-body" cx="56%" cy="42%" r="60%">
        <stop offset="0%" stop-color="#edf5eb"/>
        <stop offset="48%" stop-color="#c3d7c4"/>
        <stop offset="84%" stop-color="#85a58e"/>
        <stop offset="100%" stop-color="#5a7c66"/>
      </radialGradient>
      <radialGradient id="${id}-base" cx="50%" cy="94%" r="36%">
        <stop offset="0%" stop-color="#bf7c89" stop-opacity="0.46"/>
        <stop offset="100%" stop-color="#bf7c89" stop-opacity="0"/>
      </radialGradient>
      <linearGradient id="${id}-sheen" x1="24%" y1="10%" x2="74%" y2="54%">
        <stop offset="0%" stop-color="#ffffff" stop-opacity="0.7"/>
        <stop offset="56%" stop-color="#ffffff" stop-opacity="0.18"/>
        <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
      </linearGradient>
    </defs>
    ${sparkleLayer}
    <g class="dew-sway" data-dew-sway>
      <g class="dew-body" data-dew-body>
        ${waveLayer}
        <path d="${DEW_SILHOUETTE_PATH}" fill="url(#${id}-body)" stroke="#4c6b59" stroke-width="1.05" stroke-opacity="0.46"/>
        <path d="${DEW_SILHOUETTE_PATH}" fill="url(#${id}-base)"/>
        <path d="M 32 14 C 46 20 59 31 66 43 C 61 37 50 27 35 19 Z" fill="url(#${id}-sheen)"/>
        <path d="M 18 67 C 19 80 28 89 44 92 C 30 88 23 79 21 66 Z" fill="#ffffff" fill-opacity="0.24"/>
        <g class="dew-face" data-dew-face transform="translate(0 2)">
          <path data-dew-brow-l d="M34.5 51.5 Q40 48.5 45.5 50.8" fill="none" stroke="#183b32" stroke-width="1.35" stroke-linecap="round" opacity="0.78"/>
          <path data-dew-brow-r d="M54.5 50.8 Q60 48.5 65.5 51.5" fill="none" stroke="#183b32" stroke-width="1.35" stroke-linecap="round" opacity="0.78"/>
          <g class="dew-eyes-open" data-dew-eyes-open>
            <g class="dew-eye dew-eye--l" data-dew-eye-l>
              <g class="dew-pupil" data-dew-pupil-l>
                <ellipse cx="40" cy="60.5" rx="3.7" ry="4.5" fill="#16382f"/>
                <circle cx="38.5" cy="58.6" r="1.25" fill="#fffdf8"/>
                <circle cx="41.4" cy="62.2" r="0.58" fill="#e8f3e6" opacity="0.85"/>
              </g>
            </g>
            <g class="dew-eye dew-eye--r" data-dew-eye-r>
              <g class="dew-pupil" data-dew-pupil-r>
                <ellipse cx="60" cy="60.5" rx="3.7" ry="4.5" fill="#16382f"/>
                <circle cx="58.5" cy="58.6" r="1.25" fill="#fffdf8"/>
                <circle cx="61.4" cy="62.2" r="0.58" fill="#e8f3e6" opacity="0.85"/>
              </g>
            </g>
          </g>
          <g class="dew-eyes-happy" data-dew-eyes-happy aria-hidden="true">
            <path d="M35.5 61 Q40 55.8 44.5 61" fill="none" stroke="#16382f" stroke-width="2.1" stroke-linecap="round"/>
            <path d="M55.5 61 Q60 55.8 64.5 61" fill="none" stroke="#16382f" stroke-width="2.1" stroke-linecap="round"/>
          </g>
          <g class="dew-cheeks" data-dew-cheeks>
            <ellipse cx="31.5" cy="66.8" rx="3.9" ry="1.6" fill="#ba6474"/>
            <ellipse cx="68.5" cy="66.8" rx="3.9" ry="1.6" fill="#ba6474"/>
          </g>
          <path data-dew-mouth d="M44 69.5 Q50 73.2 56 69.5" fill="none" stroke="#16382f" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
      </g>
    </g>
  </svg>`;
}

const EXPRESSIONS = {
  idle: {
    browL: 'M34.5 51.5 Q40 48.8 45.5 50.8',
    browR: 'M54.5 50.8 Q60 48.8 65.5 51.5',
    mouth: 'M44.2 69.5 Q50 73.0 55.8 69.5',
    px: 0, py: 0, tilt: 0, lift: 0, blush: 0.28, eyeScaleY: 1, happyEyes: false,
  },
  greeting: {
    browL: 'M34 49.5 Q40 46 45.5 48.8',
    browR: 'M54.5 48.8 Q60 46 66 49.5',
    mouth: 'M43 69 Q50 75 57 69',
    px: 0.8, py: -0.5, tilt: -4, lift: -2, blush: 0.42, eyeScaleY: 1.04, happyEyes: false,
  },
  curious: {
    browL: 'M34 49 Q40 45.5 45.5 49',
    browR: 'M54.5 51.5 Q60 49.5 65.5 51.8',
    mouth: 'M47.8 70.5 Q50 72.8 52.2 70.5 Q50 68.8 47.8 70.5',
    px: 1.6, py: -0.6, tilt: 6.5, lift: -1, blush: 0.3, eyeScaleY: 1.06, happyEyes: false,
  },
  listening: {
    browL: 'M34.5 51 Q40 48.8 45.5 50.5',
    browR: 'M54.5 50.5 Q60 48.8 65.5 51',
    mouth: 'M45 70 Q50 72.2 55 70',
    px: 0.4, py: 2.2, tilt: -2.2, lift: 0.5, blush: 0.3, eyeScaleY: 0.96, happyEyes: false,
  },
  thinking: {
    browL: 'M34.5 50.8 Q40 48.5 45.5 51',
    browR: 'M54.5 49.5 Q60 46.8 65.5 50',
    mouth: 'M46 70.8 Q50 70 54 71.2',
    px: 2.3, py: -1.8, tilt: 4.5, lift: -1, blush: 0.24, eyeScaleY: 0.92, happyEyes: false,
  },
  happy: {
    browL: 'M34 49.5 Q40 46.2 45.5 49',
    browR: 'M54.5 49 Q60 46.2 66 49.5',
    mouth: 'M43 69 Q50 75.5 57 69',
    px: 0, py: 0, tilt: -2.5, lift: -2.5, blush: 0.5, eyeScaleY: 1, happyEyes: true,
  },
  celebrate: {
    browL: 'M34 48.5 Q40 45 45.5 48.2',
    browR: 'M54.5 48.2 Q60 45 66 48.5',
    mouth: 'M42.5 68.5 Q50 76 57.5 68.5',
    px: 0, py: -0.8, tilt: -5, lift: -4, blush: 0.56, eyeScaleY: 1, happyEyes: true,
  },
  acknowledge: {
    browL: 'M34.5 50.5 Q40 48 45.5 50',
    browR: 'M54.5 50 Q60 48 65.5 50.5',
    mouth: 'M44 69.5 Q50 73.5 56 69.5',
    px: 0, py: 1, tilt: 2.5, lift: 1, blush: 0.38, eyeScaleY: 0.85, happyEyes: false,
  },
  reassure: {
    browL: 'M34.5 51.8 Q40 49.8 45.5 50.4',
    browR: 'M54.5 50.4 Q60 49.8 65.5 51.8',
    mouth: 'M45 70.2 Q50 72.3 55 70.2',
    px: 0, py: 0.4, tilt: -1.2, lift: 0, blush: 0.22, eyeScaleY: 0.96, happyEyes: false,
  },
  sleepy: {
    browL: 'M35 53 Q40 51.8 45 52.8',
    browR: 'M55 52.8 Q60 51.8 65 53',
    mouth: 'M46.5 70.8 Q50 71.8 53.5 70.8',
    px: 0, py: 0.8, tilt: 3, lift: 1.5, blush: 0.2, eyeScaleY: 0.22, happyEyes: false,
  },
};

const PLAYFUL_REACTIONS = [
  { state: 'celebrate', quip: 'Hehe, hi there! Ready to explore Aastha together?' },
  { state: 'curious', quip: 'Ooh, curious? Ask me about any skin or hair concern!' },
  { state: 'happy', quip: 'That made me smile! Need clinic hours, fees, or a guide?' },
  { state: 'greeting', quip: 'A little stretch helps everyone. What shall we look up next?' },
];

export function mountDewRig(container, { canMove, enableSleepy = false, onPlayfulTap = null } = {}) {
  if (!container) return null;
  const svg = container.querySelector('.dew-rig');
  if (!svg) return null;

  const browL = svg.querySelector('[data-dew-brow-l]');
  const browR = svg.querySelector('[data-dew-brow-r]');
  const mouth = svg.querySelector('[data-dew-mouth]');
  const eyesOpen = svg.querySelector('[data-dew-eyes-open]');
  const eyesHappy = svg.querySelector('[data-dew-eyes-happy]');

  let currentState = 'idle';
  let blinkTimer = 0;
  let idleTimer = 0;
  let resetTimer = 0;
  let tapCount = 0;
  let disposed = false;

  const moving = () => (typeof canMove === 'function' ? canMove() : true);

  function applyState(stateName, { autoReturnMs = 0 } = {}) {
    if (disposed) return;
    const key = EXPRESSIONS[stateName] ? stateName : 'idle';
    currentState = key;
    const expr = EXPRESSIONS[key];
    container.dataset.dewState = key;

    if (browL) browL.setAttribute('d', expr.browL);
    if (browR) browR.setAttribute('d', expr.browR);
    if (mouth) mouth.setAttribute('d', expr.mouth);

    svg.style.setProperty('--dew-px', `${expr.px}px`);
    svg.style.setProperty('--dew-py', `${expr.py}px`);
    svg.style.setProperty('--dew-tilt', `${moving() ? expr.tilt : 0}deg`);
    svg.style.setProperty('--dew-lift', `${moving() ? expr.lift : 0}px`);
    svg.style.setProperty('--dew-blush', String(expr.blush));
    svg.style.setProperty('--dew-eye-y', String(expr.eyeScaleY));

    if (eyesOpen) eyesOpen.style.opacity = expr.happyEyes ? '0' : '1';
    if (eyesHappy) eyesHappy.style.opacity = expr.happyEyes ? '1' : '0';

    clearTimeout(resetTimer);
    if (autoReturnMs > 0 && key !== 'idle' && key !== 'sleepy') {
      resetTimer = setTimeout(() => {
        if (!disposed && currentState === key) applyState('idle');
      }, autoReturnMs);
    }
    if (enableSleepy) scheduleSleepy();
  }

  function scheduleBlink() {
    clearTimeout(blinkTimer);
    if (disposed) return;
    const delay = 3600 + Math.round(Math.random() * 2800);
    blinkTimer = setTimeout(() => {
      if (disposed) return;
      if (moving() && !document.hidden && currentState !== 'sleepy' && !EXPRESSIONS[currentState]?.happyEyes) {
        container.classList.add('is-dew-blinking');
        setTimeout(() => container.classList.remove('is-dew-blinking'), 135);
      }
      scheduleBlink();
    }, delay);
  }

  function scheduleSleepy() {
    clearTimeout(idleTimer);
    if (disposed || !enableSleepy) return;
    idleTimer = setTimeout(() => {
      if (!disposed && moving() && currentState === 'idle') {
        applyState('sleepy');
      }
    }, 32000);
  }

  function wake() {
    if (currentState === 'sleepy') applyState('idle');
    else if (enableSleepy) scheduleSleepy();
  }

  function triggerPlayfulTap() {
    const pick = PLAYFUL_REACTIONS[tapCount % PLAYFUL_REACTIONS.length];
    tapCount++;
    applyState(pick.state, { autoReturnMs: 2200 });
    if (typeof onPlayfulTap === 'function') onPlayfulTap(pick.quip, pick.state);
  }

  if (onPlayfulTap) {
    container.addEventListener('click', triggerPlayfulTap);
  }

  applyState('idle');
  scheduleBlink();

  return {
    setState: applyState,
    wake,
    triggerPlayfulTap,
    getState: () => currentState,
    destroy: () => {
      disposed = true;
      clearTimeout(blinkTimer);
      clearTimeout(idleTimer);
      clearTimeout(resetTimer);
    },
  };
}
