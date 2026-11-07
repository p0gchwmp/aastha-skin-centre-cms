/** Aastha flagship. Existing Motion13.4 + native scrolling; SSR is the baseline. */
import { animate, scroll, stagger } from 'motion';

const root = document.querySelector('[data-flagship]');
if (root) {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const motionButton = root.querySelector('[data-motion-toggle]');
  const sharedMotion = root.hasAttribute('data-richness');
  let paused = false;
  if (sharedMotion) {
    try { paused = sessionStorage.getItem('aastha-motion-paused') === 'true'; } catch {}
  }
  const motionState = { paused, cleanups: [], entrancePlayed: false };
  const moving = () => !reduced.matches && !motionState.paused;
  const ease = [.22, 1, .36, 1];
  const swaps = new WeakMap();
  const settle = (element, keyboard = false) => {
    swaps.get(element)?.cancel();
    if (!moving() || keyboard) return;
    const control = animate(element, { opacity: [.78, 1], transform: ['translateY(10px)', 'translateY(0px)'] }, { duration: .24, ease });
    swaps.set(element, control);
  };
  root.classList.add('enhanced');
  const menu = root.querySelector('.fl-menu');
  menu?.querySelectorAll('a').forEach(link => link.addEventListener('click', () => { menu.open=false; }));

  // The marquee is static until observed; hover/focus/offscreen pause independently.
  const marquee = root.querySelector('[data-marquee]');
  const marqueeButton = marquee.querySelector('[data-marquee-toggle]');
  const loopState = { seen: false, held: false, hover: false, focus: false };
  const syncLoop = () => {
    const run = moving() && loopState.seen && !loopState.held && !loopState.hover && !loopState.focus && !document.hidden;
    marquee.classList.toggle('is-running', run);
    marqueeButton.hidden = reduced.matches;
    marqueeButton.textContent = loopState.held ? 'Resume marquee' : 'Pause marquee';
    marqueeButton.setAttribute('aria-pressed', String(loopState.held));
  };
  marqueeButton.addEventListener('click', () => { loopState.held = !loopState.held; syncLoop(); });
  [['pointerenter','hover',true],['pointerleave','hover',false],['focusin','focus',true],['focusout','focus',false]].forEach(([event,key,value]) => marquee.addEventListener(event, () => { loopState[key] = value; syncLoop(); }));
  new IntersectionObserver(([entry]) => { loopState.seen = entry.isIntersecting; syncLoop(); }).observe(marquee);
  document.addEventListener('visibilitychange', syncLoop);

  const setupSelector = (container, choiceAttr, panelAttr, onSelect) => {
    const choices = [...container.querySelectorAll(`[${choiceAttr}]`)];
    const panels = [...container.querySelectorAll(`[${panelAttr}]`)];
    const select = (key, keyboard = true) => {
      const current = panels.find(p => p.getAttribute(panelAttr) === key);
      if (!current) return;
      panels.forEach(p => { p.hidden = p !== current; });
      choices.forEach(a => a.setAttribute('aria-expanded', String(a.getAttribute(choiceAttr) === key)));
      container.dataset.selected = key;
      settle(current, keyboard);
      onSelect?.(key);
    };
    choices.forEach((choice, index) => {
      choice.addEventListener('click', event => {
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button > 0) return;
        event.preventDefault(); select(choice.getAttribute(choiceAttr), event.detail === 0);
      });
      choice.addEventListener('keydown', event => {
        if (!['ArrowDown','ArrowUp','ArrowLeft','ArrowRight','Home','End'].includes(event.key)) return;
        event.preventDefault();
        let next = index + (['ArrowDown','ArrowRight'].includes(event.key) ? 1 : -1);
        if (event.key === 'Home') next = 0;
        if (event.key === 'End') next = choices.length - 1;
        next = (next + choices.length) % choices.length;
        choices[next].focus({ preventScroll: true }); select(choices[next].getAttribute(choiceAttr));
      });
    });
    const requested = panels.find(panel => '#' + panel.id === location.hash);
    if (choices.length) select(requested ? requested.getAttribute(panelAttr) : choices[0].getAttribute(choiceAttr));
  };
  const atlas = root.querySelector('[data-atlas]');
  setupSelector(atlas, 'data-concern', 'data-concern-panel');
  setupSelector(root.querySelector('[data-clinics]'), 'data-clinic-choice', 'data-clinic-panel');

  // Native touch/wheel/keyboard scroll; pointer enhancement waits for drag intent.
  const rail = root.querySelector('[data-rail]');
  const exhibits = [...rail.querySelectorAll('[data-exhibit]')];
  const previous = root.querySelector('[data-rail-prev]');
  const next = root.querySelector('[data-rail-next]');
  const progress = root.querySelector('[data-rail-progress]');
  const railStatus = root.querySelector('[data-rail-status]');
  previous.hidden = next.hidden = false;
  const updateRail = () => {
    if (!exhibits.length) { previous.disabled=next.disabled=true; progress.value=0; railStatus.textContent='Treatment groups appear when guides are published.'; return; }
    const end = rail.scrollWidth - rail.clientWidth;
    const value = end > 0 ? Math.min(1, Math.max(0, rail.scrollLeft / end)) : 0;
    progress.value = value; previous.disabled = value < .005; next.disabled = value > .995;
    const closest = exhibits.reduce((best, e, i) => Math.abs(e.offsetLeft - rail.scrollLeft - rail.offsetLeft) < Math.abs(exhibits[best].offsetLeft - rail.scrollLeft - rail.offsetLeft) ? i : best, 0);
    exhibits.forEach((item,index) => item.classList.toggle('is-active',index === closest));
    railStatus.textContent = `${closest + 1} of ${exhibits.length} treatment groups`;
  };
  const moveRail = (direction, keyboard) => {
    rail.classList.toggle('pointer-motion', !keyboard);
    rail.scrollBy({ left: direction * rail.clientWidth * .75, behavior: moving() && !keyboard ? 'smooth' : 'instant' });
  };
  previous.addEventListener('click', e => moveRail(-1, e.detail === 0));
  next.addEventListener('click', e => moveRail(1, e.detail === 0));
  rail.addEventListener('keydown', e => {
    rail.classList.remove('pointer-motion');
    if (e.target !== rail || !['ArrowLeft','ArrowRight','Home','End'].includes(e.key)) return;
    e.preventDefault();
    if (e.key === 'Home' || e.key === 'End') rail.scrollTo({ left: e.key === 'Home' ? 0 : rail.scrollWidth, behavior: 'instant' });
    else moveRail(e.key === 'ArrowRight' ? 1 : -1, true);
  });
  let drag = null, suppressClick = false;
  rail.addEventListener('pointerdown', e => {
    rail.classList.add('pointer-motion');
    if (e.pointerType !== 'mouse' || e.button !== 0) return;
    drag = { id: e.pointerId, x: e.clientX, y: e.clientY, left: rail.scrollLeft, active: false };
  });
  rail.addEventListener('pointermove', e => {
    if (!drag || drag.id !== e.pointerId) return;
    const dx = e.clientX - drag.x;
    if (!drag.active && Math.abs(dx) > 8 && Math.abs(dx) > Math.abs(e.clientY - drag.y)) {
      drag.active = true; suppressClick = true; rail.setPointerCapture(e.pointerId); rail.classList.add('is-dragging');
    }
    if (drag.active) { e.preventDefault(); rail.scrollLeft = drag.left - dx; }
  });
  const stopDrag = () => {
    if (!drag) return;
    if (rail.hasPointerCapture(drag.id)) rail.releasePointerCapture(drag.id);
    drag = null; rail.classList.remove('is-dragging');
    setTimeout(() => { suppressClick = false; }, 0);
  };
  rail.addEventListener('pointerup', stopDrag); rail.addEventListener('pointercancel', stopDrag); rail.addEventListener('lostpointercapture', stopDrag);
  rail.addEventListener('click', e => { if (suppressClick) { e.preventDefault(); e.stopImmediatePropagation(); } }, true);
  rail.addEventListener('dragstart', e => e.preventDefault());
  rail.addEventListener('wheel', () => rail.classList.add('pointer-motion'), { passive:true });
  document.addEventListener('keydown', e => { if (e.key === 'Tab') rail.classList.remove('pointer-motion'); });
  let railFrame = 0;
  rail.addEventListener('scroll', () => { if (!railFrame) railFrame = requestAnimationFrame(() => { railFrame = 0; updateRail(); }); }, { passive: true });
  new ResizeObserver(updateRail).observe(rail); updateRail();

  // Care keeps all five articles in the document. Only the companion plate changes.
  const care = root.querySelector('[data-care]');
  const careWords = care.querySelector('[data-care-words]');
  const carePhoto = care.querySelector('figure img');
  const careSteps = [...care.querySelectorAll('[data-care-step]')];
  const careLinks = [...care.querySelectorAll('nav a')];
  const photoNames = ['skin-daylight','skin-texture','skin-daylight','hair-texture','skin-texture'];
  const photoSources = Object.fromEntries([...atlas.querySelectorAll('[data-photo]')].map(panel => { const image=panel.querySelector('img'); return [panel.dataset.photo,{src:image.getAttribute('src'),srcset:image.getAttribute('srcset')}]; }));
  let activeCare = 0, careAnimation, careInitialized = false;
  const setCare = (index, keyboard = false) => {
    activeCare = index;
    careSteps.forEach((a,i) => a.classList.toggle('is-current', i === index));
    careLinks.forEach((a,i) => { if (i === index) a.setAttribute('aria-current','step'); else a.removeAttribute('aria-current'); });
    const label = careLinks[index].getAttribute('aria-label');
    if (!careInitialized || careWords.firstElementChild.textContent !== label) {
      careAnimation?.cancel();
      careWords.firstElementChild.textContent = label;
      if (moving() && !keyboard) careAnimation = animate(careWords, { opacity:[.84,1], transform:['translateY(8px)','translateY(0px)'] }, { duration:.22,ease });
      else { careWords.style.transform='none'; careWords.style.opacity='1'; }
      careInitialized = true;
    }
    const name = photoNames[index];
    if (carePhoto && photoSources[name] && carePhoto.dataset.current !== name) {
      carePhoto.src = photoSources[name].src;
      carePhoto.srcset = photoSources[name].srcset;
      carePhoto.alt = name === 'hair-texture' ? 'Illustrative natural hair texture' : 'Illustrative natural skin detail';
      carePhoto.dataset.current = name;
    }
  };
  const careObserver = new IntersectionObserver(() => {
    const index = careSteps.findIndex(step => { const box=step.getBoundingClientRect(); return box.top <= innerHeight*.45 && box.bottom >= innerHeight*.45; });
    if (index >= 0 && !motionState.paused) setCare(index);
  }, { rootMargin: '-25% 0px -35% 0px', threshold: [0,.2,.5] });
  careSteps.forEach(s => careObserver.observe(s));
  careLinks.forEach((a,i) => a.addEventListener('click', e => setCare(i, e.detail === 0)));
  setCare(0, true);

  const currentChapter = root.querySelector('[data-current-chapter]');
  const chapters = [...root.querySelectorAll('[data-chapter]')];
  const chapterObserver = new IntersectionObserver(entries => {
    const active = entries.filter(e => e.isIntersecting).sort((a,b) => a.boundingClientRect.top - b.boundingClientRect.top)[0];
    if (active) currentChapter.textContent = active.target.dataset.chapter;
  }, { rootMargin: '-15% 0px -65% 0px' });
  chapters.forEach(c => chapterObserver.observe(c));
  const pageProgress = root.querySelector('[data-page-progress]');
  const bindProgress = () => scroll(value => { pageProgress.style.transform = `scaleX(${value})`; });
  let stopProgress = bindProgress();

  const configureMotion = () => {
    if (sharedMotion) root.toggleAttribute('data-motion-paused', motionState.paused);
    motionState.cleanups.splice(0).forEach(fn => fn());
    root.classList.toggle('has-motion', !reduced.matches);
    root.classList.toggle('motion-running', moving());
    if (!moving()) {
      careAnimation?.cancel(); careWords.style.transform='none'; careWords.style.opacity='1';
      root.querySelectorAll('[data-concern-panel],[data-clinic-panel]').forEach(panel => { swaps.get(panel)?.cancel(); panel.style.transform='none'; panel.style.opacity='1'; });
    }
    motionButton.hidden = reduced.matches;
    motionButton.setAttribute('aria-pressed', String(motionState.paused));
    motionButton.textContent = motionState.paused ? 'Resume motion' : 'Pause motion';
    if (moving() && !root.hasAttribute('data-care-edition')) {
      const hero = root.querySelector('.fl-hero');
      const title = hero.querySelector('h1');
      const figure = hero.querySelector('figure');
      const coverTitle = animate(title, { transform: ['translateY(0px)','translateY(-46px)'], opacity: [1,.74] }, { ease:'linear' });
      const coverPhoto = animate(figure, { transform: ['translateY(0px)','translateY(-24px)'] }, { ease:'linear' });
      const cancelTitle = scroll(coverTitle, { target:hero, offset:['start start','end start'] });
      const cancelPhoto = scroll(coverPhoto, { target:hero, offset:['start start','end start'] });
      motionState.cleanups.push(() => { cancelTitle(); cancelPhoto(); coverTitle.cancel(); coverPhoto.cancel(); title.style.transform='none'; title.style.opacity='1'; figure.style.transform='none'; });
      const plate = root.querySelector('.fl-atlas-panels');
      const plateAnimation = animate(plate, { transform:['translateY(32px)','translateY(0px)'] }, { ease:'linear' });
      const cancelPlate = scroll(plateAnimation, { target:root.querySelector('.fl-atlas-stage'), offset:['start end','start start'] });
      motionState.cleanups.push(() => { cancelPlate(); plateAnimation.cancel(); plate.style.transform='none'; });
      const atlasStage = root.querySelector('.fl-atlas-stage');
      const detailImages = [...atlas.querySelectorAll('.fl-atlas-image-window img')];
      const detailMotion = animate(detailImages, { transform:['translateY(10px) scale(1.12)','translateY(-18px) scale(1.12)'] }, { ease:'linear' });
      const cancelDetails = scroll(detailMotion, { target:atlasStage, offset:['start start','end end'] });
      const caption = root.querySelector('[data-atlas-caption]');
      const atlasProgress = root.querySelector('[data-atlas-progress]');
      const captions = ['Start with a concern. Explore at your pace.','Read the published guides. Keep your own questions in mind.','Continue the conversation with a dermatologist.'];
      let lastPhase = -1;
      const cancelGuide = scroll(value => {
        atlasProgress.style.transform = `scaleX(${value})`;
        const phase = Math.min(2,Math.floor(value*3));
        if (phase !== lastPhase) { caption.textContent = captions[phase]; lastPhase = phase; }
      }, { target:atlasStage, offset:['start start','end end'] });
      motionState.cleanups.push(() => { cancelDetails(); cancelGuide(); detailMotion.cancel(); detailImages.forEach(img => img.style.transform='none'); caption.textContent=captions[0]; atlasProgress.style.transform='scaleX(0)'; });

      if (!motionState.entrancePlayed) {
        motionState.entrancePlayed = true;
        // Keep the H1 and physician painted immediately. Entrance is supporting copy/caption only.
        const entrance = animate([hero.querySelector('.fl-hero-copy'),hero.querySelector('figcaption')], { opacity:[.86,1], transform:['translateY(12px)','translateY(0px)'] }, { duration:.48,delay:stagger(.05),ease });
        motionState.cleanups.push(() => { entrance.cancel(); });
      }
    }
    const centered = careSteps.findIndex(step => { const rect=step.getBoundingClientRect(); return rect.top <= innerHeight*.45 && rect.bottom >= innerHeight*.45; });
    setCare(moving() && centered >= 0 ? centered : activeCare, true); syncLoop();
  };
  motionButton.addEventListener('click', () => {
    motionState.paused = !motionState.paused;
    if (sharedMotion) {
      try { sessionStorage.setItem('aastha-motion-paused', String(motionState.paused)); } catch {}
    }
    configureMotion();
  });
  reduced.addEventListener('change', configureMotion);
  let resizeTimer;
  window.addEventListener('resize', () => { clearTimeout(resizeTimer); resizeTimer = setTimeout(() => setCare(activeCare,true),120); }, { passive:true });
  const start = () => { configureMotion(); root.dataset.ready = 'true'; };
  if ('requestIdleCallback' in window) requestIdleCallback(start, { timeout:500 }); else setTimeout(start,80);
  window.addEventListener('pageshow', event => {
    if (!event.persisted) return;
    if (sharedMotion) {
      try { motionState.paused = sessionStorage.getItem('aastha-motion-paused') === 'true'; } catch {}
    }
    stopProgress = bindProgress();
    configureMotion();
  });
  window.addEventListener('pagehide', () => { stopProgress(); motionState.cleanups.splice(0).forEach(fn => fn()); careAnimation?.cancel(); });
}
