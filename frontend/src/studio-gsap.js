/** Isolated, query-selected comparison. This chunk is never requested by the default candidate. */
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { Flip } from 'gsap/Flip';
import { Draggable } from 'gsap/Draggable';
gsap.registerPlugin(ScrollTrigger,Flip,Draggable);
export function setupGsap({root,region,cards,pose}){
 const ctx=gsap.context(()=>{},root),proxy={progress:0};
 const timeline=gsap.timeline({scrollTrigger:{trigger:region,start:'top 110px',end:'bottom bottom',scrub:true,invalidateOnRefresh:true},onUpdate:()=>pose(proxy.progress)}).to(proxy,{progress:1,ease:'none'});
 const drags=Draggable.create(cards,{type:'x,y',minimumMovement:9,dragClickables:false,allowNativeTouchScrolling:true,onPress(){this.target.style.zIndex='12'},onRelease(){gsap.to(this.target,{x:0,y:0,duration:.35,ease:'power3.out',onComplete:()=>{this.target.style.zIndex='';pose(proxy.progress)}})}});
 requestAnimationFrame(()=>ScrollTrigger.refresh());
 return {spread(change){const before=Flip.getState(cards);change();Flip.from(before,{duration:.6,ease:'power3.inOut',scale:true,absolute:false})},pause(){timeline.pause();drags.forEach(d=>d.disable())},destroy(){drags.forEach(d=>d.kill());timeline.scrollTrigger?.kill();timeline.kill();ctx.revert()}};
}
