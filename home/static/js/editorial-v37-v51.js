/* V5.1: native scroll turns the care line into a two-step published-page guide. */
(() => {
  const root = document.querySelector('[data-v51]');
  if (!root) return;
  const stage = root.querySelector('[data-v5-discovery]');
  const field = root.querySelector('[data-v5-field]');
  const words = [...root.querySelectorAll('[data-v5-concern]')];
  const paths = [...root.querySelectorAll('[data-v5-path]')];
  const reading = root.querySelector('[data-v5-reading]');
  const back = root.querySelector('[data-v5-back]');
  const status = root.querySelector('[data-v5-status]');
  const toggle = root.querySelector('[data-v5-motion]');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const desktop = matchMedia('(min-width: 1000px)');
  let selected = null;
  let paused = false;
  let frame = 0;
  let origins = [];
  let revealAll = false;

  const canMove = () => desktop.matches && !reduced.matches && !paused && !revealAll && !selected;
  const resetTransforms = () => words.forEach(word => { word.style.transform = ''; });
  const measure = () => {
    resetTransforms();
    let cursor = 0;
    const fieldBounds = field.getBoundingClientRect();
    origins = words.map(word => {
      const bounds = word.getBoundingClientRect();
      const start = {x: cursor - (bounds.left - fieldBounds.left), y: 16 - (bounds.top - fieldBounds.top)};
      cursor += word.offsetWidth + 56;
      return start;
    });
  };
  const paint = () => {
    frame = 0;
    if (!canMove()) { resetTransforms(); return; }
    const rect = stage.getBoundingClientRect();
    // Native scrolling, no wheel/touch interception or artificial scroll speed.
    // Resolve while entering the viewport, beside the departing cover.
    // The bridge uses normal page flow, without a blank pinned scroll reserve.
    const progress = Math.max(0, Math.min(1, (innerHeight * .65 - rect.top) / 300));
    const eased = 1 - Math.pow(1 - progress, 3);
    words.forEach((word, i) => {
      const origin = origins[i];
      if (origin) word.style.transform = `translate3d(${origin.x * (1-eased)}px, ${origin.y * (1-eased)}px, 0)`;
    });
  };
  const requestPaint = () => { if (!frame) frame = requestAnimationFrame(paint); };
  const configure = () => {
    const enabled = desktop.matches && !reduced.matches && !revealAll && !paused && !selected;
    stage.toggleAttribute('data-v5-choreography', enabled);
    toggle.hidden = !(desktop.matches && !reduced.matches);
    measure(); requestPaint();
  };

  words.forEach(word => word.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button > 0) return;
    const path = paths.find(item => item.dataset.v5Path === word.dataset.v5Concern);
    if (!path) return; // A real link remains the failure/no-JS path.
    event.preventDefault();
    const from = word.getBoundingClientRect();
    selected = word;
    revealAll = true;
    resetTransforms();
    stage.dataset.v5Focused = word.dataset.v5Concern;
    words.forEach(item => { item.hidden = item !== word; item.setAttribute('aria-expanded',String(item === word)); });
    paths.forEach(item => { item.hidden = item !== path; });
    reading.hidden = false;
    status.textContent = `${word.querySelector('.v51-topic > span').textContent.trim()}: choose a published guide or request a consultation.`;
    configure();
    const to = word.getBoundingClientRect();
    // A single occasional state transition; keyboard and reduced motion are instant.
    if (!reduced.matches && event.detail > 0) {
      word.getAnimations().forEach(animation => animation.cancel());
      word.animate([
        {transform:`translate(${from.left-to.left}px,${from.top-to.top}px)`},
        {transform:'translate(0,0)'},
      ], {duration:240,easing:'cubic-bezier(.23,1,.32,1)'});
    }
    back.focus({preventScroll:true});
  }));

  back.addEventListener('click', () => {
    const previous = selected;
    selected = null;
    delete stage.dataset.v5Focused;
    words.forEach(word => { word.hidden = false; word.setAttribute('aria-expanded','false'); });
    paths.forEach(path => { path.hidden = true; });
    reading.hidden = true;
    status.textContent = 'All concerns. Choose what’s on your mind.';
    resetTransforms();
    configure();
    previous?.focus({preventScroll:true});
  });
  toggle.addEventListener('click', () => {
    paused = !paused;
    revealAll = paused;
    toggle.setAttribute('aria-pressed',String(paused));
    toggle.textContent = paused ? 'Resume motion' : 'Pause motion';
    configure();
  });
  field.addEventListener('focusin', event => {
    // Pointer focus must not move a target between pointerdown and pointerup.
    if (event.target.matches(':focus-visible')) { revealAll = true; resetTransforms(); configure(); }
  });
  root.querySelectorAll('[data-v5-explore]').forEach(link => link.addEventListener('click', () => {
    revealAll = true;
    resetTransforms();
    configure();
    root.querySelector('.v5-mobile-menu')?.removeAttribute('open');
  }));
  // Only sample geometry inside this section; no perpetual animation loop.
  const observer = new IntersectionObserver(entries => {
    if (entries[0].isIntersecting) window.addEventListener('scroll',requestPaint,{passive:true});
    else window.removeEventListener('scroll',requestPaint);
    requestPaint();
  });
  observer.observe(stage);
  window.addEventListener('resize',configure,{passive:true});
  reduced.addEventListener('change',configure);
  desktop.addEventListener('change',configure);
  document.fonts.ready.then(configure);
})();
