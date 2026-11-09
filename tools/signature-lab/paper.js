const WIDTH = 520;
const HEIGHT = 650;

function lettering(ctx, text, x, y, limit, line) {
  let row = "";
  for (const word of text.split(" ")) {
    const next = row ? row + " " + word : word;
    if (row && ctx.measureText(next).width > limit) {
      ctx.fillText(row, x, y);
      y += line;
      row = word;
    } else row = next;
  }
  ctx.fillText(row, x, y);
  return y + line;
}

function stock({ color, ink, kicker, title, notes }) {
  const canvas = document.createElement("canvas");
  canvas.width = WIDTH;
  canvas.height = HEIGHT;
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = color;
  ctx.fillRect(0, 0, WIDTH, HEIGHT);

  let seed = 911;
  const random = () => {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return seed / 4294967296;
  };
  for (let i = 0; i < 7500; i++) {
    const x = random() * WIDTH, y = random() * HEIGHT;
    ctx.fillStyle = i % 3 ? "rgba(54,33,38,.09)" : "rgba(255,251,227,.23)";
    ctx.fillRect(x, y, .8 + random(), 1);
  }

  ctx.strokeStyle = ink;
  ctx.fillStyle = ink;
  ctx.lineWidth = 1;
  ctx.strokeRect(30, 30, WIDTH - 60, HEIGHT - 60);
  ctx.font = "600 20px system-ui";
  ctx.fillText(kicker, 50, 75);
  ctx.font = notes ? "49px Georgia" : "73px Georgia";
  let y = lettering(ctx, title, 50, notes ? 165 : 248, 423, notes ? 53 : 69);
  if (notes) {
    ctx.font = "500 22px system-ui";
    notes.forEach((note, i) => {
      y += 19;
      ctx.beginPath();
      ctx.moveTo(50, y - 24);
      ctx.lineTo(470, y - 24);
      ctx.stroke();
      y = lettering(ctx, String(i + 1).padStart(2, "0") + "  " + note, 50, y, 420, 28);
    });
  } else {
    ctx.save();
    ctx.globalAlpha = .22;
    for (let i = 0; i < 5; i++) {
      ctx.beginPath();
      ctx.ellipse(382, 442, 72 + i * 13, 110 + i * 12, -.55, 0, Math.PI * 2);
      ctx.stroke();
    }
    ctx.restore();
  }
  ctx.font = "600 16px system-ui";
  ctx.fillText("AASTHA SKIN CENTRE  /  JAMMU", 50, 588);
  return canvas;
}

function triangle(ctx, texture, source, destination, shade) {
  const [[u0, v0], [u1, v1], [u2, v2]] = source;
  const [p, q, r] = destination;
  const du1 = u1 - u0, du2 = u2 - u0, dv1 = v1 - v0, dv2 = v2 - v0;
  const determinant = du1 * dv2 - du2 * dv1;
  const dx1 = q.x - p.x, dx2 = r.x - p.x, dy1 = q.y - p.y, dy2 = r.y - p.y;
  const a = (dx1 * dv2 - dx2 * dv1) / determinant;
  const b = (dy1 * dv2 - dy2 * dv1) / determinant;
  const c = (dx2 * du1 - dx1 * du2) / determinant;
  const d = (dy2 * du1 - dy1 * du2) / determinant;
  ctx.save();
  ctx.beginPath();
  const center = { x: (p.x + q.x + r.x) / 3, y: (p.y + q.y + r.y) / 3 };
  [p, q, r].forEach((point, i) => {
    const dx = point.x - center.x, dy = point.y - center.y;
    const length = Math.hypot(dx, dy) || 1;
    ctx[i ? "lineTo" : "moveTo"](point.x + dx / length * .52, point.y + dy / length * .52);
  });
  ctx.closePath();
  ctx.clip();
  ctx.transform(a, b, c, d, p.x - a * u0 - c * v0, p.y - b * u0 - d * v0);
  ctx.drawImage(texture, 0, 0);
  ctx.fillStyle = shade;
  ctx.fillRect(0, 0, WIDTH, HEIGHT);
  ctx.restore();
}

export function createPaper(canvas, stage, titles) {
  const ctx = canvas.getContext("2d", { alpha: true });
  if (!ctx) throw new Error("Canvas 2D unavailable");
  const left = stock({ color: "#e5d0a8", ink: "#4b2a3c", kicker: "CLINICAL FOLIO / 01", title: "Acne-scar guide." });
  const front = stock({ color: "#884e57", ink: "#fff1d7", kicker: "CONSULTATION NOTES", title: "Before your consultation" });
  const reverse = stock({ color: "#dabb95", ink: "#4a2c41", kicker: "READING COPY", title: "Acne-scar guide." });
  const under = stock({ color: "#f4e3bf", ink: "#4c2b3f", kicker: "FROM THE PUBLISHED GUIDE", title: "Inside the folio", notes: titles });

  let width, height, density, leafWidth, leafHeight, cx, cy, cols, rows;
  function resize() {
    width = stage.clientWidth;
    height = stage.clientHeight;
    density = Math.min(devicePixelRatio || 1, 1.65);
    canvas.width = Math.round(width * density);
    canvas.height = Math.round(height * density);
    cx = width / 2;
    cy = height * .515;
    leafWidth = width * (width < 500 ? .36 : .32);
    leafHeight = height * (width < 500 ? .65 : .70);
    cols = width < 500 ? 16 : 24;
    rows = width < 500 ? 2 : 3;
  }
  resize();

  function draw(progress, twist) {
    ctx.setTransform(density, 0, 0, density, 0, 0);
    ctx.clearRect(0, 0, width, height);
    ctx.save();
    ctx.shadowColor = "rgba(12,5,15,.75)";
    ctx.shadowBlur = 20;
    ctx.shadowOffsetY = 14;
    ctx.fillStyle = "#79514f";
    ctx.fillRect(cx - leafWidth, cy - leafHeight / 2, leafWidth * 2, leafHeight);
    ctx.restore();
    ctx.drawImage(left, cx - leafWidth, cy - leafHeight / 2, leafWidth, leafHeight);
    ctx.drawImage(under, cx, cy - leafHeight / 2, leafWidth, leafHeight);
    const gutter = ctx.createLinearGradient(cx - 16, 0, cx + 16, 0);
    gutter.addColorStop(0, "#321c2700");
    gutter.addColorStop(.5, "#321c277a");
    gutter.addColorStop(1, "#321c2700");
    ctx.fillStyle = gutter;
    ctx.fillRect(cx - 16, cy - leafHeight / 2, 32, leafHeight);

    if (progress === 0 || progress === 1) {
      const end = progress === 1;
      const x = end ? cx - leafWidth : cx;
      ctx.drawImage(end ? reverse : front, x, cy - leafHeight / 2, leafWidth, leafHeight);
      positionGrip(end ? cx - leafWidth : cx + leafWidth, cy + leafHeight / 2);
      return;
    }

    const angle = Math.PI * progress;
    const flex = Math.max(0, Math.sin(angle));
    if (flex > .02) {
      ctx.save();
      ctx.translate(cx + leafWidth * Math.cos(angle) * .36, cy + leafHeight * .32);
      ctx.scale(leafWidth * .74, leafHeight * .22);
      const shadow = ctx.createRadialGradient(0, 0, .08, 0, 0, 1);
      shadow.addColorStop(0, `rgba(43,23,34,${.4 * flex})`);
      shadow.addColorStop(1, "rgba(43,23,34,0)");
      ctx.fillStyle = shadow;
      ctx.fillRect(-1, -1, 2, 2);
      ctx.restore();
    }
    const camera = Math.max(600, width * 1.14);
    const mesh = [];
    for (let row = 0; row <= rows; row++) {
      const v = row / rows;
      let x = 0, z = 1.3;
      const line = [];
      for (let col = 0; col <= cols; col++) {
        const u = col / cols;
        const bend = angle + flex * ((u - .41) * .65 + twist * (v - .45) * u * .58);
        if (col) {
          x += Math.cos(bend) * leafWidth / cols;
          z += Math.sin(bend) * leafWidth / cols;
        }
        const scale = camera / (camera - z * .65);
        line.push({ x: cx + x * scale, y: cy + ((v - .5) * leafHeight - z * .078) * scale, z, bend });
      }
      mesh.push(line);
    }

    const faces = [];
    for (let col = 0; col < cols; col++) {
      for (let row = 0; row < rows; row++) {
        const a = mesh[row][col], b = mesh[row][col + 1], c = mesh[row + 1][col + 1], d = mesh[row + 1][col];
        faces.push({ a,b,c,d,row,col,z:(a.z + b.z + c.z + d.z) / 4 });
      }
    }
    faces.sort((a, b) => a.z - b.z);
    for (const { a,b,c,d,row,col } of faces) {
      const normal = Math.cos((a.bend + b.bend + c.bend + d.bend) / 4);
      const back = normal < 0;
      const texture = back ? reverse : front;
      const u0 = WIDTH * (back ? 1 - col / cols : col / cols);
      const u1 = WIDTH * (back ? 1 - (col + 1) / cols : (col + 1) / cols);
      const v0 = HEIGHT * row / rows, v1 = HEIGHT * (row + 1) / rows;
      const shade = `rgba(48,24,32,${.31 * (1 - Math.abs(normal))})`;
      // A solid backfill prevents antialiased seams from exposing the stage.
      ctx.fillStyle = back ? "#bc936f" : "#74454e";
      ctx.beginPath();
      ctx.moveTo(a.x, a.y);
      for (const point of [b,c,d]) ctx.lineTo(point.x, point.y);
      ctx.closePath();
      ctx.fill();
      triangle(ctx, texture, [[u0,v0],[u1,v0],[u1,v1]], [a,b,c], shade);
      triangle(ctx, texture, [[u0,v0],[u1,v1],[u0,v1]], [a,c,d], shade);
    }
    const tip = mesh[rows][cols];
    positionGrip(tip.x, tip.y);
  }

  function positionGrip(x, y) {
    stage.style.setProperty("--grip-x", Math.round(x) + "px");
    stage.style.setProperty("--grip-y", Math.round(y) + "px");
  }
  return { draw, resize };
}
