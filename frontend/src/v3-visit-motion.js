/** GSAP is loaded only for this new, near-view wide-screen visit composition. */
import gsap from 'gsap';import{Flip}from'gsap/Flip';gsap.registerPlugin(Flip);
export function visitMotion(root){let active=null;return{capture(){active?.kill();return Flip.getState(root.querySelectorAll('.v3-visit-card'))},play(state){active=Flip.from(state,{duration:.26,ease:'power2.out',absolute:false,prune:true})},destroy(){active?.kill()}}}
