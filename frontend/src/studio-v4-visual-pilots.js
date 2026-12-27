// Artwork owns motion only. Wagtail directory selection, guide links and booking keep their owners.
const mounted = new WeakMap();
export async function mountVisualPilots(root, canMove) {
  if (mounted.has(root)) return mounted.get(root);
  const abort = new AbortController(), signal = abort.signal;
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  const hosts = [...root.querySelectorAll('[data-v8-pilot]')];
  const exhibition = hosts.find(h => h.dataset.v8Pilot === 'exhibition');
  const premiumExhibition = exhibition?.closest('[data-premium-work="home"]');
  const discovery = hosts.find(h => h.dataset.v8Pilot === 'discovery');
  const medical = hosts.find(h => h.dataset.v8Pilot === 'medical');
  const dialog = medical?.querySelector('[data-v9-medical-dialog]');
  const dialogImage = dialog?.querySelector('img');
  const button = medical?.querySelector('[data-v8-detail]');
  const studyStage = discovery?.querySelector('[data-v9-study-stage]');
  const collectionPlate = discovery?.querySelector('[data-v20-collection-plate]');
  const study = discovery?.querySelector('[data-v9-study]');
  const companion = discovery?.querySelector('[data-v9-companion]');
  const targets = hosts.flatMap(h => [...h.querySelectorAll('img')]);
  const revisions = new WeakMap(), nativeStates = new WeakMap(), tweens = new Map();
  let disposed = false, gsap, engineLoad, observer, raf = 0, top = 0, height = 1, travel = 0, selected = null, detail = false;
  let artToken = 0, artReady = true, signature = '';
  const image = host => host?.matches('img') ? host : host?.querySelector('[data-v8-collage],img');
  const stop = () => { tweens.forEach(t => t.kill()); tweens.clear(); };
  const engine = () => engineLoad ||= import('gsap').then(module => {
    if (!disposed) {
      gsap = module.gsap;
      targets.forEach(target => {
        const state = nativeStates.get(target);
        if (state) gsap.set(target, { x: 0, y: 0, ...state });
      });
    }
    return gsap;
  }).catch(() => null);
  const clearInline = target => {
    if (!target) return;
    if (gsap) gsap.killTweensOf(target);
    for (const property of ['transform', 'clip-path', 'opacity']) target.style.removeProperty(property);
    nativeStates.delete(target);
  };
  const set = (host, values, animate) => {
    if (disposed || !host) return;
    const target = image(host), revision = (revisions.get(target) || 0) + 1;
    revisions.set(target, revision);
    if (!gsap) {
      if (animate && canMove()) engine().then(() => { if (!disposed && revisions.get(target) === revision) set(host, values, !!gsap && canMove()); });
      else {
        nativeStates.set(target, values);
        target.style.transform = `translate(calc(${values.xPercent || 0}% + ${values.x || 0}px),calc(${values.yPercent || 0}% + ${values.y || 0}px)) scale(${values.scale ?? 1})`;
        if (values.clipPath) target.style.clipPath = values.clipPath;
        if (values.opacity !== undefined) target.style.opacity = values.opacity;
      }
      return;
    }
    tweens.get(target)?.kill(); tweens.delete(target); gsap.killTweensOf(target);
    if (animate && canMove()) {
      const tween = gsap.to(target, {
        ...values, duration: .45, ease: 'power3.out', overwrite: true,
        onComplete: () => { tweens.delete(target); clearInline(target); }
      });
      tweens.set(target, tween);
    } else gsap.set(target, values);
  };
  const settle = () => { clearInline(study); clearInline(companion); };
  const load = async spec => {
    if (!spec) return;
    const img = new Image(); img.sizes = '(max-width: 700px) 90vw, 34vw'; img.srcset = spec.srcset; img.src = spec.src;
    await img.decode();
  };
  const frame = animate => {
    if (!discovery) return;
    const state = selected || { key: 'collection', full: true, label: 'Treatment collection' };
    const key = state.full ? 'collection' : state.key;
    const next = JSON.stringify([key, state.label, state.study?.src, state.companion?.src]);
    if (next === signature) { if (artReady) settle(); return; }
    signature = next;
    const token = ++artToken;
    artReady = false;
    settle();
    if (key === 'collection' || !state.study) {
      if (collectionPlate) collectionPlate.hidden = false;
      if (studyStage) { studyStage.hidden = true; delete studyStage.dataset.hasCompanion; }
      if (study) study.hidden = true;
      if (companion) companion.hidden = true;
      discovery.dataset.artTheme = 'collection';
      delete discovery.dataset.artPending;
      artReady = true;
      return;
    }
    discovery.dataset.artPending = '';
    Promise.all([load(state.study), load(state.companion)]).then(() => {
      if (disposed || token !== artToken) return;
      if (collectionPlate) collectionPlate.hidden = true;
      if (study) {
        study.sizes = '(max-width: 700px) 90vw, 34vw';
        study.srcset = state.study.srcset;
        study.src = state.study.src;
        study.alt = state.study.alt;
        study.style.objectPosition = state.study.pos || '50% 50%';
        study.hidden = false;
      }
      if (companion) {
        if (state.companion) {
          companion.sizes = '(max-width: 700px) 45vw, 18vw';
          companion.srcset = state.companion.srcset;
          companion.src = state.companion.src;
          companion.alt = state.companion.alt;
          companion.hidden = false;
        } else {
          companion.hidden = true;
          companion.removeAttribute('src');
          companion.removeAttribute('srcset');
        }
      }
      if (studyStage) {
        studyStage.hidden = false;
        if (state.companion) studyStage.dataset.hasCompanion = 'true';
        else delete studyStage.dataset.hasCompanion;
      }
      discovery.dataset.artTheme = key;
      delete discovery.dataset.artPending;
      artReady = true;
      if (animate && canMove() && discovery.getClientRects().length) {
        set(study, { opacity: .45, xPercent: 0, yPercent: 0, scale: 1.02 }, false);
        if (state.companion) set(companion, { opacity: .45, xPercent: 0, yPercent: 0, scale: 1.02 }, false);
        set(study, { opacity: 1, xPercent: 0, yPercent: 0, scale: 1 }, true);
        if (state.companion) set(companion, { opacity: 1, xPercent: 0, yPercent: 0, scale: 1 }, true);
      } else settle();
    }).catch(() => {
      if (!disposed && token === artToken) {
        artReady = true;
        delete discovery.dataset.artPending;
        if (collectionPlate) collectionPlate.hidden = false;
        if (studyStage) { studyStage.hidden = true; delete studyStage.dataset.hasCompanion; }
        if (study) study.hidden = true;
        if (companion) companion.hidden = true;
        discovery.dataset.artTheme = 'collection';
      }
    });
  };
  const scroll = () => {
    raf = 0; if (!exhibition || !gsap || disposed) return;
    const p = Math.max(0, Math.min(1, (scrollY + innerHeight - top) / (height + innerHeight)));
    const active = canMove() && innerWidth > 700;
    set(exhibition, {
      x: active ? -travel * p : 0, xPercent: 0, yPercent: 0,
      scale: active && premiumExhibition ? 1.14 - .12 * p : 1, clipPath: 'inset(0)'
    }, false);
    if (premiumExhibition) {
      exhibition.style.setProperty('--exhibit-progress', active ? p : 0);
      exhibition.style.setProperty('--exhibit-depth', active ? Math.sin(p * Math.PI) : 0);
    }
  };
  const requestScroll = () => { if (!raf && !disposed) raf = requestAnimationFrame(scroll); };
  const measure = () => {
    if (exhibition) {
      top = exhibition.getBoundingClientRect().top + scrollY;
      height = exhibition.offsetHeight;
      travel = Math.max(0, image(exhibition).offsetWidth - exhibition.querySelector('.v8-panorama-window').clientWidth);
    }
    requestScroll();
  };
  const sync = () => {
    stop(); frame(false);
    if (dialog?.open) set(dialogImage, { opacity: 1, scale: 1 }, false);
    if (exhibition && canMove() && !gsap) engine().then(requestScroll);
    requestScroll();
  };
  const controller = {
    snapshot: () => ({
      disposed, hosts: hosts.length, tweens: [...tweens.values()].filter(t => t.isActive()).length,
      frame: raf, selected, detail, artReady, artTheme: discovery?.dataset.artTheme, travel, gsapReady: !!gsap
    }),
    destroy: () => {
      if (disposed) return; disposed = true; ++artToken; abort.abort(); preference.removeEventListener('change', sync); observer?.disconnect(); cancelAnimationFrame(raf); raf = 0; stop();
      targets.forEach(clearInline);
      if (premiumExhibition) for (const property of ['--exhibit-progress', '--exhibit-depth']) exhibition.style.removeProperty(property);
      if (dialog?.open) dialog.close(); if (button) { button.hidden = true; button.setAttribute('aria-expanded', 'false'); }
      mounted.delete(root); delete root.visualPilotsController;
    }
  };
  mounted.set(root, controller); root.visualPilotsController = controller;
  root.addEventListener('studio:motion', sync, { signal }); preference.addEventListener('change', sync);
  window.addEventListener('pagehide', e => { if (!e.persisted) controller.destroy(); }, { signal });
  if (discovery) {
    const preview = discovery.closest('[data-v4-directory-preview]');
    selected = preview.guideArtSelection || { key: 'collection', full: true, label: 'Treatment collection' };
    preview.addEventListener('studio:guide-preview', e => { selected = e.detail; frame(e.detail.animate); }, { signal });
  }
  if (button && dialog) {
    button.hidden = false;
    button.addEventListener('click', () => {
      dialogImage.srcset = dialogImage.dataset.srcset; dialogImage.src = dialogImage.dataset.src;
      dialog.showModal(); detail = true; button.setAttribute('aria-expanded', 'true');
      if (canMove()) set(dialogImage, { opacity: .5, scale: .96 }, false);
      set(dialogImage, { opacity: 1, scale: 1 }, canMove());
    }, { signal });
    dialog.querySelector('[data-v9-medical-close]').addEventListener('click', () => dialog.close(), { signal });
    dialog.addEventListener('close', () => { detail = false; button.setAttribute('aria-expanded', 'false'); set(dialogImage, { opacity: 1, scale: 1 }, false); if (button.isConnected) button.focus({ preventScroll: true }); }, { signal });
  }
  if (exhibition) {
    window.addEventListener('scroll', requestScroll, { passive: true, signal });
    window.addEventListener('resize', measure, { passive: true, signal });
    observer = new IntersectionObserver(entries => { if (entries.some(entry => entry.isIntersecting)) measure(); }, { rootMargin: '100px' });
    observer.observe(exhibition);
  }
  if (exhibition && canMove()) await engine();
  if (disposed) return controller;
  sync(); measure();
  return controller;
}
