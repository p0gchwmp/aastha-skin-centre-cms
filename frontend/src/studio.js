import { animate, scroll } from 'motion';

const root=document.querySelector('[data-studio]');
if(root){
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 const cleanups=[],animations=new Map();
 let paused=false;
 try{paused=localStorage.getItem('aastha-studio-motion')==='paused'}catch{}
 const canMove=()=>!reduced.matches&&!paused;
 const swap=(node)=>{if(!canMove()||!node)return;animations.get(node)?.cancel();const a=animate(node,{transform:['translateY(9px)','translateY(0px)']},{duration:.26,ease:[.22,1,.36,1]});animations.set(node,a)};
 const pauseButton=root.querySelector('[data-st-pause]');
 const publishMotion=()=>{root.classList.toggle('is-paused',paused||reduced.matches);if(pauseButton){pauseButton.hidden=reduced.matches;pauseButton.setAttribute('aria-pressed',String(paused));pauseButton.firstChild.textContent=paused?'Resume motion':'Pause motion'}root.dispatchEvent(new CustomEvent('studio:motion'))};
 pauseButton?.addEventListener('click',()=>{paused=!paused;try{localStorage.setItem('aastha-studio-motion',paused?'paused':'running')}catch{}if(paused)animations.forEach(a=>a.cancel());publishMotion()});
 reduced.addEventListener('change',publishMotion);publishMotion();

 // Native disclosure remains usable without enhancement. Escape returns focus.
 root.querySelectorAll('[data-st-menu]').forEach(menu=>{
  if(menu.hasAttribute('data-v11-navigation'))return;
  const summary=menu.querySelector('summary'),panel=menu.querySelector('.st-menu-panel');let keyboardOpen=false;summary.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' ')keyboardOpen=true});summary.addEventListener('pointerdown',()=>keyboardOpen=false);
  menu.addEventListener('toggle',()=>{summary.setAttribute('aria-expanded',String(menu.open));if(menu.open&&!keyboardOpen)swap(panel)});
  menu.addEventListener('keydown',e=>{if(e.key==='Escape'){menu.open=false;summary.focus()}});
  menu.addEventListener('focusout',e=>{if(e.relatedTarget&&!menu.contains(e.relatedTarget))menu.open=false});
  document.addEventListener('pointerdown',e=>{if(menu.open&&!menu.contains(e.target))menu.open=false});
  menu.querySelectorAll('[data-nav-note]').forEach(a=>{const show=()=>{menu.querySelector('[data-nav-preview]').textContent=a.dataset.navNote;const img=menu.querySelector('[data-nav-image]');if(!img)return;if(a.dataset.navPhoto){img.src=a.dataset.navPhoto;img.hidden=false}else img.hidden=true};a.addEventListener('pointerenter',show);a.addEventListener('focus',show)});
 });

 // Real links are the no-JS atlas. Selection enhances them into a stable media stage.
 root.querySelectorAll('[data-st-atlas]').forEach(atlas=>{
  if(atlas.hasAttribute('data-v6-atlas'))return;
  const choices=[...atlas.querySelectorAll('[data-atlas-choice]')],panels=[...atlas.querySelectorAll('[data-atlas-panel]')];
  const select=(key,move)=>{choices.forEach(a=>{const active=a.dataset.atlasChoice===key;a.setAttribute('aria-expanded',String(active));a.classList.toggle('is-selected',active)});panels.forEach(p=>{
   p.hidden=p.dataset.atlasPanel!==key;
   if(p.hidden)return;
   if(move)swap(p);
  });atlas.dataset.selected=key};
  choices.forEach(a=>a.addEventListener('click',e=>{if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;e.preventDefault();select(a.dataset.atlasChoice,e.detail!==0)}));
  atlas.classList.add('is-ready');const hashKey=location.hash.replace('#atlas-','');select(choices.some(a=>a.dataset.atlasChoice===hashKey)?hashKey:choices[0]?.dataset.atlasChoice,false);
 });

 root.querySelectorAll('[data-st-branches]').forEach(branches=>{
  const choices=[...branches.querySelectorAll('[data-branch-choice]')],panels=[...branches.querySelectorAll('[data-branch-panel]')];
  const select=(key,motion)=>{choices.forEach(a=>a.setAttribute('aria-expanded',String(a.dataset.branchChoice===key)));panels.forEach(p=>{p.hidden=p.dataset.branchPanel!==key;if(!p.hidden&&motion)swap(p)});branches.dataset.selected=key};
  choices.forEach(a=>a.addEventListener('click',e=>{if(e.metaKey||e.ctrlKey||e.shiftKey)return;e.preventDefault();select(a.dataset.branchChoice,e.detail!==0)}));
  branches.classList.add('is-ready');const slug=location.hash.startsWith('#visit-')?location.hash.replace('#visit-',''):location.pathname.split('/').filter(Boolean).at(-1);select(choices.some(a=>a.dataset.branchChoice===slug)?slug:choices[0]?.dataset.branchChoice,false);
 });

 // Click-safe native rail: drag has a 7px threshold and never replaces vertical touch scrolling.
 root.querySelectorAll('[data-st-rail]').forEach(section=>{
  const rail=section.querySelector('.st-rail'),prev=section.querySelector('[data-rail-prev]'),next=section.querySelector('[data-rail-next]'),status=section.querySelector('[data-rail-status]'),items=[...rail.children];
  section.querySelector('.st-rail-controls').hidden=false;
  const stride=()=>items[1]?items[1].offsetLeft-items[0].offsetLeft:rail.clientWidth;
  const update=()=>{const index=Math.min(items.length-1,Math.max(0,Math.round(rail.scrollLeft/stride())));status.textContent=`${index+1} of ${items.length}`;prev.disabled=rail.scrollLeft<5;next.disabled=rail.scrollLeft+rail.clientWidth>=rail.scrollWidth-5};
  const step=(direction,instant=false)=>rail.scrollBy({left:stride()*direction,behavior:canMove()&&!instant?'smooth':'instant'});
  prev.addEventListener('click',e=>step(-1,e.detail===0));next.addEventListener('click',e=>step(1,e.detail===0));rail.addEventListener('scroll',update,{passive:true});rail.addEventListener('keydown',e=>{if(e.target!==rail)return;if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();step(e.key==='ArrowRight'?1:-1,true)}});
  let drag=null,suppress=false;
  rail.addEventListener('pointerdown',e=>{if(e.pointerType!=='mouse'||e.button!==0)return;drag={x:e.clientX,left:rail.scrollLeft,id:e.pointerId,moved:false};suppress=false});
  rail.addEventListener('pointermove',e=>{if(!drag)return;const dx=e.clientX-drag.x;if(Math.abs(dx)>7){drag.moved=true;suppress=true;rail.setPointerCapture(drag.id);rail.classList.add('is-dragging');rail.scrollLeft=drag.left-dx}});
  const release=()=>{if(!drag)return;const moved=drag.moved;drag=null;rail.classList.remove('is-dragging');if(moved){const index=Math.round(rail.scrollLeft/stride());rail.scrollTo({left:index*stride(),behavior:canMove()?'smooth':'instant'})}};
  rail.addEventListener('pointerup',release);rail.addEventListener('pointercancel',release);rail.addEventListener('lostpointercapture',release);rail.addEventListener('click',e=>{if(suppress){e.preventDefault();e.stopImmediatePropagation();suppress=false}},true);rail.addEventListener('dragstart',e=>e.preventDefault());new ResizeObserver(update).observe(rail);update();
 });

 const folio=root.querySelector('[data-st-folio]:not([data-v4-interface="treatment-folio-v1"])');
 if(folio){
  const cards=[...folio.querySelectorAll('[data-folio-sheet]')],region=folio.querySelector('.st-folio-scroll'),stage=folio.querySelector('.st-folio-stage'),spread=folio.querySelector('[data-folio-spread]');
  const wide=matchMedia('(min-width:1101px)');let stop=null,metrics=[],progress=0,locked=false,focused=false,engine=null,version=0;
  const flat=()=>cards.forEach(c=>c.style.removeProperty('transform'));
  const measure=()=>{flat();const r=stage.getBoundingClientRect();metrics=cards.map((card,i)=>{const b=card.getBoundingClientRect();return{x:r.width/2-(b.left-r.left)-b.width/2,y:r.height/2-(b.top-r.top)-b.height/2,rotation:(i-2.5)*3.2}})};
  const pose=p=>{progress=p;if(!canMove()||locked||focused){flat();return}cards.forEach((card,i)=>{const m=metrics[i];if(!m)return;const arrival=Math.max(0,Math.min(1,(p*1.8-i*.045)/.62)),opening=Math.max(0,Math.min(1,(p-.52)/.42));const smooth=1-(1-opening)**3;card.style.transform=`translate3d(${m.x*(1-smooth)}px,${(m.y+(1-arrival)*650)*(1-smooth)}px,0) rotate(${m.rotation*(1-smooth)}deg) scale(${1+(1-smooth)*.24})`})};
  const setup=async()=>{const ticket=++version;stop?.();stop=null;engine?.destroy();engine=null;flat();folio.classList.remove('is-choreographed');spread.hidden=true;if(!wide.matches||!canMove())return;folio.classList.add('is-choreographed');spread.hidden=false;measure();
   if(new URLSearchParams(location.search).get('engine')==='gsap'){
    const {setupGsap}=await import('./studio-gsap.js');if(ticket!==version)return;engine=setupGsap({root:folio,region,cards,pose});root.dataset.folioEngine='gsap';
   }else{stop=scroll(pose,{target:region,offset:['start 110px','end end']});root.dataset.folioEngine='motion'}
  };
  spread.addEventListener('click',event=>{locked=!locked;spread.setAttribute('aria-pressed',String(locked));spread.firstChild.textContent=locked?'Return to scroll sequence':'Spread the collection';if(engine&&event.detail!==0){engine.spread(()=>{if(locked)flat();else pose(progress)})}else{if(locked)flat();else pose(progress)}});
  folio.addEventListener('focusin',e=>{if(e.target.closest('[data-folio-sheet]')){focused=true;flat()}});folio.addEventListener('focusout',e=>{if(!e.relatedTarget?.closest('[data-folio-sheet]')){focused=false;pose(progress)}});
  wide.addEventListener('change',setup);root.addEventListener('studio:motion',()=>{if(canMove())setup();else{flat();engine?.pause();}});window.addEventListener('resize',()=>{if(wide.matches&&canMove()){measure();pose(progress)}});document.fonts.ready.then(setup);cleanups.push(()=>{stop?.();engine?.destroy()});
 }

 // One continuous camera-like cover handoff, without hiding the headline or delaying the action.
 const cover=root.querySelector('.st-cover'),coverMedia=root.querySelector('[data-cover-media]');
 if(cover&&coverMedia){const stop=scroll(p=>{coverMedia.style.transform=canMove()?`translate3d(0,${p*125}px,0) scale(${1-p*.18})`:''},{target:cover,offset:['start start','end start']});cleanups.push(stop);root.addEventListener('studio:motion',()=>{if(!canMove())coverMedia.style.removeProperty('transform')})}

 const care=root.querySelector('[data-st-care]');
 if(care){const stages=[...care.querySelectorAll('[data-st-care-stage]')],links=[...care.querySelectorAll('.st-care-companion a')],words=['Understand','Examine','Explain','Plan','Review'];const observer=new IntersectionObserver(entries=>{for(const e of entries)if(e.isIntersecting){const i=+e.target.dataset.stCareStage;care.querySelector('[data-care-current]').textContent=words[i];care.querySelector('[data-care-context]').textContent=['History and priorities','Clinical examination','Options and limitations','Individual planning','Response and tolerability'][i];care.querySelectorAll('[data-care-node]').forEach((n,j)=>n.classList.toggle('is-current',i===j));links.forEach((a,j)=>{if(i===j)a.setAttribute('aria-current','step');else a.removeAttribute('aria-current')})}},{rootMargin:'-22% 0px -48% 0px',threshold:0});stages.forEach(s=>observer.observe(s));cleanups.push(()=>observer.disconnect())}

 root.querySelectorAll('[data-st-reading]').forEach(reading=>{
  if(reading.hasAttribute('data-reading-room'))return;
  const article=reading.querySelector('.st-prose'),links=[...reading.querySelectorAll('nav a[href^="#"]')],meter=reading.querySelector('[data-reading-meter]'),label=reading.querySelector('[data-reading-label]');if(!article)return;
  const headings=[...article.querySelectorAll('h2[id]')];const update=()=>{const active=[...headings].reverse().find(h=>h.getBoundingClientRect().top<180)||headings[0];links.forEach(a=>{if(a.hash===`#${active?.id}`)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')});const r=article.getBoundingClientRect(),p=Math.max(0,Math.min(1,-r.top/Math.max(1,r.height-innerHeight)));if(meter)meter.style.transform=`scaleX(${p})`;if(label)label.textContent=p>=.99?'End of guide':'Reading the published guide'};
  let pending=false;const onScroll=()=>{if(pending)return;pending=true;requestAnimationFrame(()=>{update();pending=false})};window.addEventListener('scroll',onScroll,{passive:true});cleanups.push(()=>window.removeEventListener('scroll',onScroll));if(innerWidth<=700)reading.querySelector('details')?.removeAttribute('open');update();
 });

 root.querySelectorAll('[data-st-directory]').forEach(directory=>{
  const input=directory.querySelector('input'),items=[...directory.querySelectorAll('[data-guide-entry]')],groups=[...directory.querySelectorAll('[data-guide-group]')],count=directory.querySelector('[data-directory-count]'),preview=directory.querySelector('[data-guide-preview]');directory.querySelector('[data-directory-tools]').hidden=false;
  input.addEventListener('input',()=>{const q=input.value.trim().toLocaleLowerCase();let visible=0;items.forEach(item=>{item.hidden=!item.textContent.toLocaleLowerCase().includes(q);if(!item.hidden)visible++});groups.forEach(g=>g.hidden=![...g.querySelectorAll('[data-guide-entry]')].some(e=>!e.hidden));count.textContent=`${visible} published guides`;directory.querySelector('[data-directory-empty]').hidden=visible!==0});
  directory.querySelectorAll('[data-guide-link]').forEach(a=>{const show=()=>{preview.querySelector('span').textContent=a.textContent;preview.querySelector('p').textContent=a.dataset.preview};a.addEventListener('pointerenter',show);a.addEventListener('focus',show)});
 });

 root.querySelectorAll('[data-visit-checklist]').forEach(list=>{const boxes=[...list.querySelectorAll('input')],status=list.querySelector('[data-checklist-status]');boxes.forEach(box=>box.addEventListener('change',()=>{const count=boxes.filter(b=>b.checked).length;status.textContent=count===boxes.length?'Your checklist is complete. Reception still confirms your appointment.':`${count} of ${boxes.length} preparation steps checked. This is your own checklist.`}))});

 root.querySelectorAll('[data-appointment-form]').forEach(form=>{
  if(form.dataset.appointmentController==='v2')form.hidden=false;
  form.addEventListener('invalid',e=>{const field=e.target;e.preventDefault();field.setAttribute('aria-invalid','true');let note=field.parentElement.querySelector('.st-form-field-note');if(!note){note=document.createElement('span');note.className='st-form-field-note';note.id=`st-error-${field.name}`;field.parentElement.append(note);field.setAttribute('aria-describedby',note.id)}note.textContent=field.validity.valueMissing?'Please complete this field.':field.validationMessage;requestAnimationFrame(()=>form.querySelector('[aria-invalid=true]')?.focus())},true);
  form.querySelectorAll('input,select,textarea').forEach(field=>field.addEventListener('input',()=>{if(field.validity.valid){field.removeAttribute('aria-invalid');field.parentElement.querySelector('.st-form-field-note')?.remove();field.removeAttribute('aria-describedby')}}));
 });
 document.addEventListener('aastha:appointment-request-opened',()=>setTimeout(()=>{const status=root.querySelector('[data-form-status]');if(status)status.textContent='Your request is prepared for WhatsApp. Review and send the message there; reception confirms availability. If no tab opened, use the direct WhatsApp link.'},0));
 const progress=root.querySelector('[data-st-progress]');if(progress){let queued=false,maxScroll=Math.max(0,document.documentElement.scrollHeight-innerHeight);const measureScroll=()=>{maxScroll=Math.max(0,document.documentElement.scrollHeight-innerHeight)};const ro=typeof ResizeObserver!=='undefined'?new ResizeObserver(measureScroll):null;ro?.observe(document.body);window.addEventListener('resize',measureScroll,{passive:true});const update=()=>{if(queued)return;queued=true;requestAnimationFrame(()=>{progress.style.transform=`scaleX(${maxScroll>0?Math.min(1,scrollY/maxScroll):0})`;queued=false})};window.addEventListener('scroll',update,{passive:true});update();cleanups.push(()=>{window.removeEventListener('scroll',update);window.removeEventListener('resize',measureScroll);ro?.disconnect()})}
 window.addEventListener('pagehide',event=>{if(event.persisted)return;cleanups.forEach(fn=>fn());animations.forEach(a=>a.cancel())},{once:true});
}
