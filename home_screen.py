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
    border: 1px solid rgba(0, 230, 118, 0.25);
    background:
      radial-gradient(ellipse at 50% 54%, rgba(124, 58, 237, 0.16) 0%, rgba(0, 230, 118, 0.11) 26%, rgba(4, 12, 8, 0.94) 56%, #020503 84%);
    box-shadow: inset 0 0 80px rgba(0, 230, 118, 0.08), 0 0 40px rgba(0, 0, 0, 0.85);
    overflow: hidden;
  }

  canvas#fx {
    position: absolute; inset: 0; width: 100%; height: 100%;
    z-index: 1; pointer-events: none;
  }

  /* Corner brackets */
  .corner {
    position: absolute; width: 20px; height: 20px; z-index: 10;
    border-color: rgba(0, 230, 118, 0.62); border-style: solid; pointer-events: none;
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
    position: relative; z-index: 9;
    display: flex; justify-content: space-between; align-items: center;
    height: 50px; padding: 0 28px;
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
    background: rgba(0, 230, 118, 0.24);
    box-shadow: 0 0 12px rgba(0, 230, 118, 0.35);
  }
  @keyframes pulseDot {
    0%, 100% { transform: scale(1); opacity: 1; }
    50%      { transform: scale(1.35); opacity: 0.55; }
  }

  /* ============================================================
     SCREEN 2: SHINING ACE CARD (NO CIRCLE!) + SWOOSHING MINI CARDS
     ============================================================ */
  .scene {
    position: relative; z-index: 4;
    width: 100%; height: 578px;
  }

  .scene-head {
    position: absolute; top: 12px; left: 50%; transform: translateX(-50%);
    text-align: center; z-index: 8; pointer-events: none;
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

  /* Swoosh Trail SVG overlay (behind main card, connects card -> mini cards) */
  svg#trails {
    position: absolute; inset: 0; width: 100%; height: 100%;
    z-index: 3; pointer-events: none;
  }
  .trail-line {
    fill: none;
    stroke-width: 2;
    stroke-linecap: round;
    opacity: 0;
    transition: stroke-dashoffset 0.58s cubic-bezier(0.16, 1, 0.3, 1), opacity 0.45s ease;
  }
  .trail-line.left-t  { stroke: url(#trailL); }
  .trail-line.right-t { stroke: url(#trailR); }
  .trail-line.dealt   { opacity: 0.36; }
  .trail-line.hot     { opacity: 0.95; stroke-width: 3; filter: drop-shadow(0 0 8px #00E676); }
  .trail-line.right-t.hot { filter: drop-shadow(0 0 8px #A78BFA); }

  /* Full Glowing Ace Card — NO CIRCLE, NO RINGS */
  .ace-wrap {
    position: absolute;
    left: 50%; top: 55%;
    transform: translate(-50%, -50%);
    width: 286px; height: 378px;
    z-index: 6;
    display: flex; align-items: center; justify-content: center;
    animation: aceFloat 4.2s ease-in-out infinite;
  }
  @keyframes aceFloat {
    0%, 100% { transform: translate(-50%, -50%) translateY(0px); }
    50%      { transform: translate(-50%, -50%) translateY(-8px); }
  }
  /* Soft green + violet flame aura behind the card (NOT a circle border!) */
  .ace-aura {
    position: absolute;
    inset: -26px -34px;
    background:
      radial-gradient(ellipse at 32% 18%, rgba(0, 230, 118, 0.36), transparent 55%),
      radial-gradient(ellipse at 62% 38%, rgba(167, 139, 250, 0.34), transparent 58%),
      radial-gradient(ellipse at 50% 82%, rgba(0, 230, 118, 0.22), transparent 55%);
    filter: blur(22px);
    animation: auraPulse 3.2s ease-in-out infinite;
    pointer-events: none;
    z-index: 0;
  }
  @keyframes auraPulse {
    0%, 100% { opacity: 0.72; transform: scale(0.96); }
    50%      { opacity: 1;    transform: scale(1.06); }
  }
  .ace-card {
    position: relative; z-index: 1;
    width: 100%; height: 100%;
    border-radius: 18px;
    overflow: hidden;
    background: #040806;
    box-shadow:
      0 0 28px rgba(0, 230, 118, 0.38),
      0 0 58px rgba(139, 92, 246, 0.34),
      0 18px 42px rgba(0, 0, 0, 0.78);
    transition: transform 0.25s ease, box-shadow 0.25s ease;
  }
  .ace-card.flash {
    box-shadow:
      0 0 46px rgba(0, 230, 118, 0.85),
      0 0 84px rgba(167, 139, 250, 0.72),
      0 18px 42px rgba(0, 0, 0, 0.85);
  }
  .ace-card img {
    width: 100%; height: 100%;
    object-fit: cover;
    object-position: center center;
    display: block;
  }
  /* Glossy light-glint sweep across the Ace card */
  .ace-shine {
    position: absolute; inset: 0;
    pointer-events: none;
    background: linear-gradient(
      115deg,
      transparent 28%,
      rgba(255, 255, 255, 0.08) 44%,
      rgba(185, 246, 202, 0.28) 50%,
      rgba(196, 181, 253, 0.16) 55%,
      transparent 68%
    );
    transform: translateX(-140%);
    animation: shineSweep 4.6s ease-in-out infinite;
  }
  @keyframes shineSweep {
    0%   { transform: translateX(-140%); }
    42%  { transform: translateX(140%); }
    100% { transform: translateX(140%); }
  }
  .ace-fallback {
    display: flex; align-items: center; justify-content: center;
    height: 100%; padding: 20px; text-align: center;
    font-family: Consolas, monospace; font-size: 12px; color: #A9CBB8; line-height: 1.5;
  }
  .ace-fallback b { color: #00E676; }

  /* Swooshing Mini Feature Cards (start hidden BEHIND Ace card!) */
  .mcard {
    position: absolute; z-index: 5;
    width: 248px;
    background: linear-gradient(155deg, rgba(8, 22, 14, 0.94), rgba(6, 13, 10, 0.94));
    border: 1px solid rgba(0, 230, 118, 0.38);
    border-top: 2.5px solid #00E676;
    border-radius: 12px;
    padding: 13px 15px;
    box-shadow: 0 10px 26px rgba(0, 0, 0, 0.60), 0 0 16px rgba(0, 230, 118, 0.12);
    opacity: 0;
    cursor: pointer;
    pointer-events: none;
    will-change: transform, opacity;
  }
  .mcard.right {
    border-color: rgba(167, 139, 250, 0.42);
    border-top: 2.5px solid #A78BFA;
    box-shadow: 0 10px 26px rgba(0, 0, 0, 0.60), 0 0 16px rgba(167, 139, 250, 0.14);
    text-align: right;
  }
  .mcard.landed {
    pointer-events: auto;
  }
  .mcard.landed:hover {
    transform: translate(0px, -4px) scale(1.04) rotate(0deg) !important;
    border-color: #69F0AE;
    box-shadow: 0 0 26px rgba(0, 230, 118, 0.38), 0 12px 28px rgba(0, 0, 0, 0.65);
  }
  .mcard.right.landed:hover {
    border-color: #C4B5FD;
    box-shadow: 0 0 26px rgba(167, 139, 250, 0.40), 0 12px 28px rgba(0, 0, 0, 0.65);
  }
  @keyframes landPopGreen {
    0%   { box-shadow: 0 0 38px rgba(0, 230, 118, 0.78); }
    100% { box-shadow: 0 10px 26px rgba(0, 0, 0, 0.60), 0 0 16px rgba(0, 230, 118, 0.12); }
  }
  @keyframes landPopViolet {
    0%   { box-shadow: 0 0 38px rgba(167, 139, 250, 0.80); }
    100% { box-shadow: 0 10px 26px rgba(0, 0, 0, 0.60), 0 0 16px rgba(167, 139, 250, 0.14); }
  }
  .mcard.flash-g { animation: landPopGreen 0.65s ease; }
  .mcard.flash-v { animation: landPopViolet 0.65s ease; }

  .mc-tag {
    font-family: Consolas, monospace; font-size: 10px; font-weight: 700;
    letter-spacing: 0.14em; color: #00E676; margin-bottom: 4px;
  }
  .mcard.right .mc-tag { color: #C4B5FD; }
  .mc-title { font-size: 15px; font-weight: 800; color: #EFFBF4; margin-bottom: 3px; }
  .mc-desc { font-size: 12px; color: #A2C5B1; line-height: 1.4; }

  /* Balanced resting positions around the Ace card */
  .m0 { left: 3.5%;  top: 108px; }
  .m1 { left: 1.5%;  top: 256px; }
  .m2 { left: 3.5%;  top: 404px; }
  .m3 { right: 3.5%; top: 108px; }
  .m4 { right: 1.5%; top: 256px; }
  .m5 { right: 3.5%; top: 404px; }

  .sim-foot {
    position: absolute; bottom: 10px; left: 50%; transform: translateX(-50%);
    font-family: Consolas, monospace; font-size: 10px; letter-spacing: 0.12em;
    color: rgba(127, 168, 147, 0.78); z-index: 8; pointer-events: none;
    white-space: nowrap;
  }

  @keyframes spinCW  { from { transform: rotate(0deg); }   to { transform: rotate(360deg); } }
  @keyframes spinCCW { from { transform: rotate(360deg); } to { transform: rotate(0deg); } }

  @media (max-width: 960px) {
    .ace-wrap { width: 210px; height: 278px; }
    .mcard { width: 190px; padding: 9px 11px; }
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
      <button class="replay-btn" onclick="replayDeal()">↻ DEAL AGAIN</button>
    </div>
  </div>

  <!-- SCREEN 2: SHINING ACE CARD + SWOOSHING MINI FEATURE CARDS -->
  <div class="scene" id="scene">
    <div class="scene-head">
      <div class="scene-title">DOOM <span>-</span> BACHALE</div>
      <div class="scene-sub">Test every response before you make it.</div>
    </div>

    <!-- Energy swoosh trails behind the Ace card -->
    <svg id="trails">
      <defs>
        <linearGradient id="trailL" x1="100%" y1="0%" x2="0%" y2="0%">
          <stop offset="0%" stop-color="#A78BFA"/>
          <stop offset="50%" stop-color="#00E676"/>
          <stop offset="100%" stop-color="#69F0AE"/>
        </linearGradient>
        <linearGradient id="trailR" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#00E676"/>
          <stop offset="55%" stop-color="#69F0AE"/>
          <stop offset="100%" stop-color="#A78BFA"/>
        </linearGradient>
      </defs>
    </svg>

    <!-- Main Glowing Ace of Spades Card (NO CIRCLE AROUND IT!) -->
    <div class="ace-wrap" id="aceWrap">
      <div class="ace-aura"></div>
      <div class="ace-card" id="aceCard">
        __CENTER_IMAGE__
        <div class="ace-shine"></div>
      </div>
    </div>

    <!-- 6 Mini Feature Cards swooshing out from behind the Ace card -->
    <div class="mcard left m0" data-idx="0">
      <div class="mc-tag">01 &bull; DETECT</div>
      <div class="mc-title">Isolation Forest</div>
      <div class="mc-desc">Learns normal traffic and flags unusual behaviour.</div>
    </div>
    <div class="mcard left m1" data-idx="1">
      <div class="mc-tag">02 &bull; EXPLAIN</div>
      <div class="mc-title">Attack Classification</div>
      <div class="mc-desc">Names the attack with clear plain-English reasons.</div>
    </div>
    <div class="mcard left m2" data-idx="2">
      <div class="mc-tag">03 &bull; BLAST RADIUS</div>
      <div class="mc-title">Delay Impact</div>
      <div class="mc-desc">Shows how responding late spreads risk to neighbours.</div>
    </div>

    <div class="mcard right m3" data-idx="3">
      <div class="mc-tag">04 &bull; SIMULATE</div>
      <div class="mc-title">4 Response Futures</div>
      <div class="mc-desc">Compare Do Nothing, Block, Isolate, and Decoy.</div>
    </div>
    <div class="mcard right m4" data-idx="4">
      <div class="mc-tag">05 &bull; CONTAIN</div>
      <div class="mc-title">Isolate or Decoy</div>
      <div class="mc-desc">Disconnect a threat or divert it to a virtual decoy.</div>
    </div>
    <div class="mcard right m5" data-idx="5">
      <div class="mc-tag">06 &bull; RECORD</div>
      <div class="mc-title">Incident Log</div>
      <div class="mc-desc">Tracks every event and exports a summary report.</div>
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
    dealCardsFromAce();
  }, 160);
}
preloader.addEventListener("click", finishPreloader);

const bootTimer = setInterval(() => {
  if (preDone) { clearInterval(bootTimer); return; }
  elapsed += TICK_MS;
  const pct = Math.min(100, (elapsed / DURATION_MS) * 100);
  preBar.style.width = pct + "%";
  preCount.textContent = String(Math.max(1, Math.ceil((DURATION_MS - elapsed) / 1000)));
  preStatus.textContent = bootSteps[Math.min(4, Math.floor((pct / 100) * 5))];
  if (elapsed >= DURATION_MS) {
    clearInterval(bootTimer);
    finishPreloader();
  }
}, TICK_MS);

// ------------------------------------------------------------------
// 2. Magician Swoosh Deal: Mini Cards Burst Out of the Ace Card!
// ------------------------------------------------------------------
const aceWrap = document.getElementById("aceWrap");
const aceCard = document.getElementById("aceCard");
const trailsSvg = document.getElementById("trails");
const cards = Array.from(document.querySelectorAll(".mcard"));
const START_ROT = [-24, -14, -22, 24, 14, 22];
let trailPaths = [];
let dealTimers = [];

function clearTimers() {
  dealTimers.forEach(t => clearTimeout(t));
  dealTimers = [];
}

function getAceCenter() {
  return { cx: aceWrap.offsetLeft, cy: aceWrap.offsetTop };
}

function buildTrailsAndOffsets() {
  Array.from(trailsSvg.querySelectorAll(".trail-line")).forEach(el => el.remove());
  trailPaths = [];
  const { cx, cy } = getAceCenter();
  const SVG_NS = "http://www.w3.org/2000/svg";

  return cards.map((card) => {
    const isLeft = card.classList.contains("left");
    const restCx = card.offsetLeft + card.offsetWidth / 2;
    const restCy = card.offsetTop + card.offsetHeight / 2;
    const edgeX = isLeft ? (card.offsetLeft + card.offsetWidth) : card.offsetLeft;

    // Curved swoosh energy trail from behind Ace card -> inner edge of mini card
    const midX = (cx + edgeX) / 2;
    const liftY = (restCy < cy ? -32 : restCy > cy ? 32 : -18);
    const p = document.createElementNS(SVG_NS, "path");
    p.setAttribute("d", `M ${cx.toFixed(1)} ${cy.toFixed(1)} Q ${midX.toFixed(1)} ${(cy + liftY).toFixed(1)}, ${edgeX.toFixed(1)} ${restCy.toFixed(1)}`);
    p.classList.add("trail-line", isLeft ? "left-t" : "right-t");
    trailsSvg.appendChild(p);
    const len = p.getTotalLength();
    p.style.strokeDasharray = len;
    p.style.strokeDashoffset = len;
    trailPaths.push(p);

    return { dx: cx - restCx, dy: cy - restCy };
  });
}

function tuckCardsBehindAce(offsets) {
  cards.forEach((card, i) => {
    card.classList.remove("landed", "flash-g", "flash-v");
    card.style.transition = "none";
    card.style.opacity = "0";
    card.style.transform = `translate(${offsets[i].dx.toFixed(1)}px, ${offsets[i].dy.toFixed(1)}px) scale(0.16) rotate(${START_ROT[i]}deg)`;
  });
}

function dealCardsFromAce() {
  clearTimers();
  const offsets = buildTrailsAndOffsets();
  tuckCardsBehindAce(offsets);

  // Force browser reflow so the start position commits before animating
  void document.body.offsetWidth;

  cards.forEach((card, i) => {
    const startDelay = 280 + i * 620;
    const isLeft = card.classList.contains("left");

    dealTimers.push(setTimeout(() => {
      // Pulse the Ace card as each mini-card launches out
      aceCard.classList.add("flash");
      setTimeout(() => aceCard.classList.remove("flash"), 240);

      // Draw swoosh trail outward
      if (trailPaths[i]) {
        trailPaths[i].style.opacity = "0.95";
        trailPaths[i].style.strokeDashoffset = "0";
      }

      // Burst the mini-card out with a crisp spring swoosh
      card.style.transition = "transform 0.72s cubic-bezier(0.16, 1.22, 0.34, 1), opacity 0.32s ease";
      card.style.opacity = "1";
      card.style.transform = "translate(0px, 0px) scale(1) rotate(0deg)";

      // Settle glow + dim trail after landing
      dealTimers.push(setTimeout(() => {
        card.classList.add("landed", isLeft ? "flash-g" : "flash-v");
        if (trailPaths[i]) {
          trailPaths[i].classList.add("dealt");
          trailPaths[i].style.opacity = "";
        }
      }, 660));
    }, startDelay));
  });
}

function replayDeal() {
  clearTimers();
  const { cx, cy } = getAceCenter();
  // Pull all cards smoothly back into the Ace card first
  trailPaths.forEach(p => { p.classList.remove("dealt", "hot"); p.style.opacity = "0"; });
  cards.forEach((card, i) => {
    card.classList.remove("landed", "flash-g", "flash-v");
    const restCx = card.offsetLeft + card.offsetWidth / 2;
    const restCy = card.offsetTop + card.offsetHeight / 2;
    card.style.transition = "transform 0.36s cubic-bezier(0.55, 0, 0.85, 0.35), opacity 0.28s ease";
    card.style.opacity = "0";
    card.style.transform = `translate(${(cx - restCx).toFixed(1)}px, ${(cy - restCy).toFixed(1)}px) scale(0.16) rotate(${START_ROT[i]}deg)`;
  });
  dealTimers.push(setTimeout(dealCardsFromAce, 430));
}

// Highlight swoosh trail when hovering any mini card
cards.forEach((card, i) => {
  card.addEventListener("mouseenter", () => { if (trailPaths[i]) trailPaths[i].classList.add("hot"); });
  card.addEventListener("mouseleave", () => { if (trailPaths[i]) trailPaths[i].classList.remove("hot"); });
});

window.addEventListener("resize", () => {
  if (!preDone) return;
  const dealt = cards.map(c => c.classList.contains("landed"));
  buildTrailsAndOffsets();
  trailPaths.forEach((p, i) => {
    if (dealt[i]) { p.style.strokeDashoffset = "0"; p.classList.add("dealt"); }
  });
});

// ------------------------------------------------------------------
// 3. Ambient Green + Violet Flame Sparks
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

const sparks = Array.from({ length: 54 }, (_, i) => ({
  x: Math.random() * 1400,
  y: Math.random() * 640,
  r: 1 + Math.random() * 2.2,
  vy: 0.32 + Math.random() * 0.8,
  vx: (Math.random() - 0.5) * 0.32,
  col: i % 2 === 0 ? "#00E676" : "#A78BFA",
  a: 0.22 + Math.random() * 0.58,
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
    uri = _load_center_image_data_uri()
    if uri:
        img_html = f'<img src="{uri}" alt="DOOM - BACHALE Ace Card" />'
    else:
        img_html = '<div class="ace-fallback">Save your image as<br/><b>assets/center_card.jpg</b></div>'
    html = _HOME_HTML.replace("__CENTER_IMAGE__", img_html)
    components.html(html, height=height, scrolling=False)
