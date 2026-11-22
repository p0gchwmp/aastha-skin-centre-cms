import gsap from 'gsap';
import { Draggable } from 'gsap/Draggable';

export function mountPaper(details, canMove) {
  const abort = new AbortController();
  const { signal } = abort;
  const swatch = details.querySelector('.v12-swatch');
  const controls = details.querySelector('.v12-material-controls');
  const input = controls.querySelector('input');
  const delta = controls.querySelector('.v12-light-pull');
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  const pointer = matchMedia('(hover: hover) and (pointer: fine)');
  let surface, drag, tween, ticket = 0;
  controls.hidden = false;

  const paint = value => {
    input.value = value;
    const light = Number(input.value);
    controls.querySelector('output').value = light + '%';
    swatch.style.setProperty('--light', light + '%');
    surface?.draw(light / 100);
  };
  const stop = () => {
    ticket++;
    tween?.kill();
    drag?.kill();
    drag = undefined;
    delta.hidden = true;
  };
  const sync = async () => {
    if (!canMove() || !pointer.matches) { stop(); return; }
    if (drag) return;
    delta.hidden = false;
    let start;
    const proxy = document.createElement('div');
    gsap.registerPlugin(Draggable);
    drag = Draggable.create(proxy, {
      trigger: delta, type: 'x', dragClickables: true, allowNativeTouchScrolling: true,
      onPress() { start = Number(input.value) - this.x * .26; tween?.kill(); },
      onDrag() { paint(start + this.x * .26); },
      onDragEnd() {
        const position = { value: Number(input.value) };
        tween = gsap.to(position, { value: Math.round(position.value / 5) * 5, duration: .3,
          onUpdate: () => paint(position.value) });
      },
    })[0];
    if (surface) return;
    const pending = ++ticket;
    try {
      const { paperSurface } = await import('./studio-v4-paper-surface.js');
      if (signal.aborted || ticket !== pending || !canMove()) return;
      surface = paperSurface(swatch, () => {
        surface?.destroy();
        surface = undefined;
      });
      paint(input.value);
    } catch {
      // Responsive CSS paper and the same labelled slider remain available.
    }
  };
  delta.addEventListener('keydown', event => {
    if (event.key === ' ' || event.key === 'Enter') { event.preventDefault(); paint(42); }
  }, { signal });
  input.addEventListener('input', () => { tween?.kill(); paint(input.value); }, { signal });
  for (const media of [preference, pointer]) media.addEventListener('change', sync, { signal });
  details.closest('[data-v4]').addEventListener('studio:motion', sync, { signal });
  paint(input.value);
  sync();
  return () => {
    abort.abort();
    stop();
    surface?.destroy();
  };
}
