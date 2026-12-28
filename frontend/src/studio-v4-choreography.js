/**
 * Aastha V4 — Luxury Editorial Masked Typography & Zero-Lag Motion Choreography
 *
 * Architecture:
 * - Zero flash: below-the-fold headings are prepared BEFORE entering the viewport
 *   (once after document.fonts.ready, in a single batched read -> write pass).
 * - Above-the-fold & already-passed headings (including halfway-down refresh / anchor
 *   loads) are left 100% untouched and immediately visible.
 * - True visual line-by-line masked rises using pure GPU compositor transform
 *   (translate3d(0, 108%, 0) -> translate3d(0, 0, 0)) inside overflow:hidden line clips.
 * - Native DOM text is cleanly restored immediately after reveal completes (or on
 *   cancel, pause-motion, resize, hashchange, bfcache pageshow, or focusin).
 * - Zero scroll-linked layout measurements or parallax: 60fps silky scroll on desktop
 *   and throttled mobile.
 */

const EASE_EDITORIAL = 'cubic-bezier(0.22, 1, 0.36, 1)';
const EASE_TACTILE = 'cubic-bezier(0.2, 0.85, 0.3, 1)';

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
].join(', ');

const STAGGER_CONTAINER_SELECTORS = [
  '#jammu-clinics .v3-visit-dossiers',
  '.v4-reading-close .v4-reading-shelf',
  '.v18-home-journal-more',
  '.v17-journal-archive',
  '.v4-reading-close.v11-related .v11-related-spread',
  '.v4-physician-work .v20-work-list',
].join(', ');

function measureVisualLines(el) {
  if (el.childNodes.length !== 1 || el.firstChild.nodeType !== Node.TEXT_NODE) return null;
  const textNode = el.firstChild;
  const raw = textNode.textContent || '';
  if (!raw.trim() || raw.length > 160) return null;

  const tokens = [];
  const re = /\S+\s*/g;
  let match;
  while ((match = re.exec(raw)) !== null) {
    tokens.push({ text: match[0], start: match.index, end: match.index + match[0].length });
  }
  if (!tokens.length) return null;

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
  if (!lines.length || lines.length > 5) return null;
  return { raw, lines };
}

function getSupportingFollowers(headingEl) {
  const parent = headingEl.closest('header, .st-section-intro, .v7-folio-heading, .v21-close-grid, .v22-faq-grid, .st-doctor-copy');
  if (!parent) return [];
  return [...parent.querySelectorAll(':scope > p, :scope > div > p, .v22-close-stack > p')]
    .filter(n => n !== headingEl && n.offsetParent !== null)
    .slice(0, 2);
}

export function mountEditorialChoreography(root, canMove) {
  if (!root || root.dataset.v5ChoreographyMounted) return null;
  root.dataset.v5ChoreographyMounted = 'true';

  const events = new AbortController();
  const { signal } = events;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const mobile = matchMedia('(max-width: 700px)');

  const activeAnimations = new Set();
  const preparedHeadings = new Map(); // el -> { raw, hadAriaLabel, inners, followers, revealed }
  const preparedImages = new Map();   // frame -> { img, revealed }
  const preparedGroups = new Map();   // container -> { items, revealed }
  const completed = new WeakSet();

  let observer = null;
  let resizeTimer = 0;
  let settleTimer = 0;
  let lastWidth = window.innerWidth;
  let disposed = false;

  const track = anim => {
    if (!anim) return anim;
    activeAnimations.add(anim);
    const cleanup = () => activeAnimations.delete(anim);
    anim.addEventListener('finish', cleanup, { once: true });
    anim.addEventListener('cancel', cleanup, { once: true });
    return anim;
  };

  // 1. Zero-layout, change-only Masthead elevation & desktop concierge threshold
  const masthead = root.querySelector('.v15-masthead, header.st-masthead, .st-header');
  let mastRaf = 0;
  let lastMastState = null;
  let lastScrollState = null;
  const updateMasthead = () => {
    mastRaf = 0;
    const sy = window.scrollY;
    const isMast = sy > 18;
    const isScrolled = sy > 120;
    if (masthead && isMast !== lastMastState) {
      lastMastState = isMast;
      masthead.dataset.mastheadScrolled = isMast ? 'true' : 'false';
    }
    if (isScrolled !== lastScrollState) {
      lastScrollState = isScrolled;
      root.dataset.p6Scrolled = isScrolled ? 'true' : 'false';
    }
  };
  const flushSkippedAboveFold = () => {
    if (disposed || (!preparedHeadings.size && !preparedImages.size && !preparedGroups.size)) return;
    const vh = window.innerHeight || 900;
    for (const [el, entry] of [...preparedHeadings.entries()]) {
      if (entry.revealed) continue;
      const r = el.getBoundingClientRect();
      if (r.bottom < 0) {
        observer?.unobserve(el);
        completed.add(el);
        restoreHeading(el);
      } else if (r.top < vh + 40) {
        observer?.unobserve(el);
        revealHeading(el);
      }
    }
    for (const [frame, entry] of [...preparedImages.entries()]) {
      if (entry.revealed) continue;
      const r = frame.getBoundingClientRect();
      if (r.bottom < 0) {
        observer?.unobserve(frame);
        completed.add(frame);
        restoreImage(frame);
      } else if (r.top < vh + 40) {
        observer?.unobserve(frame);
        revealImage(frame);
      }
    }
    for (const [container, entry] of [...preparedGroups.entries()]) {
      if (entry.revealed) continue;
      const r = container.getBoundingClientRect();
      if (r.bottom < 0) {
        observer?.unobserve(container);
        completed.add(container);
        restoreGroup(container);
      } else if (r.top < vh + 40) {
        observer?.unobserve(container);
        revealGroup(container);
      }
    }
  };
  const queueMasthead = () => {
    if (!mastRaf) mastRaf = requestAnimationFrame(updateMasthead);
    if (preparedHeadings.size || preparedImages.size || preparedGroups.size) {
      clearTimeout(settleTimer);
      settleTimer = setTimeout(flushSkippedAboveFold, 320);
    }
  };
  window.addEventListener('scroll', queueMasthead, { passive: true, signal });
  window.addEventListener('scrollend', () => { clearTimeout(settleTimer); flushSkippedAboveFold(); }, { passive: true, signal });
  updateMasthead();

  // Restore helpers — guaranteed crisp visible DOM in all exit paths
  function restoreHeading(el) {
    const entry = preparedHeadings.get(el);
    if (!entry) return;
    preparedHeadings.delete(el);
    if (el.isConnected) {
      el.textContent = entry.raw;
      if (!entry.hadAriaLabel) el.removeAttribute('aria-label');
      el.removeAttribute('data-v27-prepared');
    }
    for (const f of entry.followers) {
      f.removeAttribute('data-v27-follower');
      f.style.removeProperty('opacity');
      f.style.removeProperty('transform');
    }
  }

  function restoreImage(frame) {
    const entry = preparedImages.get(frame);
    if (!entry) return;
    preparedImages.delete(frame);
    frame.removeAttribute('data-v27-media-pending');
    if (entry.img) {
      entry.img.style.removeProperty('transform');
      entry.img.style.removeProperty('opacity');
    }
  }

  function restoreGroup(container) {
    const entry = preparedGroups.get(container);
    if (!entry) return;
    preparedGroups.delete(container);
    for (const item of entry.items) {
      item.removeAttribute('data-v27-item-pending');
      item.style.removeProperty('opacity');
      item.style.removeProperty('transform');
    }
  }

  function restoreEverything(markDone = false) {
    for (const a of [...activeAnimations]) {
      try { a.cancel(); } catch {}
    }
    activeAnimations.clear();
    for (const el of [...preparedHeadings.keys()]) {
      if (markDone) completed.add(el);
      restoreHeading(el);
    }
    for (const frame of [...preparedImages.keys()]) {
      if (markDone) completed.add(frame);
      restoreImage(frame);
    }
    for (const container of [...preparedGroups.keys()]) {
      if (markDone) completed.add(container);
      restoreGroup(container);
    }
  }

  // Reveal executors (pure compositor WAAPI, zero layout reads during scroll!)
  function revealHeading(el) {
    const entry = preparedHeadings.get(el);
    if (!entry || entry.revealed) return;
    entry.revealed = true;
    completed.add(el);
    el.dataset.p5Reveal = 'done';
    el.dataset.p6LineReveal = String(entry.inners.length);

    if (!canMove()) {
      restoreHeading(el);
      return;
    }

    const lineDur = mobile.matches ? 340 : 500;
    const lineStagger = mobile.matches ? 35 : 48;
    const anims = entry.inners.map((inner, idx) => {
      const a = track(inner.animate(
        [
          { transform: 'translate3d(0, 108%, 0)' },
          { transform: 'translate3d(0, 0, 0)' },
        ],
        { duration: lineDur, delay: idx * lineStagger, easing: EASE_EDITORIAL, fill: 'both' }
      ));
      return a;
    });

    // Subtle supporting description entrance
    const fDur = mobile.matches ? 260 : 380;
    entry.followers.forEach((node, idx) => {
      const a = track(node.animate(
        [
          { opacity: 0, transform: 'translate3d(0, 8px, 0)' },
          { opacity: 1, transform: 'translate3d(0, 0, 0)' },
        ],
        { duration: fDur, delay: 65 + idx * 45, easing: EASE_EDITORIAL, fill: 'both' }
      ));
      a.addEventListener('finish', () => {
        node.removeAttribute('data-v27-follower');
        node.style.removeProperty('opacity');
        node.style.removeProperty('transform');
      }, { once: true });
    });

    const last = anims[anims.length - 1];
    if (last) {
      last.addEventListener('finish', () => restoreHeading(el), { once: true });
      last.addEventListener('cancel', () => restoreHeading(el), { once: true });
    } else {
      restoreHeading(el);
    }
  }

  function revealImage(frame) {
    const entry = preparedImages.get(frame);
    if (!entry || entry.revealed) return;
    entry.revealed = true;
    completed.add(frame);
    frame.dataset.p5Media = 'done';

    if (!canMove() || !entry.img) {
      restoreImage(frame);
      return;
    }

    const a = track(entry.img.animate(
      [
        { transform: 'scale(1.035)', opacity: 0.92 },
        { transform: 'scale(1)', opacity: 1 },
      ],
      { duration: 480, easing: EASE_EDITORIAL, fill: 'both' }
    ));
    a.addEventListener('finish', () => restoreImage(frame), { once: true });
    a.addEventListener('cancel', () => restoreImage(frame), { once: true });
  }

  function revealGroup(container) {
    const entry = preparedGroups.get(container);
    if (!entry || entry.revealed) return;
    entry.revealed = true;
    completed.add(container);
    container.dataset.p5Stagger = 'done';

    if (!canMove()) {
      restoreGroup(container);
      return;
    }

    const dur = mobile.matches ? 240 : 340;
    const step = mobile.matches ? 28 : 38;
    const anims = entry.items.map((item, idx) => {
      const a = track(item.animate(
        [
          { opacity: 0, transform: 'translate3d(0, 10px, 0)' },
          { opacity: 1, transform: 'translate3d(0, 0, 0)' },
        ],
        { duration: dur, delay: idx * step, easing: EASE_EDITORIAL, fill: 'both' }
      ));
      return a;
    });
    const last = anims[anims.length - 1];
    if (last) {
      last.addEventListener('finish', () => restoreGroup(container), { once: true });
      last.addEventListener('cancel', () => restoreGroup(container), { once: true });
    } else {
      restoreGroup(container);
    }
  }

  // 2. Single batched Read -> Write preparation AFTER fonts ready (zero mid-scroll layout!)
  function prepareScrollChoreography() {
    observer?.disconnect();
    observer = null;
    if (disposed || !canMove()) return;

    const vh = window.innerHeight || 900;
    const thresholdY = vh * 0.96;

    // --- PHASE A: BATCHED READS (zero DOM writes in this loop) ---
    const headingsToWrap = [];
    root.querySelectorAll(HEADING_SELECTORS).forEach(el => {
      if (completed.has(el) || preparedHeadings.has(el)) return;
      const rect = el.getBoundingClientRect();
      // Already visible OR above current scroll position (refresh halfway down / anchor): leave untouched!
      if (rect.height === 0 || rect.top < thresholdY) {
        completed.add(el);
        return;
      }
      const split = measureVisualLines(el);
      if (!split) {
        completed.add(el);
        return;
      }
      const followers = getSupportingFollowers(el).filter(f => !completed.has(f));
      headingsToWrap.push({ el, split, followers });
    });

    const imagesToPrep = [];
    // Keep mobile touch scrolling ultra-clean: subtle image settle runs on desktop only
    if (!mobile.matches) {
      root.querySelectorAll(IMAGE_FRAME_SELECTORS).forEach(frame => {
        if (completed.has(frame) || preparedImages.has(frame)) return;
        const rect = frame.getBoundingClientRect();
        if (rect.height === 0 || rect.top < thresholdY) {
          completed.add(frame);
          return;
        }
        const img = frame.querySelector('img');
        if (img) imagesToPrep.push({ frame, img });
      });
    }

    const groupsToPrep = [];
    root.querySelectorAll(STAGGER_CONTAINER_SELECTORS).forEach(container => {
      if (completed.has(container) || preparedGroups.has(container)) return;
      const rect = container.getBoundingClientRect();
      if (rect.height === 0 || rect.top < thresholdY) {
        completed.add(container);
        return;
      }
      const items = [...container.children].filter(el => !el.hidden && el.offsetParent !== null).slice(0, 6);
      if (items.length >= 2) groupsToPrep.push({ container, items });
    });

    // --- PHASE B: BATCHED WRITES (pre-tuck below-the-fold targets BEFORE they enter viewport) ---
    const observeTargets = new Map();

    for (const { el, split, followers } of headingsToWrap) {
      const hadAriaLabel = el.hasAttribute('aria-label');
      if (!hadAriaLabel) el.setAttribute('aria-label', split.raw.trim());
      el.setAttribute('data-v27-prepared', 'true');
      const frag = document.createDocumentFragment();
      const inners = split.lines.map(lineText => {
        const clip = document.createElement('span');
        clip.className = 'v27-line-clip';
        clip.setAttribute('aria-hidden', 'true');
        const inner = document.createElement('span');
        inner.className = 'v27-line';
        inner.textContent = lineText;
        clip.append(inner);
        frag.append(clip);
        return inner;
      });
      el.textContent = '';
      el.append(frag);

      for (const f of followers) {
        f.setAttribute('data-v27-follower', 'pending');
      }

      preparedHeadings.set(el, { raw: split.raw, hadAriaLabel, inners, followers, revealed: false });
      observeTargets.set(el, 'heading');
    }

    for (const { frame, img } of imagesToPrep) {
      frame.setAttribute('data-v27-media-pending', 'true');
      preparedImages.set(frame, { img, revealed: false });
      observeTargets.set(frame, 'image');
    }

    for (const { container, items } of groupsToPrep) {
      for (const item of items) item.setAttribute('data-v27-item-pending', 'true');
      preparedGroups.set(container, { items, revealed: false });
      observeTargets.set(container, 'group');
    }

    if (!observeTargets.size) return;

    // Trigger smoothly just as target crosses bottom viewport edge (40px pre-entry buffer)
    observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        const el = entry.target;
        const kind = observeTargets.get(el);
        if (!entry.isIntersecting) {
          // Fast-scroll / anchor jump already passed above viewport -> restore immediately without re-animating on reverse scroll!
          if (entry.boundingClientRect.bottom < 0) {
            observer?.unobserve(el);
            completed.add(el);
            if (kind === 'heading') restoreHeading(el);
            else if (kind === 'image') restoreImage(el);
            else if (kind === 'group') restoreGroup(el);
          }
          continue;
        }
        observer?.unobserve(el);
        if (kind === 'heading') revealHeading(el);
        else if (kind === 'image') revealImage(el);
        else if (kind === 'group') revealGroup(el);
      }
    }, { rootMargin: '0px 0px 40px 0px', threshold: 0 });

    for (const el of observeTargets.keys()) observer.observe(el);
  }

  // 3. Smooth accordion (<details>) reveal polish across FAQs & disclosures
  root.querySelectorAll('.st-faq details, .v22-faq-list details, .v4-request-desk details').forEach(det => {
    det.addEventListener('toggle', () => {
      if (!det.open || !canMove()) return;
      const body = det.querySelector(':scope > p, :scope > div');
      if (body) {
        track(body.animate(
          [{ opacity: 0, transform: 'translate3d(0, -4px, 0)' }, { opacity: 1, transform: 'translate3d(0, 0, 0)' }],
          { duration: 220, easing: EASE_TACTILE }
        ));
      }
    }, { signal });
  });

  // 4. Booking interaction progress & readiness feedback (without changing consent workflow)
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
      }
    }, { signal });
    syncBookingSteps();
  }

  // 5. Bulletproof lifecycle, pause-motion, resize, anchor, bfcache & keyboard-focus guards
  const onMotionChange = () => {
    if (!canMove()) {
      observer?.disconnect();
      observer = null;
      restoreEverything(false);
    } else {
      prepareScrollChoreography();
    }
  };
  root.addEventListener('studio:motion', onMotionChange, { signal });
  reduced.addEventListener('change', onMotionChange, { signal });

  window.addEventListener('hashchange', () => {
    observer?.disconnect();
    observer = null;
    restoreEverything(true);
    updateMasthead();
  }, { signal });

  window.addEventListener('pageshow', event => {
    if (event.persisted) {
      observer?.disconnect();
      observer = null;
      restoreEverything(true);
      updateMasthead();
    }
  }, { signal });

  window.addEventListener('resize', () => {
    if (window.innerWidth === lastWidth) return;
    lastWidth = window.innerWidth;
    clearTimeout(resizeTimer);
    observer?.disconnect();
    observer = null;
    restoreEverything(false);
    resizeTimer = setTimeout(() => {
      if (!disposed && canMove()) prepareScrollChoreography();
    }, 150);
  }, { passive: true, signal });

  // Keyboard Tab focus inside any pending/animating section immediately reveals it cleanly
  root.addEventListener('focusin', event => {
    const target = event.target;
    if (!target || !(target instanceof Element)) return;
    for (const [el, entry] of [...preparedHeadings.entries()]) {
      const section = el.closest('section, article') || el.closest('header');
      if (section && section.contains(target)) {
        observer?.unobserve(el);
        completed.add(el);
        restoreHeading(el);
      } else if (entry.revealed && activeAnimations.size) {
        for (const a of [...activeAnimations]) { try { a.finish(); } catch {} }
      }
    }
    for (const [container] of [...preparedGroups.entries()]) {
      if (container.contains(target)) {
        observer?.unobserve(container);
        completed.add(container);
        restoreGroup(container);
      }
    }
  }, { passive: true, signal });

  window.addEventListener('pagehide', e => {
    if (!e.persisted) {
      disposed = true;
      clearTimeout(resizeTimer);
      clearTimeout(settleTimer);
      observer?.disconnect();
      restoreEverything(false);
      events.abort();
      delete root.dataset.v5ChoreographyMounted;
    }
  }, { signal });

  // Wait for loaded webfonts so measured line breaks match final editorial typography exactly!
  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(() => {
      if (!disposed && canMove()) prepareScrollChoreography();
    });
  } else if (canMove()) {
    prepareScrollChoreography();
  }

  return {
    destroy: () => {
      disposed = true;
      clearTimeout(resizeTimer);
      observer?.disconnect();
      restoreEverything(false);
      events.abort();
    },
  };
}
