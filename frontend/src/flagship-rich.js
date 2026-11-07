/** Signature folio: five sheets, one reversible spatial composition. */
import { animate, scroll } from 'motion';
const root=document.querySelector('[data-rich]:not([data-care-edition])');
if(root){
 const stage=root.querySelector('[data-folio]'),sheets=[...stage.querySelectorAll('[data-folio-sheet]')];
 const reduced=matchMedia('(prefers-reduced-motion:reduce)'),desktop=matchMedia('(min-width:1100px) and (min-height:760px)');
 const status=stage.querySelector('[data-folio-status]'),rail=stage.querySelector('.rf-folio-sheets');
 let cleanup=[],active=0,ready=false;
 const previous=stage.querySelector('[data-folio-prev]'),next=stage.querySelector('[data-folio-next]');
 previous.hidden=next.hidden=false;
 const updateControls=()=>{previous.disabled=active===0;next.disabled=active===sheets.length-1;};
 const paused=()=>root.querySelector('[data-motion-toggle]').getAttribute('aria-pressed')==='true';
 const clear=()=>{cleanup.splice(0).forEach(f=>f());sheets.forEach(e=>{e.style.transform='none';e.style.opacity='1'});};
 const configure=()=>{
  clear();const choreographed=desktop.matches&&!reduced.matches;stage.classList.toggle('is-choreographed',choreographed);
  if(!choreographed||paused()){status.textContent='Explore all five pathways';return;}
  sheets.forEach((sheet,i)=>{
   const complete=root.classList.contains('ce');
   const angle=(complete?[-3,2,-2,3,-1]:[-8,5,-3,7,-5])[i],settle=(complete?[16,-12,32,-8,12]:[20,-35,45,-20,30])[i];
   const scale=complete?[1,.96,1.04,.95,1][i]:1;
   const animation=animate(sheet,{transform:[`translateY(-850px) rotate(${angle-8}deg) scale(.94)`,`translateY(${settle}px) rotate(${angle}deg) scale(${scale})`]},{ease:'linear'});
   const start=i*.10,end=start+.14;
   const stop=scroll(animation,{target:stage,offset:[`${start} start`,`${end} start`]});
   cleanup.push(()=>{stop();animation.cancel()});
  });
  const stop=scroll(value=>{active=Math.min(4,Math.floor(value*5));status.textContent=`${active+1} of 5 / ${sheets[active].querySelector('h3').textContent}`;updateControls()},{target:stage,offset:['start start','end end']});cleanup.push(stop);
 };
 const move=(direction,event)=>{active=Math.max(0,Math.min(4,active+direction));if(stage.classList.contains('is-choreographed')){clear();sheets[active].querySelector('a').focus({preventScroll:true});status.textContent=`${active+1} of 5 / all folios available`;}else{rail.scrollTo({left:sheets[active].offsetLeft-rail.offsetLeft,behavior:!reduced.matches&&!paused()&&event.detail?'smooth':'instant'});status.textContent=`${active+1} of 5 pathways`}updateControls()};
 stage.querySelector('[data-folio-prev]').addEventListener('click',e=>move(-1,e));stage.querySelector('[data-folio-next]').addEventListener('click',e=>move(1,e));
 stage.addEventListener('focusin',e=>{const sheet=e.target.closest('[data-folio-sheet]');if(sheet){active=sheets.indexOf(sheet);clear();updateControls();status.textContent=`${active+1} of 5 / all pathways available`;}});
 let railFrame=0;
 rail.addEventListener('scroll',()=>{if(railFrame||stage.classList.contains('is-choreographed'))return;railFrame=requestAnimationFrame(()=>{railFrame=0;active=sheets.reduce((best,s,i)=>Math.abs(s.offsetLeft-rail.offsetLeft-rail.scrollLeft)<Math.abs(sheets[best].offsetLeft-rail.offsetLeft-rail.scrollLeft)?i:best,0);status.textContent=`${active+1} of 5 pathways`;updateControls()})},{passive:true});updateControls();
 root.querySelector('[data-motion-toggle]').addEventListener('click',()=>requestAnimationFrame(()=>{
  configure();
  if(paused())root.querySelectorAll('.fl-hero h1,.fl-hero figure,.fl-hero-copy,.fl-hero figcaption').forEach(element=>{element.getAnimations().forEach(animation=>animation.cancel());element.style.transform='none';element.style.opacity='1';});
 }));
 reduced.addEventListener('change',configure);desktop.addEventListener('change',configure);
 const observer=new IntersectionObserver(entries=>{if(entries.some(e=>e.isIntersecting)&&!ready){ready=true;configure();observer.disconnect()}},{rootMargin:'800px'});observer.observe(stage);
 stage.classList.toggle('is-choreographed',desktop.matches&&!reduced.matches);
 const sourcePhotos=Object.fromEntries([...root.querySelectorAll('[data-rich-care-source]')].map(t=>[t.dataset.richCareSource,t.content.querySelector('img')]));
 const words=root.querySelector('[data-care-words]'),photo=root.querySelector('[data-care] figure img');
 const updateCare=()=>{const source=sourcePhotos[words.textContent.trim()];if(source){photo.src=source.getAttribute('src');photo.srcset=source.getAttribute('srcset');photo.alt='Illustrative personal-care detail; not a clinic procedure or result';}};
 new MutationObserver(updateCare).observe(words,{subtree:true,childList:true,characterData:true});updateCare();
 window.addEventListener('pagehide',clear);window.addEventListener('pageshow',e=>{if(e.persisted)configure()});
}
