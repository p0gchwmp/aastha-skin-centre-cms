import { scroll } from 'motion';

export function mountCollection(scene, root, canMove) {
  const region = scene.querySelector('.st-folio-scroll');
  const sheets = [...region.querySelectorAll('[data-folio-sheet]')];
  const control = scene.querySelector('[data-folio-spread]');
  const label = control.querySelector('span');
  const wide = matchMedia('(min-width: 1101px)');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let stop;
  let paused = false;

  function reset() {
    stop?.();
    stop = undefined;
    sheets.forEach(sheet => sheet.style.removeProperty('transform'));
  }

  function sync() {
    reset();
    const available = wide.matches && canMove();
    control.hidden = !available;
    control.setAttribute('aria-pressed', String(paused));
    label.textContent = paused ? 'Restore sheet motion' : 'Keep sheets still';
    if (!available || paused || region.contains(document.activeElement)) return;

    stop = scroll(progress => {
      sheets.forEach((sheet, index) => {
        const remaining = Math.max(0, 1 - progress * (1.5 - index * .075));
        const easing = remaining * remaining;
        const side = index % 3 - 1;
        sheet.style.transform = easing > 0
          ? `translate(${side * 14 * easing}px, ${(34 + index * 3) * easing}px) rotate(${side * 1.5 * easing}deg)`
          : '';
      });
    }, { target: region, offset: ['start 95%', 'start 28%'] });
  }

  control.addEventListener('click', () => { paused = !paused; sync(); });
  region.addEventListener('focusin', reset);
  region.addEventListener('focusout', event => { if (!region.contains(event.relatedTarget)) sync(); });
  root.addEventListener('studio:motion', sync);
  wide.addEventListener('change', sync);
  reduced.addEventListener('change', sync);
  window.addEventListener('pagehide', event => {
    if (event.persisted) return;
    reset();
    wide.removeEventListener('change', sync);
    reduced.removeEventListener('change', sync);
    root.removeEventListener('studio:motion', sync);
  });
  sync();
}
