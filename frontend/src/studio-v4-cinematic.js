export async function mountCinematicCollection(scene, root, canMove) {
  let gsap;
  let ScrollTrigger;
  let engine;
  const region = scene.querySelector('.st-folio-scroll');
  const stage = scene.querySelector('.st-folio-stage');
  const sheets = [...scene.querySelectorAll('[data-folio-sheet]')];
  const premium = Boolean(scene.closest('[data-premium-work="home"]'));
  const control = scene.querySelector('[data-folio-spread]');
  const label = control.querySelector('span');
  const controls = scene.querySelector('.v5-collection-controls');
  const status = controls.querySelector('[data-v5-sheet-status]');
  const previous = controls.querySelector('[data-v5-sheet-prev]');
  const next = controls.querySelector('[data-v5-sheet-next]');
  const desktop = matchMedia('(min-width: 1101px)');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let trigger;
  let paused = false;
  let geometry = [];
  let frame;
  let disposed = false;

  function flat() {
    if (gsap) gsap.set(sheets, { clearProps: 'transform' });
    if (premium) scene.style.removeProperty('--folio-depth');
  }

  function pose(progress) {
    if (paused || !canMove() || region.contains(document.activeElement)) {
      flat();
      return;
    }
    if (premium) scene.style.setProperty('--folio-depth', String(Math.sin(progress * Math.PI)));
    for (const [index, sheet] of sheets.entries()) {
      const stack = geometry[index];
      // The first three readable sheets descend, gather, then reopen as a complete set.
      const gather = Math.max(0, Math.min(1, progress / .43));
      const settle = Math.max(0, Math.min(1, (progress - .43) / .57));
      const gathered = Math.sin(gather * Math.PI / 2) * (1 - settle * settle * (3 - 2 * settle));
      const arrival = (1 - gather) * (index < 3 ? 55 + index * 32 : 150 + index * 12);
      gsap.set(sheet, {
        x: stack.x * gathered,
        y: stack.y * gathered + arrival * (1 - settle),
        rotation: (index - 2.5) * 3.2 * gathered,
        ...(premium ? { rotationX: (index % 2 ? -1 : 1) * gathered * 10, z: gathered * index * 8 } : {}),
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
    const active = desktop.matches && canMove() && !!gsap;
    control.hidden = !active;
    controls.hidden = desktop.matches;
    control.setAttribute('aria-pressed', String(paused));
    label.textContent = paused ? 'Resume collection motion' : 'Pause collection motion';
    if (!active || disposed) return;

    scene.classList.add('is-cinematic-active');
    const bounds = stage.getBoundingClientRect();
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

  function updateRail() {
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(() => {
      const closest = sheets.reduce((best, sheet, index) =>
        Math.abs(sheet.offsetLeft - region.scrollLeft) < Math.abs(sheets[best].offsetLeft - region.scrollLeft)
          ? index : best, 0);
      status.textContent = (closest + 1) + ' of ' + sheets.length + ' guides';
      previous.disabled = region.scrollLeft < 2;
      next.disabled = region.scrollLeft + region.clientWidth >= region.scrollWidth - 3;
    });
  }

  function move(direction) {
    const width = sheets[1] ? sheets[1].offsetLeft - sheets[0].offsetLeft : region.clientWidth;
    region.scrollBy({ left: direction * width, behavior: canMove() ? 'smooth' : 'instant' });
  }

  control.addEventListener('click', () => { paused = !paused; sync(); });
  previous.addEventListener('click', () => move(-1));
  next.addEventListener('click', () => move(1));
  region.addEventListener('scroll', updateRail, { passive: true });
  region.addEventListener('focusin', flat);
  region.addEventListener('focusout', event => {
    if (!region.contains(event.relatedTarget) && trigger) pose(trigger.progress);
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
  root.addEventListener('studio:motion', reconcile);
  desktop.addEventListener('change', reconcile);
  reduced.addEventListener('change', reconcile);
  window.addEventListener('resize', reconcile);
  window.addEventListener('pagehide', event => {
    if (event.persisted) return;
    disposed = true;
    trigger?.kill();
    cancelAnimationFrame(frame);
    flat();
    root.removeEventListener('studio:motion', reconcile);
    desktop.removeEventListener('change', reconcile);
    reduced.removeEventListener('change', reconcile);
    window.removeEventListener('resize', reconcile);
  });
  await document.fonts.ready;
  if (!scene.isConnected || disposed) return;
  scene.classList.add('has-cinematic-controls');
  reconcile();
}
