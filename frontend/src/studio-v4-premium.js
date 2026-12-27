const root = document.querySelector('[data-v4]');
if (root) {
  const events = new AbortController();
  const { signal } = events;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const fine = matchMedia('(min-width: 961px) and (hover: hover) and (pointer: fine)');
  const canMove = () => !reduced.matches && !root.classList.contains('is-paused') && !document.hidden;
  const cleanups = [];
  const listen = (node, name, fn) => node?.addEventListener(name, fn, { signal });
  const motion = new Map();
  const pendingMotion = new Map();
  let motionModule;
  const play = async (element, keyframes, duration = .28) => {
    if (!element || !canMove()) return;
    const request = Symbol();
    pendingMotion.set(element, request);
    motionModule ??= import('motion/mini').catch(() => null);
    const module = await motionModule;
    if (!module || !canMove() || pendingMotion.get(element) !== request || signal.aborted) return;
    pendingMotion.delete(element);
    motion.get(element)?.cancel();
    motion.set(element, module.animate(element, keyframes, { duration, ease: [.22,.68,.26,1] }));
  };
  const resetMotion = () => {
    motion.forEach(animation => animation.cancel());
    motion.clear();
    pendingMotion.clear();
  };

  const directory = root.querySelector('[data-v4-directory][data-premium-work]');
  if (directory) {
    let flip, gsapRef, loading, state, tween;
    const treatment = directory.dataset.premiumWork === 'treatments';
    const parts = () => [
      directory.querySelector('[data-v4-directory-preview]'),
      ...directory.querySelectorAll('[data-v4-directory-group]:not([hidden])'),
    ].filter(node => node?.getClientRects().length);
    const clearFlipProps = () => {
      if (!gsapRef) return;
      const targets = [
        directory.querySelector('[data-v4-directory-preview]'),
        ...directory.querySelectorAll('[data-v4-directory-group]'),
      ].filter(Boolean);
      gsapRef.set(targets, { clearProps: 'transform,width,height,left,top' });
    };
    const prepare = () => {
      if (!treatment || loading || !canMove() || !fine.matches) return;
      loading = Promise.all([import('gsap'), import('gsap/Flip')]).then(([{ default: gsap }, { Flip }]) => {
        if (!signal.aborted) { gsap.registerPlugin(Flip); gsapRef = gsap; flip = Flip; }
      }).catch(() => {});
    };
    listen(directory, 'pointerover', prepare);
    listen(directory, 'focusin', prepare);
    prepare();
    listen(directory, 'studio:directory-before', () => {
      tween?.kill();
      tween = undefined;
      clearFlipProps();
      state = flip && canMove() && fine.matches ? flip.getState(parts()) : undefined;
    });
    listen(directory, 'studio:directory-after', ({ detail }) => {
      const heading = directory.querySelector('[data-v4-directory-group]:not([hidden]) h2');
      if (state && detail.animate) {
        tween = flip.from(state, {
          targets: parts(), duration: .42, scale: false, simple: true, ease: 'power3.out', prune: true,
          onComplete: () => { tween = undefined; clearFlipProps(); },
        });
      }
      if (detail.animate) play(heading, { clipPath: ['inset(0 35% 0 0)', 'inset(0)'] }, .36);
      state = undefined;
    });
    const finishFlip = () => { tween?.kill(); tween = undefined; clearFlipProps(); };
    listen(root, 'studio:motion', finishFlip);
    listen(reduced, 'change', finishFlip);
    listen(fine, 'change', finishFlip);
    cleanups.push(finishFlip);
  }

  const home = root.querySelector('[data-premium-work="home"]');
  if (home) {
    const control = home.querySelector('[data-v12-scroll]');
    let stopScroll, requested = false, ticket = 0;
    function suspendScroll() {
      ticket++;
      stopScroll?.();
      stopScroll = undefined;
      control?.setAttribute('aria-pressed', 'false');
    }
    async function reconcile() {
      if (control) control.hidden = !fine.matches || reduced.matches;
      if (!requested || !canMove() || !fine.matches) {
        suspendScroll();
        return;
      }
      if (stopScroll) return;
      const pending = ++ticket;
      try {
        const [{ default: gsap }, { startEditorialScroll }] = await Promise.all([
          import('gsap'), import('./editorial-scroll.js'),
        ]);
        if (pending !== ticket || signal.aborted || !canMove() || !fine.matches) return;
        stopScroll = startEditorialScroll(gsap);
        control.setAttribute('aria-pressed', 'true');
      } catch {
        requested = false;
        suspendScroll();
      }
    }
    listen(control, 'click', () => { requested = !requested; reconcile(); });
    listen(root, 'studio:motion', reconcile);
    listen(fine, 'change', reconcile);
    listen(reduced, 'change', reconcile);
    listen(document, 'visibilitychange', reconcile);
    listen(window, 'pageshow', reconcile);
    listen(window, 'pagehide', suspendScroll);
    cleanups.push(suspendScroll);
    reconcile();
  }

  const doctor = root.querySelector('[data-premium-work="doctor"]');
  if (doctor) {
    const toc = root.querySelector('.v4-physician-contents');
    const chapters = [...toc.querySelectorAll('a[href^="#"]')].map(link => [link, document.getElementById(link.hash.slice(1))])
      .filter(([, section]) => section);
    const update = () => {
      const boundary = Math.max(120, innerHeight * .32);
      const active = chapters.findLast(([, section]) => section.getBoundingClientRect().top <= boundary) || chapters[0];
      for (const [link] of chapters) {
        if (active?.[0] === link) link.setAttribute('aria-current', 'location');
        else link.removeAttribute('aria-current');
      }
    };
    let frame = 0;
    const schedule = () => {
      if (!frame) frame = requestAnimationFrame(() => { frame = 0; update(); });
    };
    window.addEventListener('scroll', schedule, { passive: true, signal });
    listen(window, 'resize', schedule);
    listen(window, 'hashchange', schedule);
    listen(window, 'pageshow', schedule);
    cleanups.push(() => cancelAnimationFrame(frame));
    update();
    if (scrollY === 0 && !location.hash && fine.matches) {
      play(doctor.querySelector('h1'), { transform: ['translateY(13px)', 'translateY(0)'] }, .64);
      play(doctor.querySelector('figcaption'), { clipPath: ['inset(0 65% 0 0)', 'inset(0)'] }, .52);
    }
  }

  const material = root.querySelector('[data-premium-work="material"]');
  const currentChapter = root.querySelector('[data-reading-current]');
  if (currentChapter) {
    let title = currentChapter.textContent;
    const chapter = new MutationObserver(() => {
      if (title === currentChapter.textContent) return;
      title = currentChapter.textContent;
      play(currentChapter, { transform: ['translateY(3px)', 'translateY(0)'], opacity: [.78, 1] }, .24);
    });
    chapter.observe(currentChapter, { childList: true });
    cleanups.push(() => chapter.disconnect());
  }

  if (material) {
    let dispose;
    const load = async () => {
      if (!material.open) { dispose?.(); dispose = undefined; return; }
      const { mountPaper } = await import('./studio-v4-premium-paper.js');
      if (material.open && !dispose && !signal.aborted) dispose = mountPaper(material, canMove);
    };
    listen(material, 'toggle', () => load().catch(() => {}));
    cleanups.push(() => dispose?.());
  }

  const sampler = root.querySelector('[data-v12-journal-sampler]');
  if (sampler) {
    let dispose;
    const load = async () => {
      if (!sampler.open || dispose) return;
      const { mountJournalSampler } = await import('./studio-v4-premium-journal.jsx');
      if (sampler.open && !dispose && !signal.aborted) dispose = mountJournalSampler(sampler, canMove);
    };
    listen(sampler, 'toggle', () => load().catch(() => {}));
    cleanups.push(() => dispose?.());
  }

  listen(root, 'studio:motion', resetMotion);
  listen(reduced, 'change', resetMotion);
  listen(window, 'pagehide', event => {
    if (event.persisted) return;
    events.abort();
    resetMotion();
    cleanups.forEach(dispose => dispose());
  });
}
