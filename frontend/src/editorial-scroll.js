import Lenis from 'lenis';
import { ScrollTrigger } from 'gsap/ScrollTrigger';

export function startEditorialScroll(gsap) {
  gsap.registerPlugin(ScrollTrigger);
  const lenis = new Lenis({
    autoRaf: false,
    syncTouch: false,
    smoothWheel: true,
    duration: .64,
    prevent: element => Boolean(element.closest?.('[data-v4-guide], [data-st-menu], dialog, form')),
  });
  const tick = seconds => lenis.raf(seconds * 1000);
  lenis.on('scroll', ScrollTrigger.update);
  gsap.ticker.add(tick);
  ScrollTrigger.refresh();
  return () => {
    gsap.ticker.remove(tick);
    lenis.off('scroll', ScrollTrigger.update);
    lenis.destroy();
  };
}
