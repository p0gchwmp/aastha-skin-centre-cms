import gsap from 'gsap';

export function mountCreativeMotion(root) {
  const abort = new AbortController();
  const { signal } = abort;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const finePointer = matchMedia('(hover: hover) and (pointer: fine)');
  const print = matchMedia('print');
  const canMove = () => !reduced.matches && !print.matches && !root.classList.contains('is-paused') && !document.hidden;
  const context = gsap.context(() => {}, root);
  const animate = (target, from, to) => {
    if (!target || !canMove()) return;
    gsap.killTweensOf(target);
    context.add(() => gsap.fromTo(target, from, { ...to, clearProps: Object.keys(from).join(',') }));
  };

  const opening = root.querySelector('.v4-opening');
  if (opening && !root.hasAttribute('data-v4-release') && !scrollY && !location.hash) {
    animate(opening.querySelector('h1'), { y: 14 }, { y: 0, duration: .72, ease: 'power3.out' });
    animate(opening.querySelector('.v4-opening-portrait img'), { clipPath: 'inset(4% 0 0 0)' },
      { clipPath: 'inset(0% 0 0 0)', duration: .83, ease: 'power3.out' });
  }

  const atlas = root.querySelector('[data-st-atlas]');
  const atlasObserver = atlas && new MutationObserver(() => {
    const panel = atlas.querySelector('[data-atlas-panel]:not([hidden])');
    animate(panel?.querySelector('figure img'), { clipPath: 'inset(0 6% 0 0)', scale: 1.03 },
      { clipPath: 'inset(0 0% 0 0)', scale: 1, duration: .48, ease: 'power3.out' });
  });
  atlasObserver?.observe(atlas, { attributes: true, attributeFilter: ['data-selected'] });

  const journal = root.querySelector('.v4-journal-covers');
  const featuredCover = journal?.querySelector('.v4-story-cover');
  const entered = entries => {
    if (!entries.some(entry => entry.isIntersecting) || !canMove()) return;
    animate(featuredCover, { clipPath: 'inset(0 0 9% 0)' },
      { clipPath: 'inset(0 0 0% 0)', duration: .66, ease: 'power3.out' });
    viewport.disconnect();
  };
  const viewport = featuredCover && new IntersectionObserver(entered, { threshold: .28 });
  if (featuredCover) viewport.observe(featuredCover);

  const proof = root.querySelector('[data-v4-scroll-proof]');
  let destroyScroll;
  let request = 0;
  const stopScroll = () => {
    request += 1;
    destroyScroll?.();
    destroyScroll = undefined;
    proof?.setAttribute('aria-pressed', 'false');
  };
  const reconcile = () => {
    if (!canMove()) {
      context.revert();
      stopScroll();
    }
    if (proof) proof.hidden = !(finePointer.matches && canMove());
    if (!finePointer.matches && destroyScroll) stopScroll();
  };
  proof?.addEventListener('click', async () => {
    if (destroyScroll) {
      stopScroll();
      return;
    }
    if (!canMove() || !finePointer.matches) return;
    const pending = ++request;
    try {
      const { startEditorialScroll } = await import('./editorial-scroll.js');
      if (signal.aborted || pending !== request || !canMove() || !finePointer.matches) return;
      destroyScroll = startEditorialScroll(gsap);
      proof.setAttribute('aria-pressed', 'true');
    } catch {
      stopScroll();
    }
  }, { signal });

  root.addEventListener('studio:motion', reconcile, { signal });
  for (const media of [reduced, print, finePointer]) media.addEventListener('change', reconcile, { signal });
  document.addEventListener('visibilitychange', reconcile, { signal });
  window.addEventListener('pagehide', event => {
    stopScroll();
    if (event.persisted) return;
    abort.abort();
    atlasObserver?.disconnect();
    viewport?.disconnect();
    context.revert();
  }, { signal });
  reconcile();
}
