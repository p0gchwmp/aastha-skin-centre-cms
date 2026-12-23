export async function mountCinematicCollection(scene, root, canMove) {
  let gsap;
  let ScrollTrigger;
  let engine;
  const region = scene.querySelector('.st-folio-scroll');
  const stage = scene.querySelector('.st-folio-stage');
  const sheets = [...scene.querySelectorAll('[data-folio-sheet]')];
  const grid = stage.querySelector('.st-folio-sheets');
  const sheetIndex = scene.querySelector('[data-sheet-index]');
  const sheetButtons = [...(sheetIndex?.querySelectorAll('[data-sheet-target]') || [])];
  const sequence = scene.querySelector('[data-collection-sequence]');
  const phases = [...(sequence?.querySelectorAll('[data-collection-phase]') || [])];
  const events = new AbortController();
  const { signal } = events;
  const listen = (target, event, fn, options={}) => target?.addEventListener(event, fn, {...options,signal});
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
  const focusInSheet = () => sheets.some(sheet => sheet.contains(document.activeElement));

  function indicatePhase(progress) {
    const index = progress < .22 ? 0 : progress < .72 ? 1 : 2;
    if (phaseIndex !== index) {
      phases.forEach((button, i) => button.setAttribute('aria-pressed', String(i === index)));
      phaseIndex = index;
    }
    sequence?.style.setProperty('--sequence-progress', String(progress));
  }

  function flat() {
    if (gsap) gsap.set(sheets, { clearProps: 'transform' });
    if (premium) scene.style.removeProperty('--folio-depth');
  }

  function pose(progress) {
    indicatePhase(progress);
    if (paused || !canMove() || focusInSheet()) {
      flat();
      return;
    }
    if (premium) scene.style.setProperty('--folio-depth', String(Math.sin(progress * Math.PI)));
    const gather = Math.min(1, progress / .43);
    for (const [index, sheet] of sheets.entries()) {
      const stack = geometry[index];
      // The upper row clears first, so the lower row can fan back into place.
      const release = premium ? .43 + (index < 3 ? index : index + 2) * .014 : .43;
      const settle = Math.max(0, Math.min(1, (progress - release) / (1 - release)));
      const gathered = Math.sin(gather * Math.PI / 2) * (1 - settle * settle * (3 - 2 * settle));
      const descent = index < 3 ? 42 + index * 26 : 104 + index * 16;
      const arrival = (1 - gather) ** 1.35 * descent;
      gsap.set(sheet, {
        x: stack.x * gathered,
        y: stack.y * gathered + arrival * (1 - settle),
        rotation: (index - 2.5) * 3.8 * gathered,
        ...(premium ? { rotationX: (index % 2 ? -1 : 1) * gathered * 8, z: gathered * index * 9 } : {}),
        scale: 1 + .035 * gathered,
        zIndex: index + 1,
      });
    }
  }

  function sync() {
    trigger?.kill();
    trigger = undefined;
    flat();
    scene.classList.remove('is-cinematic-active');
    // A locally paused collection is a normal, readable grid: do not leave a
    // long, empty sticky scroll stage, and keep the resume control available.
    const available = desktop.matches && canMove() && !!gsap;
    const active = available && !paused;
    control.hidden = !available;
    controls.hidden = !mobile.matches;
    if (sheetIndex) sheetIndex.hidden = !mobile.matches;
    if (sequence) sequence.hidden = !active;
    phaseIndex = -1;
    control.setAttribute('aria-pressed', String(paused));
    label.textContent = paused ? 'Resume collection motion' : 'Pause collection motion';
    if (!active || disposed) return;

    scene.classList.add('is-cinematic-active');
    const bounds = grid.getBoundingClientRect();
    geometry = sheets.map((sheet, index) => {
      const rect = sheet.getBoundingClientRect();
      return {
        x: bounds.width / 2 - (rect.left - bounds.left) - rect.width / 2 + (index - 2.5) * 17,
        y: bounds.height / 2 - (rect.top - bounds.top) - rect.height / 2 + (index - 2.5) * 10,
      };
    });
    trigger = ScrollTrigger.create({
      trigger: region,
      start: 'top 100px',
      end: 'bottom bottom',
      onUpdate: self => pose(self.progress),
      invalidateOnRefresh: true,
    });
    pose(trigger.progress);
  }

  function renderRail(index) {
    railIndex = index;
    const title = sheets[index]?.querySelector('.v4-sheet-index span:last-child')?.textContent.trim();
    status.textContent = (index + 1) + ' of ' + sheets.length + ' guides' + (title ? ' · ' + title : '');
    previous.disabled = index === 0;
    next.disabled = index === sheets.length - 1;
    sheetButtons.forEach((button,i) => {
      if (i === index) button.setAttribute('aria-current','true');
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
    },0);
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
    region.scrollTo({left, behavior: canMove() ? 'smooth' : 'instant'});
    railTimer = setTimeout(finishRail, 650);
  }

  listen(control, 'click', () => { paused = !paused; sync(); });
  listen(previous, 'click', () => selectSheet((railTarget ?? railIndex) - 1));
  listen(next, 'click', () => selectSheet((railTarget ?? railIndex) + 1));
  sheetButtons.forEach((button, index) => listen(button, 'click', () => selectSheet(index)));
  listen(sheetIndex,'keydown',event=>{
    const index=sheetButtons.indexOf(event.target);
    if(index<0)return;
    const target=event.key==='Home'?0:event.key==='End'?sheetButtons.length-1:
      event.key==='ArrowRight'?Math.min(sheetButtons.length-1,index+1):event.key==='ArrowLeft'?Math.max(0,index-1):-1;
    if(target<0)return;
    event.preventDefault();sheetButtons[target].focus({preventScroll:true});selectSheet(target);
  });
  phases.forEach(button => listen(button,'click',event=>{
    if (!trigger || !canMove() || paused) return;
    const value=Number(button.dataset.collectionPhase);
    // A real ScrollTrigger position, not an imitation or a second animation.
    window.scrollTo({top:Math.round(trigger.start+(trigger.end-trigger.start)*value),behavior:event.detail===0?'instant':'smooth'});
  }));
  listen(region, 'scroll', updateRail, { passive: true });
  listen(region, 'scrollend', finishRail, {passive:true});
  listen(region, 'pointerdown', finishRail, {passive:true});
  listen(region, 'wheel', finishRail, {passive:true});
  listen(region, 'focusin', () => { if (focusInSheet()) flat(); });
  listen(region, 'focusout', event => {
    if (!sheets.some(sheet=>sheet.contains(event.relatedTarget)) && trigger) requestAnimationFrame(()=>trigger && pose(trigger.progress));
  });
  const reconcile = async () => {
    if (desktop.matches && canMove() && !gsap && !disposed) {
      // Touch rails and reduced-motion visitors never need the desktop scroll engine.
      engine ||= Promise.all([import('gsap'), import('gsap/ScrollTrigger')]);
      try {
        const [core, plugin] = await engine;
        if (disposed) return;
        gsap = core.default;
        ScrollTrigger = plugin.ScrollTrigger;
        gsap.registerPlugin(ScrollTrigger);
      } catch {
        // Published links and the static image-led layout remain available on a loading failure.
        engine = undefined;
      }
    }
    if (disposed) return;
    sync();
    updateRail();
  };
  listen(root, 'studio:motion', () => { if (!canMove()) { finishRail(); region.scrollTo({left:region.scrollLeft,behavior:'instant'}); } reconcile(); });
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
