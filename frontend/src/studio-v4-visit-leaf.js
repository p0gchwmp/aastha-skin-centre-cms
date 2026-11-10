import gsap from 'gsap';

export async function mountVisitLeaf(host, canMove) {
  await document.fonts.ready;
  if (!host.isConnected || !canMove()) return;
  const canvas = host.querySelector('canvas');
  const toggle = host.querySelector('button');
  const notes = document.getElementById(toggle.getAttribute('aria-controls'));
  const context = canvas.getContext('2d');
  if (!context || !notes) return;

  const paper = document.createElement('canvas');
  paper.width = 426;
  paper.height = 186;
  const ink = paper.getContext('2d');
  if (!ink) return;

  const colors = getComputedStyle(host);
  const textColor = colors.getPropertyValue('--st-ink').trim();
  const paperColor = colors.getPropertyValue('--st-white').trim();
  const backColor = colors.getPropertyValue('--st-sage').trim();
  const deskColor = colors.getPropertyValue('--st-deep').trim();
  const display = colors.getPropertyValue('--st-display').trim();
  const body = colors.getPropertyValue('--st-body').trim();
  const { width, height } = canvas;
  const x0 = 27;
  const y0 = 32;
  const { width: leafWidth, height: leafHeight } = paper;
  const slice = 6;
  const model = { turn: notes.open ? 1 : 0 };
  let gesture;
  let settle;

  ink.fillStyle = paperColor;
  ink.fillRect(0, 0, leafWidth, leafHeight);
  ink.strokeStyle = textColor;
  ink.lineWidth = 1;
  ink.strokeRect(15, 15, leafWidth - 30, leafHeight - 30);
  ink.fillStyle = textColor;
  ink.font = `550 40px ${display}`;
  ink.fillText('Visit notes', 34, 76);
  for (let y = 110; y <= 148; y += 19) {
    ink.beginPath();
    ink.moveTo(34, y);
    ink.lineTo(leafWidth - 34, y);
    ink.stroke();
  }

  function render() {
    context.fillStyle = deskColor;
    context.fillRect(0, 0, width, height);
    context.fillStyle = backColor;
    context.fillRect(x0, y0, leafWidth, leafHeight);
    context.fillStyle = textColor;
    context.font = `550 25px ${display}`;
    context.fillText('Bring a question', 227, 113);
    context.font = `650 15px ${body}`;
    context.fillText('Use the headings below', 231, 144);

    let x = x0;
    let depth = 0;
    for (let column = 0; column < leafWidth; column += slice) {
      const along = column / leafWidth;
      const angle = model.turn * Math.PI * Math.pow(along, .85);
      const dx = Math.cos(angle) * slice;
      const cast = Math.sin(angle);
      depth += cast * slice;
      const lift = depth * .16;
      const spread = 1 + depth * .00085;

      context.save();
      context.translate(x, y0 - lift);
      context.transform(dx / slice, -cast * .14, 0, spread, 0, 0);
      if (dx > 0) {
        context.drawImage(paper, column, 0, slice, leafHeight, 0, 0, slice + .65, leafHeight);
      } else {
        context.fillStyle = backColor;
        context.fillRect(0, 0, slice + .65, leafHeight);
      }
      context.globalAlpha = cast * .22;
      context.fillStyle = deskColor;
      context.fillRect(0, 0, slice + .65, leafHeight);
      context.restore();
      x += dx;
    }
  }

  const snap = () => {
    settle?.kill();
    const turn = notes.open ? 1 : 0;
    toggle.setAttribute('aria-expanded', String(notes.open));
    toggle.textContent = notes.open ? 'Close the visit notes' : 'Turn the page for visit notes';
    if (canMove()) {
      settle = gsap.to(model, { turn, duration: .36, ease: 'power3.out', onUpdate: render });
    } else {
      model.turn = turn;
      render();
    }
  };

  const finish = (event, accept) => {
    if (!gesture || gesture.id !== event.pointerId) return;
    const open = model.turn > .44;
    gesture = undefined;
    if (accept && open !== notes.open) notes.open = open;
    else snap();
  };

  canvas.addEventListener('pointerdown', event => {
    const bounds = canvas.getBoundingClientRect();
    const ratio = (event.clientX - bounds.left) / bounds.width;
    if (!event.isPrimary || event.button !== 0 || !canMove() || (notes.open ? ratio > .52 : ratio < .58)) return;
    canvas.setPointerCapture(event.pointerId);
    settle?.kill();
    gesture = { id: event.pointerId, start: event.clientX, turn: model.turn };
  });
  canvas.addEventListener('pointermove', event => {
    if (!gesture || gesture.id !== event.pointerId) return;
    model.turn = Math.max(0, Math.min(1, gesture.turn +
      (gesture.start - event.clientX) / (canvas.clientWidth * .65)));
    render();
  });
  canvas.addEventListener('pointerup', event => finish(event, true));
  canvas.addEventListener('pointercancel', event => finish(event, false));
  canvas.addEventListener('lostpointercapture', event => finish(event, false));
  toggle.addEventListener('click', () => { notes.open = !notes.open; });
  notes.addEventListener('toggle', snap);

  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const root = host.closest('[data-v4]');
  const reconcile = () => {
    if (canMove()) return;
    gesture = undefined;
    snap();
  };
  reduced.addEventListener('change', reconcile);
  root.addEventListener('studio:motion', reconcile);
  window.addEventListener('pagehide', event => {
    settle?.kill();
    if (event.persisted) return;
    reduced.removeEventListener('change', reconcile);
    root.removeEventListener('studio:motion', reconcile);
  });

  host.hidden = false;
  snap();
}
