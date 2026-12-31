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
    font-family: 'Bahnschrift', 'Segoe UI', Consolas, sans-serif;
    overflow: hidden;
  }
  .wrap {
    position: relative;
    width: 100%;
    height: 468px;
    border-radius: 14px;
    border: 1px solid rgba(196, 181, 253, 0.34);
    background: #000000;
    box-shadow: inset 0 0 40px rgba(139, 92, 246, 0.06), 0 10px 30px rgba(0, 0, 0, 0.78);
    overflow: hidden;
  }
  .wrap.alert {
    border-color: rgba(255, 42, 75, 0.78);
    box-shadow: inset 0 0 45px rgba(255, 42, 75, 0.14), 0 0 26px rgba(255, 42, 75, 0.25);
  }
  .wrap.decoy {
    border-color: rgba(0, 229, 255, 0.65);
    box-shadow: inset 0 0 42px rgba(0, 229, 255, 0.12), 0 0 22px rgba(0, 229, 255, 0.22);
  }
  .wrap.light {
    background: linear-gradient(155deg, #DCE4DF 0%, #CBD5CF 100%);
    border-color: #8CA095;
    box-shadow: 0 10px 28px rgba(12, 23, 18, 0.14);
  }
  .wrap.light .corner { border-color: rgba(76, 29, 149, 0.58); }
  .wrap.light .top-pill {
    color: #0C1712; background: #E8EEEA; border-color: #8CA095;
  }
  .wrap.light .legend {
    color: #1B2C23; background: rgba(232, 238, 234, 0.96); border-color: #9FB0A7;
  }
  .wrap.light .tip {
    background: #0C1712; color: #F5F3FF; border-color: #34D399;
    box-shadow: 0 8px 24px rgba(12, 23, 18, 0.30);
  }
  canvas { width: 100%; height: 100%; display: block; }
  .corner {
    position: absolute; width: 16px; height: 16px;
    border-color: rgba(196, 181, 253, 0.75); border-style: solid; pointer-events: none;
  }
  .wrap.alert .corner { border-color: rgba(255, 42, 75, 0.92); }
  .wrap.decoy .corner { border-color: rgba(0, 229, 255, 0.92); }
  .tl { top: 8px; left: 8px; border-width: 2px 0 0 2px; }
  .tr { top: 8px; right: 8px; border-width: 2px 2px 0 0; }
  .bl { bottom: 8px; left: 8px; border-width: 0 0 2px 2px; }
  .br { bottom: 8px; right: 8px; border-width: 0 2px 2px 0; }

  .top-pill {
    position: absolute; top: 10px; right: 16px;
    font-family: Consolas, monospace; font-size: 10px; letter-spacing: 0.12em;
    color: #C4B5FD;
    background: rgba(12, 9, 22, 0.88);
    border: 1px solid rgba(196, 181, 253, 0.32);
    padding: 4px 10px; border-radius: 999px;
    pointer-events: none;
  }
  .legend {
    position: absolute; bottom: 8px; left: 50%; transform: translateX(-50%);
    display: flex; align-items: center; gap: 14px; white-space: nowrap;
    font-family: Consolas, monospace; font-size: 10.5px; color: #C2B8DF;
    background: rgba(8, 6, 14, 0.92);
    border: 1px solid rgba(196, 181, 253, 0.22);
    padding: 5px 14px; border-radius: 999px;
    pointer-events: none;
  }
  .lg { display: flex; align-items: center; gap: 5px; }
  .sw { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }
  .tip {
    position: absolute; display: none; pointer-events: none;
    background: rgba(6, 4, 12, 0.97);
    border: 1px solid rgba(196, 181, 253, 0.6);
    color: #F5F3FF; padding: 9px 12px; border-radius: 8px;
    font-family: Consolas, monospace; font-size: 11px; line-height: 1.5;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.75); z-index: 10;
  }
</style>
</head>
<body>
<div id="wrap" class="wrap">
  <div class="corner tl"></div><div class="corner tr"></div>
  <div class="corner bl"></div><div class="corner br"></div>
  <div class="top-pill" id="topPill">SIMULATED NETWORK</div>
  <canvas id="c"></canvas>
  <div class="legend">
    <span class="lg"><i class="sw" style="background:#34D399"></i>Normal</span>
    <span class="lg"><i class="sw" style="background:#FBBF24"></i>Next Hop</span>
    <span class="lg"><i class="sw" style="background:#F97316"></i>At Risk</span>
    <span class="lg"><i class="sw" style="background:#FF2A4B"></i>Breached</span>
    <span class="lg"><i class="sw" style="background:#64748B"></i>Offline</span>
    <span class="lg"><i class="sw" style="background:#00E5FF;border-radius:2px;transform:rotate(45deg)"></i>Decoy</span>
    <span style="opacity:0.45">|</span>
    <span>Badge = Importance (1–10)</span>
  </div>
  <div id="tip" class="tip"></div>
</div>
<script>
const DATA = __PAYLOAD__;
const wrap = document.getElementById('wrap');
const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d');
const tip = document.getElementById('tip');
const topPill = document.getElementById('topPill');

if (DATA.mode === 'alert') wrap.classList.add('alert');
if (DATA.mode === 'decoy') wrap.classList.add('decoy');
const IS_LIGHT = DATA.theme === 'light';
if (IS_LIGHT) wrap.classList.add('light');
const activeLinks = DATA.edges.filter(e => !e.cut).length;
topPill.textContent = `SIMULATED • ${activeLinks}/${DATA.edges.length} LINKS ACTIVE`;

let W = 960, H = 468, hovered = null;
function resize() {
  const rect = wrap.getBoundingClientRect();
  W = rect.width || 960;
  H = rect.height || 468;
  const dpr = window.devicePixelRatio || 1;
  canvas.width = W * dpr;
  canvas.height = H * dpr;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}
resize();
window.addEventListener('resize', resize);

function toXY(x, y) {
  const padX = 72, padY = 58;
  const nx = (x - (-3.9)) / (5.1 - (-3.9));
  const ny = (2.8 - y) / (2.8 - (-2.8));
  return [padX + nx * (W - 2 * padX), padY + ny * (H - 2 * padY - 12)];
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
      speed: e.hot ? (0.011 + Math.random() * 0.007) : (0.0042 + Math.random() * 0.0028),
    });
  }
});

const nodePos = {};
function updateNodePos() {
  DATA.nodes.forEach(n => { nodePos[n.id] = toXY(n.x, n.y); });
  if (DATA.decoy) nodePos['__DECOY__'] = toXY(DATA.decoy.x, DATA.decoy.y);
}

function roundRect(x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.lineTo(x + w - r, y); ctx.quadraticCurveTo(x + w, y, x + w, y + r);
  ctx.lineTo(x + w, y + h - r); ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  ctx.lineTo(x + r, y + h); ctx.quadraticCurveTo(x, y + h, x, y + h - r);
  ctx.lineTo(x, y + r); ctx.quadraticCurveTo(x, y, x + r, y);
  ctx.closePath();
}

function drawGridAndZones() {
  ctx.save();
  ctx.fillStyle = IS_LIGHT ? 'rgba(109, 40, 217, 0.14)' : 'rgba(196, 181, 253, 0.09)';
  for (let gx = 24; gx < W; gx += 42) {
    for (let gy = 24; gy < H; gy += 42) {
      ctx.fillRect(gx, gy, 1.4, 1.4);
    }
  }

  const zones = IS_LIGHT ? [
    { x1: -3.65, x2: -0.35, label: 'EDGE / ENTRY', col: 'rgba(5, 150, 105, 0.35)', fill: 'rgba(5, 150, 105, 0.05)', txt: '#047857' },
    { x1: -0.22, x2: 2.75,  label: 'CORE NETWORK', col: 'rgba(109, 40, 217, 0.32)', fill: 'rgba(109, 40, 217, 0.045)', txt: '#5B21B6' },
    { x1: 3.05,  x2: 4.82,  label: 'CRITICAL DATA', col: 'rgba(217, 119, 6, 0.35)', fill: 'rgba(245, 158, 11, 0.06)', txt: '#B45309' },
  ] : [
    { x1: -3.65, x2: -0.35, label: 'EDGE / ENTRY', col: 'rgba(52, 211, 153, 0.22)', fill: 'rgba(52, 211, 153, 0.025)', txt: '#6EE7B7' },
    { x1: -0.22, x2: 2.75,  label: 'CORE NETWORK', col: 'rgba(196, 181, 253, 0.22)', fill: 'rgba(167, 139, 250, 0.03)', txt: '#C4B5FD' },
    { x1: 3.05,  x2: 4.82,  label: 'CRITICAL DATA', col: 'rgba(251, 191, 36, 0.24)', fill: 'rgba(251, 191, 36, 0.025)', txt: '#FCD34D' },
  ];
  zones.forEach(z => {
    const [sx, sy] = toXY(z.x1, 2.72);
    const [ex, ey] = toXY(z.x2, -2.62);
    roundRect(sx, sy, ex - sx, ey - sy, 12);
    ctx.fillStyle = z.fill;
    ctx.fill();
    ctx.strokeStyle = z.col;
    ctx.lineWidth = 1;
    ctx.setLineDash([5, 5]);
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.fillStyle = z.txt;
    ctx.font = 'bold 10px Consolas, monospace';
    ctx.textAlign = 'center';
    ctx.fillText(z.label, (sx + ex) / 2, sy + 16);
  });
  ctx.restore();
}

// Crisp minimalist vector icons per device
function drawDeviceIcon(id, cx, cy, color) {
  ctx.save();
  ctx.strokeStyle = color;
  ctx.fillStyle = color;
  ctx.lineWidth = 1.8;
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';

  if (id === 'Finance DB') {
    // Database cylinder
    ctx.beginPath(); ctx.ellipse(cx, cy - 5, 7, 2.8, 0, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(cx - 7, cy - 5); ctx.lineTo(cx - 7, cy + 5);
    ctx.ellipse(cx, cy + 5, 7, 2.8, 0, Math.PI, 0, true); ctx.lineTo(cx + 7, cy - 5); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(cx, cy, 7, 2.6, 0, 0, Math.PI); ctx.stroke();
  } else if (id === 'Auth Gateway') {
    // Shield + keyhole
    ctx.beginPath();
    ctx.moveTo(cx, cy - 8); ctx.lineTo(cx + 7, cy - 5); ctx.lineTo(cx + 6, cy + 2);
    ctx.quadraticCurveTo(cx + 4, cy + 7, cx, cy + 8.5);
    ctx.quadraticCurveTo(cx - 4, cy + 7, cx - 6, cy + 2);
    ctx.lineTo(cx - 7, cy - 5); ctx.closePath(); ctx.stroke();
    ctx.beginPath(); ctx.arc(cx, cy - 1, 1.8, 0, Math.PI * 2); ctx.fill();
  } else if (id === 'API Router') {
    // Hub spokes
    ctx.beginPath(); ctx.arc(cx, cy, 3, 0, Math.PI * 2); ctx.fill();
    [0, Math.PI / 2, Math.PI, 1.5 * Math.PI].forEach(a => {
      const px = cx + Math.cos(a) * 8, py = cy + Math.sin(a) * 8;
      ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(px, py); ctx.stroke();
      ctx.beginPath(); ctx.arc(px, py, 1.7, 0, Math.PI * 2); ctx.fill();
    });
  } else if (id === 'Main Server') {
    // Server rack bars
    [-5.5, 0, 5.5].forEach(dy => {
      roundRect(cx - 7.5, cy + dy - 2, 15, 4, 1); ctx.stroke();
      ctx.fillRect(cx + 4, cy + dy - 0.8, 1.6, 1.6);
    });
  } else if (id === 'Backup Node') {
    // Hard drive / vault box
    roundRect(cx - 7.5, cy - 6.5, 15, 13, 2); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(cx - 7.5, cy + 1.5); ctx.lineTo(cx + 7.5, cy + 1.5); ctx.stroke();
    ctx.beginPath(); ctx.arc(cx + 4, cy + 4, 1.2, 0, Math.PI * 2); ctx.fill();
  } else if (id === 'Admin Laptop') {
    // Laptop
    roundRect(cx - 6.5, cy - 6, 13, 9, 1.5); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(cx - 9, cy + 5.5); ctx.lineTo(cx + 9, cy + 5.5); ctx.stroke();
  } else if (id === 'User Portal') {
    // Globe
    ctx.beginPath(); ctx.arc(cx, cy, 7.5, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(cx, cy, 3.2, 7.5, 0, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(cx - 7.5, cy); ctx.lineTo(cx + 7.5, cy); ctx.stroke();
  } else {
    // IoT Cam
    roundRect(cx - 7, cy - 4.5, 10, 9, 1.5); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(cx + 3, cy - 2); ctx.lineTo(cx + 8, cy - 5);
    ctx.lineTo(cx + 8, cy + 5); ctx.lineTo(cx + 3, cy + 2); ctx.closePath(); ctx.stroke();
  }
  ctx.restore();
}

function drawAttackRings(time) {
  const breached = DATA.nodes.find(n => n.pulse);
  if (!breached) return;
  const [bx, by] = nodePos[breached.id];

  ctx.save();
  // Animated expanding wave
  const w1 = (time * 0.0012) % 1;
  ctx.beginPath();
  ctx.arc(bx, by, 26 + w1 * 72, 0, Math.PI * 2);
  ctx.strokeStyle = '#FF2A4B';
  ctx.globalAlpha = (1 - w1) * 0.65;
  ctx.lineWidth = 2;
  ctx.stroke();

  // Clear HOP 1 & HOP 2 dashed blast-radius rings
  ctx.globalAlpha = 0.25;
  ctx.setLineDash([4, 6]);
  ctx.lineWidth = 1.2;
  ctx.beginPath(); ctx.arc(bx, by, 92, 0, Math.PI * 2); ctx.stroke();
  ctx.beginPath(); ctx.arc(bx, by, 172, 0, Math.PI * 2); ctx.stroke();
  ctx.setLineDash([]);
  ctx.globalAlpha = 0.72;
  ctx.fillStyle = '#FF6B81';
  ctx.font = 'bold 9px Consolas, monospace';
  ctx.textAlign = 'center';
  ctx.fillText('HOP 1', bx, by - 96);
  ctx.fillText('HOP 2', bx, by - 176);
  ctx.restore();
}

function draw(time) {
  if (document.hidden) { requestAnimationFrame(draw); return; }
  updateNodePos();
  ctx.clearRect(0, 0, W, H);
  drawGridAndZones();
  drawAttackRings(time);

  // Links with clear thickness + state color
  DATA.edges.forEach(e => {
    const [x1, y1] = nodePos[e.a];
    const [x2, y2] = nodePos[e.b];
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);
    if (e.cut) {
      ctx.strokeStyle = 'rgba(100, 116, 139, 0.38)';
      ctx.setLineDash([6, 6]);
      ctx.lineWidth = 1.8;
    } else if (e.hot) {
      ctx.strokeStyle = 'rgba(255, 42, 75, 0.85)';
      ctx.shadowColor = '#FF2A4B';
      ctx.shadowBlur = 10;
      ctx.lineWidth = 2.8;
    } else {
      ctx.strokeStyle = IS_LIGHT ? 'rgba(109, 40, 217, 0.42)' : 'rgba(196, 181, 253, 0.34)';
      ctx.lineWidth = 2.2;
    }
    ctx.stroke();
    ctx.restore();
  });

  // Animated traffic packets (fast lightweight halo instead of heavy shadowBlur)
  packets.forEach(p => {
    p.t += p.speed * p.dir;
    if (p.t > 1) p.t = 0;
    if (p.t < 0) p.t = 1;
    const [x1, y1] = nodePos[p.a];
    const [x2, y2] = nodePos[p.b];
    const px = x1 + (x2 - x1) * p.t;
    const py = y1 + (y2 - y1) * p.t;
    const col = p.hot ? '#FF4D6A' : '#34D399';
    ctx.beginPath();
    ctx.arc(px, py, p.hot ? 7.5 : 5.4, 0, Math.PI * 2);
    ctx.fillStyle = p.hot ? 'rgba(255, 77, 106, 0.24)' : 'rgba(52, 211, 153, 0.20)';
    ctx.fill();
    ctx.beginPath();
    ctx.arc(px, py, p.hot ? 4.0 : 2.8, 0, Math.PI * 2);
    ctx.fillStyle = col;
    ctx.fill();
  });

  // Decoy Trap node
  if (DATA.decoy) {
    const [ax, ay] = nodePos[DATA.decoy.from];
    const [dx, dy] = nodePos['__DECOY__'];
    ctx.save();
    ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(dx, dy);
    ctx.strokeStyle = '#00E5FF'; ctx.setLineDash([5, 5]);
    ctx.lineDashOffset = -time * 0.04; ctx.lineWidth = 2.5;
    ctx.shadowColor = '#00E5FF'; ctx.shadowBlur = 10; ctx.stroke();
    ctx.setLineDash([]);

    const pt = (time * 0.0013) % 1;
    ctx.beginPath(); ctx.arc(ax + (dx - ax) * pt, ay + (dy - ay) * pt, 4.2, 0, Math.PI * 2);
    ctx.fillStyle = '#00E5FF'; ctx.fill();

    ctx.translate(dx, dy); ctx.rotate(time * 0.0022);
    ctx.beginPath(); ctx.arc(0, 0, 26, 0, Math.PI * 1.35);
    ctx.strokeStyle = '#00E5FF'; ctx.lineWidth = 2; ctx.stroke();
    ctx.restore();

    ctx.save();
    ctx.translate(dx, dy); ctx.rotate(Math.PI / 4);
    ctx.fillStyle = '#051A22'; ctx.strokeStyle = '#00E5FF'; ctx.lineWidth = 2.2;
    ctx.shadowColor = '#00E5FF'; ctx.shadowBlur = 16;
    ctx.fillRect(-13, -13, 26, 26); ctx.strokeRect(-13, -13, 26, 26);
    ctx.restore();

    ctx.fillStyle = '#67E8F9';
    ctx.font = 'bold 10.5px Consolas, monospace';
    ctx.textAlign = 'center';
    ctx.fillText('DECOY TRAP', dx, dy - 30);
  }

  // Device Nodes with icons, importance corner badge & clear status tag
  DATA.nodes.forEach(n => {
    const [nx, ny] = nodePos[n.id];
    const r = 22;

    // Dark center circle with glowing colored ring (much cleaner & easier to read!)
    ctx.save();
    ctx.beginPath();
    ctx.arc(nx, ny, r, 0, Math.PI * 2);
    ctx.fillStyle = IS_LIGHT ? '#EBF0ED' : '#07050E';
    ctx.fill();
    ctx.lineWidth = hovered && hovered.id === n.id ? 3.4 : 2.6;
    ctx.strokeStyle = n.color;
    ctx.shadowColor = n.color;
    ctx.shadowBlur = hovered && hovered.id === n.id ? 18 : 0;
    ctx.stroke();
    ctx.restore();

    drawDeviceIcon(n.id, nx, ny, n.color);

    // Corner importance badge (1-10)
    const bx = nx + r * 0.72, by = ny - r * 0.72;
    ctx.save();
    ctx.beginPath(); ctx.arc(bx, by, 9, 0, Math.PI * 2);
    ctx.fillStyle = IS_LIGHT ? '#EDE9FE' : '#0E0A18'; ctx.fill();
    ctx.strokeStyle = IS_LIGHT ? '#7C3AED' : '#C4B5FD'; ctx.lineWidth = 1.2; ctx.stroke();
    ctx.fillStyle = IS_LIGHT ? '#130E24' : '#F5F3FF';
    ctx.font = 'bold 9.5px Consolas, monospace';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(String(n.crit), bx, by + 0.5);
    ctx.restore();

    // Device name cleanly above
    ctx.fillStyle = IS_LIGHT ? '#130E24' : '#F5F3FF';
    ctx.font = 'bold 11.5px Bahnschrift, Segoe UI, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText(n.id, nx, ny - r - 10);

    // Short status pill below ONLY when non-normal
    if (n.status !== 'NORMAL') {
      const label = n.status === 'COMPROMISED' ? 'BREACHED'
                  : n.status === 'OFFLINE / ISOLATED' ? 'OFFLINE'
                  : n.status === 'DIVERTED TO DECOY' ? 'DIVERTED'
                  : n.status === 'NEXT HOP RISK' ? 'NEXT HOP'
                  : 'AT RISK';
      ctx.save();
      ctx.font = 'bold 9px Consolas, monospace';
      const tw = ctx.measureText(label).width + 10;
      roundRect(nx - tw / 2, ny + r + 5, tw, 15, 4);
      ctx.fillStyle = IS_LIGHT ? '#EBF0ED' : '#0A0812'; ctx.fill();
      ctx.strokeStyle = n.color; ctx.lineWidth = 1; ctx.stroke();
      ctx.fillStyle = n.color;
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(label, nx, ny + r + 13);
      ctx.restore();
    }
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
    if (Math.hypot(mx - nx, my - ny) <= 26) hovered = n;
  });
  if (hovered) {
    tip.style.display = 'block';
    tip.style.left = Math.min(mx + 14, W - 205) + 'px';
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


def render_doomsday_radar(payload: dict, height: int = 478):
    html = _HTML_TEMPLATE.replace("__PAYLOAD__", json.dumps(payload))
    components.html(html, height=height, scrolling=False)
