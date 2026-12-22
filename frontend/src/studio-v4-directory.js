export function mountDirectory(directory, canMove) {
  const form = directory.querySelector('form');
  if (!form) return;
  const search = form.querySelector('input');
  const count = form.querySelector('[data-v4-directory-count]');
  const filters = directory.querySelector('[data-v4-directory-filters]');
  const buttons = [...filters.querySelectorAll('button')];
  const categorySelect = filters.querySelector('[data-v4-category-select]');
  const spread = directory.querySelector('[data-v4-directory-spread]');
  const premium = directory.hasAttribute('data-premium-work');
  const groups = [...directory.querySelectorAll('[data-v4-directory-group]')];
  const entries = groups.flatMap(group => [...group.querySelectorAll('[data-v4-directory-entry]')]);
  const preview = directory.querySelector('[data-v4-directory-preview]');
  const pilot = directory.matches('[data-v8-directory], [data-v9-concerns]');
  const plate = preview?.querySelector('[data-v4-directory-plate], .v5-editorial');
  const image = !pilot && directory.hasAttribute('data-v5-directory') ? plate?.querySelector('img') : null;
  const glyphs = [...(plate?.querySelectorAll('[data-v4-preview-glyph]') || [])];
  const subject = plate?.querySelector('[data-v15-preview-subject]');
  const title = preview?.querySelector('[data-v4-preview-title]');
  const previewCategory = preview?.querySelector('[data-v4-preview-category]');
  const summary = preview?.querySelector('[data-v4-preview-summary]');
  const read = preview?.querySelector('[data-v4-preview-link]');
  const empty = directory.querySelector('[data-v4-directory-empty]');
  const desktop = matchMedia('(min-width: 961px)');
  const disclosure = directory.querySelector('[data-v5-preview-disclosure]');
  if (disclosure) disclosure.open = desktop.matches;
  const abort = new AbortController(), signal = abort.signal;
  let category = '', active, selectedEntry, reveal, hoverArmed = true;
  let pointer = {x: 0, y: 0}, selectionPointer = {...pointer};

  const show = (entry, animate = false, origin = 'selection') => {
    if (!pilot) spread.dataset.theme = entry?.dataset.guideTheme || '';
    if (!preview) return;
    if (!entry) { preview.hidden = true; return; }
    preview.hidden = false;
    preview.dataset.previewOrigin = origin;
    if (active === entry) return;
    active = entry;
    const {guideTitle, guideTheme, guideSummary} = entry.dataset;
    if (!pilot) preview.dataset.theme = guideTheme;
    const categoryTitle = entry.closest('section').querySelector('h2').textContent;
    previewCategory.textContent = categoryTitle;
    if (subject) subject.textContent = categoryTitle;
    title.textContent = guideTitle;
    summary.textContent = guideSummary;
    read.href = entry.querySelector('h3 a').href;
    if (!pilot && image) {
      if (image.getAttribute('src') !== entry.dataset.editorialSrc) {
        image.srcset = entry.dataset.editorialSrcset;
        image.src = entry.dataset.editorialSrc;
        image.alt = entry.dataset.editorialAlt;
        plate.querySelector('cite').textContent = entry.dataset.editorialTitle;
      }
      const link = preview.querySelector('[data-v5-preview-image-link]');
      link.href = read.href; link.setAttribute('aria-label', 'Read ' + guideTitle);
    } else if (!pilot && plate) {
      plate.className = 'v4-catalogue-mark v4-subject--' + guideTheme;
      for (const glyph of glyphs) glyph.hidden = glyph.dataset.v4PreviewGlyph !== guideTheme;
    }
    reveal?.cancel();
    if (!pilot && plate && animate && canMove()) reveal = plate.animate([{opacity:.65},{opacity:1}],{duration:140});
  };

  const publishCategoryArt = animate => {
    if (!pilot) return;
    const group = groups.find(group => group.id === category), data = group?.dataset || {};
    const detail = {
      key: data.visualTheme || 'collection', full: !category || data.visualTheme === 'collection',
      category, label: group?.querySelector('h2').textContent || 'Treatment collection', animate,
      study: data.studySrc ? {src:data.studySrc,srcset:data.studySrcset,alt:data.studyAlt,title:data.studyTitle} : null,
      companion: data.companionSrc ? {src:data.companionSrc,srcset:data.companionSrcset,alt:data.companionAlt,title:data.companionTitle} : null
    };
    spread.dataset.theme = detail.key;
    directory.dataset.selectedCategory = category;
    if (preview) {
      preview.dataset.theme = detail.key;
      preview.guideArtSelection = detail;
      preview.dispatchEvent(new CustomEvent('studio:guide-preview',{detail}));
    }
  };
  const update = (animate = false) => {
    const layoutChanged = premium && spread.dataset.premiumCategory !== category;
    if (layoutChanged) directory.dispatchEvent(new Event('studio:directory-before'));
    const terms = search.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean), visible = [];
    for (const group of groups) {
      const inCategory = !category || group.id === category;
      const groupEntries = [...group.querySelectorAll('[data-v4-directory-entry]')];
      for (const entry of groupEntries) {
        const text = terms.length && inCategory ? (entry.textContent+' '+entry.dataset.guideTitle).toLocaleLowerCase() : '';
        entry.hidden = !inCategory || !terms.every(term => text.includes(term));
        if (!entry.hidden) visible.push(entry);
      }
      group.hidden = groupEntries.every(entry => entry.hidden);
    }
    count.textContent = visible.length === 1 ? '1 matching entry' : `${visible.length} matching entries`;
    empty.hidden = visible.length > 0;
    selectedEntry = (!category && !terms.length ? visible.find(entry => entry.hasAttribute('data-v4-directory-lead')) : null) || visible[0];
    publishCategoryArt(animate);
    show(selectedEntry, animate);
    if (layoutChanged) {
      spread.dataset.premiumCategory = category;
      directory.dispatchEvent(new CustomEvent('studio:directory-after', {detail: {animate}}));
    }
  };
  const select = key => {
    category = key; categorySelect.value = key;
    buttons.forEach(button => button.setAttribute('aria-pressed',String(button.dataset.category === key)));
    hoverArmed = false; selectionPointer = {...pointer};
  };
  const syncHash = () => {const key=location.hash.slice(1);select(groups.some(group=>group.id===key)?key:'');update();};
  const choose = (key, animate = false) => {
    select(key);
    const target = category?'#'+category:location.pathname+location.search;
    if (premium && location.hash !== (category ? target : '')) history.pushState(history.state, '', target);
    else if (!premium) history.replaceState(history.state, '', target);
    update(animate);
  };
  buttons.forEach(button => button.addEventListener('click',event=>choose(button.dataset.category,event.detail>0),{signal}));
  categorySelect.addEventListener('change',()=>choose(categorySelect.value,true),{signal});
  directory.addEventListener('pointermove',event=>{
    if(event.pointerType!=='mouse')return;
    const moved=Math.hypot(event.clientX-pointer.x,event.clientY-pointer.y)>1;
    pointer={x:event.clientX,y:event.clientY};
    if(moved && Math.hypot(pointer.x-selectionPointer.x,pointer.y-selectionPointer.y)>=6)hoverArmed=true;
    if(pilot && hoverArmed && moved){const link=event.target.closest('[data-v4-directory-entry] h3 a');if(link)show(link.closest('[data-v4-directory-entry]'),false,'hover');}
  },{passive:true,signal});
  for(const entry of entries){
    const link=entry.querySelector('h3 a');
    link.addEventListener('pointerenter',event=>{if(event.pointerType==='mouse' && !pilot)show(entry,true,'hover');},{signal});
    link.addEventListener('focus',()=>show(entry,false,'focus'),{signal});
  }
  search.addEventListener('input',()=>{hoverArmed=false;selectionPointer={...pointer};update();},{signal});
  empty.querySelector('button').addEventListener('click',()=>{search.value='';choose('');search.focus();},{signal});
  const stopReveal=()=>{if(!canMove())reveal?.cancel();};
  const preference=matchMedia('(prefers-reduced-motion: reduce)'),root=directory.closest('[data-v4]');
  root.addEventListener('studio:motion',stopReveal,{signal});preference.addEventListener('change',stopReveal);
  desktop.addEventListener('change',()=>{if(disclosure)disclosure.open=desktop.matches;update();},{signal});
  window.addEventListener('hashchange',syncHash,{signal});
  if (premium) window.addEventListener('popstate',syncHash,{signal});
  window.addEventListener('pagehide',event=>{if(!event.persisted){abort.abort();preference.removeEventListener('change',stopReveal);reveal?.cancel();}},{signal});
  filters.hidden=false;count.hidden=false;syncHash();
}
