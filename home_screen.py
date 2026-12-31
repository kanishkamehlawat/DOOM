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
      radial-gradient(circle at 72% 44%, rgba(0, 230, 118, 0.16) 0%, rgba(5, 22, 13, 0.88) 38%, #020503 78%);
    box-shadow: inset 0 0 80px rgba(0, 230, 118, 0.10), 0 0 40px rgba(0, 0, 0, 0.85);
    overflow: hidden;
  }
  canvas#fx {
    position: absolute; inset: 0; width: 100%; height: 100%; z-index: 1; pointer-events: none;
  }

  /* Corner HUD brackets */
  .corner {
    position: absolute; width: 22px; height: 22px; z-index: 6;
    border-color: rgba(0, 230, 118, 0.65); border-style: solid; pointer-events: none;
  }
  .tl { top: 12px; left: 12px; border-width: 2px 0 0 2px; }
  .tr { top: 12px; right: 12px; border-width: 2px 2px 0 0; }
  .bl { bottom: 12px; left: 12px; border-width: 0 0 2px 2px; }
  .br { bottom: 12px; right: 12px; border-width: 0 2px 2px 0; }

  /* Top Navbar */
  .nav {
    position: relative; z-index: 5;
    display: flex; justify-content: space-between; align-items: center;
    padding: 15px 30px;
    border-bottom: 1px solid rgba(0, 230, 118, 0.16);
    background: linear-gradient(180deg, rgba(2, 8, 5, 0.88), transparent);
    font-family: Consolas, 'Courier New', monospace;
    font-size: 11px; letter-spacing: 0.12em;
  }
  .brand { color: #E6F4EC; font-weight: 700; display: flex; align-items: center; gap: 9px; }
  .dot {
    width: 8px; height: 8px; border-radius: 50%; background: #00E676;
    box-shadow: 0 0 10px #00E676;
    animation: pulseDot 1.8s ease-in-out infinite;
  }
  .nav-stats { display: flex; gap: 20px; color: #7FA893; }
  .nav-stats b { color: #00E676; }
  @keyframes pulseDot {
    0%, 100% { transform: scale(1); opacity: 1; }
    50%      { transform: scale(1.35); opacity: 0.55; }
  }

  /* Center Hero */
  .hero {
    position: relative; z-index: 4;
    display: flex; align-items: center; justify-content: space-between;
    height: 405px; padding: 0 46px;
  }

  /* Left: Text & USP */
  .copy { max-width: 560px; }
  .eyebrow {
    display: inline-block;
    font-family: Consolas, monospace; font-size: 11px; letter-spacing: 0.16em;
    color: #00E676; border: 1px solid rgba(0, 230, 118, 0.45);
    background: rgba(0, 230, 118, 0.08);
    padding: 5px 13px; border-radius: 999px; margin-bottom: 14px;
  }
  .title {
    font-size: 68px; font-weight: 800; line-height: 0.96;
    letter-spacing: 0.06em; color: #F1F8F4;
    text-shadow: 0 0 22px rgba(0, 230, 118, 0.38);
    animation: fadeUp 0.9s ease-out both;
  }
  .title span { color: #00E676; }
  .usp {
    font-size: 24px; font-weight: 700; letter-spacing: 0.02em;
    color: #69F0AE; margin-top: 10px; line-height: 1.25;
    animation: fadeUp 1.05s ease-out both;
  }
  .tagline {
    margin-top: 12px; font-size: 15px; line-height: 1.6; color: #B7D4C3;
    max-width: 500px;
    animation: fadeUp 1.2s ease-out both;
  }
  .sim-note {
    display: inline-block; margin-top: 12px;
    font-family: Consolas, monospace; font-size: 11px;
    color: #96BDA7; background: rgba(0, 230, 118, 0.06);
    border: 1px solid rgba(0, 230, 118, 0.25);
    padding: 4px 10px; border-radius: 6px;
    letter-spacing: 0.05em;
  }
  .term {
    margin-top: 14px;
    font-family: Consolas, 'Courier New', monospace; font-size: 12px;
    color: #00E676; min-height: 32px;
    background: rgba(3, 14, 8, 0.80);
    border-left: 3px solid #00E676;
    padding: 8px 12px; border-radius: 0 6px 6px 0;
    letter-spacing: 0.04em;
    box-shadow: 0 0 16px rgba(0, 230, 118, 0.12);
  }
  @keyframes fadeUp {
    from { opacity: 0; transform: translateY(14px); }
    to   { opacity: 1; transform: translateY(0); }
  }

  /* Right: Original Shield Dome Over 8 Connected Nodes Emblem */
  .emblem-wrap {
    position: relative; width: 390px; height: 390px;
    display: flex; align-items: center; justify-content: center;
  }
  .emblem-svg {
    width: 100%; height: 100%;
    filter: drop-shadow(0 0 24px rgba(0, 230, 118, 0.28));
  }
  .spin-slow { transform-origin: 200px 210px; animation: spinCW 28s linear infinite; }
  .spin-rev  { transform-origin: 200px 210px; animation: spinCCW 20s linear infinite; }
  @keyframes spinCW  { from { transform: rotate(0deg); }   to { transform: rotate(360deg); } }
  @keyframes spinCCW { from { transform: rotate(360deg); } to { transform: rotate(0deg); } }

  .dome-shell {
    animation: domeGlow 3.6s ease-in-out infinite;
  }
  @keyframes domeGlow {
    0%, 100% { opacity: 0.82; }
    50%      { opacity: 1; }
  }
  .scan-line {
    animation: scanVertical 4s ease-in-out infinite;
  }
  @keyframes scanVertical {
    0%   { transform: translateY(0px); opacity: 0.15; }
    50%  { transform: translateY(135px); opacity: 0.75; }
    100% { transform: translateY(0px); opacity: 0.15; }
  }
  .node-dot {
    animation: nodePulse 2.4s ease-in-out infinite;
    transform-box: fill-box;
    transform-origin: center;
  }
  .n2 { animation-delay: 0.3s; }
  .n3 { animation-delay: 0.6s; }
  .n4 { animation-delay: 0.9s; }
  .n5 { animation-delay: 1.2s; }
  .n6 { animation-delay: 1.5s; }
  .n7 { animation-delay: 1.8s; }
  .n8 { animation-delay: 2.1s; }
  @keyframes nodePulse {
    0%, 100% { transform: scale(1); opacity: 0.88; }
    50%      { transform: scale(1.22); opacity: 1; }
  }
  .link-flow {
    stroke-dasharray: 6 8;
    animation: dashMove 2.2s linear infinite;
  }
  @keyframes dashMove {
    from { stroke-dashoffset: 28; }
    to   { stroke-dashoffset: 0; }
  }

  /* Bottom 3 Feature Cards */
  .cards {
    position: relative; z-index: 5;
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px;
    padding: 0 30px 18px 30px;
  }
  .card {
    background: rgba(6, 17, 11, 0.84);
    border: 1px solid rgba(0, 230, 118, 0.24);
    border-top: 2px solid #00E676;
    border-radius: 10px;
    padding: 13px 16px;
    transition: transform 0.2s ease, border-color 0.2s ease;
  }
  .card:hover {
    transform: translateY(-3px);
    border-color: #69F0AE;
    box-shadow: 0 0 20px rgba(0, 230, 118, 0.18);
  }
  .c-tag {
    font-family: Consolas, monospace; font-size: 11px; font-weight: 700;
    letter-spacing: 0.14em; color: #00E676; margin-bottom: 4px;
  }
  .c-title { font-size: 15px; font-weight: 700; color: #EFFBF4; margin-bottom: 4px; }
  .c-desc { font-size: 12.5px; color: #96BFA8; line-height: 1.45; }

  @media (max-width: 900px) {
    .hero { flex-direction: column; padding: 14px 20px; text-align: center; height: auto; }
    .title { font-size: 46px; }
    .emblem-wrap { width: 250px; height: 250px; }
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
    <div class="brand"><span class="dot"></span> DOOM // BACHALE &nbsp;|&nbsp; SIMULATED TRAFFIC</div>
    <div class="nav-stats">
      <span>STATUS: <b>READY</b></span>
      <span>DEVICES: <b>08</b></span>
      <span>RESPONSES: <b>04</b></span>
      <span>MODEL: <b>ISOLATION FOREST</b></span>
    </div>
  </div>

  <!-- Hero -->
  <div class="hero">
    <div class="copy">
      <div class="eyebrow">CYBER DEFENSE SIMULATOR</div>
      <div class="title">DOOM <span>// BACHALE</span></div>
      <div class="usp">Test every response before you make it.</div>
      <div class="tagline">
        Most dashboards stop at "attack detected." We show what happens next: 4 possible responses, what each one saves and what each one breaks.
      </div>
      <div class="sim-note">NOTE: All network traffic and attack data are simulated for safe testing.</div>
      <div id="term" class="term">&gt; LOADING SIMULATION...</div>
    </div>

    <!-- Original Emblem: Glowing Shield Dome Over 8 Connected Dots -->
    <div class="emblem-wrap">
      <svg class="emblem-svg" viewBox="0 0 400 400">
        <defs>
          <radialGradient id="domeFill" cx="50%" cy="38%" r="58%">
            <stop offset="0%" stop-color="#00E676" stop-opacity="0.28"/>
            <stop offset="55%" stop-color="#00E676" stop-opacity="0.09"/>
            <stop offset="100%" stop-color="#00E676" stop-opacity="0.02"/>
          </radialGradient>
          <radialGradient id="baseGlow" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stop-color="#00E676" stop-opacity="0.32"/>
            <stop offset="100%" stop-color="#00E676" stop-opacity="0"/>
          </radialGradient>
          <linearGradient id="rimGrad" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stop-color="#00E676" stop-opacity="0.35"/>
            <stop offset="50%" stop-color="#B9F6CA" stop-opacity="0.95"/>
            <stop offset="100%" stop-color="#00E676" stop-opacity="0.35"/>
          </linearGradient>
          <clipPath id="domeClip">
            <path d="M52,258 A148,148 0 0,1 348,258 Z"/>
          </clipPath>
        </defs>

        <!-- Subtle outer defense rings -->
        <g class="spin-slow">
          <circle cx="200" cy="210" r="176" fill="none" stroke="rgba(0,230,118,0.28)" stroke-width="1.2" stroke-dasharray="14 10 3 10"/>
        </g>
        <g class="spin-rev">
          <circle cx="200" cy="210" r="160" fill="none" stroke="rgba(0,230,118,0.20)" stroke-width="1" stroke-dasharray="4 12"/>
        </g>

        <!-- Glowing floor ellipse -->
        <ellipse cx="200" cy="264" rx="158" ry="34" fill="url(#baseGlow)"/>

        <!-- Shield Dome -->
        <g class="dome-shell">
          <path d="M52,258 A148,148 0 0,1 348,258 Z"
                fill="url(#domeFill)" stroke="url(#rimGrad)" stroke-width="2.4"/>
          <!-- Dome meridian ribs -->
          <path d="M200,110 C150,145 126,198 118,258" fill="none" stroke="rgba(0,230,118,0.22)" stroke-width="1.1"/>
          <path d="M200,110 C250,145 274,198 282,258" fill="none" stroke="rgba(0,230,118,0.22)" stroke-width="1.1"/>
          <path d="M200,110 L200,258" fill="none" stroke="rgba(0,230,118,0.16)" stroke-width="1"/>
          <!-- Horizontal latitude arcs -->
          <path d="M88,194 Q200,224 312,194" fill="none" stroke="rgba(0,230,118,0.20)" stroke-width="1"/>
          <path d="M126,144 Q200,166 274,144" fill="none" stroke="rgba(0,230,118,0.18)" stroke-width="1"/>

          <!-- Vertical scan sweep clipped to dome -->
          <g clip-path="url(#domeClip)">
            <rect class="scan-line" x="45" y="108" width="310" height="3" fill="#69F0AE"/>
          </g>
        </g>

        <!-- Dome base ring -->
        <ellipse cx="200" cy="258" rx="148" ry="22" fill="none" stroke="#00E676" stroke-width="2" opacity="0.72"/>
        <ellipse cx="200" cy="258" rx="126" ry="16" fill="none" stroke="rgba(0,230,118,0.3)" stroke-width="1" stroke-dasharray="5 5"/>

        <!-- Apex shield icon node -->
        <polygon points="200,92 214,99 211,115 200,122 189,115 186,99"
                 fill="#051F11" stroke="#69F0AE" stroke-width="2"/>
        <circle cx="200" cy="106" r="4" fill="#00E676"/>

        <!-- 8 Connected Network Dots Inside the Shield Dome -->
        <!-- Connections matching the 8-node network topology -->
        <g stroke="#00E676" stroke-width="1.8" opacity="0.72">
          <line class="link-flow" x1="184" y1="224" x2="232" y2="218"/> <!-- API Router - Main Server -->
          <line class="link-flow" x1="184" y1="224" x2="152" y2="176"/> <!-- API Router - Auth Gateway -->
          <line class="link-flow" x1="184" y1="224" x2="106" y2="226"/> <!-- API Router - User Portal -->
          <line class="link-flow" x1="184" y1="224" x2="162" y2="254"/> <!-- API Router - IoT Cam -->
          <line class="link-flow" x1="232" y1="218" x2="286" y2="188"/> <!-- Main Server - Finance DB -->
          <line class="link-flow" x1="232" y1="218" x2="288" y2="246"/> <!-- Main Server - Backup Node -->
          <line class="link-flow" x1="152" y1="176" x2="106" y2="190"/> <!-- Auth Gateway - Admin Laptop -->
          <line class="link-flow" x1="286" y1="188" x2="288" y2="246"/> <!-- Finance DB - Backup Node -->
        </g>

        <!-- 8 glowing dots -->
        <g>
          <circle class="node-dot n1" cx="106" cy="190" r="6.5" fill="#00E676" stroke="#03120A" stroke-width="2"/> <!-- Admin Laptop -->
          <circle class="node-dot n2" cx="152" cy="176" r="8"   fill="#69F0AE" stroke="#03120A" stroke-width="2"/> <!-- Auth Gateway -->
          <circle class="node-dot n3" cx="106" cy="226" r="6.5" fill="#00E676" stroke="#03120A" stroke-width="2"/> <!-- User Portal -->
          <circle class="node-dot n4" cx="184" cy="224" r="9"   fill="#B9F6CA" stroke="#03120A" stroke-width="2"/> <!-- API Router -->
          <circle class="node-dot n5" cx="162" cy="254" r="5.5" fill="#00E676" stroke="#03120A" stroke-width="2"/> <!-- IoT Cam -->
          <circle class="node-dot n6" cx="232" cy="218" r="8"   fill="#69F0AE" stroke="#03120A" stroke-width="2"/> <!-- Main Server -->
          <circle class="node-dot n7" cx="286" cy="188" r="8.5" fill="#B9F6CA" stroke="#03120A" stroke-width="2"/> <!-- Finance DB -->
          <circle class="node-dot n8" cx="288" cy="246" r="7.5" fill="#00E676" stroke="#03120A" stroke-width="2"/> <!-- Backup Node -->
        </g>

        <text x="200" y="308" text-anchor="middle" fill="rgba(127,168,147,0.85)"
              font-family="Consolas, monospace" font-size="10" letter-spacing="2">
          8-NODE PROTECTED TOPOLOGY
        </text>
      </svg>
    </div>
  </div>

  <!-- 3 Feature Cards -->
  <div class="cards">
    <div class="card">
      <div class="c-tag">01 // DETECT</div>
      <div class="c-title">Spot unusual behaviour.</div>
      <div class="c-desc">An Isolation Forest learns normal traffic and flags what doesn't fit.</div>
    </div>
    <div class="card">
      <div class="c-tag">02 // SIMULATE</div>
      <div class="c-title">Compare 4 futures.</div>
      <div class="c-desc">See devices at risk and services lost for each response.</div>
    </div>
    <div class="card">
      <div class="c-tag">03 // CONTAIN</div>
      <div class="c-title">Act with confidence.</div>
      <div class="c-desc">Isolate the threat or divert it to a decoy.</div>
    </div>
  </div>
</div>

<script>
const lines = [
  "> LOADING ISOLATION FOREST MODEL... [OK]",
  "> MAPPING 8 SIMULATED NETWORK DEVICES... [OK]",
  "> READY TO COMPARE 4 RESPONSE FUTURES.",
  "> \"TEST EVERY RESPONSE BEFORE YOU MAKE IT.\""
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

const sparks = Array.from({ length: 42 }, () => ({
  x: Math.random() * 1400,
  y: Math.random() * 650,
  r: 1 + Math.random() * 1.8,
  vy: 0.25 + Math.random() * 0.65,
  vx: (Math.random() - 0.5) * 0.25,
  a: 0.18 + Math.random() * 0.5,
}));

function drawGrid(t) {
  const horizon = H * 0.66;
  ctx.save();
  ctx.strokeStyle = "rgba(0, 230, 118, 0.08)";
  ctx.lineWidth = 1;
  for (let i = -10; i <= 10; i++) {
    ctx.beginPath();
    ctx.moveTo(W * 0.5 + i * 28, horizon);
    ctx.lineTo(W * 0.5 + i * 160, H);
    ctx.stroke();
  }
  const offset = (t * 0.025) % 1;
  for (let j = 0; j < 10; j++) {
    const p = (j + offset) / 10;
    const y = horizon + p * p * (H - horizon);
    ctx.globalAlpha = 0.03 + p * 0.14;
    ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
  }
  ctx.restore();
}

function frame(t) {
  ctx.clearRect(0, 0, W, H);
  drawGrid(t);
  sparks.forEach(s => {
    s.y -= s.vy; s.x += s.vx;
    if (s.y < -10) { s.y = H + 10; s.x = Math.random() * W; }
    ctx.save();
    ctx.beginPath();
    ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
    ctx.fillStyle = "#00E676";
    ctx.globalAlpha = s.a;
    ctx.shadowColor = "#00E676";
    ctx.shadowBlur = 8;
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
