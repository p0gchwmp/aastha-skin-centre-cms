// Original paper-jacket interaction. The existing V3 checklist remains its only state/copy owner.
const owners = new WeakMap();
const clamp = (n, lo, hi) => Math.max(lo, Math.min(hi, n));
const rubber = (n, distance) => distance * (1 - 1 / (n / distance + 1));

export function mountClinicalFolio(host, root, canMove) {
  if (owners.has(host)) return owners.get(host);
  const jacket = host.querySelector('[data-folio-jacket]');
  const bookBody = host.querySelector('[data-folio-book]');
  const title = host.querySelector('.v7-jacket-front h3');
  const monograph = host.querySelector('.v7-monograph-mark');
  const curl = host.querySelector('[data-folio-curl]');
  const stage = host.querySelector('.v7-paper-stage');
  const premium = Boolean(host.querySelector('.v12-material'));
  const turn = host.querySelector('[data-folio-toggle]');
  const tab = host.querySelector('[data-folio-drag]');
  const status = host.querySelector('[data-folio-pose-status]');
  const dialog = host.querySelector('[data-folio-sheet]');
  const launch = host.querySelector('[data-folio-sheet-open]');
  const close = host.querySelector('[data-folio-sheet-close]');
  const grip = host.querySelector('[data-folio-sheet-drag]');
  const expand = host.querySelector('[data-folio-sheet-expand]');
  const body = host.querySelector('[data-folio-sheet-body]');
  const slot = host.querySelector('[data-folio-sheet-slot]');
  const home = host.querySelector('[data-folio-notes-home]');
  const notes = home.querySelector('[data-folio-points-content]');
  if (!jacket || !notes || !dialog) return;
  const abort = new AbortController();
  const mobile = matchMedia('(max-width:700px)');
  const reduced = matchMedia('(prefers-reduced-motion:reduce)');
  const book = { p: canMove() ? 0 : 1 }, sheet = { y: 0 };
  let gsap, loading, bookTween, sheetTween, bookTarget = book.p, sheetState = 'closed';
  let disposed = false, nearby = false, bookDrag, sheetDrag, suppressBookClick = false, suppressSheetClick = false;
  let listeners = 0, bookDrags = 0, sheetDrags = 0, releases = 0;
  const originalHomeStyle = home.getAttribute('style');
  const listen = (node, type, fn, options = {}) => { node.addEventListener(type, fn, { ...options, signal: abort.signal }); listeners++; };
  function stopBook() { bookTween?.kill(); bookTween = undefined; }
  function stopSheet() { sheetTween?.kill(); sheetTween = undefined; }
  function fitTitle() {
    title.style.removeProperty('font-size');
    let size = parseFloat(getComputedStyle(title).fontSize);
    while (size > 16 && (title.scrollWidth > title.clientWidth || title.offsetTop + title.offsetHeight > monograph.offsetTop - 8)) {
      size = Math.max(16, size - .5); title.style.fontSize = size + 'px';
    }
  }
  function paintBook() {
    const bend = Math.sin(clamp(book.p, 0, 1) * Math.PI);
    const pose = clamp(book.p, -.025, 1.02);
    // Recenter the opening spread as one object; the handle is on the same cover.
    bookBody.style.transform = `translate3d(${-(mobile.matches ? 6 : 22) * (1 - clamp(book.p, 0, 1))}%,0,0)`;
    jacket.style.transform = `rotateY(${-(mobile.matches ? 108 : 154) * pose}deg)`;
    const verso = pose * (mobile.matches ? 108 : 154) > 90;
    tab.style.transform = `translateZ(${verso ? -4 : 4}px) rotateY(${verso ? 180 : 0}deg)`;
    curl.style.transform = `translateZ(3px) rotateY(${-bend * 22}deg)`;
    jacket.style.setProperty('--paper-bend', bend.toFixed(3));
    host.style.setProperty('--paper-progress', clamp(book.p, 0, 1).toFixed(3));
  }
  function paintSheet() { dialog.style.transform = `translate3d(0,${sheet.y}px,0)`; }
  async function load() {
    if (disposed || gsap || !canMove()) return;
    loading ||= import('gsap');
    try { const module = await loading; if (!disposed) gsap = module.default; } catch { loading = undefined; }
  }
  function turnTo(target, animate = true, velocity = 0) {
    stopBook(); bookTarget = target;
    turn.setAttribute('aria-pressed', String(target === 1));
    turn.textContent = target ? 'Close jacket' : 'Open jacket';
    status.textContent = target ? 'Jacket open · consultation policy visible' : 'Jacket closed · open to view consultation policy';
    const done = () => { bookTween = undefined; status.textContent = target ? 'Jacket open · consultation policy visible' : 'Jacket closed · open to view consultation policy'; };
    const duration = premium ? clamp(.24 + Math.abs(target - book.p) * .30 - Math.abs(velocity) * .09, .22, .5) : .42;
    if (animate && canMove() && gsap) bookTween = gsap.to(book, { p: target, duration, ease: 'power3.out', onUpdate: paintBook, onComplete: done });
    else { book.p = target; paintBook(); done(); }
  }
  function sheetHeight() { return dialog.clientHeight || Math.min(innerHeight * .86, 780); }
  function sheetTo(state, animate = true) {
    stopSheet(); sheetState = state;
    const height = sheetHeight();
    const target = state === 'expanded' ? 0 : state === 'reading' ? height * .32 : height + 24;
    expand.textContent = state === 'expanded' ? 'Reading height' : 'Expand sheet';
    // Layout changes once at a resting state; the travelling sheet uses only a transform.
    if (state !== 'closed') body.style.maxHeight = Math.max(120, height - target - dialog.querySelector('header').offsetHeight - 20) + 'px';
    const done = () => {
      sheetTween = undefined;
      if (state === 'closed' && dialog.open) dialog.close();
    };
    if (animate && canMove() && gsap) sheetTween = gsap.to(sheet, { y: target, duration: state === 'closed' ? .22 : .28, ease: 'power3.out', onUpdate: paintSheet, onComplete: done });
    else { sheet.y = target; paintSheet(); done(); }
  }
  function restoreNotes(focus = true) {
    stopSheet();
    if (notes.parentElement !== home) home.append(notes);
    if (originalHomeStyle === null) home.removeAttribute('style'); else home.setAttribute('style', originalHomeStyle);
    sheetState = 'closed'; sheet.y = 0;
    dialog.removeAttribute('style'); body.removeAttribute('style');
    host.classList.remove('has-reading-sheet');
    if (focus && !disposed && mobile.matches) launch.focus({ preventScroll: true });
  }
  function openSheet(event) {
    if (!mobile.matches || typeof dialog.showModal !== 'function') return;
    load(); stopSheet();
    home.style.minHeight = home.getBoundingClientRect().height + 'px';
    slot.append(notes);
    sheet.y = sheetHeight() + 24; paintSheet();
    dialog.showModal();
    host.classList.add('has-reading-sheet');
    sheet.y = sheetHeight() + 24; paintSheet();
    sheetTo('reading', event.detail > 0);
    close.focus({ preventScroll: true });
  }
  function releaseCapture(handle, drag) {
    if (drag && handle.hasPointerCapture?.(drag.id)) handle.releasePointerCapture(drag.id);
  }
  function bindDrag(handle, kind) {
    const isBook = kind === 'book';
    listen(handle, 'pointerdown', event => {
      if (!canMove() || (event.pointerType === 'mouse' && event.button !== 0)) return;
      event.preventDefault(); handle.focus({ preventScroll: true }); load();
      if (isBook) stopBook(); else stopSheet();
      const coordinate = isBook ? event.clientX : event.clientY;
      const drag = { id: event.pointerId, origin: coordinate, last: coordinate, time: performance.now(), base: isBook ? book.p : sheet.y, velocity: 0, moved: false };
      if (isBook) { bookDrag = drag; bookDrags++; } else { sheetDrag = drag; sheetDrags++; }
      handle.setPointerCapture(event.pointerId);
    });
    listen(handle, 'pointermove', event => {
      const drag = isBook ? bookDrag : sheetDrag;
      if (!drag || drag.id !== event.pointerId) return;
      const coordinate = isBook ? event.clientX : event.clientY;
      const now = performance.now(), delta = coordinate - drag.origin;
      const travel = Math.max(stage.clientWidth * .65, 150);
      const instantaneous = (coordinate - drag.last) / Math.max(1, now - drag.time);
      drag.velocity = drag.velocity * .6 + instantaneous * .4;
      drag.last = coordinate; drag.time = now; drag.moved ||= Math.abs(delta) > 5;
      if (isBook) {
        const raw = drag.base - delta / travel;
        book.p = raw < 0 ? -rubber(-raw, .08) : raw > 1 ? 1 + rubber(raw - 1, .08) : raw;
        paintBook();
      } else {
        const raw = drag.base + delta, max = sheetHeight() + 24;
        sheet.y = raw < 0 ? -rubber(-raw, 70) : raw > max ? max + rubber(raw - max, 70) : raw;
        paintSheet();
      }
    });
    const end = (event, cancelled = false) => {
      const drag = isBook ? bookDrag : sheetDrag;
      if (!drag || drag.id !== event.pointerId) return;
      if (isBook) bookDrag = undefined; else sheetDrag = undefined;
      releaseCapture(handle, drag);
      releases++;
      if (isBook) {
        suppressBookClick = drag.moved;
        const velocity = cancelled || (premium && performance.now() - drag.time > 90) ? 0 : drag.velocity;
        const projected = book.p - velocity * 150 / Math.max(stage.clientWidth * .65, 150);
        turnTo(projected >= .5 ? 1 : 0, true, velocity);
      } else {
        suppressSheetClick = drag.moved;
        const height = sheetHeight(), projected = sheet.y + (cancelled ? 0 : drag.velocity * 150);
        const candidates = [['expanded', 0], ['reading', height * .32], ['closed', height + 24]];
        const target = candidates.reduce((a, b) => Math.abs(b[1] - projected) < Math.abs(a[1] - projected) ? b : a)[0];
        sheetTo(target);
      }
    };
    listen(handle, 'pointerup', event => end(event));
    listen(handle, 'pointercancel', event => end(event, true));
    listen(handle, 'lostpointercapture', event => end(event, true));
  }
  function reconcile() {
    fitTitle();
    const mechanicalFocus = document.activeElement === tab || document.activeElement === turn;
    const dragA = bookDrag, dragB = sheetDrag; bookDrag = sheetDrag = undefined;
    releaseCapture(tab, dragA); releaseCapture(grip, dragB);
    stopBook(); stopSheet();
    if (!canMove()) turnTo(1, false); else turnTo(bookTarget, false);
    tab.disabled = !canMove(); turn.disabled = !canMove();
    tab.hidden = !canMove(); host.querySelector('[data-folio-controls]').hidden = !canMove();
    host.classList.toggle('is-folio-static', !canMove());
    if (!canMove() && mechanicalFocus) host.querySelector('#folio-context').focus({ preventScroll: true });
    grip.setAttribute('aria-label', canMove() ? 'Resize reading sheet. Drag up to expand or down to close; Enter switches height.' : 'Switch reading sheet height');
    paintBook();
    if (!mobile.matches && dialog.open) {
      const target = notes.querySelector('input:checked') || notes.querySelector('input');
      dialog.close(); restoreNotes(false); target?.focus();
    }
    else if (dialog.open) sheetTo(sheetState === 'closed' ? 'reading' : sheetState, false);
    if (nearby && canMove()) load();
  }
  bindDrag(tab, 'book'); bindDrag(grip, 'sheet');
  listen(turn, 'click', event => turnTo(bookTarget ? 0 : 1, event.detail > 0));
  listen(tab, 'click', event => { const ignore = suppressBookClick && event.detail > 0; suppressBookClick = false; if (!ignore) turnTo(bookTarget ? 0 : 1, event.detail > 0); });
  listen(launch, 'click', openSheet);
  listen(close, 'click', event => sheetTo('closed', event.detail > 0));
  listen(expand, 'click', event => sheetTo(sheetState === 'expanded' ? 'reading' : 'expanded', event.detail > 0));
  listen(grip, 'click', event => { const ignore = suppressSheetClick && event.detail > 0; suppressSheetClick = false; if (!ignore) sheetTo(sheetState === 'expanded' ? 'reading' : 'expanded', event.detail > 0); });
  listen(grip, 'keydown', event => {
    if (event.key === 'ArrowUp' || event.key === 'ArrowDown') { event.preventDefault(); sheetTo(event.key === 'ArrowUp' ? 'expanded' : 'reading', false); }
  });
  listen(dialog, 'cancel', event => { event.preventDefault(); sheetTo('closed', false); });
  listen(dialog, 'close', () => restoreNotes(!disposed));
  listen(dialog, 'click', event => { if (event.target === dialog) { const r = dialog.getBoundingClientRect(); if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) sheetTo('closed'); } });
  listen(dialog, 'click', event => {
    const link = event.target.closest('.v7-reading-point a');
    if (link) { sheetTo('closed', false); requestAnimationFrame(() => { if (disposed) return; const target = document.getElementById(link.hash.slice(1)); if (target) { target.setAttribute('tabindex', '-1'); target.focus({ preventScroll: true }); } }); }
  });
  listen(root, 'studio:motion', reconcile); listen(reduced, 'change', reconcile);
  listen(host, 'focusin', event => {
    const target = event.target;
    requestAnimationFrame(() => {
      if (disposed || dialog.open || !mobile.matches || document.activeElement !== target) return;
      const dock = root.querySelector('.st-mobile-contact');
      const safeBottom = innerHeight - (dock?.getBoundingClientRect().height || 0) - 16;
      const rect = target.getBoundingClientRect();
      if (rect.bottom > safeBottom) scrollBy({ top: rect.bottom - safeBottom, behavior: 'instant' });
    });
  });
  listen(window, 'resize', reconcile);
  listen(window, 'pagehide', event => { if (event.persisted) reconcile(); else destroy(); });
  listen(window, 'pageshow', event => { if (event.persisted) reconcile(); });
  // Tactile feedback for reading-point checkboxes and smooth target pulse on Read / Return links
  const syncCheckedRows = () => {
    notes.querySelectorAll('.v7-reading-point').forEach(row => {
      const cb = row.querySelector('input[type="checkbox"]');
      row.dataset.checked = cb?.checked ? 'true' : 'false';
    });
  };
  listen(notes, 'change', event => {
    syncCheckedRows();
    const row = event.target.closest?.('.v7-reading-point');
    if (row && canMove()) {
      row.animate([{ backgroundColor: 'rgba(104, 34, 58, 0.08)' }, { backgroundColor: 'transparent' }], { duration: 420, easing: 'cubic-bezier(0.22,1,0.36,1)' });
    }
  });
  listen(host, 'click', event => {
    const jump = event.target.closest('.v7-reading-point a[href^="#"], .v7-folio-read-guide[href^="#"]');
    if (!jump) return;
    const id = decodeURIComponent(jump.hash.slice(1));
    const targetEl = document.getElementById(id);
    if (targetEl) {
      targetEl.classList.remove('is-p5-target-pulse');
      void targetEl.offsetWidth;
      targetEl.classList.add('is-p5-target-pulse');
      setTimeout(() => targetEl.classList.remove('is-p5-target-pulse'), 1400);
    }
  });
  syncCheckedRows();

  const observer = new IntersectionObserver(entries => { nearby = entries.some(e => e.isIntersecting); if (nearby) load(); }, { rootMargin: '180px' });
  observer.observe(host);
  host.classList.add('is-folio-ready');
  tab.hidden = false; host.querySelector('[data-folio-controls]').hidden = false;
  launch.hidden = typeof dialog.showModal !== 'function';
  paintBook(); reconcile();
  document.fonts.ready.then(() => { if (!disposed) fitTitle(); });
  function destroy() {
    if (disposed) return;
    disposed = true;
    const dragA = bookDrag, dragB = sheetDrag; bookDrag = sheetDrag = undefined;
    releaseCapture(tab, dragA); releaseCapture(grip, dragB);
    stopBook(); stopSheet(); gsap?.killTweensOf([book, sheet]);
    if (dialog.open) dialog.close(); restoreNotes(false);
    abort.abort(); listeners = 0; observer.disconnect();
    jacket.removeAttribute('style'); curl.removeAttribute('style'); bookBody.removeAttribute('style'); tab.removeAttribute('style'); title.style.removeProperty('font-size');
    host.classList.remove('is-folio-ready', 'is-folio-static');
    tab.hidden = true; host.querySelector('[data-folio-controls]').hidden = true; launch.hidden = true;
    owners.delete(host); delete host.clinicalFolioController;
  }
  const controller = { destroy, snapshot: () => ({ disposed, progress: book.p, bookTarget, sheetState, sheetY: sheet.y,
    bookDragging: !!bookDrag, sheetDragging: !!sheetDrag, bookDrags, sheetDrags, releases,
    listeners, observers: disposed ? 0 : 1, engineLoaded: !!gsap,
    ownedTweens: gsap ? gsap.getTweensOf([book, sheet]).length : 0, notesInSheet: notes.parentElement === slot }) };
  owners.set(host, controller); Object.defineProperty(host, 'clinicalFolioController', { value: controller, configurable: true });
  return controller;
}
