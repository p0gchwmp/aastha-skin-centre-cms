// One controller per actual article. Native headings/anchors remain the content authority.
const owners=new WeakMap();
const clamp=n=>Math.max(0,Math.min(1,n));
export function mountReadingRoom(host,root,canMove){
 if(owners.has(host))return owners.get(host);
 const article=host.querySelector('article.st-prose'),bar=host.querySelector('[data-reading-compass]'),details=host.querySelector('[data-reading-chapters]');
 const masthead=root.querySelector('.v15-masthead');
 const links=[...host.querySelectorAll('[data-reading-link]')];
 const headings=links.map(a=>{const id=decodeURIComponent(a.hash.substring(1));return document.getElementById(id)});
 if(!article||!bar||headings.some(h=>!h))return null;
 const abort=new AbortController(),{signal}=abort,current=host.querySelector('[data-reading-current]'),count=host.querySelector('[data-reading-count]'),progress=host.querySelector('[data-article-progress]'),prev=host.querySelector('[data-reading-prev]'),next=host.querySelector('[data-reading-next]');
 const originalTabs=new Map(headings.map(h=>[h,h.getAttribute('tabindex')]));headings.forEach(h=>h.tabIndex=-1);
 let active=0,raf=0,disposed=false,offset=100,value=0,target=null,targetTimer=0;
 const update=()=>{
  raf=0;if(disposed)return;
  const mastheadHeight=masthead?.getBoundingClientRect().height??0;
  offset=mastheadHeight+bar.getBoundingClientRect().height+24;
  host.style.setProperty('--reading-masthead',`${mastheadHeight}px`);
  host.style.setProperty('--reading-offset',`${offset}px`);
  const positions=headings.map(h=>h.getBoundingClientRect().top);
  const observed=positions.reduce((index,top,i)=>top<=offset+2?i:index,0);
  if(target!==null && Math.abs(positions[target]-offset)<=4){clearTimeout(targetTimer);target=null;}
  active=target ?? observed;
  const r=article.getBoundingClientRect(),dock=document.querySelector('.st-mobile-contact'),dockHeight=dock&&getComputedStyle(dock).display!=='none'?dock.getBoundingClientRect().height:0;
  const start=r.top+scrollY-offset,end=r.bottom+scrollY-(innerHeight-dockHeight-24);
  value=clamp((scrollY-start)/Math.max(1,end-start));progress.value=value*100;
  const nextLabel=links[active].textContent.replace(/^\s*\d+\s*/,'').trim();
  if(current.textContent!==nextLabel){
   current.textContent=nextLabel;
   if(canMove())current.animate([{opacity:.55,transform:'translateY(3px)'},{opacity:1,transform:'none'}],{duration:220,easing:'cubic-bezier(.22,1,.36,1)'});
  }
  count.textContent=`Section ${active+1} of ${headings.length}`;
  links.forEach((a,i)=>{if(i===active)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')});
  prev.disabled=active===0;next.disabled=active===headings.length-1;
 };
 const queue=()=>{if(!raf&&!disposed)raf=requestAnimationFrame(update)};
 const clearTarget=()=>{clearTimeout(targetTimer);target=null;queue()};
 const navigate=(heading,smooth,writeHistory=true)=>{
  if(!heading)return;
  details.open=false;clearTimeout(targetTimer);target=headings.indexOf(heading);update();
  const url=new URL(location.href);url.hash=heading.id;
  if(writeHistory&&url.hash!==location.hash)history.pushState(history.state,'',url.pathname+url.search+url.hash);
  heading.focus({preventScroll:true});
  heading.classList.remove('is-p5-target-pulse');
  void heading.offsetWidth;
  heading.classList.add('is-p5-target-pulse');
  setTimeout(()=>heading.classList.remove('is-p5-target-pulse'),1300);
  window.scrollTo({top:Math.max(0,heading.getBoundingClientRect().top+scrollY-offset),behavior:smooth&&canMove()?'smooth':'instant'});
  targetTimer=setTimeout(clearTarget,1000);queue();
 };
 links.forEach((a,i)=>a.addEventListener('click',e=>{if(e.ctrlKey||e.metaKey||e.altKey||e.shiftKey||e.button!==0)return;e.preventDefault();navigate(headings[i],e.detail!==0)},{signal}));
 prev.addEventListener('click',e=>navigate(headings[Math.max(0,active-1)],e.detail!==0),{signal});next.addEventListener('click',e=>navigate(headings[Math.min(headings.length-1,active+1)],e.detail!==0),{signal});
 details.addEventListener('keydown',e=>{if(e.key==='Escape'&&details.open){e.preventDefault();details.open=false;details.querySelector('summary').focus()}},{signal});
 document.addEventListener('pointerdown',e=>{if(details.open&&!details.contains(e.target))details.open=false},{signal});
 details.addEventListener('focusout',e=>{if(e.relatedTarget&&!details.contains(e.relatedTarget))details.open=false},{signal});
 window.addEventListener('scroll',queue,{passive:true,signal});window.addEventListener('resize',queue,{signal});
 for(const event of ['wheel','touchstart'])window.addEventListener(event,e=>{if(!bar.contains(e.target))clearTarget()},{passive:true,signal});
 window.addEventListener('keydown',event=>{if(['PageUp','PageDown','Home','End','ArrowUp','ArrowDown'].includes(event.key)&&!bar.contains(event.target))clearTarget()},{signal});
 window.addEventListener('scrollend',()=>{if(target!==null && Math.abs(headings[target].getBoundingClientRect().top-offset)<=6)clearTarget()},{passive:true,signal});
 const hash=()=>{const h=headings.find(h=>'#'+h.id===location.hash);if(h)navigate(h,false,false);else queue()};
 window.addEventListener('hashchange',hash,{signal});window.addEventListener('pageshow',e=>{if(e.persisted&&location.hash)hash();else queue()},{signal});
 root.addEventListener('studio:motion',()=>{if(!canMove()){clearTarget();window.scrollTo({top:scrollY,behavior:'instant'});}queue()},{signal});
 const observer=new ResizeObserver(queue);observer.observe(article);observer.observe(bar);if(masthead)observer.observe(masthead);
 host.classList.add('is-enhanced');host.querySelector('[data-reading-controls]').hidden=false;progress.hidden=false;update();
 document.fonts.ready.then(()=>{if(!disposed){if(location.hash)hash();else queue()}});
 const controller={snapshot:()=>({active,value,offset,raf,disposed,observer:!disposed,headings:headings.length}),destroy(){if(disposed)return;disposed=true;abort.abort();observer.disconnect();clearTimeout(targetTimer);cancelAnimationFrame(raf);raf=0;host.classList.remove('is-enhanced');host.style.removeProperty('--reading-offset');host.style.removeProperty('--reading-masthead');links.forEach(a=>a.removeAttribute('aria-current'));for(const[h,tab]of originalTabs){if(tab===null)h.removeAttribute('tabindex');else h.setAttribute('tabindex',tab)}host.querySelector('[data-reading-controls]').hidden=true;progress.hidden=true;details.open=false;owners.delete(host)}};
 host.readingRoomController=controller;owners.set(host,controller);
 window.addEventListener('pagehide',e=>{if(!e.persisted)controller.destroy()},{signal});return controller;
}
