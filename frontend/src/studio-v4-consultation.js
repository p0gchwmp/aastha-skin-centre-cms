export function mountConsultation(section, root, canMove) {
  const index = section.querySelector('[data-consultation-index]');
  const choices = [...index.querySelectorAll('[data-consultation-choice]')];
  const pages = [...section.querySelectorAll('[data-consultation-page]')];
  if (!choices.length || choices.length !== pages.length || section.dataset.consultationReady !== undefined) return;

  const events = new AbortController();
  const { signal } = events;
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  let active = -1;
  let reveal;

  function select(position, options = {}) {
    const { animate = false, focus = false, record = false } = options;
    const choice = choices[position];
    if (!choice) return;
    if (record && location.hash !== choice.hash) history.pushState(history.state, '', choice.hash);
    if (focus || (active >= 0 && pages[active].contains(document.activeElement) && active !== position)) {
      choice.focus({ preventScroll: true });
    }
    if (active === position) return;
    reveal?.cancel();
    active = position;
    choices.forEach((tab, i) => {
      const selected = i === position;
      tab.setAttribute('aria-selected', String(selected));
      tab.tabIndex = selected ? 0 : -1;
      pages[i].hidden = !selected;
    });
    if (animate && canMove()) {
      reveal = pages[position].querySelector('.v16-consultation-copy').animate(
        [{ opacity: .55, transform: 'translateY(5px)' }, { opacity: 1, transform: 'none' }],
        { duration: 210, easing: 'cubic-bezier(.22,1,.36,1)' },
      );
    }
  }

  function followFragment() {
    const position = choices.findIndex(choice => choice.hash === location.hash);
    select(position === -1 ? 0 : position);
  }

  index.setAttribute('role', 'tablist');
  choices.forEach((choice, i) => {
    choice.setAttribute('role', 'tab');
    choice.setAttribute('aria-controls', pages[i].id);
    pages[i].setAttribute('role', 'tabpanel');
    pages[i].setAttribute('aria-labelledby', choice.id);
    pages[i].tabIndex = 0;
  });
  section.dataset.consultationReady = '';
  followFragment();
  if (choices.some(choice => choice.hash === location.hash)) {
    requestAnimationFrame(() => section.scrollIntoView({ block: 'start', behavior: 'instant' }));
  }

  index.addEventListener('click', event => {
    const position = choices.indexOf(event.target.closest('[data-consultation-choice]'));
    if (position === -1 || event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    select(position, { animate: true, record: true });
  }, { signal });
  index.addEventListener('keydown', event => {
    if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
    const offsets = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 };
    const offset = offsets[event.key];
    const position = event.key === 'Home' ? 0 : event.key === 'End' ? choices.length - 1
      : offset ? (active + offset + choices.length) % choices.length
      : event.key === ' ' ? active : -1;
    if (position === -1) return;
    event.preventDefault();
    select(position, { focus: true, record: true });
  }, { signal });
  window.addEventListener('hashchange', followFragment, { signal });
  window.addEventListener('pagehide', event => {
    reveal?.cancel();
    if (!event.persisted) events.abort();
  }, { signal });
  root.addEventListener('studio:motion', () => { if (!canMove()) reveal?.cancel(); }, { signal });
  preference.addEventListener('change', () => { if (!canMove()) reveal?.cancel(); }, { signal });
}
