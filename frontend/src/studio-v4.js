import './studio-v3.js';
import {scroll} from 'motion';
import { mountCollection } from './studio-v4-collection.js';
import { mountJournal } from './studio-v4-journal.js';
import { mountNavigation } from './studio-v4-navigation.js';
import { mountDirectory } from './studio-v4-directory.js';
const root=document.querySelector('[data-v4]');
if(root){
 if (root.hasAttribute('data-v4-creative-motion')) {
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  let mounted = false;
  const mount = () => {
   if (mounted || preference.matches || root.classList.contains('is-paused')) return;
   mounted = true;
   import('./creative-motion.js').then(({ mountCreativeMotion }) => {
    mountCreativeMotion(root);
    root.dataset.v4MotionReady = '';
   }).catch(() => { mounted = false; });
  };
  root.addEventListener('studio:motion', mount);
  if (root.hasAttribute('data-v4-release')) {
   // Render the publication first. The motion layer enhances the next interaction.
   for (const event of ['pointerdown', 'keydown', 'scroll']) {
    window.addEventListener(event, mount, { once: true, passive: true });
   }
  } else if (document.readyState === 'complete') mount();
  else window.addEventListener('load', mount, { once: true });
 }

 const reduced=matchMedia('(prefers-reduced-motion: reduce)'),moving=()=>!reduced.matches&&!root.classList.contains('is-paused');
 const readingRoom=root.querySelector('[data-reading-room]');
 if(readingRoom)import('./studio-v4-reading-room.js').then(({mountReadingRoom})=>mountReadingRoom(readingRoom,root,moving)).catch(()=>{});
 const navigation=root.querySelector('[data-v11-navigation]');
 if(navigation)mountNavigation(navigation,root,moving);
 const careAtlas = root.querySelector('[data-v6-atlas]');
 if (careAtlas) import('./studio-v4-atlas.js').then(({ mountCareAtlas }) => {
  mountCareAtlas(careAtlas, root, moving);
 }).catch(() => {});
 const collection = root.querySelector('[data-v4-interface="treatment-folio-v1"]');
 if (collection?.hasAttribute('data-cinematic-collection')) {
  import('./studio-v4-cinematic.js').then(({ mountCinematicCollection }) => {
   mountCinematicCollection(collection, root, moving);
  }).catch(() => {});
 } else if (collection) mountCollection(collection, root, moving);
 const journalIndex = root.querySelector('[data-v4-journal-index]');
 if (journalIndex) mountJournal(journalIndex);
 const directory = root.querySelector('[data-v4-directory]');
 if (directory) mountDirectory(directory, moving);
 if (root.querySelector('[data-v8-pilot]')) import('./studio-v4-visual-pilots.js').then(({ mountVisualPilots }) => {
  mountVisualPilots(root, moving);
 }).catch(() => {});
 const visitLeaf = root.querySelector('[data-v4-visit-leaf]');
 const pageArtwork = root.querySelector('[data-page-artwork]');
 if(pageArtwork) import('./studio-v4-page-artwork.js').then(({mountPageArtwork})=>mountPageArtwork(pageArtwork,root,moving)).catch(()=>{});
 const clinicalFolio = root.querySelector('[data-v7-folio]');
 if (clinicalFolio) import('./studio-v4-clinical-folio.js').then(({ mountClinicalFolio }) => {
  mountClinicalFolio(clinicalFolio, root, moving);
 }).catch(() => {});
 if (visitLeaf && moving()) {
  const observer = new IntersectionObserver(entries => {
   if (!entries.some(entry => entry.isIntersecting)) return;
   observer.disconnect();
   if (moving()) import('./studio-v4-visit-leaf.js').then(({ mountVisitLeaf }) => {
    if (moving()) mountVisitLeaf(visitLeaf, moving);
   }).catch(() => {});
  }, { rootMargin: '120px' });
  observer.observe(visitLeaf.parentElement);
 }
 if(root.querySelector('.v4-question-cover'))root.querySelectorAll('[data-v4-concern-jump]').forEach(link=>link.addEventListener('click',event=>{if(event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;const choice=root.querySelector(`[data-atlas-choice="${link.dataset.v4ConcernJump}"]`);if(!choice)return;event.preventDefault();choice.dispatchEvent(new MouseEvent('click',{bubbles:true,detail:event.detail}));history.pushState({},'',link.hash);root.querySelector('#skin-atlas').scrollIntoView({behavior:moving()&&event.detail!==0?'smooth':'instant',block:'start'});if(event.detail===0)choice.focus({preventScroll:true})}));
 root.querySelectorAll('.st-desktop-nav a,.v4-menu-panel nav a').forEach(a=>{if(new URL(a.href).pathname===location.pathname)a.setAttribute('aria-current','page')});
 const menu=root.querySelector('[data-st-menu]');if(menu&&!menu.hasAttribute('data-v11-navigation'))menu.addEventListener('toggle',()=>menu.querySelector('summary').setAttribute('aria-label',menu.open?'Close navigation':'Explore Aastha'));
 const band=root.querySelector('.v4-band'),toggle=band?.querySelector('[data-v4-band-toggle]'),box=band?.querySelector('[data-v4-band-pause]');if(toggle&&box){band.querySelector('[data-v4-band-fallback]').hidden=true;const sync=()=>{toggle.hidden=reduced.matches;toggle.disabled=root.classList.contains('is-paused');toggle.firstChild.textContent=toggle.disabled?'Motion paused':box.checked?'Resume band':'Pause band';toggle.setAttribute('aria-pressed',String(box.checked||toggle.disabled))};toggle.addEventListener('click',()=>{box.checked=!box.checked;sync()});root.addEventListener('studio:motion',sync);reduced.addEventListener('change',sync);sync()}
 const atlas=root.querySelector('#skin-atlas');if(atlas&&!atlas.hasAttribute('data-v6-atlas')){const stop=scroll(p=>atlas.style.setProperty('--leaf-turn',moving()&&innerWidth>700?String(Math.max(0,1-p*2)):'0'),{target:atlas,offset:['start end','start 35%']});window.addEventListener('pagehide',event=>{if(!event.persisted)stop()},{once:true})}
 const cover=root.querySelector('[data-v4-cover]'),material=cover?.querySelector('.v4-cover-material');
 if(cover&&material){const stop=scroll(p=>{material.style.transform=moving()&&innerWidth>1100?`translateY(${-p*55}px) rotate(${p*3}deg)`:''},{target:cover,offset:['start start','end start']});const reset=()=>{if(!moving())material.style.removeProperty('transform')};root.addEventListener('studio:motion',reset);window.addEventListener('pagehide',event=>{if(event.persisted)return;stop();root.removeEventListener('studio:motion',reset)},{once:true})}
 root.querySelectorAll('[data-v4-exhibition]').forEach(scene=>{const rail=scene.querySelector('.st-rail'),items=[...rail.children],label=scene.querySelector('[data-v4-exhibit-current]'),progress=scene.querySelector('[data-v4-exhibit-progress]');let pending=false;const update=()=>{pending=false;const left=rail.getBoundingClientRect().left;let selected=0,best=Infinity;items.forEach((item,i)=>{const d=Math.abs(item.getBoundingClientRect().left-left);if(d<best){best=d;selected=i}});if(rail.scrollLeft+rail.clientWidth>=rail.scrollWidth-2)selected=items.length-1;label.textContent=items[selected].dataset.v4ExhibitTitle;progress.value=selected+1};const changed=()=>{if(!pending){pending=true;requestAnimationFrame(update)}};rail.addEventListener('scroll',changed,{passive:true});window.addEventListener('pagehide',event=>{if(!event.persisted)rail.removeEventListener('scroll',changed)},{once:true});update()});
 const companion=root.querySelector('.st-care-companion'),current=companion?.querySelector('[data-care-current]');if(current){const words=['Understand','Examine','Explain','Plan','Review'];const update=()=>companion.dataset.v4Stage=String(Math.max(0,words.indexOf(current.textContent)));const mo=new MutationObserver(update);mo.observe(current,{childList:true,characterData:true,subtree:true});update();window.addEventListener('pagehide',event=>{if(!event.persisted)mo.disconnect()},{once:true})}
 root.querySelectorAll('.st-footer a').forEach(a=>{if(new URL(a.href).pathname===location.pathname&&!a.hash)a.setAttribute('aria-current','page')});

 root.querySelectorAll('[data-v4-scope]').forEach(scope=>{const title=scope.querySelector('[data-v4-scope-preview-title]'),intro=scope.querySelector('[data-v4-scope-preview-intro]'),read=scope.querySelector('[data-v4-scope-preview-link]');scope.querySelectorAll('[data-v4-scope-link]').forEach(link=>{const update=()=>{title.textContent=link.dataset.v4ScopeTitle;intro.textContent=link.dataset.v4ScopeIntro;read.href=link.href};link.addEventListener('pointerenter',update);link.addEventListener('focus',update)});if(innerWidth<=700)[...scope.querySelectorAll('.v4-scope-index>details')].slice(1).forEach(d=>d.open=false)});
 if(innerWidth<=700)root.querySelectorAll('.v4-reading-jacket>details').forEach(d=>d.open=false);

 root.querySelectorAll('[data-v4-copy-address]').forEach(button => {
  const status = button.closest('[data-v4-address-card]').querySelector('[data-v4-address-status]');
  button.hidden = false;
  button.addEventListener('click', async () => {
   button.removeAttribute('data-copied');
   try {
    await navigator.clipboard.writeText(button.dataset.v4CopyAddress);
    button.dataset.copied = '';
    status.textContent = 'Branch address copied.';
   } catch {
    status.textContent = 'Copy unavailable. Select the address text above.';
   }
  });
 });
 const appointment = root.querySelector('[data-appointment-form]');
 const readiness = root.querySelector('[data-v4-request-readiness]');
 if (appointment && readiness) {
  const updateReadiness = () => readiness.toggleAttribute('data-ready',
   [...appointment.elements].every(field => !field.willValidate || field.validity.valid));
  appointment.addEventListener('input', updateReadiness);
  appointment.addEventListener('change', updateReadiness);
  updateReadiness();
 }
 const form=appointment,errors=root.querySelector('[data-v4-request-errors]');if(form&&errors){let pending=false;const update=()=>{pending=false;const invalid=[...form.querySelectorAll('input,select,textarea')].filter(f=>!f.validity.valid);errors.hidden=invalid.length===0;errors.querySelector('[data-v4-error-count]').textContent=invalid.length===1?'One field needs attention.':`${invalid.length} fields need attention.`;const list=errors.querySelector('[data-v4-error-list]');list.replaceChildren();invalid.forEach(field=>{const item=document.createElement('li'),button=document.createElement('button');button.type='button';button.textContent=field.name==='consent'?'Contact consent':field.closest('label')?.querySelector('span')?.textContent.replace('*','').trim()||field.name;button.addEventListener('click',()=>field.focus());item.append(button);list.append(item)})};form.addEventListener('invalid',()=>{if(!pending){pending=true;requestAnimationFrame(update)}},true);form.addEventListener('input',()=>{if(!errors.hidden)update()});form.addEventListener('change',()=>{if(!errors.hidden)update()})}

}
