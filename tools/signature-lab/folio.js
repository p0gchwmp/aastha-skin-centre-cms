const folio = document.querySelector("[data-folio]");
const stage = folio.querySelector("[data-paper-stage]");
const canvas = folio.querySelector("[data-paper-canvas]");
const toggle = folio.querySelector("[data-paper-toggle]");
const grip = folio.querySelector("[data-paper-grip]");
const status = folio.querySelector("[data-paper-status]");
const chapters = [...document.querySelectorAll(".folio-chapter h3")].map(h => h.textContent);
const reduced = matchMedia("(prefers-reduced-motion: reduce)");
const supportsPaper = Boolean(window.PointerEvent && window.CanvasRenderingContext2D);
const interactive = () => supportsPaper && !reduced.matches && !document.hidden;
const clamp = (value, min, max) => Math.min(max, Math.max(min, value));
let paper, loading, drag, frame, previous;
let position = 0, speed = 0, target = 0, twist = 0;
let opened = false;
let suppressClickUntil = 0;

function syncControls() {
  const label = opened ? "Close the folio" : "Open the folio";
  toggle.textContent = label;
  grip.setAttribute("aria-label", label);
  toggle.setAttribute("aria-pressed", String(opened));
  grip.setAttribute("aria-pressed", String(opened));
  status.textContent = opened ? "Folio open. Three published sections follow."
    : interactive() ? "Drag the corner to turn the cover." : "Three published sections";
  stage.dataset.open = String(opened);
  stage.querySelector("[data-paper-kicker]").textContent = opened ? "FROM THE PUBLISHED GUIDE" : "CONSULTATION NOTES";
  stage.querySelector("[data-paper-head]").textContent = opened ? "Inside the folio" : "Before your consultation";
}

function draw() {
  if (!paper || !interactive()) return;
  canvas.hidden = false;
  stage.classList.add("is-rendered");
  paper.draw(clamp(position, -.015, 1.025), twist);
  stage.dataset.progress = position.toFixed(3);
}

function tick(now) {
  frame = undefined;
  if (!interactive()) return;
  const dt = clamp((now - previous) / 1000, .001, .033);
  previous = now;
  if (!drag) {
    speed += (176 * (target - position) - 18 * speed) * dt;
    position += speed * dt;
    twist *= Math.pow(.02, dt);
  }
  draw();
  if (drag) return;
  if (Math.abs(speed) + Math.abs(position - target) + Math.abs(twist) < .004) {
    position = target;
    twist = 0;
    draw();
    return;
  }
  frame = requestAnimationFrame(tick);
}

function schedule() {
  if (frame || !interactive()) return;
  previous = performance.now();
  frame = requestAnimationFrame(tick);
}

async function prepare() {
  if (!interactive()) return;
  if (!loading) {
    stage.dataset.paperLoading = "";
    loading = import("./paper.js").then(({ createPaper }) => {
      paper = createPaper(canvas, stage, chapters);
      stage.dataset.paperReady = "";
      draw();
    }).catch(() => {
      grip.hidden = true;
      canvas.hidden = true;
      stage.classList.remove("is-rendered");
    }).finally(() => { delete stage.dataset.paperLoading; });
  }
  await loading;
}

async function setOpen(value) {
  opened = value;
  target = value ? 1 : 0;
  syncControls();
  await prepare();
  if (paper && interactive()) schedule();
  else position = target;
}

function start(event) {
  if (!interactive() || drag || event.button !== 0) return;
  const fromGrip = Boolean(event.target.closest("[data-paper-grip]"));
  if (!fromGrip && event.pointerType !== "mouse") return;
  drag = { id: event.pointerId, x: event.clientX, y: event.clientY, start: position, moved: false };
  speed = 0;
  (fromGrip ? grip : stage).setPointerCapture(event.pointerId);
  prepare();
}

function move(event) {
  if (!drag || event.pointerId !== drag.id) return;
  const dx = drag.x - event.clientX, dy = event.clientY - drag.y;
  if (!drag.moved && Math.abs(dx) + Math.abs(dy) < 7) return;
  drag.moved = true;
  position = clamp(drag.start + dx / (stage.clientWidth * .53), 0, 1);
  twist = clamp(dy / (stage.clientHeight * .33), -1.15, 1.15);
  schedule();
}

function release(event) {
  if (!drag || event.pointerId !== drag.id) return;
  const moved = drag.moved;
  drag = undefined;
  if (moved) {
    suppressClickUntil = performance.now() + 300;
    setOpen(event.type === "pointercancel" ? opened : position >= .42);
  }
}

function reset() {
  cancelAnimationFrame(frame);
  frame = undefined;
  drag = undefined;
  position = target;
  twist = 0;
  speed = 0;
  const hideGrip = !interactive();
  if (hideGrip && grip === document.activeElement) toggle.focus();
  grip.hidden = hideGrip;
  syncControls();
  canvas.hidden = true;
  stage.classList.remove("is-rendered");
  if (interactive() && paper) draw();
}

stage.addEventListener("pointerdown", start);
stage.addEventListener("pointermove", move);
stage.addEventListener("pointerup", release);
stage.addEventListener("pointercancel", release);
// A touch drag can suppress Chromium's next compatibility click.
let tapStart;
let lastTouchToggle = -Infinity;
toggle.addEventListener("pointerdown", event => {
  if (event.pointerType === "touch") {
    tapStart = { id: event.pointerId, x: event.clientX, y: event.clientY };
  }
});
toggle.addEventListener("pointercancel", () => { tapStart = undefined; });
toggle.addEventListener("pointerup", event => {
  const start = tapStart;
  tapStart = undefined;
  if (!start || event.pointerId !== start.id) return;
  if (Math.hypot(event.clientX - start.x, event.clientY - start.y) > 9) return;
  lastTouchToggle = performance.now();
  setOpen(!opened);
});
toggle.addEventListener("click", event => {
  if (event.detail && performance.now() - lastTouchToggle < 400) return;
  setOpen(!opened);
});
grip.addEventListener("click", () => {
  if (performance.now() >= suppressClickUntil) setOpen(!opened);
});
new ResizeObserver(() => {
  paper?.resize();
  if (paper) draw();
}).observe(stage);
reduced.addEventListener("change", reset);
document.addEventListener("visibilitychange", reset);
window.addEventListener("pagehide", reset);
toggle.hidden = false;
reset();
