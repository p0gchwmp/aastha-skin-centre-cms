/** Care Edition enhancements. Published content and ordinary links lead every scene. */
import { animate, scroll } from 'motion';

const root = document.querySelector('[data-care-edition]');
if (root) {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const desktop = matchMedia('(min-width:1100px) and (min-height:800px)');
  const pause = root.querySelector('[data-motion-toggle]');
  const moving = () => !reduced.matches && pause.getAttribute('aria-pressed') !== 'true';
  const ease = [.22, 1, .36, 1];

  function setUpCareEdition() {
    const stage = root.querySelector('[data-care-folio]');
    const sheets = [...stage.querySelectorAll('[data-care-sheet]')];
    const rail = stage.querySelector('[data-care-sheets]');
    const previous = stage.querySelector('[data-care-prev]');
    const next = stage.querySelector('[data-care-next]');
    const status = stage.querySelector('[data-care-status]');
    let active = 0;
    let cleanup = [];
    let focused = false;
    let entrance;
    let played = false;
    const clear = () => {
      cleanup.splice(0).forEach(stop => stop());
      sheets.forEach(sheet => { sheet.style.transform = 'none'; });
    };
    const update = () => {
      previous.disabled = active === 0;
      next.disabled = active === sheets.length - 1;
      status.textContent = desktop.matches
        ? `${sheets.length} care sheets, all links available`
        : `${active + 1} of ${sheets.length} care sheets`;
    };
    const configure = () => {
      clear();
      const spatial = desktop.matches && !reduced.matches;
      stage.classList.toggle('is-care-choreographed', spatial);
      if (!moving()) {
        entrance?.cancel();
        root.querySelector('.care-cover-portrait').style.transform = 'none';
      }
      if (!spatial || !moving() || focused) return;
      sheets.forEach((sheet, index) => {
        const angle = [-3, 2, -2, 3][index];
        const settled = [0, 16, 0, 24][index];
        const animation = animate(sheet, {
          transform: [
            `translateY(${-60 - index * 12}px) rotate(${angle - 3}deg)`,
            `translateY(${settled}px) rotate(${angle}deg)`,
          ],
        }, { ease: 'linear' });
        const stop = scroll(animation, {
          target: stage,
          offset: [`${index * .07} start`, `${.24 + index * .07} start`],
        });
        cleanup.push(() => { stop(); animation.cancel(); });
      });
    };
    const move = (direction, event) => {
      active = Math.min(sheets.length - 1, Math.max(0, active + direction));
      if (stage.classList.contains('is-care-choreographed')) {
        focused = true;
        clear();
        sheets[active].querySelector('a').focus({ preventScroll: true });
      } else {
        rail.scrollTo({
          left: sheets[active].offsetLeft - rail.offsetLeft,
          behavior: moving() && event.detail ? 'smooth' : 'instant',
        });
      }
      update();
    };
    previous.hidden = next.hidden = false;
    previous.addEventListener('click', event => move(-1, event));
    next.addEventListener('click', event => move(1, event));
    stage.addEventListener('focusin', event => {
      const sheet = event.target.closest('[data-care-sheet]');
      if (!sheet) return;
      focused = true;
      clear();
      active = sheets.indexOf(sheet);
      update();
    });
    let frame = 0;
    rail.addEventListener('scroll', () => {
      if (frame || desktop.matches) return;
      frame = requestAnimationFrame(() => {
        frame = 0;
        const nearest = sheets.reduce((best, sheet, index) =>
          Math.abs(sheet.offsetLeft - rail.offsetLeft - rail.scrollLeft) <
          Math.abs(sheets[best].offsetLeft - rail.offsetLeft - rail.scrollLeft) ? index : best, 0);
        if (nearest !== active) { active = nearest; update(); }
      });
    }, { passive: true });
    const refresh = () => {
      configure();
      if (!played && moving()) {
        played = true;
        entrance = animate(root.querySelector('.care-cover-portrait'),
          { transform: ['translateY(18px) rotate(1deg)', 'translateY(0px) rotate(0deg)'] },
          { duration: .6, ease });
      }
    };
    new MutationObserver(refresh).observe(pause, { attributes: true, attributeFilter: ['aria-pressed'] });
    reduced.addEventListener('change', refresh);
    desktop.addEventListener('change', configure);
    window.addEventListener('pagehide', () => { clear(); entrance?.cancel(); });
    window.addEventListener('pageshow', event => { if (event.persisted) refresh(); });
    refresh();
    update();

    const atlas = root.querySelector('[data-atlas]');
    const selectionStatus = atlas.querySelector('[data-care-selection]');
    const announce = event => {
      const choice = event.target.closest('[data-concern]');
      if (!choice || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      const panel = atlas.querySelector(`[data-concern-panel="${atlas.dataset.selected}"]`);
      const count = panel.querySelectorAll('li a').length;
      selectionStatus.textContent = `${panel.querySelector('h3').textContent}. ${count} published guides.`;
    };
    atlas.addEventListener('click', announce);
    atlas.addEventListener('keydown', event => {
      if (['ArrowDown', 'ArrowUp', 'ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) announce(event);
    });
    atlas.querySelectorAll('[data-care-return]').forEach(link => link.addEventListener('click', event => {
      event.preventDefault();
      atlas.querySelector(`[data-concern="${atlas.dataset.selected}"]`).focus();
    }));
    const menu = root.querySelector('.ce-navigation');
    let pointer = false;
    let opening;
    menu.querySelector('summary').addEventListener('click', event => { pointer = event.detail > 0; });
    menu.addEventListener('toggle', () => {
      opening?.cancel();
      if (menu.open && pointer && moving()) {
        opening = animate(menu.querySelector('.ce-navigation-panel'),
          { transform: ['translateY(-8px)', 'translateY(0px)'], opacity: [.88, 1] },
          { duration: .18, ease });
      }
      pointer = false;
    });
  }
  if (root.dataset.ready === 'true') setUpCareEdition();
  else {
    const ready = new MutationObserver(() => {
      if (root.dataset.ready !== 'true') return;
      ready.disconnect();
      setUpCareEdition();
    });
    ready.observe(root, { attributes: true, attributeFilter: ['data-ready'] });
  }
}
