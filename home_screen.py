import streamlit.components.v1 as components

_HOME_HTML = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 100%; height: 100%; overflow: hidden;
    background: #030705;
    color: #E6F4EC;
    font-family: 'Bahnschrift', 'Segoe UI', system-ui, sans-serif;
  }
  .stage {
    position: relative;
    width: 100%; height: 625px;
    border-radius: 16px;
    border: 1px solid rgba(0, 230, 118, 0.28);
    background:
      radial-gradient(circle at 50% 42%, rgba(0, 230, 118, 0.20) 0%, rgba(5, 22, 13, 0.85) 38%, #020503 78%);
    box-shadow: inset 0 0 80px rgba(0, 230, 118, 0.12), 0 0 40px rgba(0, 0, 0, 0.85);
    overflow: hidden;
  }
  canvas#fx {
    position: absolute; inset: 0; width: 100%; height: 100%; z-index: 1; pointer-events: none;
  }

  /* Corner HUD brackets */
  .corner {
    position: absolute; width: 22px; height: 22px; z-index: 6;
    border-color: rgba(0, 230, 118, 0.72); border-style: solid; pointer-events: none;
  }
  .tl { top: 12px; left: 12px; border-width: 2px 0 0 2px; }
  .tr { top: 12px; right: 12px; border-width: 2px 2px 0 0; }
  .bl { bottom: 12px; left: 12px; border-width: 0 0 2px 2px; }
  .br { bottom: 12px; right: 12px; border-width: 0 2px 2px 0; }

  /* Top Cybersec Website Navbar */
  .nav {
    position: relative; z-index: 5;
    display: flex; justify-content: space-between; align-items: center;
    padding: 16px 30px;
    border-bottom: 1px solid rgba(0, 230, 118, 0.16);
    background: linear-gradient(180deg, rgba(2, 8, 5, 0.85), transparent);
    font-family: Consolas, 'Courier New', monospace;
    font-size: 11px; letter-spacing: 0.12em;
  }
  .brand { color: #E6F4EC; font-weight: 700; display: flex; align-items: center; gap: 9px; }
  .dot {
    width: 8px; height: 8px; border-radius: 50%; background: #00E676;
    box-shadow: 0 0 12px #00E676;
    animation: pulseDot 1.4s ease-in-out infinite;
  }
  .nav-stats { display: flex; gap: 22px; color: #7FA893; }
  .nav-stats b { color: #00E676; }
  @keyframes pulseDot {
    0%, 100% { transform: scale(1); opacity: 1; }
    50%      { transform: scale(1.4); opacity: 0.55; }
  }

  /* Center Hero */
  .hero {
    position: relative; z-index: 4;
    display: flex; align-items: center; justify-content: space-between;
    height: 410px; padding: 0 46px;
  }

  /* Left: Cinematic Title */
  .copy { max-width: 520px; }
  .eyebrow {
    display: inline-block;
    font-family: Consolas, monospace; font-size: 11px; letter-spacing: 0.16em;
    color: #00E676; border: 1px solid rgba(0, 230, 118, 0.45);
    background: rgba(0, 230, 118, 0.08);
    padding: 5px 12px; border-radius: 999px; margin-bottom: 14px;
  }
  .title {
    font-size: 86px; font-weight: 900; line-height: 0.92;
    letter-spacing: 0.08em; color: #F1F8F4;
    text-shadow:
      0 0 18px rgba(0, 230, 118, 0.55),
      0 0 48px rgba(0, 230, 118, 0.28),
      0 6px 0 #051A0E;
    animation: titleReveal 1.1s ease-out both;
  }
  .subtitle {
    font-size: 32px; font-weight: 800; letter-spacing: 0.28em;
    color: #00E676; margin-top: 4px;
    text-shadow: 0 0 16px rgba(0, 230, 118, 0.6);
    animation: titleReveal 1.3s ease-out both;
  }
  .tagline {
    margin-top: 14px; font-size: 15px; line-height: 1.55; color: #B7D4C3;
    max-width: 460px;
  }
  .term {
    margin-top: 16px;
    font-family: Consolas, 'Courier New', monospace; font-size: 12px;
    color: #00E676; min-height: 22px;
    background: rgba(3, 14, 8, 0.78);
    border-left: 3px solid #00E676;
    padding: 8px 12px; border-radius: 0 6px 6px 0;
    letter-spacing: 0.04em;
    box-shadow: 0 0 18px rgba(0, 230, 118, 0.14);
  }
  @keyframes titleReveal {
    from { opacity: 0; transform: translateY(18px) scale(0.97); filter: blur(6px); }
    to   { opacity: 1; transform: translateY(0) scale(1); filter: blur(0); }
  }

  /* Right: Stylized Armored Cyber-Doom Mask + Arcane Rings */
  .mask-wrap {
    position: relative; width: 390px; height: 390px;
    display: flex; align-items: center; justify-content: center;
    animation: floatMask 4.2s ease-in-out infinite;
  }
  @keyframes floatMask {
    0%, 100% { transform: translateY(0px); }
    50%      { transform: translateY(-10px); }
  }
  .rings-svg { position: absolute; inset: 0; width: 100%; height: 100%; }
  .spin-cw  { transform-origin: 200px 200px; animation: spinCW 22s linear infinite; }
  .spin-ccw { transform-origin: 200px 200px; animation: spinCCW 14s linear infinite; }
  .spin-fast{ transform-origin: 200px 200px; animation: spinCW 7s linear infinite; }
  @keyframes spinCW  { from { transform: rotate(0deg); }   to { transform: rotate(360deg); } }
  @keyframes spinCCW { from { transform: rotate(360deg); } to { transform: rotate(0deg); } }

  .mask-svg {
    position: relative; z-index: 2; width: 295px; height: 295px;
    filter: drop-shadow(0 0 26px rgba(0, 230, 118, 0.38));
  }
  .doom-eye {
    animation: eyeIgnite 2.4s ease-in-out infinite;
  }
  @keyframes eyeIgnite {
    0%, 100% { opacity: 0.88; filter: drop-shadow(0 0 8px #00E676); }
    50%      { opacity: 1;    filter: drop-shadow(0 0 20px #69F0AE); }
  }
  .sheen {
    animation: sweepSheen 4.8s ease-in-out infinite;
  }
  @keyframes sweepSheen {
    0%   { transform: translateX(-220px); opacity: 0; }
    35%  { opacity: 0.35; }
    65%  { transform: translateX(260px); opacity: 0; }
    100% { transform: translateX(260px); opacity: 0; }
  }

  /* Bottom 3 Feature Cards */
  .cards {
    position: relative; z-index: 5;
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px;
    padding: 0 30px 18px 30px;
  }
  .card {
    background: rgba(6, 17, 11, 0.80);
    border: 1px solid rgba(0, 230, 118, 0.24);
    border-top: 2px solid #00E676;
    border-radius: 10px;
    padding: 13px 16px;
    backdrop-filter: blur(4px);
    transition: transform 0.2s ease, border-color 0.2s ease;
  }
  .card:hover {
    transform: translateY(-3px);
    border-color: #69F0AE;
    box-shadow: 0 0 20px rgba(0, 230, 118, 0.20);
  }
  .c-tag {
    font-family: Consolas, monospace; font-size: 10px; letter-spacing: 0.14em;
    color: #00E676; margin-bottom: 4px;
  }
  .c-title { font-size: 15px; font-weight: 700; color: #EFFBF4; margin-bottom: 3px; }
  .c-desc { font-size: 12px; color: #8AB09B; line-height: 1.4; }

  @media (max-width: 900px) {
    .hero { flex-direction: column; padding: 14px 20px; text-align: center; height: auto; }
    .title { font-size: 56px; }
    .mask-wrap { width: 250px; height: 250px; }
    .mask-svg { width: 195px; height: 195px; }
  }
</style>
</head>
<body>
<div class="stage">
  <canvas id="fx"></canvas>
  <div class="corner tl"></div><div class="corner tr"></div>
  <div class="corner bl"></div><div class="corner br"></div>

  <!-- Navbar -->
  <div class="nav">
    <div class="brand"><span class="dot"></span> DOOM // BACHALE &nbsp;|&nbsp; PROJECT DOOMSDAY</div>
    <div class="nav-stats">
      <span>STATUS: <b>ARMED</b></span>
      <span>NODES: <b>08</b></span>
      <span>TIMELINES: <b>04</b></span>
      <span>ENGINE: <b>ISOLATION FOREST</b></span>
    </div>
  </div>

  <!-- Hero -->
  <div class="hero">
    <div class="copy">
      <div class="eyebrow">☣ &nbsp;MULTIVERSE CYBER DEFENSE PROTOCOL</div>
      <div class="title">DOOM</div>
      <div class="subtitle">// BACHALE</div>
      <div class="tagline">
        Most dashboards just scream <i>"attack detected."</i><br/>
        We fork the multiverse — simulating <b>4 defense futures</b> so you know what breaks before you pull the plug.
      </div>
      <div id="term" class="term">&gt; BOOTING DEFENSE GRID...</div>
    </div>

    <!-- Arcane-Cyber Portal Rings + Stylized Metallic Armored Mask -->
    <div class="mask-wrap">
      <svg class="rings-svg" viewBox="0 0 400 400">
        <defs>
          <radialGradient id="portalGlow" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stop-color="#00E676" stop-opacity="0.34"/>
            <stop offset="65%" stop-color="#00E676" stop-opacity="0.06"/>
            <stop offset="100%" stop-color="#00E676" stop-opacity="0"/>
          </radialGradient>
        </defs>
        <circle cx="200" cy="200" r="185" fill="url(#portalGlow)"/>
        <g class="spin-cw">
          <circle cx="200" cy="200" r="176" fill="none" stroke="#00E676" stroke-width="1.5" stroke-dasharray="18 10 4 10" opacity="0.55"/>
          <circle cx="200" cy="200" r="168" fill="none" stroke="#69F0AE" stroke-width="0.9" stroke-dasharray="2 14" opacity="0.5"/>
        </g>
        <g class="spin-ccw">
          <circle cx="200" cy="200" r="146" fill="none" stroke="#00E676" stroke-width="2" stroke-dasharray="60 22 14 22" opacity="0.65"/>
          <polygon points="200,54 326,127 326,273 200,346 74,273 74,127" fill="none" stroke="rgba(0,230,118,0.28)" stroke-width="1.2"/>
        </g>
        <g class="spin-fast">
          <circle cx="200" cy="200" r="126" fill="none" stroke="#00E5FF" stroke-width="1.3" stroke-dasharray="12 40" opacity="0.55"/>
        </g>
      </svg>

      <!-- Original Stylized Armored Cyber-Warlord Mask SVG -->
      <svg class="mask-svg" viewBox="0 0 300 300">
        <defs>
          <linearGradient id="hoodGrad" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#0D3B22"/>
            <stop offset="48%" stop-color="#072113"/>
            <stop offset="100%" stop-color="#020B06"/>
          </linearGradient>
          <linearGradient id="metalGrad" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#8DA3AC"/>
            <stop offset="32%" stop-color="#455A64"/>
            <stop offset="68%" stop-color="#263238"/>
            <stop offset="100%" stop-color="#607D8B"/>
          </linearGradient>
          <linearGradient id="metalDark" x1="0%" y1="0%" x2="0%" y2="100%">
            <stop offset="0%" stop-color="#37474F"/>
            <stop offset="100%" stop-color="#141C20"/>
          </linearGradient>
          <linearGradient id="sheenGrad" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
            <stop offset="50%" stop-color="#B9F6CA" stop-opacity="0.7"/>
            <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
          </linearGradient>
          <clipPath id="faceClip">
            <path d="M100,82 L150,68 L200,82 L212,148 L194,218 L150,236 L106,218 L88,148 Z"/>
          </clipPath>
        </defs>

        <!-- Outer Armored Hood -->
        <path d="M150,14 C96,18 56,56 44,122 L32,226 L88,274 L150,282 L212,274 L268,226 L256,122 C244,56 204,18 150,14 Z"
              fill="url(#hoodGrad)" stroke="#00E676" stroke-width="2" stroke-opacity="0.55"/>
        <!-- Hood Folds -->
        <path d="M62,115 C70,62 106,36 150,34 C194,36 230,62 238,115" fill="none" stroke="#1E7D48" stroke-width="2.2" opacity="0.7"/>
        <path d="M44,216 L76,172 M256,216 L224,172" stroke="#00E676" stroke-width="1.2" opacity="0.35"/>

        <!-- Deep Hood Shadow Recess -->
        <path d="M88,88 C100,56 124,48 150,48 C176,48 200,56 212,88 L226,184 L198,246 L150,256 L102,246 L74,184 Z"
              fill="#020804"/>

        <!-- Metallic Faceplate -->
        <path d="M100,82 L150,68 L200,82 L212,148 L194,218 L150,236 L106,218 L88,148 Z"
              fill="url(#metalGrad)" stroke="#B0BEC5" stroke-width="1.6"/>
        <!-- Cheek Bevel Shading -->
        <path d="M100,82 L126,118 L112,172 L106,218 L88,148 Z" fill="url(#metalDark)" opacity="0.62"/>
        <path d="M200,82 L174,118 L188,172 L194,218 L212,148 Z" fill="#10181C" opacity="0.55"/>
        <!-- Forehead Crest & Brow Ridge -->
        <path d="M102,102 L150,118 L198,102 L194,122 L150,134 L106,122 Z" fill="#1A2429" stroke="#78909C" stroke-width="0.9"/>
        <line x1="150" y1="68" x2="150" y2="118" stroke="#CFD8DC" stroke-width="1.2" opacity="0.55"/>
        <!-- Nose Guard -->
        <path d="M140,124 L160,124 L164,174 L150,180 L136,174 Z" fill="url(#metalGrad)" stroke="#263238" stroke-width="1"/>

        <!-- Armored Eye Recesses -->
        <polygon points="108,128 142,135 138,148 106,143" fill="#020A05"/>
        <polygon points="192,128 158,135 162,148 194,143" fill="#020A05"/>
        <!-- Glowing Emerald Eyes -->
        <polygon class="doom-eye" points="111,132 139,137 136,144 110,140" fill="#00E676"/>
        <polygon class="doom-eye" points="118,135 135,138 134,141 117,139" fill="#E8FFF2"/>
        <polygon class="doom-eye" points="189,132 161,137 164,144 190,140" fill="#00E676"/>
        <polygon class="doom-eye" points="182,135 165,138 166,141 183,139" fill="#E8FFF2"/>

        <!-- Jaw Plate & Respirator Grill -->
        <path d="M114,184 L186,184 L180,218 L150,228 L120,218 Z" fill="#182227" stroke="#90A4AE" stroke-width="1.2"/>
        <g fill="#030906" stroke="#37474F" stroke-width="0.6">
          <rect x="122" y="191" width="5" height="22" rx="1.5"/>
          <rect x="131" y="190" width="5" height="26" rx="1.5"/>
          <rect x="140" y="190" width="5" height="28" rx="1.5"/>
          <rect x="148" y="190" width="5" height="29" rx="1.5"/>
          <rect x="157" y="190" width="5" height="28" rx="1.5"/>
          <rect x="166" y="190" width="5" height="26" rx="1.5"/>
          <rect x="175" y="191" width="5" height="22" rx="1.5"/>
        </g>

        <!-- Corner Armor Rivets -->
        <g fill="#CFD8DC" opacity="0.85">
          <circle cx="109" cy="92" r="2.2"/><circle cx="191" cy="92" r="2.2"/>
          <circle cx="96" cy="152" r="2.2"/><circle cx="204" cy="152" r="2.2"/>
          <circle cx="114" cy="212" r="2"/><circle cx="186" cy="212" r="2"/>
        </g>

        <!-- Animated Metallic Sheen -->
        <g clip-path="url(#faceClip)">
          <rect class="sheen" x="80" y="60" width="44" height="200" fill="url(#sheenGrad)" transform="skewX(-22)"/>
        </g>
      </svg>
    </div>
  </div>

  <!-- 3 Cybersec Feature Cards -->
  <div class="cards">
    <div class="card">
      <div class="c-tag">01 // ANOMALY ENGINE</div>
      <div class="c-title">Catches Stealth Zero-Days</div>
      <div class="c-desc">Pure-Python Isolation Forest flags multi-metric shifts even when every signal stays below static 3× rules.</div>
    </div>
    <div class="card">
      <div class="c-tag">02 // KILLER USP</div>
      <div class="c-title">Multiverse Timeline Simulator</div>
      <div class="c-desc">Clones your network and scores 4 parallel responses — comparing Breach Impact vs. Service Downtime live.</div>
    </div>
    <div class="card">
      <div class="c-tag">03 // LIVE CONTAINMENT</div>
      <div class="c-title">Decoy Trap &amp; Blast Radius</div>
      <div class="c-desc">60 FPS animated packet radar with multi-hop reaction delay slider and zero-downtime Honeypot diversion.</div>
    </div>
  </div>
</div>

<script>
// Typewriter terminal loop
const lines = [
  "> INITIALIZING PURE-PYTHON ISOLATION FOREST... [OK]",
  "> MAPPING 8 CRITICAL INFRASTRUCTURE NODES... [OK]",
  "> MULTIVERSE TIMELINE SIMULATOR ARMED.",
  "> \"DOOM SIMULATES EVERY FUTURE BEFORE HE STRIKES.\""
];
const term = document.getElementById("term");
let li = 0, ci = 0;
function typeLoop() {
  const txt = lines[li];
  term.textContent = txt.slice(0, ci) + (ci % 2 === 0 ? "█" : " ");
  ci++;
  if (ci <= txt.length) {
    setTimeout(typeLoop, 34);
  } else {
    setTimeout(() => { ci = 0; li = (li + 1) % lines.length; typeLoop(); }, 1800);
  }
}
typeLoop();

// 60 FPS Canvas FX: perspective cyber grid + rising emerald embers + lightning arcs
const canvas = document.getElementById("fx");
const ctx = canvas.getContext("2d");
let W = 1200, H = 625;
function resize() {
  const r = canvas.parentElement.getBoundingClientRect();
  W = r.width || 1200; H = r.height || 625;
  const dpr = window.devicePixelRatio || 1;
  canvas.width = W * dpr; canvas.height = H * dpr;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}
resize();
window.addEventListener("resize", resize);

const sparks = Array.from({ length: 55 }, () => ({
  x: Math.random() * 1400,
  y: Math.random() * 650,
  r: 1 + Math.random() * 2.2,
  vy: 0.35 + Math.random() * 0.9,
  vx: (Math.random() - 0.5) * 0.4,
  a: 0.25 + Math.random() * 0.65,
}));

function drawGrid(t) {
  const horizon = H * 0.66;
  ctx.save();
  ctx.strokeStyle = "rgba(0, 230, 118, 0.10)";
  ctx.lineWidth = 1;
  // Perspective verticals
  for (let i = -10; i <= 10; i++) {
    ctx.beginPath();
    ctx.moveTo(W * 0.5 + i * 28, horizon);
    ctx.lineTo(W * 0.5 + i * 160, H);
    ctx.stroke();
  }
  // Moving horizontals
  const offset = (t * 0.03) % 1;
  for (let j = 0; j < 10; j++) {
    const p = ((j + offset) / 10);
    const y = horizon + p * p * (H - horizon);
    ctx.globalAlpha = 0.04 + p * 0.18;
    ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
  }
  ctx.restore();
}

function drawLightning() {
  if (Math.random() > 0.035) return;
  const cx = W * 0.78, cy = H * 0.41;
  const ang = Math.random() * Math.PI * 2;
  let x = cx + Math.cos(ang) * 115;
  let y = cy + Math.sin(ang) * 115;
  ctx.save();
  ctx.beginPath();
  ctx.moveTo(x, y);
  for (let i = 0; i < 6; i++) {
    x += (Math.random() - 0.5) * 44;
    y += (Math.random() - 0.5) * 44;
    ctx.lineTo(x, y);
  }
  ctx.strokeStyle = Math.random() > 0.35 ? "#69F0AE" : "#00E5FF";
  ctx.lineWidth = 1.6;
  ctx.shadowColor = "#00E676";
  ctx.shadowBlur = 14;
  ctx.globalAlpha = 0.75;
  ctx.stroke();
  ctx.restore();
}

function frame(t) {
  ctx.clearRect(0, 0, W, H);
  drawGrid(t);
  drawLightning();

  sparks.forEach(s => {
    s.y -= s.vy; s.x += s.vx;
    if (s.y < -10) { s.y = H + 10; s.x = Math.random() * W; }
    ctx.save();
    ctx.beginPath();
    ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
    ctx.fillStyle = "#00E676";
    ctx.globalAlpha = s.a;
    ctx.shadowColor = "#00E676";
    ctx.shadowBlur = 10;
    ctx.fill();
    ctx.restore();
  });

  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
</script>
</body>
</html>
"""


def render_home_screen(height: int = 635):
    components.html(_HOME_HTML, height=height, scrolling=False)