import base64
import os
import streamlit.components.v1 as components

_IMAGE_CANDIDATES = (
    "assets/center_card.jpg",
    "assets/center_card.jpeg",
    "assets/center_card.png",
    "assets/center_card.webp",
)


_BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def _load_center_image_data_uri() -> str:
    for rel_path in _IMAGE_CANDIDATES:
        path = os.path.join(_BASE_DIR, rel_path)
        if os.path.exists(path):
            ext = os.path.splitext(path)[1].lower().lstrip(".")
            mime = "jpeg" if ext in ("jpg", "jpeg") else ext
            with open(path, "rb") as f:
                encoded = base64.b64encode(f.read()).decode("ascii")
            return f"data:image/{mime};base64,{encoded}"
    return ""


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
    width: 100%; height: 630px;
    border-radius: 16px;
    border: 1px solid rgba(0, 230, 118, 0.28);
    background:
      radial-gradient(circle at 50% 52%, rgba(0, 230, 118, 0.14) 0%, rgba(124, 58, 237, 0.10) 28%, rgba(4, 14, 9, 0.92) 55%, #020503 82%);
    box-shadow: inset 0 0 80px rgba(0, 230, 118, 0.08), 0 0 40px rgba(0, 0, 0, 0.85);
    overflow: hidden;
  }

  canvas#fx {
    position: absolute; inset: 0; width: 100%; height: 100%;
    z-index: 1; pointer-events: none;
  }

  /* Corner brackets */
  .corner {
    position: absolute; width: 20px; height: 20px; z-index: 8;
    border-color: rgba(0, 230, 118, 0.65); border-style: solid; pointer-events: none;
  }
  .tl { top: 10px; left: 10px; border-width: 2px 0 0 2px; }
  .tr { top: 10px; right: 10px; border-width: 2px 2px 0 0; }
  .bl { bottom: 10px; left: 10px; border-width: 0 0 2px 2px; }
  .br { bottom: 10px; right: 10px; border-width: 0 2px 2px 0; }

  /* ============================================================
     SCREEN 1: 5-SECOND ENTRY LOAD SCREEN
     ============================================================ */
  .preloader {
    position: absolute; inset: 0; z-index: 40;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    background:
      radial-gradient(circle at 50% 46%, rgba(0, 230, 118, 0.16) 0%, rgba(124, 58, 237, 0.12) 26%, #020704 58%, #010202 100%);
    transition: opacity 0.7s ease, transform 0.7s ease;
    cursor: pointer;
  }
  .preloader.hide {
    opacity: 0;
    transform: scale(1.04);
    pointer-events: none;
  }
  .pre-rings {
    position: relative; width: 118px; height: 118px;
    display: flex; align-items: center; justify-content: center;
    margin-bottom: 24px;
  }
  .pre-ring-outer {
    position: absolute; inset: 0; border-radius: 50%;
    border: 2.5px solid rgba(0, 230, 118, 0.16);
    border-top-color: #00E676;
    border-right-color: #A78BFA;
    animation: spinCW 1.1s linear infinite;
    box-shadow: 0 0 26px rgba(0, 230, 118, 0.30);
  }
  .pre-ring-inner {
    position: absolute; inset: 14px; border-radius: 50%;
    border: 2px solid rgba(167, 139, 250, 0.18);
    border-bottom-color: #A78BFA;
    border-left-color: #00E676;
    animation: spinCCW 0.85s linear infinite;
  }
  .pre-count {
    font-family: Consolas, 'Courier New', monospace;
    font-size: 30px; font-weight: 800; color: #EFFBF4;
    text-shadow: 0 0 16px rgba(0, 230, 118, 0.7);
  }
  .pre-title {
    font-size: 48px; font-weight: 900; letter-spacing: 0.14em; color: #F1F8F4;
    text-shadow: 0 0 24px rgba(0, 230, 118, 0.50);
  }
  .pre-title span { color: #00E676; }
  .pre-sub {
    font-family: Consolas, monospace; font-size: 11.5px; letter-spacing: 0.2em;
    color: #9BC2AC; margin-top: 6px; text-transform: uppercase;
  }
  .pre-status {
    font-family: Consolas, 'Courier New', monospace;
    font-size: 12px; letter-spacing: 0.14em; color: #69F0AE;
    margin-top: 20px; min-height: 18px;
  }
  .pre-bar-bg {
    width: 340px; height: 6px; border-radius: 99px;
    background: rgba(255, 255, 255, 0.08);
    margin-top: 12px; overflow: hidden;
    border: 1px solid rgba(0, 230, 118, 0.28);
  }
  .pre-bar-fill {
    height: 100%; width: 0%;
    background: linear-gradient(90deg, #00A844, #00E676, #A78BFA);
    box-shadow: 0 0 12px rgba(0, 230, 118, 0.8);
    transition: width 0.08s linear;
  }
  .pre-skip {
    position: absolute; bottom: 22px;
    font-family: Consolas, monospace; font-size: 10px;
    letter-spacing: 0.16em; color: rgba(127, 168, 147, 0.65);
  }

  /* ============================================================
     NAVBAR
     ============================================================ */
  .nav {
    position: relative; z-index: 6;
    display: flex; justify-content: space-between; align-items: center;
    height: 52px; padding: 0 28px;
    border-bottom: 1px solid rgba(0, 230, 118, 0.16);
    background: linear-gradient(180deg, rgba(2, 8, 5, 0.90), rgba(2, 8, 5, 0.35));
    font-family: Consolas, 'Courier New', monospace;
    font-size: 11px; letter-spacing: 0.12em;
  }
  .brand { color: #E6F4EC; font-weight: 700; display: flex; align-items: center; gap: 9px; }
  .dot {
    width: 8px; height: 8px; border-radius: 50%; background: #00E676;
    box-shadow: 0 0 12px #00E676;
    animation: pulseDot 1.6s ease-in-out infinite;
  }
  .nav-right { display: flex; align-items: center; gap: 18px; color: #8AB09B; }
  .nav-right b { color: #00E676; }
  .replay-btn {
    background: rgba(0, 230, 118, 0.10);
    color: #69F0AE;
    border: 1px solid rgba(0, 230, 118, 0.38);
    border-radius: 6px;
    padding: 4px 10px;
    font-family: Consolas, monospace; font-size: 10px; letter-spacing: 0.1em;
    cursor: pointer;
    transition: all 0.2s ease;
  }
  .replay-btn:hover {
    background: rgba(0, 230, 118, 0.22);
    box-shadow: 0 0 12px rgba(0, 230, 118, 0.35);
  }
  @keyframes pulseDot {
    0%, 100% { transform: scale(1); opacity: 1; }
    50%      { transform: scale(1.35); opacity: 0.55; }
  }

  /* ============================================================
     SCREEN 2: CENTER IMAGE + CIRCULAR BLOOMING STEM NODES
     ============================================================ */
  .scene {
    position: relative; z-index: 4;
    width: 100%; height: 576px;
  }

  .scene-head {
    position: absolute; top: 14px; left: 50%; transform: translateX(-50%);
    text-align: center; z-index: 6; pointer-events: none;
    white-space: nowrap;
  }
  .scene-title {
    font-size: 32px; font-weight: 900; letter-spacing: 0.10em; color: #F1F8F4;
    text-shadow: 0 0 18px rgba(0, 230, 118, 0.45);
    line-height: 1.05;
  }
  .scene-title span { color: #00E676; }
  .scene-sub {
    font-size: 13px; color: #A9CBB8; letter-spacing: 0.04em; margin-top: 3px;
  }

  /* Dynamic SVG Stems Overlay */
  svg#stems {
    position: absolute; inset: 0; width: 100%; height: 100%;
    z-index: 3; pointer-events: none;
  }
  .stem-path {
    fill: none;
    stroke-width: 2.2;
    stroke-linecap: round;
    opacity: 0.92;
    transition: stroke-dashoffset 0.72s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.3s ease;
  }
  .stem-path.left-stem { stroke: url(#stemGradL); }
  .stem-path.right-stem { stroke: url(#stemGradR); }
  .stem-path.glow {
    stroke-width: 3.4;
    filter: drop-shadow(0 0 8px #00E676);
  }
  .stem-dot {
    fill: #00E676;
    stroke: #041009;
    stroke-width: 2;
    transform-box: fill-box;
    transform-origin: center;
    transform: scale(0);
    transition: transform 0.35s cubic-bezier(0.34, 1.56, 0.64, 1);
  }
  .stem-dot.show {
    transform: scale(1);
    filter: drop-shadow(0 0 10px #00E676);
  }
  .stem-dot.violet { fill: #A78BFA; }
  .stem-dot.violet.show { filter: drop-shadow(0 0 10px #A78BFA); }

  /* Center Glowing Portrait Circle */
  .center-hub {
    position: absolute;
    left: 50%; top: 53%;
    transform: translate(-50%, -50%);
    width: 268px; height: 268px;
    display: flex; align-items: center; justify-content: center;
    z-index: 5;
  }
  .hub-ring {
    position: absolute; inset: -14px; border-radius: 50%;
    border: 1.8px solid rgba(0, 230, 118, 0.35);
    border-top-color: #00E676;
    border-right-color: #A78BFA;
    animation: spinCW 18s linear infinite;
    box-shadow: 0 0 34px rgba(0, 230, 118, 0.25), inset 0 0 28px rgba(167, 139, 250, 0.16);
  }
  .hub-ring-2 {
    position: absolute; inset: -28px; border-radius: 50%;
    border: 1px dashed rgba(167, 139, 250, 0.32);
    animation: spinCCW 26s linear infinite;
  }
  .hub-circle {
    width: 244px; height: 244px; border-radius: 50%;
    overflow: hidden;
    border: 3px solid #00E676;
    background: #050B08;
    box-shadow:
      0 0 34px rgba(0, 230, 118, 0.42),
      0 0 60px rgba(139, 92, 246, 0.32),
      inset 0 0 20px rgba(0, 0, 0, 0.6);
    display: flex; align-items: center; justify-content: center;
    position: relative;
  }
  .hub-circle img {
    width: 100%; height: 100%;
    object-fit: cover;
    object-position: center 38%;
    transform: scale(1.03);
  }
  .hub-fallback {
    text-align: center; padding: 18px;
    font-family: Consolas, monospace; font-size: 11px; color: #A9CBB8; line-height: 1.5;
  }
  .hub-fallback b { color: #00E676; }

  /* Orbiting Feature Node Cards */
  .fnode {
    position: absolute; z-index: 6;
    width: 242px;
    background: rgba(6, 17, 11, 0.90);
    border: 1px solid rgba(0, 230, 118, 0.34);
    border-left: 3px solid #00E676;
    border-radius: 10px;
    padding: 11px 14px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.55);
    opacity: 0;
    transform: scale(0.86) translateY(8px);
    transition:
      opacity 0.48s ease,
      transform 0.48s cubic-bezier(0.22, 1, 0.36, 1),
      border-color 0.2s ease,
      box-shadow 0.2s ease;
    cursor: pointer;
    pointer-events: none;
  }
  .fnode.right {
    border-left: 1px solid rgba(167, 139, 250, 0.36);
    border-right: 3px solid #A78BFA;
    border-top-color: rgba(167, 139, 250, 0.34);
    border-bottom-color: rgba(167, 139, 250, 0.34);
    text-align: right;
  }
  .fnode.show {
    opacity: 1;
    transform: scale(1) translateY(0);
    pointer-events: auto;
  }
  .fnode:hover, .fnode.lit {
    border-color: #69F0AE;
    box-shadow: 0 0 22px rgba(0, 230, 118, 0.32);
    transform: scale(1.03) translateY(-2px);
  }
  .fnode.right:hover, .fnode.right.lit {
    border-color: #C4B5FD;
    box-shadow: 0 0 22px rgba(167, 139, 250, 0.34);
  }
  .fn-tag {
    font-family: Consolas, monospace; font-size: 10px; font-weight: 700;
    letter-spacing: 0.14em; color: #00E676; margin-bottom: 3px;
  }
  .fnode.right .fn-tag { color: #C4B5FD; }
  .fn-title { font-size: 14.5px; font-weight: 800; color: #EFFBF4; margin-bottom: 2px; }
  .fn-desc { font-size: 11.8px; color: #9FC1AE; line-height: 1.38; }

  /* Exact radial positions around the center circle */
  .n0 { left: 2.5%;  top: 102px; }
  .n1 { left: 1.2%;  top: 256px; }
  .n2 { left: 2.5%;  top: 410px; }
  .n3 { right: 2.5%; top: 102px; }
  .n4 { right: 1.2%; top: 256px; }
  .n5 { right: 2.5%; top: 410px; }

  .sim-foot {
    position: absolute; bottom: 10px; left: 50%; transform: translateX(-50%);
    font-family: Consolas, monospace; font-size: 10px; letter-spacing: 0.12em;
    color: rgba(127, 168, 147, 0.78); z-index: 6; pointer-events: none;
    white-space: nowrap;
  }

  @keyframes spinCW  { from { transform: rotate(0deg); }   to { transform: rotate(360deg); } }
  @keyframes spinCCW { from { transform: rotate(360deg); } to { transform: rotate(0deg); } }

  @media (max-width: 960px) {
    .fnode { width: 195px; padding: 8px 10px; }
    .hub-circle { width: 185px; height: 185px; }
    .center-hub { width: 205px; height: 205px; }
  }
</style>
</head>
<body>
<div class="stage" id="stage">
  <!-- SCREEN 1: 5-SECOND ENTRY LOAD SCREEN -->
  <div id="preloader" class="preloader" title="Click to skip">
    <div class="pre-rings">
      <div class="pre-ring-outer"></div>
      <div class="pre-ring-inner"></div>
      <div id="preCount" class="pre-count">5</div>
    </div>
    <div class="pre-title">DOOM <span>-</span> BACHALE</div>
    <div class="pre-sub">Cyber Defense Simulator</div>
    <div id="preStatus" class="pre-status">INITIALIZING NETWORK ENGINE...</div>
    <div class="pre-bar-bg"><div id="preBar" class="pre-bar-fill"></div></div>
    <div class="pre-skip">CLICK ANYWHERE TO SKIP</div>
  </div>

  <canvas id="fx"></canvas>
  <div class="corner tl"></div><div class="corner tr"></div>
  <div class="corner bl"></div><div class="corner br"></div>

  <!-- Minimal Website Navbar -->
  <div class="nav">
    <div class="brand"><span class="dot"></span> DOOM - BACHALE</div>
    <div class="nav-right">
      <span>CYBER DEFENSE SIMULATOR</span>
      <span>DEVICES: <b>08</b></span>
      <span>RESPONSES: <b>04</b></span>
      <button class="replay-btn" onclick="replayStems()">↻ REPLAY</button>
    </div>
  </div>

  <!-- SCREEN 2: CENTER IMAGE + BLOOMING STEM FEATURE NODES -->
  <div class="scene" id="scene">
    <div class="scene-head">
      <div class="scene-title">DOOM <span>-</span> BACHALE</div>
      <div class="scene-sub">Test every response before you make it.</div>
    </div>

    <svg id="stems">
      <defs>
        <linearGradient id="stemGradL" x1="100%" y1="0%" x2="0%" y2="0%">
          <stop offset="0%" stop-color="#A78BFA"/>
          <stop offset="45%" stop-color="#00E676"/>
          <stop offset="100%" stop-color="#69F0AE"/>
        </linearGradient>
        <linearGradient id="stemGradR" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#00E676"/>
          <stop offset="55%" stop-color="#69F0AE"/>
          <stop offset="100%" stop-color="#A78BFA"/>
        </linearGradient>
      </defs>
    </svg>

    <div class="center-hub" id="centerHub">
      <div class="hub-ring"></div>
      <div class="hub-ring-2"></div>
      <div class="hub-circle">
        __CENTER_IMAGE__
      </div>
    </div>

    <!-- 6 Feature Nodes blooming around the center circle one by one -->
    <div class="fnode left n0" data-idx="0">
      <div class="fn-tag">01 &bull; DETECT</div>
      <div class="fn-title">Isolation Forest</div>
      <div class="fn-desc">Learns normal traffic and flags unusual behaviour.</div>
    </div>
    <div class="fnode left n1" data-idx="1">
      <div class="fn-tag">02 &bull; EXPLAIN</div>
      <div class="fn-title">Attack Classification</div>
      <div class="fn-desc">Names the attack with clear plain-English reasons.</div>
    </div>
    <div class="fnode left n2" data-idx="2">
      <div class="fn-tag">03 &bull; BLAST RADIUS</div>
      <div class="fn-title">Delay Impact</div>
      <div class="fn-desc">Shows how responding late spreads risk to neighbours.</div>
    </div>

    <div class="fnode right n3" data-idx="3">
      <div class="fn-tag">04 &bull; SIMULATE</div>
      <div class="fn-title">4 Response Futures</div>
      <div class="fn-desc">Compare Do Nothing, Block, Isolate, and Decoy.</div>
    </div>
    <div class="fnode right n4" data-idx="4">
      <div class="fn-tag">05 &bull; CONTAIN</div>
      <div class="fn-title">Isolate or Decoy</div>
      <div class="fn-desc">Disconnect a threat or divert it to a virtual decoy.</div>
    </div>
    <div class="fnode right n5" data-idx="5">
      <div class="fn-tag">06 &bull; RECORD</div>
      <div class="fn-title">Incident Log</div>
      <div class="fn-desc">Tracks every event and exports a summary report.</div>
    </div>

    <div class="sim-foot">ALL NETWORK TRAFFIC AND RESPONSES ARE SIMULATED</div>
  </div>
</div>

<script>
// ------------------------------------------------------------------
// 1. 5-Second Entry Load Screen (click to skip)
// ------------------------------------------------------------------
const preloader = document.getElementById("preloader");
const preBar = document.getElementById("preBar");
const preStatus = document.getElementById("preStatus");
const preCount = document.getElementById("preCount");

const DURATION_MS = 5000;
const TICK_MS = 50;
const bootSteps = [
  "INITIALIZING NETWORK ENGINE...",
  "LOADING ISOLATION FOREST MODEL...",
  "MAPPING 8 SIMULATED DEVICES...",
  "PREPARING 4 RESPONSE FUTURES...",
  "READY."
];

let elapsed = 0, preDone = false;
function finishPreloader() {
  if (preDone) return;
  preDone = true;
  preBar.style.width = "100%";
  preCount.textContent = "0";
  preStatus.textContent = "READY.";
  setTimeout(() => {
    preloader.classList.add("hide");
    startStemSequence();
  }, 160);
}
preloader.addEventListener("click", finishPreloader);

const bootTimer = setInterval(() => {
  if (preDone) { clearInterval(bootTimer); return; }
  elapsed += TICK_MS;
  const pct = Math.min(100, (elapsed / DURATION_MS) * 100);
  preBar.style.width = pct + "%";
  const remaining = Math.max(1, Math.ceil((DURATION_MS - elapsed) / 1000));
  preCount.textContent = String(remaining);
  const stepIdx = Math.min(4, Math.floor((pct / 100) * 5));
  preStatus.textContent = bootSteps[stepIdx];
  if (elapsed >= DURATION_MS) {
    clearInterval(bootTimer);
    finishPreloader();
  }
}, TICK_MS);

// ------------------------------------------------------------------
// 2. Dynamic Curved Stems Growing Outward One By One
// ------------------------------------------------------------------
const scene = document.getElementById("scene");
const centerHub = document.getElementById("centerHub");
const svg = document.getElementById("stems");
const nodes = Array.from(document.querySelectorAll(".fnode"));
let stemPaths = [];
let stemDots = [];
let seqTimers = [];

function buildStems() {
  // Remove old stems (keep <defs>)
  Array.from(svg.querySelectorAll(".stem-path, .stem-dot")).forEach(el => el.remove());
  stemPaths = [];
  stemDots = [];

  const sw = scene.clientWidth || 1100;
  const sh = scene.clientHeight || 576;
  const cx = centerHub.offsetLeft;
  const cy = centerHub.offsetTop;
  const ringR = (centerHub.offsetWidth / 2) + 2;

  const SVG_NS = "http://www.w3.org/2000/svg";
  nodes.forEach((node) => {
    const isLeft = node.classList.contains("left");
    const ex = isLeft ? (node.offsetLeft + node.offsetWidth) : node.offsetLeft;
    const ey = node.offsetTop + (node.offsetHeight / 2);

    const ang = Math.atan2(ey - cy, ex - cx);
    const sx = cx + Math.cos(ang) * ringR;
    const sy = cy + Math.sin(ang) * ringR;

    // Smooth S-curve stem growing out from the circle
    const midX = (sx + ex) / 2;
    const c1x = sx + (midX - sx) * 0.72;
    const c1y = sy + (ey - sy) * 0.12;
    const c2x = ex - (ex - midX) * 0.52;
    const c2y = ey;

    const p = document.createElementNS(SVG_NS, "path");
    p.setAttribute("d", `M ${sx.toFixed(1)} ${sy.toFixed(1)} C ${c1x.toFixed(1)} ${c1y.toFixed(1)}, ${c2x.toFixed(1)} ${c2y.toFixed(1)}, ${ex.toFixed(1)} ${ey.toFixed(1)}`);
    p.classList.add("stem-path");
    p.classList.add(isLeft ? "left-stem" : "right-stem");
    svg.appendChild(p);

    const len = p.getTotalLength();
    p.style.strokeDasharray = len;
    p.style.strokeDashoffset = len;

    const d = document.createElementNS(SVG_NS, "circle");
    d.setAttribute("cx", ex.toFixed(1));
    d.setAttribute("cy", ey.toFixed(1));
    d.setAttribute("r", "5.5");
    d.classList.add("stem-dot");
    if (!isLeft) d.classList.add("violet");
    svg.appendChild(d);

    stemPaths.push(p);
    stemDots.push(d);
  });
}

function clearTimers() {
  seqTimers.forEach(t => clearTimeout(t));
  seqTimers = [];
}

function startStemSequence() {
  clearTimers();
  buildStems();
  nodes.forEach(n => n.classList.remove("show", "lit"));

  // Bloom each stem -> dot -> card one by one
  nodes.forEach((node, idx) => {
    const baseDelay = 350 + idx * 820;
    seqTimers.push(setTimeout(() => {
      if (stemPaths[idx]) stemPaths[idx].style.strokeDashoffset = "0";
    }, baseDelay));
    seqTimers.push(setTimeout(() => {
      if (stemDots[idx]) stemDots[idx].classList.add("show");
      node.classList.add("show");
    }, baseDelay + 420));
  });
}

function replayStems() {
  startStemSequence();
}

// Highlight matching stem when hovering/clicking any node card
nodes.forEach((node, idx) => {
  node.addEventListener("mouseenter", () => {
    if (stemPaths[idx]) stemPaths[idx].classList.add("glow");
    node.classList.add("lit");
  });
  node.addEventListener("mouseleave", () => {
    if (stemPaths[idx]) stemPaths[idx].classList.remove("glow");
    node.classList.remove("lit");
  });
});

window.addEventListener("resize", () => {
  if (preDone) {
    buildStems();
    stemPaths.forEach((p, i) => {
      if (nodes[i].classList.contains("show")) p.style.strokeDashoffset = "0";
    });
    stemDots.forEach((d, i) => {
      if (nodes[i].classList.contains("show")) d.classList.add("show");
    });
  }
});

// ------------------------------------------------------------------
// 3. Ambient Green + Violet Particles
// ------------------------------------------------------------------
const canvas = document.getElementById("fx");
const ctx = canvas.getContext("2d");
let W = 1200, H = 630;
function resizeFx() {
  const r = canvas.parentElement.getBoundingClientRect();
  W = r.width || 1200; H = r.height || 630;
  const dpr = window.devicePixelRatio || 1;
  canvas.width = W * dpr; canvas.height = H * dpr;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}
resizeFx();
window.addEventListener("resize", resizeFx);

const sparks = Array.from({ length: 48 }, (_, i) => ({
  x: Math.random() * 1400,
  y: Math.random() * 640,
  r: 1 + Math.random() * 2.1,
  vy: 0.25 + Math.random() * 0.65,
  vx: (Math.random() - 0.5) * 0.28,
  col: i % 3 === 0 ? "#A78BFA" : "#00E676",
  a: 0.2 + Math.random() * 0.55,
}));

function frame() {
  ctx.clearRect(0, 0, W, H);
  sparks.forEach(s => {
    s.y -= s.vy; s.x += s.vx;
    if (s.y < -10) { s.y = H + 10; s.x = Math.random() * W; }
    ctx.save();
    ctx.beginPath();
    ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
    ctx.fillStyle = s.col;
    ctx.globalAlpha = s.a;
    ctx.shadowColor = s.col;
    ctx.shadowBlur = 9;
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
    uri = _load_center_image_data_uri()
    if uri:
        img_html = f'<img src="{uri}" alt="DOOM - BACHALE centerpiece" />'
    else:
        img_html = '<div class="hub-fallback">Save your image as<br/><b>assets/center_card.jpg</b></div>'
    html = _HOME_HTML.replace("__CENTER_IMAGE__", img_html)
    components.html(html, height=height, scrolling=False)
