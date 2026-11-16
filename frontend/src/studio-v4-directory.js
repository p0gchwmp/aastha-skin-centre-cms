export function mountDirectory(directory, canMove) {
  const form = directory.querySelector('form');
  if (!form) return;
  const search = form.querySelector('input');
  const count = form.querySelector('[data-v4-directory-count]');
  const filters = directory.querySelector('[data-v4-directory-filters]');
  const buttons = [...filters.querySelectorAll('button')];
  const categorySelect = filters.querySelector('[data-v4-category-select]');
  const spread = directory.querySelector('[data-v4-directory-spread]');
  const groups = [...directory.querySelectorAll('[data-v4-directory-group]')];
  const entries = groups.flatMap(group => [...group.querySelectorAll('[data-v4-directory-entry]')]);
  const preview = directory.querySelector('[data-v4-directory-preview]');
  const photoReview = directory.hasAttribute('data-v5-directory');
  const plate = preview.querySelector('[data-v4-directory-plate], .v5-editorial');
  const image = photoReview ? plate.querySelector('img') : null;
  const glyphs = [...plate.querySelectorAll('[data-v4-preview-glyph]')];
  const title = preview.querySelector('[data-v4-preview-title]');
  const previewCategory = preview.querySelector('[data-v4-preview-category]');
  const summary = preview.querySelector('[data-v4-preview-summary]');
  const read = preview.querySelector('[data-v4-preview-link]');
  const empty = directory.querySelector('[data-v4-directory-empty]');
  const desktop = matchMedia('(min-width: 961px)');
  const disclosure = directory.querySelector('[data-v5-preview-disclosure]');
  if (disclosure) disclosure.open = desktop.matches || directory.hasAttribute('data-v8-directory');
  let category = '';
  let active;
  let reveal;

  const show = (entry, animate = false) => {
    spread.dataset.theme = entry?.dataset.guideTheme || '';
    if (!entry || (!desktop.matches && !photoReview)) {
      preview.hidden = true;
      return;
    }
    preview.hidden = false;
    // The existing directory owns selection and published links. Artwork only listens.
    if (directory.hasAttribute('data-v8-directory')) preview.dispatchEvent(new CustomEvent('studio:guide-preview', {
      detail: {key: entry.dataset.guideTheme, full: !category && !search.value.trim(), animate}
    }));
    if (active === entry) return;
    active = entry;
    const { guideTitle, guideTheme, guideSummary } = entry.dataset;
    preview.dataset.theme = guideTheme;
    previewCategory.textContent = entry.closest('section').querySelector('h2').textContent;
    title.textContent = guideTitle;
    summary.textContent = guideSummary;
    read.href = entry.querySelector('h3 a').href;
    if (image) {
      if (image.getAttribute('src') !== entry.dataset.editorialSrc) {
        image.srcset = entry.dataset.editorialSrcset;
        image.src = entry.dataset.editorialSrc;
        image.alt = entry.dataset.editorialAlt;
        plate.querySelector('cite').textContent = entry.dataset.editorialTitle;
      }
      const imageLink = preview.querySelector('[data-v5-preview-image-link]');
      imageLink.href = read.href;
      imageLink.setAttribute('aria-label', (directory.hasAttribute('data-v8-directory') ? plate.querySelector('cite').textContent + '. ' : '') + 'Read ' + guideTitle);
    } else {
      plate.className = 'v4-catalogue-mark v4-subject--' + guideTheme;
      for (const glyph of glyphs) glyph.hidden = glyph.dataset.v4PreviewGlyph !== guideTheme;
    }
    reveal?.cancel();
    if (animate && canMove() && !directory.hasAttribute('data-v8-directory')) {
      reveal = plate.animate([{ opacity: .65 }, { opacity: 1 }], { duration: 140 });
    }
  };

  const update = (animate = false) => {
    const terms = search.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    const visible = [];
    for (const group of groups) {
      const inCategory = !category || group.id === category;
      const groupEntries = [...group.querySelectorAll('[data-v4-directory-entry]')];
      for (const entry of groupEntries) {
        const text = terms.length && inCategory
          ? (entry.textContent + ' ' + entry.dataset.guideTitle).toLocaleLowerCase()
          : '';
        const hidden = !inCategory || !terms.every(term => text.includes(term));
        if (entry.hidden !== hidden) entry.hidden = hidden;
        if (!hidden) visible.push(entry);
      }
      const hidden = groupEntries.every(entry => entry.hidden);
      if (group.hidden !== hidden) group.hidden = hidden;
    }
    count.textContent = visible.length === 1 ? '1 matching entry' : `${visible.length} matching entries`;
    empty.hidden = visible.length > 0;
    const opening = !category && !terms.length
      ? visible.find(entry => entry.hasAttribute('data-v4-directory-lead'))
      : null;
    show(opening || visible[0], animate);
  };

  const select = key => {
    category = key;
    categorySelect.value = key;
    for (const button of buttons) button.setAttribute('aria-pressed', String(button.dataset.category === key));
  };

  const syncHash = () => {
    const key = location.hash.slice(1);
    select(groups.some(group => group.id === key) ? key : '');
    update();
  };

  const choose = (key, animate = false) => {
    select(key);
    const url = category ? '#' + category : location.pathname + location.search;
    history.replaceState(history.state, '', url);
    update(animate);
  };
  for (const button of buttons) {
    button.addEventListener('click', event => choose(button.dataset.category, event.detail > 0));
  }
  categorySelect.addEventListener('change', () => choose(categorySelect.value));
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
    choose('');
    search.focus();
  });
  const stopReveal = () => { if (!canMove()) reveal?.cancel(); };
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  const root = directory.closest('[data-v4]');
  root.addEventListener('studio:motion', stopReveal);
  preference.addEventListener('change', stopReveal);
  const syncViewport = () => {
    if (disclosure) disclosure.open = desktop.matches || directory.hasAttribute('data-v8-directory');
    update();
  };
  desktop.addEventListener('change', syncViewport);
  window.addEventListener('hashchange', syncHash);
  window.addEventListener('pagehide', event => {
    if (event.persisted) return;
    root.removeEventListener('studio:motion', stopReveal);
    preference.removeEventListener('change', stopReveal);
    desktop.removeEventListener('change', syncViewport);
    window.removeEventListener('hashchange', syncHash);
    reveal?.cancel();
  });
  filters.hidden = false;
  count.hidden = false;
  syncHash();
}
