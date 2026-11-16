// Optional artwork inspection. Clinical reading, Atlas, Folio and booking keep their owners.
const mounted = new WeakMap();
export function mountPageArtwork(figure, root, canMove) {
  if (mounted.has(figure)) return mounted.get(figure);
  const abort = new AbortController(), signal = abort.signal;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const dialog = figure.querySelector('dialog'), opener = figure.querySelector('[data-page-art-open]');
  const full = dialog.querySelector('[data-page-art-full]'), viewport = full.parentElement;
  const texture = dialog.querySelector('[data-page-art-texture]');
  const image = figure.querySelector('.v10-art-window img');
  const animated = figure.dataset.pageArtwork==='laser-hair';
  let disposed=false,gsap,load,observer,visible=false,raf=0,tween,revision=0;
  const stop=()=>{tween?.kill();tween=null;if(gsap)gsap.killTweensOf(image)};
  const reset=()=>{stop();image.style.removeProperty('transform')};
  const engine=()=>load ||= import('gsap').then(m=>{if(!disposed)gsap=m.gsap;return gsap}).catch(()=>null);
  const update=()=>{
    raf=0;if(disposed||!visible||!animated||innerWidth<=700||!canMove()){reset();return}
    if(!gsap){engine().then(()=>{if(!disposed&&gsap)schedule()});return}
    const r=figure.querySelector('.v10-art-window').getBoundingClientRect();
    const progress=Math.max(0,Math.min(1,(innerHeight-r.top)/(innerHeight+r.height)));
    stop();tween=gsap.to(image,{x:-progress*r.width*.08,duration:.45,ease:'power2.out',overwrite:true,onComplete:()=>tween=null});
  };
  const schedule=()=>{if(!raf&&!disposed)raf=requestAnimationFrame(update)};
  const sync=()=>{if(!canMove())reset();else schedule()};
  const fit=()=>{viewport.classList.remove('is-texture');viewport.scrollTo(0,0);texture.setAttribute('aria-pressed','false');texture.textContent='Explore material detail'};
  opener.hidden=false;
  opener.addEventListener('click',async()=>{
    const token=++revision;fit();
    if(!full.src)full.src=full.dataset.src;
    // Show the accessible frame immediately; decode never delays or traps the user.
    dialog.showModal();
    await full.decode().catch(()=>{});
    if(disposed||token!==revision||!dialog.open||!canMove())return;
    const engineInstance=await engine();
    if(!disposed&&token===revision&&dialog.open&&canMove()&&engineInstance)engineInstance.fromTo(full,{opacity:.65},{opacity:1,duration:.35,ease:'power2.out',clearProps:'opacity'});
  },{signal});
  const closeButton=dialog.querySelector('[data-page-art-close]');
  closeButton.addEventListener('click',()=>dialog.close(),{signal});
  // Native momentum scrolling can suppress click after delivering touchend to Close.
  // A stationary single-finger tap is still the same explicit close command.
  let closeTouch;
  closeButton.addEventListener('touchstart',event=>{
    const touch=event.touches.length===1?event.touches[0]:null;
    closeTouch=touch?{id:touch.identifier,x:touch.clientX,y:touch.clientY}:null;
  },{passive:true,signal});
  closeButton.addEventListener('touchcancel',()=>{closeTouch=null},{signal});
  closeButton.addEventListener('touchend',event=>{
    const start=closeTouch;closeTouch=null;
    const touch=start&&[...event.changedTouches].find(t=>t.identifier===start.id);
    if(!touch||Math.hypot(touch.clientX-start.x,touch.clientY-start.y)>10)return;
    if(event.cancelable)event.preventDefault();
    dialog.close();
  },{passive:false,signal});
  dialog.addEventListener('close',()=>{++revision;gsap?.killTweensOf(full);full.style.removeProperty('opacity');fit();if(!disposed)opener.focus({preventScroll:true})},{signal});
  texture.addEventListener('click',()=>{const active=!viewport.classList.contains('is-texture');fit();if(active){viewport.classList.add('is-texture');texture.setAttribute('aria-pressed','true');texture.textContent='Fit complete artwork';viewport.focus({preventScroll:true})}},{signal});
  const motion=()=>{gsap?.killTweensOf(full);full.style.removeProperty('opacity');sync()};
  root.addEventListener('studio:motion',motion,{signal});reduced.addEventListener('change',motion,{signal});
  if(animated){observer=new IntersectionObserver(entries=>{visible=entries.some(e=>e.isIntersecting);if(visible)schedule();else reset()});observer.observe(figure);window.addEventListener('scroll',schedule,{passive:true,signal});window.addEventListener('resize',schedule,{passive:true,signal})}
  const controller={snapshot:()=>({disposed,dialogOpen:dialog.open,texture:viewport.classList.contains('is-texture'),raf,tweens:(tween?1:0)+(gsap?.getTweensOf(full).length||0),observer:!!observer,engineLoaded:!!gsap}),destroy:()=>{if(disposed)return;disposed=true;++revision;abort.abort();observer?.disconnect();observer=null;cancelAnimationFrame(raf);raf=0;reset();gsap?.killTweensOf(full);full.style.removeProperty('opacity');if(dialog.open)dialog.close();opener.hidden=true;mounted.delete(figure)}};
  figure.pageArtworkController=controller;mounted.set(figure,controller);
  window.addEventListener('pagehide',event=>{if(!event.persisted)controller.destroy()},{signal});
  return controller;
}
