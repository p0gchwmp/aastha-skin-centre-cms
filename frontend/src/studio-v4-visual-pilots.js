// Artwork enhancement only. Published content, directory selection and booking keep their owners.
const mounted = new WeakMap();
const frames = {acne:[1.85,23,27],pigment:[1.85,-22,27],hair:[1.85,23,0],medical:[1.85,-22,0],laser:[1.85,23,-27],aesthetic:[1.85,-22,-27]};
export async function mountVisualPilots(root, canMove) {
  if (mounted.has(root)) return mounted.get(root);
  const abort = new AbortController(), signal = abort.signal;
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  const hosts = [...root.querySelectorAll('[data-v8-pilot]')];
  let disposed = false, gsap, engineLoad, raf = 0, top = 0, height = 1, tweens = new Map();
  const revisions = new WeakMap();
  const nativeStates = new WeakMap();
  const exhibition = hosts.find(h => h.dataset.v8Pilot === 'exhibition');
  const discovery = hosts.find(h => h.dataset.v8Pilot === 'discovery');
  const medical = hosts.find(h => h.dataset.v8Pilot === 'medical');
  let selected = null, detail = false;
  const image = host => host?.querySelector('img');
  const stop = () => { tweens.forEach(t => t.kill()); tweens.clear(); };
  const engine = () => engineLoad ||= import('gsap').then(module => {
    if (!disposed) {
      gsap = module.gsap;
      hosts.forEach(host => {
        const target = image(host), state = nativeStates.get(target);
        // Preserve percentage framing rather than decomposing it into pixels.
        if (state) gsap.set(target, {x:0,y:0,...state});
      });
    }
    return gsap;
  }).catch(() => null);
  const set = (host, values, animate) => {
    if (disposed || !host) return;
    const target = image(host);
    const revision = (revisions.get(target) || 0) + 1;
    revisions.set(target, revision);
    if (!gsap) {
      if (animate && canMove()) {
        engine().then(() => {
          // A newer selection, Pause or teardown wins over a pending import.
          if (!disposed && revisions.get(target) === revision) set(host, values, !!gsap && canMove());
        });
      } else {
        nativeStates.set(target, values);
        target.style.transform = `translate(${values.xPercent || 0}%, ${values.yPercent || 0}%) scale(${values.scale ?? 1})`;
        if (values.clipPath) target.style.clipPath = values.clipPath;
      }
      return;
    }
    tweens.get(target)?.kill();tweens.delete(target);
    gsap.killTweensOf(target);
    if (animate && canMove()) {
      const tween = gsap.to(target, {...values,duration:.8,ease:'power3.inOut',overwrite:true,onComplete:()=>tweens.delete(target)});
      tweens.set(target,tween);
    } else gsap.set(target,values);
  };
  const frame = animate => {
    const [scale,xPercent,yPercent] = selected?.full ? [1,0,0] : frames[selected?.key] || [1,0,0];
    set(discovery,{scale,xPercent,yPercent},animate);
  };
  const scroll = () => {
    raf = 0;
    if (!exhibition || !gsap || disposed) return;
    const p = Math.max(0,Math.min(1,(scrollY+innerHeight-top)/(height+innerHeight)));
    // Mobile uses native horizontal exploration; never compete with a touch pan.
    const active = canMove() && innerWidth > 700;
    set(exhibition,{scale:active ? 1.075-p*.075 : 1,clipPath:active ? `inset(0 ${(1-p)*3}% 0 ${(1-p)*3}%)`:'inset(0 0% 0 0%)'},false);
  };
  const requestScroll = () => { if (!raf && !disposed) raf = requestAnimationFrame(scroll); };
  const measure = () => { if (exhibition) {top=exhibition.getBoundingClientRect().top+scrollY;height=exhibition.offsetHeight;}requestScroll(); };
  const sync = () => {stop();frame(false);set(medical,{scale:detail?1.32:1,xPercent:detail?8:0,yPercent:detail?8:0},false);if(exhibition && canMove() && !gsap)engine().then(requestScroll);requestScroll();};
  const controller = {
    snapshot:()=>({disposed,hosts:hosts.length,tweens:[...tweens.values()].filter(t=>t.isActive()).length,frame:raf,selected,detail,gsapReady:!!gsap}),
    destroy:()=>{if(disposed)return;disposed=true;abort.abort();preference.removeEventListener('change',sync);cancelAnimationFrame(raf);raf=0;stop();hosts.forEach(h=>{if(gsap)gsap.killTweensOf(image(h));image(h).style.removeProperty('transform');image(h).style.removeProperty('clip-path');});if(button){button.hidden=true;button.setAttribute('aria-pressed','false');button.textContent='Inspect illustration detail';}mounted.delete(root);delete root.visualPilotsController;}
  };
  mounted.set(root,controller);root.visualPilotsController=controller;
  root.addEventListener('studio:motion',sync,{signal});preference.addEventListener('change',sync);
  window.addEventListener('pagehide',e=>{if(!e.persisted)controller.destroy();},{signal});
  if (discovery) {
    const preview=discovery.closest('[data-v4-directory-preview]');
    selected={key:preview.dataset.theme,full:!location.hash};
    preview.addEventListener('studio:guide-preview',e=>{selected=e.detail;frame(e.detail.animate);},{signal});
  }
  const button=medical?.querySelector('[data-v8-detail]');
  if(button){button.hidden=false;button.addEventListener('click',()=>{detail=!detail;button.setAttribute('aria-pressed',String(detail));button.textContent=detail?'Return to full illustration':'Inspect illustration detail';set(medical,{scale:detail?1.32:1,xPercent:detail?8:0,yPercent:detail?8:0},true);},{signal});}
  if(exhibition){window.addEventListener('scroll',requestScroll,{passive:true,signal});window.addEventListener('resize',measure,{passive:true,signal});}
  // The panorama has continuous scroll choreography; directory/detail reading
  // starts with native static transforms and loads GSAP only on an animated action.
  if (exhibition && canMove()) await engine();
  if(disposed)return controller;
  sync();measure();
  return controller;
}
