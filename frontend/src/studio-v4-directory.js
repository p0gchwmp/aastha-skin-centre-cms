export function mountDirectory(directory, canMove) {
  const form = directory.querySelector('form');
  if (!form) return;
  const search = form.querySelector('input');
  const count = form.querySelector('[data-v4-directory-count]');
  const filters = directory.querySelector('[data-v4-directory-filters]');
  const buttons = [...filters.querySelectorAll('button')];
  const groups = [...directory.querySelectorAll('[data-v4-directory-group]')];
  const entries = groups.flatMap(group => [...group.querySelectorAll('[data-v4-directory-entry]')]);
  const preview = directory.querySelector('[data-v4-directory-preview]');
  const plate = preview.querySelector('figure');
  const image = plate.querySelector('img');
  const title = preview.querySelector('[data-v4-preview-title]');
  const summary = preview.querySelector('[data-v4-preview-summary]');
  const read = preview.querySelector('a');
  const empty = directory.querySelector('[data-v4-directory-empty]');
  const desktop = matchMedia('(min-width: 761px)');
  let category = '';
  let active;
  let reveal;

  const show = (entry, animate = false) => {
    if (!entry || !desktop.matches) {
      preview.hidden = true;
      return;
    }
    preview.hidden = false;
    if (active === entry) return;
    active = entry;
    const { guideTitle, guidePhoto, guideTheme, guideSummary, guideSrcset } = entry.dataset;
    preview.dataset.theme = guideTheme;
    title.textContent = guideTitle;
    summary.textContent = guideSummary;
    read.href = entry.querySelector('h3 a').href;
    plate.hidden = !guidePhoto;
    reveal?.cancel();
    if (guidePhoto && image.getAttribute('src') !== guidePhoto) {
      image.srcset = guideSrcset;
      image.src = guidePhoto;
      if (animate && canMove()) {
        reveal = image.animate(
          [{ clipPath: 'inset(0 0 12% 0)' }, { clipPath: 'inset(0)' }],
          { duration: 220, easing: 'cubic-bezier(.22,1,.36,1)' },
        );
      }
    }
  };

  const update = (animate = false) => {
    const terms = search.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    const visible = [];
    for (const group of groups) {
      const inCategory = !category || group.id === category;
      const groupEntries = [...group.querySelectorAll('[data-v4-directory-entry]')];
      for (const entry of groupEntries) {
        const text = (entry.textContent + ' ' + entry.dataset.guideTitle).toLocaleLowerCase();
        entry.hidden = !inCategory || !terms.every(term => text.includes(term));
        if (!entry.hidden) visible.push(entry);
      }
      group.hidden = groupEntries.every(entry => entry.hidden);
    }
    count.textContent = visible.length === 1 ? '1 matching entry' : `${visible.length} matching entries`;
    empty.hidden = visible.length > 0;
    show(visible[0], animate);
  };

  const select = key => {
    category = key;
    for (const button of buttons) button.setAttribute('aria-pressed', String(button.dataset.category === key));
  };

  const syncHash = () => {
    const key = location.hash.slice(1);
    select(groups.some(group => group.id === key) ? key : '');
    update();
  };

  for (const button of buttons) {
    button.addEventListener('click', event => {
      select(button.dataset.category);
      if (category) history.replaceState(history.state, '', '#' + category);
      else history.replaceState(history.state, '', location.pathname + location.search);
      update(event.detail > 0);
    });
  }
  for (const entry of entries) {
    const link = entry.querySelector('h3 a');
    link.addEventListener('pointerenter', event => {
      if (event.pointerType === 'mouse') show(entry, true);
    });
    link.addEventListener('focus', () => show(entry));
  }
  search.addEventListener('input', () => update());
  empty.querySelector('button').addEventListener('click', () => {
    search.value = '';
    select('');
    history.replaceState(history.state, '', location.pathname + location.search);
    update();
    search.focus();
  });
  const stopReveal = () => { if (!canMove()) reveal?.cancel(); };
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  const root = directory.closest('[data-v4]');
  root.addEventListener('studio:motion', stopReveal);
  preference.addEventListener('change', stopReveal);
  desktop.addEventListener('change', () => update());
  window.addEventListener('hashchange', syncHash);
  window.addEventListener('pagehide', event => {
    if (event.persisted) return;
    root.removeEventListener('studio:motion', stopReveal);
    preference.removeEventListener('change', stopReveal);
  });
  filters.hidden = false;
  count.hidden = false;
  directory.querySelector('[data-v4-directory-jumps]').hidden = true;
  syncHash();
}
