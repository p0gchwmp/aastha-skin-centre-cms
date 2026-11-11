// The current Wagtail Atlas has one selection owner. No Cursor controllers are imported.
const controllers = new WeakMap();
export const getCareAtlas = node => controllers.get(node);

export function mountCareAtlas(atlas, motionRoot, canMove) {
  if (controllers.has(atlas)) return controllers.get(atlas);
  const choices = [...atlas.querySelectorAll('[data-atlas-choice]')];
  const panels = [...atlas.querySelectorAll('[data-atlas-panel]')];
  const stage = atlas.querySelector('.v4-atlas-pages');
  const index = atlas.querySelector('.v4-atlas-index');
  const status = atlas.querySelector('[data-atlas-status]');
  if (!choices.length || choices.length !== panels.length || !stage || !index) return;
  const events = new AbortController();
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  const parts = panel => [panel.querySelector('.v5-editorial'), panel.querySelector('.v4-atlas-reading')].filter(Boolean);
  const nodes = panels.flatMap(parts);
  const originalStyles = new Map(nodes.map(node => [node, node.getAttribute('style')]));
  const originalIds = new Map(nodes.map(node => [node, node.getAttribute('data-flip-id')]));
  const cleanups = [];
  let gsap, Flip, engine, animation, selected, pending, revision = 0, disposed = false;
  let starts = 0, completions = 0, interruptions = 0, nearby = false;
  let observedWidth = stage.clientWidth;
  let listenerCount = 0;
  let leadMobile;
  const leads = panels.map(panel => ({ slot: panel.querySelector('[data-atlas-mobile-guide]'), nav: panel.querySelector('.v4-atlas-reading nav') }))
    .filter(item => item.slot).map(item => ({ ...item, link: item.slot.querySelector('a') }));
  function arrangeLeads() {
    const mobile = innerWidth <= 700;
    leadMobile = mobile;
    for (const { slot, nav, link } of leads) {
      if (mobile) slot.append(link); else nav.prepend(link);
      slot.hidden = !mobile;
    }
  }

  function listen(target, event, handler, options = {}) {
    target.addEventListener(event, handler, { ...options, signal: events.signal });
    listenerCount++;
  }
  function restoreStyles() {
    for (const [node, style] of originalStyles) {
      if (style === null) node.removeAttribute('style'); else node.setAttribute('style', style);
      node.classList.remove('is-atlas-flipping');
    }
  }
  function stop() {
    if (animation) {
      if (animation.isActive()) interruptions++;
      animation.kill();
      animation = undefined;
    }
    gsap?.killTweensOf(nodes);
    restoreStyles();
    atlas.classList.remove('is-atlas-moving');
  }
  function apply(key) {
    selected = key;
    atlas.dataset.selected = key;
    for (const choice of choices) {
      const active = choice.dataset.atlasChoice === key;
      choice.setAttribute('aria-expanded', String(active));
      choice.classList.toggle('is-selected', active);
    }
    for (const panel of panels) {
      const active = panel.dataset.atlasPanel === key;
      panel.hidden = !active;
      panel.inert = !active;
      panel.setAttribute('aria-hidden', String(!active));
    }
    const panel = panels.find(node => node.dataset.atlasPanel === key);
    if (status) status.textContent = panel.querySelector('h3').textContent + ': ' + panel.querySelectorAll('[data-atlas-guide]').length + ' published guides.';
    return panel;
  }
  async function loadEngine() {
    if (gsap || disposed || !canMove()) return;
    engine ||= Promise.all([import('gsap'), import('gsap/Flip')]);
    try {
      const [core, plugin] = await engine;
      if (disposed) return;
      gsap = core.default;
      Flip = plugin.Flip;
      gsap.registerPlugin(Flip);
    } catch { engine = undefined; }
  }
  async function select(key, animate = false, hash = false) {
    if (disposed || !choices.some(node => node.dataset.atlasChoice === key)) return;
    const ticket = ++revision;
    pending = key;
    const next = panels.find(node => node.dataset.atlasPanel === key);
    const image = next.querySelector('img');
    // Keep the current picture visible until an intentionally selected picture is decoded.
    if (animate && canMove() && image && !image.complete) {
      atlas.setAttribute('aria-busy', 'true');
      try { await image.decode(); } catch { /* The guide remains usable on an image error. */ }
    }
    if (disposed || ticket !== revision) return;
    atlas.removeAttribute('aria-busy');
    pending = undefined;
    if (selected === key) {
      if (!animate || !canMove()) stop();
      if (hash) history.replaceState(history.state, '', '#atlas-' + key);
      return;
    }
    const previous = panels.find(node => node.dataset.atlasPanel === selected);
    const move = animate && canMove() && gsap && previous;
    // Kill without completing: record the current rendered geometry before retargeting.
    animation?.kill();
    if (animation) interruptions++;
    animation = undefined;
    const state = move ? Flip.getState(parts(previous), { simple: true }) : null;
    stop();
    apply(key);
    if (hash) history.replaceState(history.state, '', '#atlas-' + key);
    if (move) {
      starts++;
      atlas.classList.add('is-atlas-moving');
      animation = Flip.from(state, {
        targets: parts(next), scale: true, simple: true, absolute: false,
        duration: .28, ease: 'power3.out', prune: true,
        onComplete() {
          if (ticket !== revision || disposed) return;
          completions++;
          animation = undefined;
          restoreStyles();
          atlas.classList.remove('is-atlas-moving');
        },
      });
    }
  }
  function settle() {
    const key = pending || selected;
    revision++;
    pending = undefined;
    atlas.removeAttribute('aria-busy');
    stop();
    apply(key);
  }
  const keyFromHash = () => choices.find(node => node.hash === location.hash)?.dataset.atlasChoice;
  for (const panel of panels) parts(panel).forEach((node, i) => node.setAttribute('data-flip-id', 'care-atlas-' + i));
  atlas.classList.add('is-ready');
  arrangeLeads();
  apply(keyFromHash() || choices[0].dataset.atlasChoice);
  listen(index, 'click', event => {
    const choice = event.target.closest('[data-atlas-choice]');
    if (!choice || !index.contains(choice) || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    select(choice.dataset.atlasChoice, event.detail > 0, true);
  });
  listen(index, 'keydown', event => {
    if (event.ctrlKey || event.metaKey || event.altKey) return;
    const choice = event.target.closest('[data-atlas-choice]');
    if (!choice) return;
    const at = choices.indexOf(choice);
    const offsets = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 };
    let target;
    if (event.key in offsets) target = choices[(at + offsets[event.key] + choices.length) % choices.length];
    else if (event.key === 'Home') target = choices[0];
    else if (event.key === 'End') target = choices.at(-1);
    else if (event.key === ' ') target = choice;
    if (!target) return;
    event.preventDefault();
    target.focus({ preventScroll: true });
    select(target.dataset.atlasChoice, false, true);
  });
  listen(index, 'pointerover', event => {
    if (event.target.closest('[data-atlas-choice]')) loadEngine();
  }, { passive: true });
  listen(stage, 'focusin', event => {
    settle();
    const target = event.target;
    requestAnimationFrame(() => {
      if (disposed || innerWidth > 700 || document.activeElement !== target) return;
      const dock = motionRoot.querySelector('.st-mobile-contact');
      const safeBottom = innerHeight - (dock?.getBoundingClientRect().height || 0) - 16;
      const rect = target.getBoundingClientRect();
      if (rect.bottom > safeBottom) scrollBy({ top: rect.bottom - safeBottom, behavior: 'instant' });
    });
  });
  listen(motionRoot, 'studio:motion', () => { settle(); if (nearby && canMove()) loadEngine(); });
  listen(preference, 'change', settle);
  listen(window, 'hashchange', () => { const key = keyFromHash(); if (key) select(key); });
  listen(window, 'pagehide', event => { if (event.persisted) settle(); else destroy(); });
  listen(window, 'pageshow', event => { if (event.persisted) settle(); });
  const visibility = new IntersectionObserver(entries => {
    nearby = entries.some(entry => entry.isIntersecting);
    if (nearby && canMove()) loadEngine();
  }, { rootMargin: '180px' });
  visibility.observe(atlas);
  cleanups.push(() => visibility.disconnect());
  const resize = new ResizeObserver(() => {
    const width = stage.clientWidth;
    if (Math.abs(width - observedWidth) > 1 || leadMobile !== (innerWidth <= 700)) { observedWidth = width; settle(); arrangeLeads(); }
  });
  resize.observe(stage);
  cleanups.push(() => resize.disconnect());
  function destroy() {
    if (disposed) return;
    disposed = true;
    revision++;
    stop();
    events.abort();
    listenerCount = 0;
    cleanups.forEach(cleanup => cleanup());
    leads.forEach(({ slot, link }) => { slot.append(link); slot.hidden = false; });
    for (const [node, id] of originalIds) {
      if (id === null) node.removeAttribute('data-flip-id'); else node.setAttribute('data-flip-id', id);
    }
    panels.forEach(panel => { panel.hidden = false; panel.inert = false; panel.removeAttribute('aria-hidden'); });
    choices.forEach(choice => { choice.removeAttribute('aria-expanded'); choice.classList.remove('is-selected'); });
    atlas.classList.remove('is-ready');
    atlas.removeAttribute('aria-busy');
    delete atlas.dataset.selected;
    if (status) status.textContent = '';
    controllers.delete(atlas);
    delete atlas.careAtlasController;
  }
  const controller = { destroy, snapshot: () => ({ selected, pending, disposed, starts, completions, interruptions,
    listeners: listenerCount, observerCount: disposed ? 0 : cleanups.length,
    engineLoaded: !!gsap, animationActive: !!animation?.isActive(), ownedTweens: gsap ? gsap.getTweensOf(nodes).length : 0 }) };
  controllers.set(atlas, controller);
  Object.defineProperty(atlas, 'careAtlasController', { value: controller, configurable: true });
  return controller;
}
