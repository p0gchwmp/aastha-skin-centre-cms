/**
 * Derma Dew — Restored Exact Original Character Animation Controller (Phase 6.3)
 *
 * Drives the exact archived `avatar-rig.html` + `avatar-eye.html` + `dew.webp` render
 * using the original smooth requestAnimationFrame brow/mouth path interpolation,
 * asynchronous eye blinking, pupil tracking, rosy cheeks, and gesture fin.
 *
 * Strictly honors prefers-reduced-motion and Aastha's Pause motion toggle.
 */

const EXPRESSIONS = {
  idle: {
    open: [1, 1],
    brow: [0, 0],
    mouth: [1.5, 2.8],
    turn: 0,
    lift: 0,
    lookX: 0,
    lookY: 0,
    blush: 0.31,
    gesture: 0,
    gestureTurn: -14,
  },
  greeting: {
    open: [0.92, 0.96],
    brow: [2.1, 1.8],
    mouth: [4.2, 7.2],
    turn: -4.5,
    lift: -2.2,
    lookX: 0.8,
    lookY: -0.6,
    blush: 0.48,
    gesture: 1,
    gestureTurn: 8,
  },
  curious: {
    open: [1.05, 0.86],
    brow: [2.6, 0.4],
    mouth: [0.2, 2.6],
    turn: 5.5,
    lift: -1,
    lookX: 2.1,
    lookY: -0.9,
    blush: 0.32,
    gesture: 0,
    gestureTurn: -14,
  },
  listening: {
    open: [1.02, 0.96],
    brow: [1.4, 0.9],
    mouth: [1.4, 2.9],
    turn: -2.8,
    lift: 0,
    lookX: 0.6,
    lookY: 2.6,
    blush: 0.34,
    gesture: 0,
    gestureTurn: -14,
  },
  thinking: {
    open: [0.85, 0.92],
    brow: [0.4, 2.1],
    mouth: [-0.4, 1.6],
    turn: 4,
    lift: -1.5,
    lookX: 2.6,
    lookY: -2.1,
    blush: 0.28,
    gesture: 0,
    gestureTurn: -14,
  },
  happy: {
    open: [0.76, 0.82],
    brow: [1.9, 1.9],
    mouth: [4.8, 7.8],
    turn: -2.5,
    lift: -2.5,
    lookX: 0,
    lookY: -0.4,
    blush: 0.56,
    gesture: 0.8,
    gestureTurn: 4,
  },
  celebrate: {
    open: [0.72, 0.78],
    brow: [2.4, 2.4],
    mouth: [5.4, 8.6],
    turn: -5,
    lift: -4,
    lookX: 0,
    lookY: -0.8,
    blush: 0.62,
    gesture: 1,
    gestureTurn: 12,
  },
  acknowledge: {
    open: [0.82, 0.86],
    brow: [1.3, 1.3],
    mouth: [3.2, 5.4],
    turn: 2.6,
    lift: 1.2,
    lookX: 0,
    lookY: 1.2,
    blush: 0.42,
    gesture: 0.45,
    gestureTurn: -4,
  },
  reassure: {
    open: [0.94, 0.94],
    brow: [0.8, 0.8],
    mouth: [1.2, 2.6],
    turn: -1.4,
    lift: 0,
    lookX: 0,
    lookY: 0.5,
    blush: 0.26,
    gesture: 0,
    gestureTurn: -14,
  },
  speaking: {
    open: [0.95, 0.98],
    brow: [1.3, 1.1],
    mouth: [2.8, 6.2],
    turn: -1.8,
    lift: -1.2,
    lookX: 0,
    lookY: 0,
    blush: 0.42,
    gesture: 0.4,
    gestureTurn: -4,
  },
  sleepy: {
    open: [0.22, 0.24],
    brow: [-0.6, -0.6],
    mouth: [0.4, 1.4],
    turn: 3.2,
    lift: 1.4,
    lookX: 0,
    lookY: 1,
    blush: 0.24,
    gesture: 0,
    gestureTurn: -14,
  },
};

const PLAYFUL_REACTIONS = [
  { state: 'celebrate', quip: 'Hehe, hi there! Ready to explore Aastha together?' },
  { state: 'curious', quip: 'Ooh, curious? Ask me about any skin or hair concern!' },
  { state: 'happy', quip: 'That made me smile! Need clinic hours, fees, or a guide?' },
  { state: 'greeting', quip: 'A quick stretch and a wave! What shall we look up next?' },
];

function drawOriginalFace(svg, values) {
  const [left, right, top, bottom] = values;
  const browL = svg.querySelector('[data-brow-left]');
  const browR = svg.querySelector('[data-brow-right]');
  const mouth = svg.querySelector('[data-mouth]');
  if (browL) browL.setAttribute('d', `M34 50 Q40 ${46 - left} 46 ${49 - left}`);
  if (browR) browR.setAttribute('d', `M54 ${49 - right} Q60 ${46 - right} 66 50`);
  if (mouth) mouth.setAttribute('d', `M43 68 Q50 ${68 + top} 57 68 Q50 ${68 + bottom} 43 68Z`);
}

export function mountDewRig(container, { canMove, enableSleepy = false, onPlayfulTap = null } = {}) {
  if (!container) return null;
  const svg = container.querySelector('.v4-avatar-stage');
  if (!svg) return null;

  const eyes = [...svg.querySelectorAll('.guide-eye')];
  let currentState = 'idle';
  let faceValues = [0, 0, 1.5, 2.8];
  let rafId = 0;
  let blinkTimer = 0;
  let idleTimer = 0;
  let resetTimer = 0;
  let tapCount = 0;
  let disposed = false;

  const moving = () => (typeof canMove === 'function' ? canMove() : true);

  function applyState(stateName, { autoReturnMs = 0, instant = false } = {}) {
    if (disposed) return;
    const key = EXPRESSIONS[stateName] ? stateName : 'idle';
    currentState = key;
    const pose = EXPRESSIONS[key];
    container.dataset.dewState = key;

    const allowMove = moving();
    container.style.setProperty('--blush', String(pose.blush));
    container.style.setProperty('--turn', `${allowMove ? pose.turn : 0}deg`);
    container.style.setProperty('--lift', `${allowMove ? pose.lift : 0}px`);
    container.style.setProperty('--look-x', `${pose.lookX}px`);
    container.style.setProperty('--look-y', `${pose.lookY}px`);
    container.style.setProperty('--gesture', String(pose.gesture));
    container.style.setProperty('--gesture-turn', `${pose.gestureTurn}deg`);
    eyes.forEach((eye, idx) => eye.style.setProperty('--eye-open', String(pose.open[idx])));

    const target = [...pose.brow, ...pose.mouth];
    cancelAnimationFrame(rafId);
    if (instant || !allowMove) {
      faceValues = target;
      drawOriginalFace(svg, target);
    } else {
      const startValues = [...faceValues];
      const startTime = performance.now();
      const step = now => {
        if (disposed) return;
        const t = Math.min(1, (now - startTime) / 225);
        const eased = 1 - (1 - t) ** 3;
        faceValues = target.map((v, i) => startValues[i] + (v - startValues[i]) * eased);
        drawOriginalFace(svg, faceValues);
        if (t < 1) rafId = requestAnimationFrame(step);
      };
      rafId = requestAnimationFrame(step);
    }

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
    const delay = 3600 + Math.round(Math.random() * 2600);
    blinkTimer = setTimeout(() => {
      if (disposed) return;
      if (moving() && !document.hidden && currentState !== 'sleepy') {
        const pose = EXPRESSIONS[currentState] || EXPRESSIONS.idle;
        eyes.forEach((eye, idx) => {
          eye.style.setProperty('--blink-speed', idx === 0 ? '80ms' : '105ms');
          eye.style.setProperty('--eye-open', '0.13');
        });
        setTimeout(() => {
          if (disposed) return;
          eyes.forEach((eye, idx) => {
            eye.style.removeProperty('--blink-speed');
            eye.style.setProperty('--eye-open', String(pose.open[idx]));
          });
        }, 125);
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
    applyState(pick.state, { autoReturnMs: 2400 });
    if (typeof onPlayfulTap === 'function') onPlayfulTap(pick.quip, pick.state);
  }

  /** Subtle synchronized mouth cadence while Derma Dew speaks aloud (respects reduced motion). */
  function pulseMouth(active, openness = 0.6) {
    if (disposed) return;
    if (!active || !moving()) {
      const pose = EXPRESSIONS[currentState] || EXPRESSIONS.idle;
      drawOriginalFace(svg, [...pose.brow, ...pose.mouth]);
      return;
    }
    const top = 1.6 + openness * 1.4;
    const bottom = 3.2 + openness * 5.2;
    drawOriginalFace(svg, [1.3, 1.1, top, bottom]);
  }

  if (onPlayfulTap) {
    container.addEventListener('click', triggerPlayfulTap);
  }

  applyState('idle', { instant: true });
  scheduleBlink();

  return {
    setState: applyState,
    wake,
    triggerPlayfulTap,
    pulseMouth,
    getState: () => currentState,
    destroy: () => {
      disposed = true;
      cancelAnimationFrame(rafId);
      clearTimeout(blinkTimer);
      clearTimeout(idleTimer);
      clearTimeout(resetTimer);
    },
  };
}
