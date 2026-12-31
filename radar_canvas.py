import json
import streamlit.components.v1 as components

_HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: transparent;
    font-family: Consolas, 'Courier New', monospace;
    overflow: hidden;
  }
  .wrap {
    position: relative;
    width: 100%;
    height: 455px;
    border-radius: 12px;
    border: 1px solid rgba(0, 230, 118, 0.30);
    background: radial-gradient(circle at 46% 50%, #091710 0%, #040906 72%);
    box-shadow: inset 0 0 40px rgba(0, 230, 118, 0.08), 0 8px 28px rgba(0, 0, 0, 0.55);
    overflow: hidden;
  }
  .wrap.alert {
    border-color: rgba(255, 42, 75, 0.72);
    box-shadow: inset 0 0 45px rgba(255, 42, 75, 0.16), 0 0 26px rgba(255, 42, 75, 0.25);
  }
  .wrap.decoy {
    border-color: rgba(0, 229, 255, 0.62);
    box-shadow: inset 0 0 45px rgba(0, 229, 255, 0.14), 0 0 24px rgba(0, 229, 255, 0.22);
  }
  canvas { width: 100%; height: 100%; display: block; }
  .corner {
    position: absolute; width: 16px; height: 16px;
    border-color: rgba(0, 230, 118, 0.8); border-style: solid; pointer-events: none;
  }
  .wrap.alert .corner { border-color: rgba(255, 42, 75, 0.92); }
  .wrap.decoy .corner { border-color: rgba(0, 229, 255, 0.92); }
  .tl { top: 8px; left: 8px; border-width: 2px 0 0 2px; }
  .tr { top: 8px; right: 8px; border-width: 2px 2px 0 0; }
  .bl { bottom: 8px; left: 8px; border-width: 0 0 2px 2px; }
  .br { bottom: 8px; right: 8px; border-width: 0 2px 2px 0; }
  .hud-tag {
    position: absolute; bottom: 10px; left: 16px;
    font-size: 10px; letter-spacing: 0.12em;
    color: rgba(127, 168, 147, 0.9); pointer-events: none;
  }
  .tip {
    position: absolute; display: none; pointer-events: none;
    background: rgba(5, 11, 8, 0.96);
    border: 1px solid rgba(0, 230, 118, 0.58);
    color: #E6F4EC; padding: 8px 11px; border-radius: 7px;
    font-size: 11px; line-height: 1.5;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.65); z-index: 10;
  }
</style>
</head>
<body>
<div id="wrap" class="wrap">
  <div class="corner tl"></div><div class="corner tr"></div>
  <div class="corner bl"></div><div class="corner br"></div>
  <canvas id="c"></canvas>
  <div id="hudTag" class="hud-tag"></div>
  <div id="tip" class="tip"></div>
</div>
<script>
const DATA = __PAYLOAD__;
const wrap = document.getElementById('wrap');
const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d');
const tip = document.getElementById('tip');
const hudTag = document.getElementById('hudTag');

if (DATA.mode === 'alert') wrap.classList.add('alert');
if (DATA.mode === 'decoy') wrap.classList.add('decoy');
const activeLinks = DATA.edges.filter(e => !e.cut).length;
hudTag.textContent = `DOOM // BACHALE  |  SIMULATED NETWORK  |  MODE: ${DATA.mode.toUpperCase()}  |  ACTIVE LINKS: ${activeLinks}/${DATA.edges.length}`;

let W = 900, H = 455, hovered = null;
function resize() {
  const rect = wrap.getBoundingClientRect();
  W = rect.width || 900;
  H = rect.height || 455;
  const dpr = window.devicePixelRatio || 1;
  canvas.width = W * dpr;
  canvas.height = H * dpr;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}
resize();
window.addEventListener('resize', resize);

function toXY(x, y) {
  const padX = 58, padY = 48;
  const nx = (x - (-4.2)) / (5.4 - (-4.2));
  const ny = (3.0 - y) / (3.0 - (-3.0));
  return [padX + nx * (W - 2 * padX), padY + ny * (H - 2 * padY)];
}

const packets = [];
DATA.edges.forEach(e => {
  if (e.cut) return;
  const count = e.hot ? 3 : 2;
  for (let i = 0; i < count; i++) {
    packets.push({
      a: e.a, b: e.b, hot: e.hot,
      t: Math.random(),
      dir: i % 2 === 0 ? 1 : -1,
      speed: e.hot ? (0.011 + Math.random() * 0.008) : (0.004 + Math.random() * 0.003),
    });
  }
});

const nodePos = {};
function updateNodePos() {
  DATA.nodes.forEach(n => { nodePos[n.id] = toXY(n.x, n.y); });
  if (DATA.decoy) nodePos['__DECOY__'] = toXY(DATA.decoy.x, DATA.decoy.y);
}

function drawGridAndZones() {
  ctx.save();
  ctx.strokeStyle = 'rgba(0, 230, 118, 0.05)';
  ctx.lineWidth = 1;
  for (let gx = 0; gx < W; gx += 48) { ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, H); ctx.stroke(); }
  for (let gy = 0; gy < H; gy += 48) { ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(W, gy); ctx.stroke(); }

  const zones = [
    { x1: -3.75, x2: -0.35, label: 'ZONE 01 // DMZ & EDGE' },
    { x1: -0.22, x2: 2.75,  label: 'ZONE 02 // CORE' },
    { x1: 3.05,  x2: 4.95,  label: 'ZONE 03 // CROWN JEWELS' },
  ];
  zones.forEach(z => {
    const [sx, sy] = toXY(z.x1, 2.75);
    const [ex, ey] = toXY(z.x2, -2.65);
    ctx.strokeStyle = 'rgba(0, 230, 118, 0.14)';
    ctx.setLineDash([4, 5]);
    ctx.strokeRect(sx, sy, ex - sx, ey - sy);
    ctx.setLineDash([]);
    ctx.fillStyle = 'rgba(0, 230, 118, 0.02)';
    ctx.fillRect(sx, sy, ex - sx, ey - sy);
    ctx.fillStyle = 'rgba(0, 230, 118, 0.62)';
    ctx.font = 'bold 10px Consolas, monospace';
    ctx.textAlign = 'center';
    ctx.fillText(z.label, (sx + ex) / 2, sy + 14);
  });
  ctx.restore();
}

function drawRadar(time) {
  const [cx, cy] = toXY(0.0, 0.0);
  const maxR = Math.min(W, H) * 0.54;
  const col = DATA.mode === 'alert' ? '255,42,75' : DATA.mode === 'decoy' ? '0,229,255' : '0,230,118';

  ctx.save();
  [0.33, 0.66, 1.0].forEach(f => {
    ctx.beginPath();
    ctx.arc(cx, cy, maxR * f, 0, Math.PI * 2);
    ctx.strokeStyle = `rgba(${col}, 0.12)`;
    ctx.lineWidth = 1;
    ctx.setLineDash([3, 6]);
    ctx.stroke();
  });
  ctx.setLineDash([]);

  const angle = (time * 0.00095) % (Math.PI * 2);
  const steps = 18;
  for (let i = 0; i < steps; i++) {
    const a0 = angle - i * 0.035;
    const a1 = a0 - 0.036;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.arc(cx, cy, maxR, a1, a0);
    ctx.closePath();
    ctx.fillStyle = `rgba(${col}, ${(1 - i / steps) * 0.13})`;
    ctx.fill();
  }
  ctx.beginPath();
  ctx.moveTo(cx, cy);
  ctx.lineTo(cx + Math.cos(angle) * maxR, cy + Math.sin(angle) * maxR);
  ctx.strokeStyle = `rgba(${col}, 0.6)`;
  ctx.lineWidth = 1.6;
  ctx.stroke();
  ctx.restore();
}

function draw(time) {
  updateNodePos();
  ctx.clearRect(0, 0, W, H);
  drawGridAndZones();
  drawRadar(time);

  // Links
  DATA.edges.forEach(e => {
    const [x1, y1] = nodePos[e.a];
    const [x2, y2] = nodePos[e.b];
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);
    if (e.cut) {
      ctx.strokeStyle = 'rgba(100, 116, 139, 0.35)';
      ctx.setLineDash([6, 6]);
      ctx.lineWidth = 1.6;
    } else if (e.hot) {
      ctx.strokeStyle = 'rgba(255, 42, 75, 0.78)';
      ctx.shadowColor = '#FF2A4B';
      ctx.shadowBlur = 11;
      ctx.lineWidth = 2.6;
    } else {
      ctx.strokeStyle = 'rgba(0, 230, 118, 0.34)';
      ctx.lineWidth = 2;
    }
    ctx.stroke();
    ctx.restore();
  });

  // Moving data packets
  packets.forEach(p => {
    p.t += p.speed * p.dir;
    if (p.t > 1) p.t = 0;
    if (p.t < 0) p.t = 1;
    const [x1, y1] = nodePos[p.a];
    const [x2, y2] = nodePos[p.b];
    const px = x1 + (x2 - x1) * p.t;
    const py = y1 + (y2 - y1) * p.t;
    ctx.save();
    ctx.beginPath();
    ctx.arc(px, py, p.hot ? 4.2 : 2.8, 0, Math.PI * 2);
    ctx.fillStyle = p.hot ? '#FF4D6A' : '#00E676';
    ctx.shadowColor = p.hot ? '#FF2A4B' : '#00E676';
    ctx.shadowBlur = p.hot ? 12 : 8;
    ctx.fill();
    ctx.restore();
  });

  // Honeypot Decoy Trap
  if (DATA.decoy) {
    const [ax, ay] = nodePos[DATA.decoy.from];
    const [dx, dy] = nodePos['__DECOY__'];
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(ax, ay); ctx.lineTo(dx, dy);
    ctx.strokeStyle = '#00E5FF';
    ctx.setLineDash([5, 5]);
    ctx.lineDashOffset = -time * 0.04;
    ctx.lineWidth = 2.4;
    ctx.shadowColor = '#00E5FF';
    ctx.shadowBlur = 10;
    ctx.stroke();
    ctx.setLineDash([]);

    const pt = (time * 0.0012) % 1;
    ctx.beginPath();
    ctx.arc(ax + (dx - ax) * pt, ay + (dy - ay) * pt, 4, 0, Math.PI * 2);
    ctx.fillStyle = '#00E5FF';
    ctx.fill();

    // Orbiting shield ring
    ctx.translate(dx, dy);
    ctx.rotate(time * 0.0022);
    ctx.beginPath(); ctx.arc(0, 0, 25, 0, Math.PI * 1.35);
    ctx.strokeStyle = '#00E5FF'; ctx.lineWidth = 2; ctx.stroke();
    ctx.rotate(Math.PI);
    ctx.beginPath(); ctx.arc(0, 0, 25, 0, Math.PI * 0.7);
    ctx.strokeStyle = 'rgba(0, 229, 255, 0.45)'; ctx.stroke();
    ctx.restore();

    ctx.save();
    ctx.translate(dx, dy);
    ctx.rotate(Math.PI / 4);
    ctx.fillStyle = '#00E5FF'; ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 2;
    ctx.shadowColor = '#00E5FF'; ctx.shadowBlur = 18;
    ctx.fillRect(-11, -11, 22, 22); ctx.strokeRect(-11, -11, 22, 22);
    ctx.restore();

    ctx.fillStyle = '#00E5FF';
    ctx.font = 'bold 11px Consolas, monospace';
    ctx.textAlign = 'center';
    ctx.fillText('DECOY TRAP', dx, dy - 28);
  }

  // Nodes + shockwave rings
  DATA.nodes.forEach(n => {
    const [nx, ny] = nodePos[n.id];
    const r = 13 + n.crit * 0.9;

    if (n.pulse) {
      for (const offset of [0, 0.5]) {
        const wave = ((time * 0.0014) + offset) % 1;
        ctx.save();
        ctx.beginPath();
        ctx.arc(nx, ny, r + wave * 36, 0, Math.PI * 2);
        ctx.strokeStyle = n.color;
        ctx.globalAlpha = (1 - wave) * (offset === 0 ? 0.78 : 0.5);
        ctx.lineWidth = 2;
        ctx.stroke();
        ctx.restore();
      }
    }

    ctx.save();
    ctx.beginPath();
    ctx.arc(nx, ny, r, 0, Math.PI * 2);
    ctx.fillStyle = n.color;
    ctx.shadowColor = n.color;
    ctx.shadowBlur = hovered && hovered.id === n.id ? 26 : (n.pulse ? 22 : 12);
    ctx.fill();
    ctx.lineWidth = hovered && hovered.id === n.id ? 3 : 2;
    ctx.strokeStyle = '#040906';
    ctx.stroke();
    ctx.restore();

    ctx.fillStyle = '#040906';
    ctx.font = 'bold 11px Consolas, monospace';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(String(n.crit), nx, ny);

    ctx.textBaseline = 'alphabetic';
    ctx.fillStyle = '#E6F4EC';
    ctx.font = 'bold 11px Consolas, monospace';
    ctx.fillText(n.id, nx, ny - r - 8);
  });

  requestAnimationFrame(draw);
}

canvas.addEventListener('mousemove', e => {
  const rect = canvas.getBoundingClientRect();
  const mx = e.clientX - rect.left;
  const my = e.clientY - rect.top;
  hovered = null;
  DATA.nodes.forEach(n => {
    const [nx, ny] = nodePos[n.id];
    if (Math.hypot(mx - nx, my - ny) <= 15 + n.crit * 0.9) hovered = n;
  });
  if (hovered) {
    tip.style.display = 'block';
    tip.style.left = Math.min(mx + 14, W - 195) + 'px';
    tip.style.top = Math.max(my - 10, 10) + 'px';
    tip.innerHTML = `<b style="color:${hovered.color}">${hovered.id}</b><br/>STATUS: ${hovered.status}<br/>IMPORTANCE: ${hovered.crit}/10<br/>SUSPICION: ${hovered.score.toFixed(2)}`;
  } else {
    tip.style.display = 'none';
  }
});
canvas.addEventListener('mouseleave', () => { hovered = null; tip.style.display = 'none'; });

requestAnimationFrame(draw);
</script>
</body>
</html>
"""


def render_doomsday_radar(payload: dict, height: int = 470):
    html = _HTML_TEMPLATE.replace("__PAYLOAD__", json.dumps(payload))
    components.html(html, height=height, scrolling=False)