export async function mountCinematicCollection(scene, root, canMove) {
  let gsap;
  let ScrollTrigger;
  let engine;
  const region = scene.querySelector('.st-folio-scroll');
  const stage = scene.querySelector('.st-folio-stage');
  const sheets = [...scene.querySelectorAll('[data-folio-sheet]')];
  const grid = stage.querySelector('.st-folio-sheets');
  const sheetIndex = scene.querySelector('[data-sheet-index]');
  const deckChips = scene.querySelector('[data-v23-deck-chips]');
  const sheetButtons = [...scene.querySelectorAll('[data-sheet-target]')];
  const sequence = scene.querySelector('[data-collection-sequence]');
  const phases = [...(sequence?.querySelectorAll('[data-collection-phase]') || [])];
  const deckNav = sequence?.querySelector('[data-v23-deck-nav]');
  const deckPrev = deckNav?.querySelector('[data-v23-deck-prev]');
  const deckNext = deckNav?.querySelector('[data-v23-deck-next]');
  const deckStatus = deckNav?.querySelector('[data-v23-deck-status]');
  const events = new AbortController();
  const { signal } = events;
  const listen = (target, event, fn, options = {}) => target?.addEventListener(event, fn, { ...options, signal });
  const premium = Boolean(scene.closest('[data-premium-work="home"]'));
  const control = scene.querySelector('[data-folio-spread]');
  const label = control.querySelector('span');
  const controls = scene.querySelector('.v5-collection-controls');
  const status = controls.querySelector('[data-v5-sheet-status]');
  const previous = controls.querySelector('[data-v5-sheet-prev]');
  const next = controls.querySelector('[data-v5-sheet-next]');
  const desktop = matchMedia('(min-width: 1101px) and (min-height: 720px)');
  const mobile = matchMedia('(max-width: 700px)');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let trigger;
  let paused = false;
  let geometry = [];
  let frame;
  let disposed = false;
  let railTarget, railTimer, phaseIndex = -1;
  let railIndex = 0;
  let activeDeckIndex = 0;
  let currentGathered = 0;
  let currentProgress = 0;
  let swipeStartX = null;
  let swipeStartY = null;
  let pointerDownOnBackground = false;

  const isDeckStacked = () => desktop.matches && !paused && canMove() && currentGathered > 0.25;
  const sheetTitle = index => sheets[index]?.querySelector('h3 a span')?.textContent.trim()
    || sheets[index]?.querySelector('.v4-sheet-index span:last-child')?.textContent.trim() || '';

  function updateDeckUI() {
    const stacked = isDeckStacked();
    scene.classList.toggle('is-deck-stacked', stacked);
    if (deckNav) deckNav.hidden = !stacked;
    if (deckChips) deckChips.hidden = !stacked;
    if (sheetIndex) sheetIndex.hidden = !mobile.matches;
    if (deckStatus) {
      deckStatus.textContent = `${activeDeckIndex + 1} of ${sheets.length} · ${sheetTitle(activeDeckIndex)}`;
    }
    sheets.forEach((sheet, idx) => {
      const isActive = stacked && idx === activeDeckIndex;
      sheet.dataset.deckActive = isActive ? 'true' : 'false';
    });
    if (stacked) {
      sheetButtons.forEach(button => {
        const idx = Number(button.dataset.sheetTarget);
        if (idx === activeDeckIndex) button.setAttribute('aria-current', 'true');
        else button.removeAttribute('aria-current');
      });
    }
  }

  function indicatePhase(progress) {
    const index = progress < .22 ? 0 : progress < .72 ? 1 : 2;
    if (phaseIndex !== index) {
      phases.forEach((button, i) => button.setAttribute('aria-pressed', String(i === index)));
      phaseIndex = index;
    }
    sequence?.style.setProperty('--sequence-progress', String(progress));
  }

  function flat() {
    currentGathered = 0;
    if (gsap) gsap.set(sheets, { clearProps: 'transform,zIndex' });
    if (premium) scene.style.removeProperty('--folio-depth');
    updateDeckUI();
  }

  function pose(progress, animateDeck = false) {
    currentProgress = progress;
    indicatePhase(progress);
    if (paused || !canMove() || !gsap || !geometry.length) {
      flat();
      return;
    }
    if (premium) scene.style.setProperty('--folio-depth', String(Math.sin(progress * Math.PI)));
    const gather = Math.min(1, progress / .43);
    let maxGathered = 0;
    const total = sheets.length;

    for (const [index, sheet] of sheets.entries()) {
      const stack = geometry[index];
      // Upper row clears slightly earlier as cards unfold back into the 3x2 grid.
      const release = premium ? .43 + (index < 3 ? index : index + 2) * .014 : .43;
      const settle = Math.max(0, Math.min(1, (progress - release) / (1 - release)));
      const gathered = Math.sin(gather * Math.PI / 2) * (1 - settle * settle * (3 - 2 * settle));
      if (gathered > maxGathered) maxGathered = gathered;

      // Gentle vertical stagger at progress=0 so ALL 6 cards stay visible & clickable in viewport.
      const descent = index < 3 ? 12 + index * 9 : 22 + (index - 3) * 8;
      const arrival = (1 - gather) ** 1.35 * descent;

      // Relative position in the interactive deck (0 = front/active card).
      const rel = (index - activeDeckIndex + total) % total;
      const isFront = rel === 0;
      const fanSlot = isFront ? 0 : (rel <= 2 ? rel : rel - total); // -3, -2, -1, 0, +1, +2
      const fanX = fanSlot * 42;
      const fanY = Math.abs(fanSlot) * 10 - (isFront ? 8 : 0);
      const fanRot = isFront ? 0 : fanSlot * 4.2;
      const zIdx = isFront ? 25 : (18 - Math.abs(fanSlot) * 3);

      const props = {
        x: (stack.cx + fanX) * gathered,
        y: (stack.cy + fanY) * gathered + arrival * (1 - settle),
        rotation: fanRot * gathered,
        ...(premium ? { rotationX: isFront ? 0 : (fanSlot > 0 ? -4 : 4) * gathered, z: isFront ? gathered * 36 : gathered * (14 - Math.abs(fanSlot) * 4) } : {}),
        scale: 1 + (isFront ? .05 : -.02 * Math.abs(fanSlot)) * gathered,
        zIndex: gathered > 0.08 ? zIdx : index + 1,
      };
      if (animateDeck) {
        gsap.to(sheet, { ...props, duration: .34, ease: 'power3.out', overwrite: 'auto' });
      } else {
        gsap.set(sheet, props);
      }
    }
    currentGathered = maxGathered;
    updateDeckUI();
  }

  function selectDeckCard(nextIndex, focusLink = false) {
    const wrapped = (nextIndex + sheets.length) % sheets.length;
    activeDeckIndex = wrapped;
    if (isDeckStacked()) {
      pose(currentProgress, true);
    } else if (mobile.matches) {
      selectSheet(wrapped);
    }
    if (focusLink) {
      sheets[wrapped]?.querySelector('.v4-sheet-link')?.focus({ preventScroll: true });
    }
  }

  function sync() {
    trigger?.kill();
    trigger = undefined;
    flat();
    scene.classList.remove('is-cinematic-active');
    const available = desktop.matches && canMove() && !!gsap;
    const active = available && !paused;
    control.hidden = !available;
    controls.hidden = !mobile.matches;
    if (sheetIndex) sheetIndex.hidden = !mobile.matches;
    if (deckChips) deckChips.hidden = true;
    if (sequence) sequence.hidden = !active;
    if (deckNav) deckNav.hidden = true;
    phaseIndex = -1;
    control.setAttribute('aria-pressed', String(paused));
    label.textContent = paused ? 'Use interactive view' : 'Show flat grid';
    if (!active || disposed) return;

    scene.classList.add('is-cinematic-active');
    const bounds = grid.getBoundingClientRect();
    geometry = sheets.map(sheet => {
      const rect = sheet.getBoundingClientRect();
      return {
        cx: bounds.width / 2 - (rect.left - bounds.left) - rect.width / 2,
        cy: bounds.height / 2 - (rect.top - bounds.top) - rect.height / 2,
      };
    });
    trigger = ScrollTrigger.create({
      trigger: region,
      start: 'top 100px',
      end: 'bottom bottom',
      onUpdate: self => pose(self.progress, false),
      invalidateOnRefresh: true,
    });
    pose(trigger.progress, false);
  }

  function renderRail(index) {
    railIndex = index;
    const title = sheetTitle(index);
    status.textContent = (index + 1) + ' of ' + sheets.length + ' guides' + (title ? ' · ' + title : '');
    previous.disabled = index === 0;
    next.disabled = index === sheets.length - 1;
    sheetButtons.forEach((button, i) => {
      if (i === index) button.setAttribute('aria-current', 'true');
      else button.removeAttribute('aria-current');
    });
  }

  function measureIndex() {
    if (region.scrollLeft <= 2) return 0;
    if (region.scrollLeft + region.clientWidth >= region.scrollWidth - 3) return sheets.length - 1;
    const center = region.getBoundingClientRect().left + region.clientWidth / 2;
    return sheets.reduce((best, sheet, index) => {
      const rect = sheet.getBoundingClientRect(), other = sheets[best].getBoundingClientRect();
      return Math.abs(rect.left + rect.width / 2 - center) < Math.abs(other.left + other.width / 2 - center) ? index : best;
    }, 0);
  }

  function finishRail() {
    clearTimeout(railTimer);
    railTarget = undefined;
    if (mobile.matches) renderRail(measureIndex());
  }

  function updateRail() {
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(() => {
      if (!mobile.matches) return;
      if (railTarget === undefined) renderRail(measureIndex());
    });
  }

  function selectSheet(index) {
    if (!mobile.matches || index < 0 || index >= sheets.length) return;
    clearTimeout(railTimer);
    railTarget = index;
    renderRail(index);
    const rect = sheets[index].getBoundingClientRect(), regionRect = region.getBoundingClientRect();
    const left = Math.max(0, Math.min(region.scrollWidth - region.clientWidth,
      region.scrollLeft + rect.left + rect.width / 2 - regionRect.left - region.clientWidth / 2));
    region.scrollTo({ left, behavior: canMove() ? 'smooth' : 'instant' });
    railTimer = setTimeout(finishRail, 650);
  }

  // Click handling on stacked deck: clicking a peeking background card brings it smoothly to the front;
  // clicking the front card (image, title, or arrow) or ANY card in opening/expanded views navigates immediately!
  sheets.forEach((sheet, idx) => {
    listen(sheet, 'pointerdown', () => {
      pointerDownOnBackground = isDeckStacked() && idx !== activeDeckIndex;
    }, { passive: true });
    listen(sheet, 'click', event => {
      if (!isDeckStacked()) { pointerDownOnBackground = false; return; }
      if (idx !== activeDeckIndex || pointerDownOnBackground) {
        pointerDownOnBackground = false;
        event.preventDefault();
        selectDeckCard(idx, true);
      }
    });
  });

  // Keyboard ArrowLeft / ArrowRight / Home / End on the stage when stacked
  listen(grid, 'keydown', event => {
    if (!isDeckStacked()) return;
    if (event.key === 'ArrowRight' || event.key === 'ArrowDown') {
      event.preventDefault();
      selectDeckCard(activeDeckIndex + 1, true);
    } else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') {
      event.preventDefault();
      selectDeckCard(activeDeckIndex - 1, true);
    } else if (event.key === 'Home') {
      event.preventDefault();
      selectDeckCard(0, true);
    } else if (event.key === 'End') {
      event.preventDefault();
      selectDeckCard(sheets.length - 1, true);
    }
  });

  // Touch / pointer swipe with tactile live drag offset on stacked deck
  listen(grid, 'pointerdown', event => {
    if (!isDeckStacked()) return;
    swipeStartX = event.clientX;
    swipeStartY = event.clientY;
  }, { passive: true });
  listen(grid, 'pointermove', event => {
    if (swipeStartX === null || !isDeckStacked() || !gsap) return;
    const dx = event.clientX - swipeStartX;
    const dy = event.clientY - swipeStartY;
    if (Math.abs(dx) > 10 && Math.abs(dx) > Math.abs(dy)) {
      const front = sheets[activeDeckIndex];
      const clamped = Math.max(-72, Math.min(72, dx * 0.45));
      if (front) gsap.set(front, { x: (geometry[activeDeckIndex]?.cx || 0) * currentGathered + clamped, rotation: clamped * 0.08 });
    }
  }, { passive: true });
  listen(grid, 'pointerup', event => {
    if (swipeStartX === null || !isDeckStacked()) { swipeStartX = null; return; }
    const dx = event.clientX - swipeStartX;
    const dy = event.clientY - swipeStartY;
    swipeStartX = null;
    swipeStartY = null;
    if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy) * 1.2) {
      selectDeckCard(activeDeckIndex + (dx < 0 ? 1 : -1), false);
    } else if (Math.abs(dx) > 10) {
      pose(currentProgress, true);
    }
  }, { passive: true });

  listen(control, 'click', () => { paused = !paused; sync(); });
  listen(previous, 'click', () => selectSheet((railTarget ?? railIndex) - 1));
  listen(next, 'click', () => selectSheet((railTarget ?? railIndex) + 1));
  listen(deckPrev, 'click', () => selectDeckCard(activeDeckIndex - 1, false));
  listen(deckNext, 'click', () => selectDeckCard(activeDeckIndex + 1, false));

  sheetButtons.forEach(button => listen(button, 'click', () => {
    const index = Number(button.dataset.sheetTarget);
    if (isDeckStacked()) selectDeckCard(index, false);
    else selectSheet(index);
  }));
  [sheetIndex, deckChips].forEach(nav => listen(nav, 'keydown', event => {
    const navButtons = [...(nav?.querySelectorAll('[data-sheet-target]') || [])];
    const index = navButtons.indexOf(event.target);
    if (index < 0) return;
    const target = event.key === 'Home' ? 0 : event.key === 'End' ? navButtons.length - 1
      : event.key === 'ArrowRight' ? Math.min(navButtons.length - 1, index + 1)
      : event.key === 'ArrowLeft' ? Math.max(0, index - 1) : -1;
    if (target < 0) return;
    event.preventDefault();
    navButtons[target].focus({ preventScroll: true });
    if (isDeckStacked()) selectDeckCard(target, false);
    else selectSheet(target);
  }));

  phases.forEach(button => listen(button, 'click', event => {
    if (!trigger || !canMove() || paused) return;
    const value = Number(button.dataset.collectionPhase);
    window.scrollTo({ top: Math.round(trigger.start + (trigger.end - trigger.start) * value), behavior: event.detail === 0 ? 'instant' : 'smooth' });
  }));

  listen(region, 'scroll', updateRail, { passive: true });
  listen(region, 'scrollend', finishRail, { passive: true });
  listen(region, 'pointerdown', finishRail, { passive: true });
  listen(region, 'wheel', finishRail, { passive: true });

  // When keyboard user tabs into any card in the stack, bring that exact card to the front instead of destroying the deck!
  listen(grid, 'focusin', event => {
    if (pointerDownOnBackground) return;
    const sheet = event.target.closest('[data-folio-sheet]');
    if (!sheet) return;
    const idx = sheets.indexOf(sheet);
    if (idx >= 0 && isDeckStacked() && idx !== activeDeckIndex) {
      activeDeckIndex = idx;
      pose(currentProgress, true);
    }
  });

  const reconcile = async () => {
    if (desktop.matches && canMove() && !gsap && !disposed) {
      engine ||= Promise.all([import('gsap'), import('gsap/ScrollTrigger')]);
      try {
        const [core, plugin] = await engine;
        if (disposed) return;
        gsap = core.default;
        ScrollTrigger = plugin.ScrollTrigger;
        gsap.registerPlugin(ScrollTrigger);
      } catch {
        engine = undefined;
      }
    }
    if (disposed) return;
    sync();
    updateRail();
  };
  listen(root, 'studio:motion', () => {
    if (!canMove()) {
      finishRail();
      region.scrollTo({ left: region.scrollLeft, behavior: 'instant' });
    }
    reconcile();
  });
  listen(desktop, 'change', reconcile);
  listen(mobile, 'change', reconcile);
  listen(reduced, 'change', reconcile);
  listen(window, 'resize', reconcile);
  listen(window, 'pagehide', event => {
    if (event.persisted) return;
    disposed = true;
    trigger?.kill();
    cancelAnimationFrame(frame);
    flat();
    clearTimeout(railTimer);
    events.abort();
  });
  await document.fonts.ready;
  if (!scene.isConnected || disposed) return;
  scene.classList.add('has-cinematic-controls');
  reconcile();
}
