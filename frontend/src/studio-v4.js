import './studio-v3.js';
import {scroll} from 'motion';
const root=document.querySelector('[data-v4]');
if(root){
 const reduced=matchMedia('(prefers-reduced-motion: reduce)'),moving=()=>!reduced.matches&&!root.classList.contains('is-paused');
 root.querySelectorAll('[data-v4-concern-jump]').forEach(link=>link.addEventListener('click',event=>{if(event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;const choice=root.querySelector(`[data-atlas-choice="${link.dataset.v4ConcernJump}"]`);if(!choice)return;event.preventDefault();choice.dispatchEvent(new MouseEvent('click',{bubbles:true,detail:event.detail}));history.pushState({},'',link.hash);root.querySelector('#skin-atlas').scrollIntoView({behavior:moving()&&event.detail!==0?'smooth':'instant',block:'start'});if(event.detail===0)choice.focus({preventScroll:true})}));
 root.querySelectorAll('.st-desktop-nav a,.v4-menu-panel nav a').forEach(a=>{if(new URL(a.href).pathname===location.pathname)a.setAttribute('aria-current','page')});
 const cover=root.querySelector('[data-v4-cover]'),material=cover?.querySelector('.v4-cover-material');
 if(cover&&material){const stop=scroll(p=>{material.style.transform=moving()&&innerWidth>1100?`translateY(${-p*55}px) rotate(${p*3}deg)`:''},{target:cover,offset:['start start','end start']});const reset=()=>{if(!moving())material.style.removeProperty('transform')};root.addEventListener('studio:motion',reset);window.addEventListener('pagehide',()=>{stop();root.removeEventListener('studio:motion',reset)},{once:true})}
}
