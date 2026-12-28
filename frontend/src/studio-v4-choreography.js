/**
 * Aastha V4 — Phase 5 Editorial Motion Choreography & Microinteraction Engine
 *
 * Principles:
 * - Progressive enhancement only: zero content ever starts hidden in CSS.
 * - Zero LCP regression: above-the-fold content is never hidden at initial paint.
 * - Play-once scroll reveals for editorial headings, supporting copy, cards & images.
 * - Honors both `prefers-reduced-motion: reduce` and Aastha's "Pause motion" control.
 * - Mobile-deliberate: shorter distances, zero parallax on touch/narrow viewports.
 */

const EASE_EDITORIAL = 'cubic-bezier(0.22, 1, 0.36, 1)';
const EASE_TACTILE = 'cubic-bezier(0.2, 0.85, 0.3, 1)';

export function mountEditorialChoreography(root, canMove) {
  if (!root || root.dataset.v5ChoreographyMounted) return null;
  root.dataset.v5ChoreographyMounted = 'true';

  const events = new AbortController();
  const { signal } = events;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const mobile = matchMedia('(max-width: 700px)');
  const fineDesktop = matchMedia('(min-width: 1101px) and (hover: hover) and (pointer: fine)');
  const activeAnimations = new Set();
  const activeRestores = new Set();
  const revealed = new WeakSet();
  let observer = null;
  let parallaxRaf = 0;

  const track = anim => {
    if (!anim) return anim;
    activeAnimations.add(anim);
    const cleanup = () => activeAnimations.delete(anim);
    anim.addEventListener('finish', cleanup, { once: true });
    anim.addEventListener('cancel', cleanup, { once: true });
    return anim;
  };

  const restoreAllSplits = () => {
    for (const restore of [...activeRestores]) {
      try { restore(); } catch {}
    }
    activeRestores.clear();
  };

  const stopAll = () => {
    for (const a of activeAnimations) {
      try { a.cancel(); } catch {}
    }
    activeAnimations.clear();
    restoreAllSplits();
    if (parallaxRaf) {
      cancelAnimationFrame(parallaxRaf);
      parallaxRaf = 0;
    }
    root.querySelectorAll('[data-p5-parallax]').forEach(el => el.style.removeProperty('--p5-py'));
  };

  const dist = (desktopPx, mobilePx) => (mobile.matches ? mobilePx : desktopPx);

  // 1. Masthead scroll elevation + scrolled desktop concierge threshold
  const masthead = root.querySelector('.v15-masthead, header.st-masthead, .st-header');
  let mastRaf = 0;
  const updateMasthead = () => {
    mastRaf = 0;
    const sy = window.scrollY;
    if (masthead) masthead.dataset.mastheadScrolled = sy > 18 ? 'true' : 'false';
    root.dataset.p6Scrolled = sy > 120 ? 'true' : 'false';
  };
  const queueMasthead = () => {
    if (!mastRaf) mastRaf = requestAnimationFrame(updateMasthead);
  };
  window.addEventListener('scroll', queueMasthead, { passive: true, signal });
  updateMasthead();

  // 2. Scroll-triggered editorial typography, staggered groups & image curtain reveals
  const HEADING_SELECTORS = [
    '#skin-atlas > .st-section-intro h2',
    '#treatment-collection > .st-wrap > .st-section-intro h2',
    '#treatment-exhibition .st-section-intro h2',
    '#care-experience .st-section-intro h2',
    '.st-doctor-feature h2',
    '#skin-journal > header h2',
    '#jammu-clinics h2',
    '#before-your-visit h2',
    '.v4-consultation-close h2',
    '.v7-folio-heading h2',
    '.v4-reading-close > header h2',
    '.v4-catalogue-cover h1',
    '.v4-journal-edition h1',
    '.v4-request-opening h1',
    '.v4-request-desk h2',
    '.v4-about-cover h1',
    '.v4-locations-cover h1',
  ].join(', ');

  const IMAGE_FRAME_SELECTORS = [
    '.st-doctor-feature figure',
    '#skin-journal .v18-home-journal-lead .v23-journal-art-link',
    '.v4-journal-lead .v23-journal-art-link',
    '.v4-reading-cover .v10-art-study .v10-art-window',
    '.v17-directory-chapter .v17-concern-print',
  ].join(', ');

  const STAGGER_CONTAINER_SELECTORS = [
    '#jammu-clinics .v3-visit-dossiers',
    '#before-your-visit .v22-faq-list',
    '.v4-reading-close .v4-reading-shelf',
    '.v18-home-journal-more',
    '.v17-journal-archive',
    '.v4-reading-close.v11-related .v11-related-spread',
    '.v4-physician-work .v20-work-list',
    '.v4-scope-grid',
  ].join(', ');

  // Measure actual visual wrapped lines using Range.getClientRects() without mutating layout permanently.
  function measureVisualLines(el) {
    if (el.childNodes.length !== 1 || el.firstChild.nodeType !== Node.TEXT_NODE) return null;
    const textNode = el.firstChild;
    const raw = textNode.textContent || '';
    if (!raw.trim() || raw.length > 140) return null;
    const tokens = [];
    const re = /\S+\s*/g;
    let match;
    while ((match = re.exec(raw)) !== null) {
      tokens.push({ text: match[0], start: match.index, end: match.index + match[0].length });
    }
    if (tokens.length < 2) return null;
    const range = document.createRange();
    const lines = [];
    let currentTop = null;
    let bucket = '';
    for (const tok of tokens) {
      range.setStart(textNode, tok.start);
      range.setEnd(textNode, tok.end);
      const rect = range.getBoundingClientRect();
      if (!rect || rect.height === 0) continue;
      const band = Math.round(rect.top / 5);
      if (currentTop === null || Math.abs(band - currentTop) <= 1) {
        bucket += tok.text;
        if (currentTop === null) currentTop = band;
      } else {
        if (bucket.trim()) lines.push(bucket.trimEnd());
        bucket = tok.text;
        currentTop = band;
      }
    }
    if (bucket.trim()) lines.push(bucket.trimEnd());
    return lines.length >= 2 && lines.length <= 4 ? { raw, lines } : null;
  }

  function animateHeading(el) {
    if (!canMove() || revealed.has(el)) return;
    revealed.add(el);
    el.dataset.p5Reveal = 'done';

    const split = measureVisualLines(el);
    if (split) {
      const original = split.raw;
      const hadAriaLabel = el.hasAttribute('aria-label');
      if (!hadAriaLabel) el.setAttribute('aria-label', original.trim());
      el.textContent = '';
      const inners = split.lines.map(lineText => {
        const mask = document.createElement('span');
        mask.className = 'v26-line-mask';
        mask.setAttribute('aria-hidden', 'true');
        const inner = document.createElement('span');
        inner.className = 'v26-line-inner';
        inner.textContent = lineText;
        mask.append(inner);
        el.append(mask);
        return inner;
      });
      let restored = false;
      const restore = () => {
        if (restored) return;
        restored = true;
        activeRestores.delete(restore);
        if (el.isConnected) {
          el.textContent = original;
          if (!hadAriaLabel) el.removeAttribute('aria-label');
        }
      };
      activeRestores.add(restore);
      const lineDur = mobile.matches ? 420 : 580;
      const lineStagger = mobile.matches ? 60 : 80;
      const anims = inners.map((inner, idx) => track(inner.animate(
        [
          { opacity: 0.01, transform: 'translate3d(0, 108%, 0)' },
          { opacity: 1, transform: 'translate3d(0, 0, 0)' },
        ],
        { duration: lineDur, delay: idx * lineStagger, easing: EASE_EDITORIAL, fill: 'backwards' }
      )));
      const lastAnim = anims[anims.length - 1];
      if (lastAnim) {
        lastAnim.addEventListener('finish', restore, { once: true });
        lastAnim.addEventListener('cancel', restore, { once: true });
      } else {
        restore();
      }
      el.dataset.p6LineReveal = String(split.lines.length);
    } else {
      const dy = dist(16, 9);
      track(el.animate(
        [
          { opacity: 0.01, transform: `translate3d(0, ${dy}px, 0)`, clipPath: 'inset(0 0 18% 0)' },
          { opacity: 1, transform: 'translate3d(0, 0, 0)', clipPath: 'inset(0 0 0% 0)' },
        ],
        { duration: mobile.matches ? 420 : 620, easing: EASE_EDITORIAL }
      ));
    }

    // Coordinate adjacent intro copy & action link right after the heading
    const parent = el.closest('header, .st-section-intro, .v7-folio-heading, .v21-close-grid, .v22-faq-grid, .st-doctor-copy');
    if (parent) {
      const followers = [...parent.querySelectorAll(':scope > p, :scope > div > p, :scope > a, :scope > div > a, .v22-close-stack')].filter(n => n !== el && !revealed.has(n));
      followers.slice(0, 3).forEach((node, idx) => {
        revealed.add(node);
        track(node.animate(
          [
            { opacity: 0.01, transform: `translate3d(0, ${dist(12, 6)}px, 0)` },
            { opacity: 1, transform: 'translate3d(0, 0, 0)' },
          ],
          { duration: mobile.matches ? 360 : 500, delay: 90 + idx * 60, easing: EASE_EDITORIAL, fill: 'backwards' }
        ));
      });
    }
  }

  function animateImageFrame(frame) {
    if (!canMove() || revealed.has(frame)) return;
    revealed.add(frame);
    frame.dataset.p5Media = 'done';
    const img = frame.querySelector('img');
    track(frame.animate(
      [
        { clipPath: mobile.matches ? 'inset(4% 0 0 0)' : 'inset(7% 0 0 0)', opacity: 0.82 },
        { clipPath: 'inset(0 0 0 0)', opacity: 1 },
      ],
      { duration: mobile.matches ? 440 : 680, easing: EASE_EDITORIAL }
    ));
    if (img) {
      track(img.animate(
        [
          { transform: mobile.matches ? 'scale(1.025)' : 'scale(1.05)' },
          { transform: 'scale(1)' },
        ],
        { duration: mobile.matches ? 520 : 820, easing: EASE_EDITORIAL }
      ));
    }
  }

  function animateStaggerContainer(container) {
    if (!canMove() || revealed.has(container)) return;
    revealed.add(container);
    container.dataset.p5Stagger = 'done';
    const items = [...container.children].filter(el => !el.hidden && el.offsetParent !== null).slice(0, 8);
    const dy = dist(14, 8);
    items.forEach((item, idx) => {
      track(item.animate(
        [
          { opacity: 0.01, transform: `translate3d(0, ${dy}px, 0)` },
          { opacity: 1, transform: 'translate3d(0, 0, 0)' },
        ],
        { duration: mobile.matches ? 340 : 480, delay: idx * 55, easing: EASE_EDITORIAL, fill: 'backwards' }
      ));
    });
  }

  function setupScrollReveals() {
    observer?.disconnect();
    observer = null;
    if (!canMove()) return;

    const targets = new Map();
    const register = (selector, kind) => {
      root.querySelectorAll(selector).forEach(el => {
        if (revealed.has(el)) return;
        const rect = el.getBoundingClientRect();
        // Never hide or delay elements already visible above the fold at initial load!
        if (rect.top < window.innerHeight * 0.92 && rect.bottom > 0) {
          revealed.add(el);
          return;
        }
        targets.set(el, kind);
      });
    };

    register(HEADING_SELECTORS, 'heading');
    register(IMAGE_FRAME_SELECTORS, 'image');
    register(STAGGER_CONTAINER_SELECTORS, 'stagger');

    if (!targets.size) return;

    observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        const el = entry.target;
        // Fast-scroll protection: if user already scrolled past this element, mark done immediately without reverse-scroll pop
        if (!entry.isIntersecting) {
          if (entry.boundingClientRect.bottom < 0) {
            revealed.add(el);
            observer?.unobserve(el);
          }
          continue;
        }
        const kind = targets.get(el);
        observer?.unobserve(el);
        if (!canMove()) continue;
        if (kind === 'heading') animateHeading(el);
        else if (kind === 'image') animateImageFrame(el);
        else if (kind === 'stagger') animateStaggerContainer(el);
      }
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0.06 });

    for (const el of targets.keys()) observer.observe(el);
  }

  // 3. Restrained desktop-only depth parallax on selected editorial frames (zero mobile overhead)
  const parallaxTargets = [
    ...root.querySelectorAll('.st-doctor-feature figure img, #skin-journal .v18-home-journal-lead img'),
  ];
  parallaxTargets.forEach(img => { img.dataset.p5Parallax = 'true'; });

  const updateParallax = () => {
    parallaxRaf = 0;
    if (!canMove() || !fineDesktop.matches) return;
    const vh = window.innerHeight || 900;
    for (const img of parallaxTargets) {
      const rect = img.getBoundingClientRect();
      if (rect.bottom < -40 || rect.top > vh + 40) continue;
      const progress = ((rect.top + rect.height / 2) / vh) - 0.5; // -0.5 .. +0.5
      const py = Math.max(-10, Math.min(10, -progress * 18));
      img.style.setProperty('--p5-py', `${py.toFixed(1)}px`);
    }
  };
  const queueParallax = () => {
    if (!parallaxRaf && canMove() && fineDesktop.matches && parallaxTargets.length) {
      parallaxRaf = requestAnimationFrame(updateParallax);
    }
  };
  window.addEventListener('scroll', queueParallax, { passive: true, signal });

  // 4. Smooth accordion (<details>) reveal polish across FAQs & disclosures
  root.querySelectorAll('.st-faq details, .v22-faq-list details, .v4-request-desk details').forEach(det => {
    det.addEventListener('toggle', () => {
      if (!det.open || !canMove()) return;
      const body = det.querySelector(':scope > p, :scope > div');
      if (body) {
        track(body.animate(
          [{ opacity: 0, transform: 'translate3d(0, -4px, 0)' }, { opacity: 1, transform: 'translate3d(0, 0, 0)' }],
          { duration: 240, easing: EASE_TACTILE }
        ));
      }
    }, { signal });
  });

  // 5. Booking interaction progress & branch/consent feedback (without changing workflow!)
  const appointmentForm = root.querySelector('[data-appointment-form]');
  const bookingSteps = [...root.querySelectorAll('.v18-booking-steps li')];
  if (appointmentForm) {
    const syncBookingSteps = () => {
      const fields = [...appointmentForm.elements].filter(el => el.willValidate);
      const filled = fields.filter(el => el.validity.valid).length;
      const allValid = fields.length > 0 && filled === fields.length;
      if (bookingSteps.length >= 2) {
        bookingSteps[0].dataset.stepState = allValid ? 'done' : 'active';
        bookingSteps[1].dataset.stepState = allValid ? 'active' : 'upcoming';
        if (bookingSteps[2]) bookingSteps[2].dataset.stepState = 'upcoming';
      }
      appointmentForm.dataset.p5Ready = allValid ? 'true' : 'false';
    };
    appointmentForm.addEventListener('input', syncBookingSteps, { signal });
    appointmentForm.addEventListener('change', syncBookingSteps, { signal });
    appointmentForm.addEventListener('submit', () => {
      if (bookingSteps.length >= 2 && appointmentForm.checkValidity()) {
        bookingSteps[0].dataset.stepState = 'done';
        bookingSteps[1].dataset.stepState = 'done';
        if (bookingSteps[2]) bookingSteps[2].dataset.stepState = 'active';
        if (canMove()) {
          track(bookingSteps[1].animate(
            [{ transform: 'scale(0.98)' }, { transform: 'scale(1)' }],
            { duration: 240, easing: EASE_TACTILE }
          ));
        }
      }
    }, { signal });
    syncBookingSteps();
  }

  // Reconcile motion preference toggles
  const onMotionChange = () => {
    if (!canMove()) {
      stopAll();
      observer?.disconnect();
      observer = null;
    } else {
      setupScrollReveals();
      queueParallax();
    }
  };
  root.addEventListener('studio:motion', onMotionChange, { signal });
  reduced.addEventListener('change', onMotionChange, { signal });
  fineDesktop.addEventListener('change', () => { if (!fineDesktop.matches) stopAll(); }, { signal });

  // Resilience for direct anchor navigation, bfcache back/forward, resize, and keyboard focus during animation
  window.addEventListener('hashchange', () => {
    stopAll();
    updateMasthead();
  }, { signal });
  window.addEventListener('pageshow', event => {
    if (event.persisted) {
      stopAll();
      updateMasthead();
    }
  }, { signal });
  window.addEventListener('resize', restoreAllSplits, { passive: true, signal });
  root.addEventListener('focusin', () => {
    if (activeAnimations.size) {
      for (const a of [...activeAnimations]) {
        try { a.finish(); } catch {}
      }
    }
  }, { passive: true, signal });

  window.addEventListener('pagehide', e => {
    if (!e.persisted) {
      stopAll();
      observer?.disconnect();
      events.abort();
      delete root.dataset.v5ChoreographyMounted;
    }
  }, { signal });

  setupScrollReveals();
  return { destroy: () => { stopAll(); observer?.disconnect(); events.abort(); } };
}
