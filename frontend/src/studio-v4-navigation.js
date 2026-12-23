const owners=new WeakMap();
export function mountNavigation(menu,root,canMove){
 if(owners.has(menu))return owners.get(menu);
 const summary=menu.querySelector('summary'),panel=menu.querySelector('.st-menu-panel'),abort=new AbortController(),{signal}=abort;
 let animation=null,disposed=false;
 const place=()=>{
  if(!menu.open)return;
  const dock=document.querySelector('.st-mobile-contact'),d=dock&&getComputedStyle(dock).display!=='none'?dock.getBoundingClientRect().height:0;
  const viewport=window.visualViewport, start=viewport?.offsetTop||0, height=viewport?.height||innerHeight;
  const bottom=start+height-d-12;
  const top=Math.max(start+8,Math.min(summary.getBoundingClientRect().bottom+12,bottom-160));
  panel.style.top=`${top}px`;panel.style.maxHeight=`${Math.max(96,bottom-top)}px`;
 };
 const close=focus=>{if(!menu.open)return;menu.open=false;animation?.cancel();animation=null;if(focus)summary.focus({preventScroll:true})};
 const sync=()=>{summary.setAttribute('aria-expanded',String(menu.open));summary.setAttribute('aria-label',menu.open?'Close navigation':'Explore Aastha');animation?.cancel();animation=null;if(menu.open){place();if(canMove())animation=panel.animate([{clipPath:'inset(0 0 22% 0)',transform:'translateY(-4px)'},{clipPath:'inset(0)',transform:'translateY(0)'}],{duration:245,easing:'cubic-bezier(.22,1,.36,1)'})}};
 menu.addEventListener('toggle',sync,{signal});
 menu.addEventListener('keydown',e=>{if(e.key==='Escape'&&menu.open){e.preventDefault();close(true)}},{signal});
 menu.addEventListener('focusout',e=>{if(e.relatedTarget&&!menu.contains(e.relatedTarget))close(false)},{signal});
 document.addEventListener('pointerdown',e=>{if(menu.open&&!menu.contains(e.target))close(false)},{signal});
 window.addEventListener('resize',place,{signal});
 window.visualViewport?.addEventListener('resize',place,{signal});
 window.visualViewport?.addEventListener('scroll',place,{passive:true,signal});
 // Focusing a menu search field may cause the phone's viewport to scroll.
 // Keep the disclosure available rather than closing it during text entry.
 window.addEventListener('scroll',()=>{if(!menu.open)return;if(panel.contains(document.activeElement))place();else close(false)},{passive:true,signal});
 const stopMotion=()=>{if(!canMove()){animation?.cancel();animation=null}};
 root.addEventListener('studio:motion',stopMotion,{signal});
 matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change',stopMotion,{signal});
 menu.querySelectorAll('[data-nav-note]').forEach(a=>{const show=()=>{const note=menu.querySelector('[data-nav-preview]');if(note)note.textContent=a.dataset.navNote};a.addEventListener('pointerenter',show,{signal});a.addEventListener('focus',show,{signal})});
 menu.querySelectorAll('nav a').forEach(a=>{const u=new URL(a.href);if(u.pathname===location.pathname)a.setAttribute('aria-current','page');else if(u.pathname!=='/'&&location.pathname.startsWith(u.pathname))a.dataset.activeSection=''});
 const back=root.querySelector('[data-v11-search-return]');
 if(back&&document.referrer&&history.length>1){try{const from=new URL(document.referrer);if(from.origin===location.origin&&from.pathname!==location.pathname){back.firstChild.textContent='Return to previous page';back.addEventListener('click',e=>{if(e.ctrlKey||e.metaKey||e.altKey||e.shiftKey)return;e.preventDefault();history.back()},{signal})}}catch{}}
 sync();const controller={snapshot:()=>({open:menu.open,disposed,animation:!!animation}),destroy(){if(disposed)return;close(false);disposed=true;abort.abort();panel.style.removeProperty('top');panel.style.removeProperty('max-height');summary.removeAttribute('aria-expanded');owners.delete(menu)}};
 menu.navigationController=controller;owners.set(menu,controller);window.addEventListener('pagehide',e=>{if(e.persisted)close(false);else controller.destroy()},{signal});return controller;
}
