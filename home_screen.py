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


def _load_uri(*rels) -> str:
    for rel in rels:
        path = os.path.join(_BASE_DIR, rel)
        if os.path.exists(path):
            ext = os.path.splitext(path)[1].lower().lstrip(".")
            mime = "jpeg" if ext in ("jpg", "jpeg") else ext
            with open(path, "rb") as f:
                encoded = base64.b64encode(f.read()).decode("ascii")
            return f"data:image/{mime};base64,{encoded}"
    return ""


def _load_center_image_data_uri() -> str:
    return _load_uri(*_IMAGE_CANDIDATES)


_HOME_HTML = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 100%; height: 100%; overflow: hidden;
    background: #000000;
    color: #F5F3FF;
    font-family: 'Bahnschrift', 'Segoe UI', system-ui, sans-serif;
  }

  .stage {
    position: relative;
    width: 100%; height: 630px;
    border-radius: 16px;
    border: 1px solid rgba(180, 155, 255, 0.30);
    background: #000000;
    box-shadow: inset 0 0 60px rgba(139, 92, 246, 0.06), 0 0 40px rgba(0, 0, 0, 0.95);
    overflow: hidden;
  }

  canvas#fx {
    position: absolute; inset: 0; width: 100%; height: 100%;
    z-index: 1; pointer-events: none;
  }

  /* Corner brackets matching card violet-emerald theme */
  .corner {
    position: absolute; width: 20px; height: 20px; z-index: 10;
    border-color: rgba(196, 181, 253, 0.65); border-style: solid; pointer-events: none;
  }
  .tl { top: 10px; left: 10px; border-width: 2px 0 0 2px; }
  .tr { top: 10px; right: 10px; border-width: 2px 2px 0 0; }
  .bl { bottom: 10px; left: 10px; border-width: 0 0 2px 2px; }
  .br { bottom: 10px; right: 10px; border-width: 0 2px 2px 0; }

  /* ============================================================
     SCREEN 1: CLEAN 5s LOAD SCREEN (ANIMATED FIGURE + DOOM FLAME)
     ============================================================ */
  .preloader {
    position: absolute; inset: 0; z-index: 40;
    display: flex; align-items: center; justify-content: center;
    background: #000000;
    transition: opacity 0.7s ease, transform 0.7s ease;
    cursor: pointer;
    overflow: hidden;
  }
  .preloader.hide {
    opacity: 0;
    transform: scale(1.04);
    pointer-events: none;
  }
  .pre-lockup {
    position: relative; z-index: 2;
    display: flex; align-items: flex-end; justify-content: center;
    height: 480px;
  }
  .pre-actor {
    position: relative;
    height: 100%;
    aspect-ratio: 3 / 4.8;
    display: flex; align-items: center; justify-content: center;
    animation: preBreathe 3.4s ease-in-out infinite;
  }
  @keyframes preBreathe {
    0%, 100% { transform: translateY(8px) scale(1.0); }
    50%      { transform: translateY(-6px) scale(1.03); }
  }
  .pre-fig-img {
    width: 100%; height: 100%;
    object-fit: cover; object-position: center 22%;
    clip-path: inset(0 0 8% 0);
    -webkit-mask-image: radial-gradient(ellipse 56% 58% at 50% 44%, #000 54%, transparent 98%);
    mask-image: radial-gradient(ellipse 56% 58% at 50% 44%, #000 54%, transparent 98%);
    filter: contrast(1.12) saturate(1.16) brightness(0.96);
    pointer-events: none;
  }
  .pre-eye {
    position: absolute; top: 29.2%; width: 13px; height: 6px; border-radius: 50%;
    background: #34D399;
    box-shadow: 0 0 18px 6px #34D399, 0 0 32px 10px rgba(167, 139, 250, 0.6);
    animation: preEye 2.0s ease-in-out infinite;
  }
  .pre-eye-l { left: 42.6%; }
  .pre-eye-r { left: 53.0%; }
  @keyframes preEye {
    0%, 100% { opacity: 0.72; transform: scale(0.94); }
    50%      { opacity: 1;    transform: scale(1.25); }
  }
  .pre-orb {
    position: absolute; left: 44%; top: 48%;
    width: 48px; height: 48px; border-radius: 50%;
    transform: translate(-50%, -50%);
    background: radial-gradient(circle, #FFFFFF 0%, #34D399 35%, rgba(167, 139, 250, 0.58) 68%, transparent 100%);
    filter: blur(2.5px);
    animation: preOrb 1.8s ease-in-out infinite;
  }
  @keyframes preOrb {
    0%, 100% { opacity: 0.58; transform: translate(-50%, -50%) scale(0.86); }
    50%      { opacity: 1;    transform: translate(-50%, -50%) scale(1.32); }
  }
  .pre-doom-wm {
    position: relative; z-index: 4;
    height: 250px; width: auto;
    margin-left: -135px;
    margin-bottom: 18px;
    mix-blend-mode: lighten;
    animation: wmFloat 3.4s ease-in-out infinite;
    pointer-events: none;
  }
  @keyframes wmFloat {
    0%, 100% { transform: translateY(0px); }
    50%      { transform: translateY(-5px); }
  }
  .pre-sfx-btn {
    position: absolute; top: 18px; right: 20px; z-index: 8;
    cursor: pointer;
    font-family: Consolas, monospace; font-size: 10px; font-weight: 700;
    letter-spacing: 0.08em; padding: 6px 12px; border-radius: 999px;
    background: rgba(10, 7, 18, 0.90); color: #DDD6FE;
    border: 1px solid rgba(196, 181, 253, 0.45);
    transition: all 0.2s ease;
  }
  .pre-sfx-btn.on {
    background: linear-gradient(90deg, #34D399, #8B5CF6);
    color: #05030A; border-color: #E9D5FF;
  }
  .pre-line-wrap {
    position: absolute; bottom: 0; left: 0; right: 0; height: 4px;
    background: rgba(255, 255, 255, 0.06); z-index: 6;
  }
  .pre-bar-fill {
    height: 100%; width: 0%;
    background: linear-gradient(90deg, #34D399, #8B5CF6, #C4B5FD);
    box-shadow: 0 0 14px rgba(167, 139, 250, 0.85);
    transition: width 0.08s linear;
  }

  /* ============================================================
     NAVBAR
     ============================================================ */
  .nav {
    position: relative; z-index: 9;
    display: flex; justify-content: space-between; align-items: center;
    height: 50px; padding: 0 28px;
    border-bottom: 1px solid rgba(196, 181, 253, 0.18);
    background: #000000;
    font-family: Consolas, 'Courier New', monospace;
    font-size: 11px; letter-spacing: 0.12em;
  }
  .brand { color: #F5F3FF; font-weight: 700; display: flex; align-items: center; gap: 9px; }
  .dot {
    width: 8px; height: 8px; border-radius: 50%; background: #34D399;
    box-shadow: 0 0 12px #34D399;
    animation: pulseDot 1.6s ease-in-out infinite;
  }
  .nav-right { display: flex; align-items: center; gap: 18px; color: #9F94C4; }
  .nav-right b { color: #C4B5FD; }
  .replay-btn {
    background: rgba(167, 139, 250, 0.12);
    color: #DDD6FE;
    border: 1px solid rgba(196, 181, 253, 0.45);
    border-radius: 6px;
    padding: 4px 10px;
    font-family: Consolas, monospace; font-size: 10px; letter-spacing: 0.1em;
    cursor: pointer;
    transition: all 0.2s ease;
  }
  .replay-btn:hover {
    background: rgba(167, 139, 250, 0.26);
    box-shadow: 0 0 14px rgba(167, 139, 250, 0.45);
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
    font-size: 32px; font-weight: 900; letter-spacing: 0.10em; color: #F5F3FF;
    text-shadow: 0 0 18px rgba(196, 181, 253, 0.55), 0 0 32px rgba(52, 211, 153, 0.25);
    line-height: 1.05;
  }
  .scene-title span { color: #34D399; }
  .scene-sub {
    font-size: 13px; color: #B8AEE0; letter-spacing: 0.04em; margin-top: 3px;
  }

  /* Swoosh Trail SVG overlay (starts cleanly at card's outer edges!) */
  svg#trails {
    position: absolute; inset: 0; width: 100%; height: 100%;
    z-index: 3; pointer-events: none;
  }
  .trail-line {
    fill: none;
    stroke-width: 1.9;
    stroke-linecap: round;
    opacity: 0;
    transition: stroke-dashoffset 0.58s cubic-bezier(0.16, 1, 0.3, 1), opacity 0.45s ease;
  }
  .trail-line.left-t  { stroke: url(#trailL); }
  .trail-line.right-t { stroke: url(#trailR); }
  .trail-line.dealt   { opacity: 0.42; }
  .trail-line.hot     { opacity: 1; stroke-width: 2.8; filter: drop-shadow(0 0 8px #B49BFF); }

  /* Full Glowing Ace Card on seamless pure black — NO box, NO circle */
  .ace-wrap {
    position: absolute;
    left: 50%; top: 55%;
    transform: translate(-50%, -50%);
    width: 345px; height: 460px;
    z-index: 6;
    display: flex; align-items: center; justify-content: center;
    animation: aceFloat 4.2s ease-in-out infinite;
    pointer-events: none;
  }
  @keyframes aceFloat {
    0%, 100% { transform: translate(-50%, -50%) translateY(0px); }
    50%      { transform: translate(-50%, -50%) translateY(-8px); }
  }
  /* Subtle edge flame glow tucked cleanly right behind the card silhouette */
  .ace-aura {
    display: none;
  }
  .ace-card {
    position: relative; z-index: 1;
    width: 100%; height: 100%;
    border-radius: 0;
    overflow: visible;
    background: transparent;
    box-shadow: none;
    mix-blend-mode: lighten;
    transition: filter 0.25s ease;
  }
  .ace-card.flash {
    filter: brightness(1.22) drop-shadow(0 0 26px rgba(180, 155, 255, 0.72));
  }
  .ace-card img {
    width: 100%; height: 100%;
    object-fit: contain;
    object-position: center center;
    display: block;
  }
  .ace-shine { display: none; }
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

  /* All 6 Mini Feature Cards unified in the Ace Card theme:
     matte black fill + glowing lavender-violet border + emerald tag accents! */
  .mcard {
    position: absolute; z-index: 5;
    width: 248px;
    background: linear-gradient(155deg, rgba(10, 7, 18, 0.94), rgba(3, 3, 6, 0.96));
    border: 1px solid rgba(196, 181, 253, 0.42);
    border-top: 2px solid #C4B5FD;
    border-radius: 12px;
    padding: 13px 15px;
    box-shadow:
      0 10px 26px rgba(0, 0, 0, 0.78),
      0 0 18px rgba(167, 139, 250, 0.16),
      inset 0 0 16px rgba(167, 139, 250, 0.05);
    opacity: 0;
    cursor: pointer;
    pointer-events: none;
    will-change: transform, opacity;
  }
  .mcard.right {
    text-align: right;
  }
  .mcard.landed {
    pointer-events: auto;
  }
  .mcard.landed:hover {
    transform: translate(0px, -4px) scale(1.04) rotate(0deg) !important;
    border-color: #E9D5FF;
    box-shadow:
      0 0 26px rgba(196, 181, 253, 0.46),
      0 0 14px rgba(52, 211, 153, 0.22),
      0 12px 28px rgba(0, 0, 0, 0.80);
  }
  @keyframes landPopCard {
    0%   { box-shadow: 0 0 38px rgba(196, 181, 253, 0.78), 0 0 18px rgba(52, 211, 153, 0.45); }
    100% { box-shadow: 0 10px 26px rgba(0, 0, 0, 0.78), 0 0 18px rgba(167, 139, 250, 0.16), inset 0 0 16px rgba(167, 139, 250, 0.05); }
  }
  .mcard.flash-g, .mcard.flash-v { animation: landPopCard 0.65s ease; }

  .mc-tag {
    font-family: Consolas, monospace; font-size: 10px; font-weight: 700;
    letter-spacing: 0.14em; color: #34D399; margin-bottom: 4px;
    text-shadow: 0 0 8px rgba(52, 211, 153, 0.45);
  }
  .mc-title { font-size: 15px; font-weight: 800; color: #F5F3FF; margin-bottom: 3px; }
  .mc-desc { font-size: 12px; color: #C2B8DF; line-height: 1.4; }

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
    color: rgba(184, 174, 224, 0.65); z-index: 8; pointer-events: none;
    white-space: nowrap;
  }

  @keyframes spinCW  { from { transform: rotate(0deg); }   to { transform: rotate(360deg); } }
  @keyframes spinCCW { from { transform: rotate(360deg); } to { transform: rotate(0deg); } }

  /* Steel Mode (Matte Brushed Sage-Titanium — zero stark white!) */
  .stage.light {
    background: linear-gradient(155deg, #D5DDD8 0%, #C3CEC7 100%);
    border-color: rgba(12, 23, 18, 0.28);
    box-shadow: 0 12px 36px rgba(12, 23, 18, 0.20);
    color: #0C1712;
  }
  .stage.light .nav {
    background: #BDC9C2;
    border-bottom-color: rgba(12, 23, 18, 0.16);
  }
  .stage.light .brand { color: #0C1712; }
  .stage.light .dot { background: #047857; box-shadow: 0 0 8px rgba(4, 120, 87, 0.5); }
  .stage.light .nav-right { color: #2D3F36; }
  .stage.light .nav-right b { color: #4C1D95; }
  .stage.light .replay-btn {
    background: #0C1712; color: #34D399; border-color: #0C1712;
  }
  .stage.light .corner { border-color: rgba(76, 29, 149, 0.55); }
  .stage.light .scene-title { color: #0C1712; text-shadow: none; }
  .stage.light .scene-title span { color: #047857; }
  .stage.light .scene-sub { color: #2B3B33; }
  .stage.light .ace-card {
    background: #030206;
    border-radius: 22px;
    padding: 10px;
    mix-blend-mode: normal;
    box-shadow: 0 18px 44px rgba(12, 23, 18, 0.38), 0 0 0 1.5px rgba(76, 29, 149, 0.48);
  }
  .stage.light .mcard {
    background: #E8EEEA;
    border-color: #9FB0A7;
    border-top: 2.5px solid #4C1D95;
    box-shadow: 0 8px 20px rgba(12, 23, 18, 0.12);
  }
  .stage.light .mcard.landed:hover {
    border-color: #047857;
    box-shadow: 0 12px 26px rgba(4, 120, 87, 0.22);
  }
  .stage.light .mc-tag { color: #047857; text-shadow: none; }
  .stage.light .mc-title { color: #0C1712; }
  .stage.light .mc-desc { color: #2D3F36; }
  .stage.light .sim-foot { color: #35493F; }
  .stage.light .trail-line.dealt { opacity: 0.72; }

  @media (max-width: 960px) {
    .ace-wrap { width: 210px; height: 278px; }
    .mcard { width: 190px; padding: 9px 11px; }
  }
</style>
</head>
<body>
<div class="stage __THEME__" id="stage">
  <!-- SCREEN 1: 5s ANIMATED DOOM FIGURE + FLAME WORDMARK ONLY -->
  <div id="preloader" class="preloader" title="Click to skip">
    <button id="preSfxBtn" class="pre-sfx-btn" onclick="event.stopPropagation(); togglePreAudio();">🔇 AUDIO</button>
    <div class="pre-lockup">
      <div class="pre-actor">
        __PRE_FIGURE__
        <div class="pre-eye pre-eye-l"></div>
        <div class="pre-eye pre-eye-r"></div>
        <div class="pre-orb"></div>
      </div>
      __PRE_WORDMARK__
    </div>
    <div class="pre-line-wrap"><div id="preBar" class="pre-bar-fill"></div></div>
  </div>

  <canvas id="fx"></canvas>
  <div class="corner tl"></div><div class="corner tr"></div>
  <div class="corner bl"></div><div class="corner br"></div>

  <!-- Minimal Website Navbar -->
  <div class="nav">
    <div class="brand"><span class="dot"></span> DOOM - BACHALE <button class="replay-btn" onclick="replayDeal()" style="margin-left:10px;">↻ DEAL AGAIN</button></div>
    <div class="nav-right">
      <span>CYBER DEFENSE SIMULATOR</span>
      <span>DEVICES: <b>08</b></span>
      <span>RESPONSES: <b>04</b></span>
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
          <stop offset="0%" stop-color="#C4B5FD"/>
          <stop offset="55%" stop-color="#A78BFA"/>
          <stop offset="100%" stop-color="#34D399"/>
        </linearGradient>
        <linearGradient id="trailR" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#C4B5FD"/>
          <stop offset="55%" stop-color="#A78BFA"/>
          <stop offset="100%" stop-color="#34D399"/>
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
// 1. 5-Second Minimal Entry Load Screen (Figure + DOOM Flame only)
// ------------------------------------------------------------------
const preloader = document.getElementById("preloader");
const preBar = document.getElementById("preBar");
const preSfxBtn = document.getElementById("preSfxBtn");

const DURATION_MS = 5000;
const TICK_MS = 50;
let preAudioCtx = null, prePulseTimer = null, preSwellTimer = null, prePlaying = false;

function stopPreAudio() {
  prePlaying = false;
  if (prePulseTimer) { clearInterval(prePulseTimer); prePulseTimer = null; }
  if (preSwellTimer) { clearInterval(preSwellTimer); preSwellTimer = null; }
  if (preAudioCtx) { try { preAudioCtx.close(); } catch (e) {} preAudioCtx = null; }
  if (preSfxBtn) { preSfxBtn.classList.remove("on"); preSfxBtn.textContent = "🔇 AUDIO"; }
}
function preBrass(ac, dest) {
  const t = ac.currentTime;
  const lp = ac.createBiquadFilter();
  lp.type = "lowpass"; lp.Q.value = 2.6;
  lp.frequency.setValueAtTime(75, t);
  lp.frequency.exponentialRampToValueAtTime(280, t + 1.2);
  lp.frequency.exponentialRampToValueAtTime(65, t + 3.0);
  const g = ac.createGain();
  g.gain.setValueAtTime(0.0001, t);
  g.gain.linearRampToValueAtTime(0.18, t + 0.85);
  g.gain.exponentialRampToValueAtTime(0.0001, t + 3.1);
  lp.connect(g); g.connect(dest);
  [55, 73.4, 110].forEach(f => {
    [-0.5, 0, 0.5].forEach(d => {
      const o = ac.createOscillator();
      o.type = "sawtooth"; o.frequency.value = f + d;
      o.connect(lp); o.start(t); o.stop(t + 3.2);
    });
  });
}
function togglePreAudio() {
  if (prePlaying) { stopPreAudio(); return; }
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) return;
  preAudioCtx = new AC();
  const mg = preAudioCtx.createGain();
  mg.gain.value = 0.24; mg.connect(preAudioCtx.destination);
  const bf = preAudioCtx.createBiquadFilter();
  bf.type = "lowpass"; bf.frequency.value = 115; bf.Q.value = 1.6;
  const bg = preAudioCtx.createGain(); bg.gain.value = 0.34;
  bf.connect(bg); bg.connect(mg);
  [36.7, 73.4, 73.9, 110].forEach((f, i) => {
    const o = preAudioCtx.createOscillator();
    o.type = i === 0 ? "triangle" : "sawtooth";
    o.frequency.value = f;
    o.connect(bf); o.start();
  });
  const lfo = preAudioCtx.createOscillator(), lg = preAudioCtx.createGain();
  lfo.frequency.value = 0.16; lg.gain.value = 50;
  lfo.connect(lg); lg.connect(bf.frequency); lfo.start();
  preBrass(preAudioCtx, mg);
  prePulseTimer = setInterval(() => {
    if (!preAudioCtx) return;
    const t = preAudioCtx.currentTime;
    const o = preAudioCtx.createOscillator(), g = preAudioCtx.createGain();
    o.type = "sine"; o.frequency.setValueAtTime(92, t);
    o.frequency.exponentialRampToValueAtTime(32, t + 0.34);
    g.gain.setValueAtTime(0.45, t);
    g.gain.exponentialRampToValueAtTime(0.0001, t + 0.40);
    o.connect(g); g.connect(mg); o.start(t); o.stop(t + 0.42);
  }, 1800);
  preSwellTimer = setInterval(() => {
    if (preAudioCtx) preBrass(preAudioCtx, mg);
  }, 4600);
  prePlaying = true;
  preSfxBtn.classList.add("on");
  preSfxBtn.textContent = "🔊 DOOM ON";
}

let elapsed = 0, preDone = false;
function finishPreloader() {
  if (preDone) return;
  preDone = true;
  preBar.style.width = "100%";
  stopPreAudio();
  setTimeout(() => {
    preloader.classList.add("hide");
    dealCardsFromAce();
  }, 160);
}
preloader.addEventListener("click", finishPreloader);

const bootTimer = setInterval(() => {
  if (preDone) { clearInterval(bootTimer); return; }
  elapsed += TICK_MS;
  preBar.style.width = Math.min(100, (elapsed / DURATION_MS) * 100) + "%";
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

    // Curved swoosh energy trail starts right at the card's OUTER edge
    // so NO line ever crosses over the glowing spade!
    const startX = isLeft ? (cx - 102) : (cx + 102);
    const startY = cy + (restCy < cy ? -32 : restCy > cy ? 32 : 0);
    const midX = (startX + edgeX) / 2;
    const liftY = (restCy < cy ? -26 : restCy > cy ? 26 : -14);
    const p = document.createElementNS(SVG_NS, "path");
    p.setAttribute("d", `M ${startX.toFixed(1)} ${startY.toFixed(1)} Q ${midX.toFixed(1)} ${(startY + liftY).toFixed(1)}, ${edgeX.toFixed(1)} ${restCy.toFixed(1)}`);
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

// Always-on UI click beep SFX inside Home Screen iframe
(function() {
  let _ac = null;
  function beep(f1, f2, dur, type, vol) {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    if (!_ac || _ac.state === "closed") _ac = new AC();
    if (_ac.state === "suspended") _ac.resume().catch(() => {});
    const t = _ac.currentTime;
    const o = _ac.createOscillator(), g = _ac.createGain();
    o.type = type || "triangle";
    o.frequency.setValueAtTime(f1, t);
    o.frequency.exponentialRampToValueAtTime(f2, t + dur);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.linearRampToValueAtTime(vol || 0.08, t + 0.006);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g); g.connect(_ac.destination);
    o.start(t); o.stop(t + dur + 0.02);
  }
  document.addEventListener("pointerdown", e => {
    if (e.target.closest(".replay-btn")) beep(180, 72, 0.11, "triangle", 0.16);
    else if (e.target.closest(".mcard")) beep(135, 58, 0.08, "triangle", 0.13);
    else if (e.target.closest(".preloader")) beep(110, 42, 0.14, "sine", 0.18);
  }, true);
})();
</script>
</body>
</html>
"""


def render_home_screen(height: int = 635, theme: str = "dark"):
    card_uri = _load_center_image_data_uri()
    fig_uri = _load_uri("assets/doom_figure.jpg", "assets/doom_figure.jpeg", "assets/doom_figure.png", "assets/doom_figure.webp")
    logo_uri = _load_uri("assets/doom_logo.jpg", "assets/doom_logo.png", "assets/doom_logo.webp")

    img_html = (
        f'<img src="{card_uri}" alt="DOOM - BACHALE Ace Card" />'
        if card_uri
        else '<div class="ace-fallback">Save your image as<br/><b>assets/center_card.jpg</b></div>'
    )
    pre_fig_html = f'<img class="pre-fig-img" src="{fig_uri}" alt="DOOM figure" />' if fig_uri else ""
    pre_wm_html = f'<img class="pre-doom-wm" src="{logo_uri}" alt="DOOM" />' if logo_uri else ""

    html = (
        _HOME_HTML
        .replace("__THEME__", "light" if theme == "light" else "")
        .replace("__CENTER_IMAGE__", img_html)
        .replace("__PRE_FIGURE__", pre_fig_html)
        .replace("__PRE_WORDMARK__", pre_wm_html)
    )
    components.html(html, height=height, scrolling=False)
