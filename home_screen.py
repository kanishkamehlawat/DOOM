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
      radial-gradient(circle at 76% 42%, rgba(0, 230, 118, 0.20) 0%, rgba(5, 22, 13, 0.86) 38%, #020503 78%);
    box-shadow: inset 0 0 80px rgba(0, 230, 118, 0.12), 0 0 40px rgba(0, 0, 0, 0.85);
    overflow: hidden;
  }

  /* ============================================================
     PHASE 1: ENTRY QUICK-LOAD SCREEN
     ============================================================ */
  .preloader {
    position: absolute; inset: 0; z-index: 30;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    background:
      radial-gradient(circle at 50% 45%, rgba(0, 230, 118, 0.18) 0%, #030A06 48%, #010302 100%);
    transition: opacity 0.65s ease, transform 0.65s ease;
    cursor: pointer;
  }
  .preloader.hide {
    opacity: 0;
    transform: scale(1.03);
    pointer-events: none;
  }
  .pre-ring {
    width: 96px; height: 96px; border-radius: 50%;
    border: 2px solid rgba(0, 230, 118, 0.18);
    border-top-color: #00E676;
    border-right-color: #69F0AE;
    animation: spinCW 0.9s linear infinite;
    box-shadow: 0 0 28px rgba(0, 230, 118, 0.35);
    margin-bottom: 22px;
    position: relative;
  }
  .pre-title {
    font-size: 46px; font-weight: 900; letter-spacing: 0.14em; color: #F1F8F4;
    text-shadow: 0 0 24px rgba(0, 230, 118, 0.55);
  }
  .pre-title span { color: #00E676; }
  .pre-status {
    font-family: Consolas, 'Courier New', monospace;
    font-size: 12px; letter-spacing: 0.16em; color: #7FA893;
    margin-top: 10px; min-height: 18px;
  }
  .pre-bar-bg {
    width: 300px; height: 5px; border-radius: 99px;
    background: rgba(255, 255, 255, 0.08);
    margin-top: 16px; overflow: hidden;
    border: 1px solid rgba(0, 230, 118, 0.25);
  }
  .pre-bar-fill {
    height: 100%; width: 0%;
    background: linear-gradient(90deg, #00A844, #00E676, #B9F6CA);
    box-shadow: 0 0 12px #00E676;
    transition: width 0.1s linear;
  }
  .pre-skip {
    position: absolute; bottom: 22px;
    font-family: Consolas, monospace; font-size: 10px;
    letter-spacing: 0.16em; color: rgba(127, 168, 147, 0.65);
  }

  /* ============================================================
     BACKGROUND FX + HUD FRAME
     ============================================================ */
  canvas#fx {
    position: absolute; inset: 0; width: 100%; height: 100%; z-index: 1; pointer-events: none;
  }
  .corner {
    position: absolute; width: 20px; height: 20px; z-index: 6;
    border-color: rgba(0, 230, 118, 0.72); border-style: solid; pointer-events: none;
  }
  .tl { top: 10px; left: 10px; border-width: 2px 0 0 2px; }
  .tr { top: 10px; right: 10px; border-width: 2px 2px 0 0; }
  .bl { bottom: 10px; left: 10px; border-width: 0 0 2px 2px; }
  .br { bottom: 10px; right: 10px; border-width: 0 2px 2px 0; }

  /* Navbar */
  .nav {
    position: relative; z-index: 5;
    display: flex; justify-content: space-between; align-items: center;
    padding: 13px 28px;
    border-bottom: 1px solid rgba(0, 230, 118, 0.16);
    background: linear-gradient(180deg, rgba(2, 8, 5, 0.88), transparent);
    font-family: Consolas, 'Courier New', monospace;
    font-size: 11px; letter-spacing: 0.12em;
  }
  .brand { color: #E6F4EC; font-weight: 700; display: flex; align-items: center; gap: 9px; }
  .dot {
    width: 8px; height: 8px; border-radius: 50%; background: #00E676;
    box-shadow: 0 0 12px #00E676;
    animation: pulseDot 1.4s ease-in-out infinite;
  }
  .nav-stats { display: flex; gap: 20px; color: #7FA893; }
  .nav-stats b { color: #00E676; }
  @keyframes pulseDot {
    0%, 100% { transform: scale(1); opacity: 1; }
    50%      { transform: scale(1.4); opacity: 0.55; }
  }

  /* ============================================================
     HERO ROW: LEFT (TITLE + SLIDESHOW) | RIGHT (RESTORED MASK)
     ============================================================ */
  .hero {
    position: relative; z-index: 4;
    display: flex; align-items: center; justify-content: space-between;
    gap: 20px;
    height: 430px; padding: 10px 38px 6px 38px;
  }
  .left-col {
    flex: 1.25; min-width: 0;
    display: flex; flex-direction: column; justify-content: center;
  }

  .eyebrow {
    display: inline-block; width: fit-content;
    font-family: Consolas, monospace; font-size: 11px; letter-spacing: 0.16em;
    color: #00E676; border: 1px solid rgba(0, 230, 118, 0.45);
    background: rgba(0, 230, 118, 0.08);
    padding: 4px 12px; border-radius: 999px; margin-bottom: 10px;
  }
  .title {
    font-size: 62px; font-weight: 900; line-height: 0.96;
    letter-spacing: 0.06em; color: #F1F8F4;
    text-shadow:
      0 0 18px rgba(0, 230, 118, 0.52),
      0 0 42px rgba(0, 230, 118, 0.24),
      0 5px 0 #051A0E;
  }
  .title .dash { color: #00E676; padding: 0 4px; }
  .usp {
    font-size: 20px; font-weight: 700; color: #69F0AE;
    margin-top: 8px; letter-spacing: 0.02em;
  }
  .sim-note {
    font-family: Consolas, monospace; font-size: 10.5px;
    color: #88B09A; margin-top: 6px; letter-spacing: 0.04em;
  }

  /* Slideshow Feature Stage */
  .slideshow {
    position: relative;
    margin-top: 16px;
    min-height: 178px;
    background: rgba(4, 15, 9, 0.84);
    border: 1px solid rgba(0, 230, 118, 0.30);
    border-left: 3px solid #00E676;
    border-radius: 12px;
    padding: 18px 22px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.52), inset 0 0 28px rgba(0, 230, 118, 0.06);
    overflow: hidden;
  }
  .slide {
    display: none;
    align-items: center;
    gap: 20px;
    animation: slideIn 0.45s ease both;
  }
  .slide.active { display: flex; }
  .slide.doom-slide {
    border-radius: 8px;
  }
  @keyframes slideIn {
    from { opacity: 0; transform: translateX(18px); }
    to   { opacity: 1; transform: translateX(0); }
  }
  .slide-copy { flex: 1; }
  .s-kicker {
    font-family: Consolas, monospace; font-size: 11px; font-weight: 700;
    letter-spacing: 0.14em; color: #00E676; margin-bottom: 6px;
  }
  .s-kicker.danger { color: #FF4D6A; }
  .s-title {
    font-size: 24px; font-weight: 800; color: #EFFBF4;
    line-height: 1.15; margin-bottom: 8px;
  }
  .s-desc {
    font-size: 13.5px; color: #A9CBB8; line-height: 1.5;
  }
  .slide-dots {
    display: flex; gap: 6px; margin-top: 12px;
  }
  .sdot {
    width: 18px; height: 4px; border-radius: 99px;
    background: rgba(127, 168, 147, 0.3); cursor: pointer;
    transition: all 0.25s ease;
  }
  .sdot.active { width: 34px; background: #00E676; box-shadow: 0 0 8px #00E676; }
  .sdot.active.danger-dot { background: #FF4D6A; box-shadow: 0 0 8px #FF2A4B; }

  /* Doomsday Clock SVG Animation (Slide 2) */
  .clock-box {
    flex-shrink: 0; width: 126px; height: 126px;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
  }
  .clock-hand {
    transform-origin: 60px 60px;
    animation: tickToMidnight 3.4s ease-in-out infinite;
  }
  @keyframes tickToMidnight {
    0%   { transform: rotate(-42deg); }
    45%  { transform: rotate(-16deg); }
    72%  { transform: rotate(-5deg); }
    88%  { transform: rotate(-1deg); }
    100% { transform: rotate(-42deg); }
  }
  .clock-pulse {
    animation: dangerPulse 1.1s ease-in-out infinite;
  }
  @keyframes dangerPulse {
    0%, 100% { opacity: 0.45; }
    50%      { opacity: 1; }
  }

  /* Mini slide icon graphic */
  .slide-icon {
    flex-shrink: 0; width: 108px; height: 108px;
    display: flex; align-items: center; justify-content: center;
    background: rgba(0, 230, 118, 0.06);
    border: 1px solid rgba(0, 230, 118, 0.24);
    border-radius: 12px;
  }

  /* Right: Restored Hooded Metallic Armored Mask */
  .mask-wrap {
    flex-shrink: 0;
    position: relative; width: 370px; height: 370px;
    display: flex; align-items: center; justify-content: center;
    animation: floatMask 4.2s ease-in-out infinite;
  }
  @keyframes floatMask {
    0%, 100% { transform: translateY(0px); }
    50%      { transform: translateY(-9px); }
  }
  .rings-svg { position: absolute; inset: 0; width: 100%; height: 100%; }
  .spin-cw  { transform-origin: 200px 200px; animation: spinCW 22s linear infinite; }
  .spin-ccw { transform-origin: 200px 200px; animation: spinCCW 14s linear infinite; }
  .spin-fast{ transform-origin: 200px 200px; animation: spinCW 7s linear infinite; }
  @keyframes spinCW  { from { transform: rotate(0deg); }   to { transform: rotate(360deg); } }
  @keyframes spinCCW { from { transform: rotate(360deg); } to { transform: rotate(0deg); } }

  .mask-svg {
    position: relative; z-index: 2; width: 280px; height: 280px;
    filter: drop-shadow(0 0 26px rgba(0, 230, 118, 0.40));
  }
  .doom-eye { animation: eyeIgnite 2.4s ease-in-out infinite; }
  @keyframes eyeIgnite {
    0%, 100% { opacity: 0.88; filter: drop-shadow(0 0 8px #00E676); }
    50%      { opacity: 1;    filter: drop-shadow(0 0 20px #69F0AE); }
  }
  .sheen { animation: sweepSheen 4.8s ease-in-out infinite; }
  @keyframes sweepSheen {
    0%   { transform: translateX(-220px); opacity: 0; }
    35%  { opacity: 0.35; }
    65%  { transform: translateX(260px); opacity: 0; }
    100% { transform: translateX(260px); opacity: 0; }
  }

  /* ============================================================
     BOTTOM 4 INTERACTIVE TAP CARDS
     ============================================================ */
  .tap-cards {
    position: relative; z-index: 5;
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px;
    padding: 8px 34px 16px 34px;
  }
  .tcard {
    position: relative; overflow: hidden;
    background: rgba(6, 17, 11, 0.84);
    border: 1px solid rgba(0, 230, 118, 0.22);
    border-radius: 10px;
    padding: 12px 14px 11px 14px;
    cursor: pointer;
    user-select: none;
    transition: transform 0.18s ease, border-color 0.2s ease, background 0.2s ease, box-shadow 0.2s ease;
  }
  .tcard:hover {
    transform: translateY(-3px);
    border-color: rgba(0, 230, 118, 0.65);
  }
  .tcard:active {
    transform: scale(0.97);
  }
  .tcard.active {
    border-color: #00E676;
    background: linear-gradient(180deg, rgba(0, 230, 118, 0.14), rgba(6, 17, 11, 0.94));
    box-shadow: 0 0 20px rgba(0, 230, 118, 0.22);
  }
  .tcard.active.danger-card {
    border-color: #FF2A4B;
    background: linear-gradient(180deg, rgba(255, 42, 75, 0.14), rgba(6, 17, 11, 0.94));
    box-shadow: 0 0 20px rgba(255, 42, 75, 0.24);
  }
  .tc-progress {
    position: absolute; top: 0; left: 0; height: 3px; width: 0%;
    background: #00E676;
  }
  .tcard.active.danger-card .tc-progress { background: #FF2A4B; }
  .tcard.active .tc-progress {
    animation: fillBar 3.8s linear forwards;
  }
  @keyframes fillBar {
    from { width: 0%; }
    to   { width: 100%; }
  }
  .tc-tag {
    font-family: Consolas, monospace; font-size: 10px; font-weight: 700;
    letter-spacing: 0.14em; color: #00E676; margin-bottom: 4px;
  }
  .tcard.danger-card .tc-tag { color: #FF6B81; }
  .tc-title { font-size: 14px; font-weight: 800; color: #EFFBF4; margin-bottom: 3px; }
  .tc-hint { font-size: 11px; color: #8AB09B; line-height: 1.35; }
  .tap-hint-pill {
    position: absolute; right: 10px; top: 10px;
    font-family: Consolas, monospace; font-size: 9px;
    color: rgba(127, 168, 147, 0.72); letter-spacing: 0.08em;
  }

  @media (max-width: 960px) {
    .hero { flex-direction: column; height: auto; padding: 12px 18px; }
    .title { font-size: 42px; }
    .mask-wrap { width: 230px; height: 230px; }
    .mask-svg { width: 180px; height: 180px; }
    .tap-cards { grid-template-columns: repeat(2, 1fr); }
  }
</style>
</head>
<body>
<div class="stage">
  <!-- PHASE 1: ENTRY QUICK LOAD SCREEN -->
  <div id="preloader" class="preloader" title="Click to skip">
    <div class="pre-ring"></div>
    <div class="pre-title">DOOM <span>-</span> BACHALE</div>
    <div id="preStatus" class="pre-status">BOOTING CYBER DEFENSE SIMULATOR...</div>
    <div class="pre-bar-bg"><div id="preBar" class="pre-bar-fill"></div></div>
    <div class="pre-skip">CLICK ANYWHERE TO SKIP INTRO</div>
  </div>

  <!-- Background FX & Corner Frame -->
  <canvas id="fx"></canvas>
  <div class="corner tl"></div><div class="corner tr"></div>
  <div class="corner bl"></div><div class="corner br"></div>

  <!-- Top Navbar -->
  <div class="nav">
    <div class="brand"><span class="dot"></span> DOOM - BACHALE &nbsp;|&nbsp; SIMULATED TRAFFIC</div>
    <div class="nav-stats">
      <span>STATUS: <b>READY</b></span>
      <span>DEVICES: <b>08</b></span>
      <span>RESPONSES: <b>04</b></span>
      <span>MODEL: <b>ISOLATION FOREST</b></span>
    </div>
  </div>

  <!-- Hero Section -->
  <div class="hero">
    <div class="left-col">
      <div class="eyebrow">CYBER DEFENSE SIMULATOR</div>
      <div class="title">DOOM<span class="dash">-</span>BACHALE</div>
      <div class="usp">Test every response before you make it.</div>
      <div class="sim-note">All network traffic and attacks are simulated for safe interactive testing.</div>

      <!-- Interactive Feature Slideshow -->
      <div class="slideshow" id="slideshow">
        <!-- Slide 1: DETECT -->
        <div class="slide active" data-slide="0">
          <div class="slide-icon">
            <svg width="70" height="70" viewBox="0 0 64 64">
              <circle cx="32" cy="32" r="24" fill="none" stroke="rgba(0,230,118,0.35)" stroke-width="2" stroke-dasharray="6 5"/>
              <circle cx="32" cy="32" r="14" fill="none" stroke="#00E676" stroke-width="2"/>
              <line x1="32" y1="32" x2="48" y2="18" stroke="#69F0AE" stroke-width="2.5" stroke-linecap="round"/>
              <circle cx="44" cy="22" r="4" fill="#00E676"/>
              <circle cx="20" cy="40" r="3" fill="#69F0AE" opacity="0.7"/>
              <circle cx="32" cy="32" r="3" fill="#FFFFFF"/>
            </svg>
          </div>
          <div class="slide-copy">
            <div class="s-kicker">SLIDE 01 OF 04 &bull; DETECT</div>
            <div class="s-title">Spot unusual behaviour.</div>
            <div class="s-desc">An Isolation Forest learns normal traffic across Requests/sec, Failed logins, and Data out — then flags what doesn't fit with plain-English reasons.</div>
            <div class="slide-dots"><span class="sdot active" onclick="goSlide(0)"></span><span class="sdot" onclick="goSlide(1)"></span><span class="sdot" onclick="goSlide(2)"></span><span class="sdot" onclick="goSlide(3)"></span></div>
          </div>
        </div>

        <!-- Slide 2: FAMOUS DOOMSDAY CLOCK -->
        <div class="slide doom-slide" data-slide="1">
          <div class="clock-box">
            <svg width="120" height="120" viewBox="0 0 120 120">
              <circle cx="60" cy="60" r="52" fill="#080305" stroke="rgba(255,42,75,0.45)" stroke-width="2"/>
              <!-- Red danger arc near midnight -->
              <path class="clock-pulse" d="M 38 14 A 50 50 0 0 1 60 10" fill="none" stroke="#FF2A4B" stroke-width="7" stroke-linecap="round"/>
              <!-- Ticks -->
              <g stroke="rgba(230,244,236,0.55)" stroke-width="2">
                <line x1="60" y1="14" x2="60" y2="23"/>
                <line x1="106" y1="60" x2="97" y2="60"/>
                <line x1="60" y1="106" x2="60" y2="97"/>
                <line x1="14" y1="60" x2="23" y2="60"/>
              </g>
              <!-- Midnight marker -->
              <text x="60" y="34" text-anchor="middle" fill="#FF4D6A" font-family="Consolas, monospace" font-size="9" font-weight="bold">12:00</text>
              <!-- Fixed hour hand at 12 -->
              <line x1="60" y1="60" x2="60" y2="39" stroke="#E6F4EC" stroke-width="3.5" stroke-linecap="round"/>
              <!-- Moving minute hand creeping toward midnight -->
              <line class="clock-hand" x1="60" y1="60" x2="60" y2="19" stroke="#FF2A4B" stroke-width="2.6" stroke-linecap="round"/>
              <circle cx="60" cy="60" r="4.5" fill="#FF2A4B"/>
            </svg>
          </div>
          <div class="slide-copy">
            <div class="s-kicker danger">SLIDE 02 OF 04 &bull; THE DOOMSDAY CLOCK</div>
            <div class="s-title">Seconds decide who survives.</div>
            <div class="s-desc">Inspired by the iconic Doomsday Clock — every second of delayed response pushes the breach deeper into connected devices. Slide delay live to watch it spread.</div>
            <div class="slide-dots"><span class="sdot" onclick="goSlide(0)"></span><span class="sdot active danger-dot" onclick="goSlide(1)"></span><span class="sdot" onclick="goSlide(2)"></span><span class="sdot" onclick="goSlide(3)"></span></div>
          </div>
        </div>

        <!-- Slide 3: SIMULATE -->
        <div class="slide" data-slide="2">
          <div class="slide-icon">
            <svg width="70" height="70" viewBox="0 0 64 64">
              <circle cx="12" cy="32" r="5" fill="#00E676"/>
              <path d="M17 32 L32 14 L52 14" fill="none" stroke="#FF4D6A" stroke-width="2.2"/>
              <path d="M17 32 L32 26 L52 26" fill="none" stroke="#FBBF24" stroke-width="2.2"/>
              <path d="M17 32 L32 38 L52 38" fill="none" stroke="#00E676" stroke-width="2.6"/>
              <path d="M17 32 L32 50 L52 50" fill="none" stroke="#00E5FF" stroke-width="2.2"/>
              <circle cx="52" cy="14" r="3.5" fill="#FF4D6A"/>
              <circle cx="52" cy="26" r="3.5" fill="#FBBF24"/>
              <circle cx="52" cy="38" r="4.5" fill="#00E676"/>
              <circle cx="52" cy="50" r="3.5" fill="#00E5FF"/>
            </svg>
          </div>
          <div class="slide-copy">
            <div class="s-kicker">SLIDE 03 OF 04 &bull; SIMULATE</div>
            <div class="s-title">Compare 4 futures.</div>
            <div class="s-desc">Most dashboards stop at "attack detected." We show <b>Do Nothing</b>, <b>Block</b>, <b>Isolate</b>, and <b>Decoy</b> — devices saved vs. services lost for each choice.</div>
            <div class="slide-dots"><span class="sdot" onclick="goSlide(0)"></span><span class="sdot" onclick="goSlide(1)"></span><span class="sdot active" onclick="goSlide(2)"></span><span class="sdot" onclick="goSlide(3)"></span></div>
          </div>
        </div>

        <!-- Slide 4: CONTAIN -->
        <div class="slide" data-slide="3">
          <div class="slide-icon">
            <svg width="70" height="70" viewBox="0 0 64 64">
              <path d="M32 8 L52 16 L49 36 C47 47 39 54 32 57 C25 54 17 47 15 36 L12 16 Z"
                    fill="rgba(0,230,118,0.14)" stroke="#00E676" stroke-width="2.5"/>
              <path d="M23 32 L29 38 L42 25" fill="none" stroke="#69F0AE" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>
          <div class="slide-copy">
            <div class="s-kicker">SLIDE 04 OF 04 &bull; CONTAIN</div>
            <div class="s-title">Act with confidence.</div>
            <div class="s-desc">Apply the recommended action in one click — isolate the threat or simulate diverting it to a decoy trap, and review the full incident log.</div>
            <div class="slide-dots"><span class="sdot" onclick="goSlide(0)"></span><span class="sdot" onclick="goSlide(1)"></span><span class="sdot" onclick="goSlide(2)"></span><span class="sdot active" onclick="goSlide(3)"></span></div>
          </div>
        </div>
      </div>
    </div>

    <!-- Restored Hooded Metallic Armored Mask + Arcane-Cyber Rings -->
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

      <!-- Restored Armored Mask SVG -->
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

        <path d="M150,14 C96,18 56,56 44,122 L32,226 L88,274 L150,282 L212,274 L268,226 L256,122 C244,56 204,18 150,14 Z"
              fill="url(#hoodGrad)" stroke="#00E676" stroke-width="2" stroke-opacity="0.55"/>
        <path d="M62,115 C70,62 106,36 150,34 C194,36 230,62 238,115" fill="none" stroke="#1E7D48" stroke-width="2.2" opacity="0.7"/>
        <path d="M44,216 L76,172 M256,216 L224,172" stroke="#00E676" stroke-width="1.2" opacity="0.35"/>

        <path d="M88,88 C100,56 124,48 150,48 C176,48 200,56 212,88 L226,184 L198,246 L150,256 L102,246 L74,184 Z"
              fill="#020804"/>

        <path d="M100,82 L150,68 L200,82 L212,148 L194,218 L150,236 L106,218 L88,148 Z"
              fill="url(#metalGrad)" stroke="#B0BEC5" stroke-width="1.6"/>
        <path d="M100,82 L126,118 L112,172 L106,218 L88,148 Z" fill="url(#metalDark)" opacity="0.62"/>
        <path d="M200,82 L174,118 L188,172 L194,218 L212,148 Z" fill="#10181C" opacity="0.55"/>
        <path d="M102,102 L150,118 L198,102 L194,122 L150,134 L106,122 Z" fill="#1A2429" stroke="#78909C" stroke-width="0.9"/>
        <line x1="150" y1="68" x2="150" y2="118" stroke="#CFD8DC" stroke-width="1.2" opacity="0.55"/>
        <path d="M140,124 L160,124 L164,174 L150,180 L136,174 Z" fill="url(#metalGrad)" stroke="#263238" stroke-width="1"/>

        <polygon points="108,128 142,135 138,148 106,143" fill="#020A05"/>
        <polygon points="192,128 158,135 162,148 194,143" fill="#020A05"/>
        <polygon class="doom-eye" points="111,132 139,137 136,144 110,140" fill="#00E676"/>
        <polygon class="doom-eye" points="118,135 135,138 134,141 117,139" fill="#E8FFF2"/>
        <polygon class="doom-eye" points="189,132 161,137 164,144 190,140" fill="#00E676"/>
        <polygon class="doom-eye" points="182,135 165,138 166,141 183,139" fill="#E8FFF2"/>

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

        <g fill="#CFD8DC" opacity="0.85">
          <circle cx="109" cy="92" r="2.2"/><circle cx="191" cy="92" r="2.2"/>
          <circle cx="96" cy="152" r="2.2"/><circle cx="204" cy="152" r="2.2"/>
          <circle cx="114" cy="212" r="2"/><circle cx="186" cy="212" r="2"/>
        </g>

        <g clip-path="url(#faceClip)">
          <rect class="sheen" x="80" y="60" width="44" height="200" fill="url(#sheenGrad)" transform="skewX(-22)"/>
        </g>
      </svg>
    </div>
  </div>

  <!-- 4 Interactive Tap Cards (controls the slideshow!) -->
  <div class="tap-cards">
    <div class="tcard active" data-tab="0" onclick="goSlide(0)">
      <div class="tc-progress"></div>
      <div class="tap-hint-pill">TAP</div>
      <div class="tc-tag">01 &bull; DETECT</div>
      <div class="tc-title">Isolation Forest</div>
      <div class="tc-hint">Spots unusual traffic automatically.</div>
    </div>
    <div class="tcard danger-card" data-tab="1" onclick="goSlide(1)">
      <div class="tc-progress"></div>
      <div class="tap-hint-pill">TAP</div>
      <div class="tc-tag">02 &bull; DOOMSDAY</div>
      <div class="tc-title">Doomsday Clock</div>
      <div class="tc-hint">Delay spreads risk to nearby nodes.</div>
    </div>
    <div class="tcard" data-tab="2" onclick="goSlide(2)">
      <div class="tc-progress"></div>
      <div class="tap-hint-pill">TAP</div>
      <div class="tc-tag">03 &bull; SIMULATE</div>
      <div class="tc-title">4 Response Futures</div>
      <div class="tc-hint">Devices saved vs. services lost.</div>
    </div>
    <div class="tcard" data-tab="3" onclick="goSlide(3)">
      <div class="tc-progress"></div>
      <div class="tap-hint-pill">TAP</div>
      <div class="tc-tag">04 &bull; CONTAIN</div>
      <div class="tc-title">Isolate or Decoy</div>
      <div class="tc-hint">Execute the safest move in one click.</div>
    </div>
  </div>
</div>

<script>
// ------------------------------------------------------------------
// 1. Entry Quick-Load Screen (~2.0s, click to skip)
// ------------------------------------------------------------------
const preloader = document.getElementById("preloader");
const preBar = document.getElementById("preBar");
const preStatus = document.getElementById("preStatus");
const bootMsgs = [
  "BOOTING CYBER DEFENSE SIMULATOR...",
  "LOADING ISOLATION FOREST MODEL...",
  "ARMING 4 RESPONSE TIMELINES...",
  "WELCOME TO DOOM - BACHALE."
];
let pct = 0, preDone = false;
function finishPreloader() {
  if (preDone) return;
  preDone = true;
  preBar.style.width = "100%";
  preStatus.textContent = bootMsgs[3];
  setTimeout(() => preloader.classList.add("hide"), 180);
  startSlideshow();
}
preloader.addEventListener("click", finishPreloader);

const bootTimer = setInterval(() => {
  if (preDone) { clearInterval(bootTimer); return; }
  pct += 5;
  preBar.style.width = Math.min(pct, 100) + "%";
  const idx = Math.min(3, Math.floor(pct / 30));
  preStatus.textContent = bootMsgs[idx];
  if (pct >= 100) {
    clearInterval(bootTimer);
    finishPreloader();
  }
}, 90);

// ------------------------------------------------------------------
// 2. Interactive Feature Slideshow + Tap Cards
// ------------------------------------------------------------------
const slides = document.querySelectorAll(".slide");
const tabs = document.querySelectorAll(".tcard");
let current = 0, slideTimer = null;

function restartProgressBar(tabEl) {
  const bar = tabEl.querySelector(".tc-progress");
  if (!bar) return;
  bar.style.animation = "none";
  void bar.offsetWidth;
  bar.style.animation = "";
}

function goSlide(idx) {
  current = idx;
  slides.forEach((s, i) => s.classList.toggle("active", i === idx));
  tabs.forEach((t, i) => {
    t.classList.toggle("active", i === idx);
    if (i === idx) restartProgressBar(t);
  });
  if (slideTimer) clearInterval(slideTimer);
  slideTimer = setInterval(() => goSlide((current + 1) % slides.length), 3800);
}

function startSlideshow() {
  goSlide(0);
}

// ------------------------------------------------------------------
// 3. Canvas FX: perspective grid + rising embers + subtle arcs
// ------------------------------------------------------------------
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

const sparks = Array.from({ length: 48 }, () => ({
  x: Math.random() * 1400,
  y: Math.random() * 650,
  r: 1 + Math.random() * 2.1,
  vy: 0.3 + Math.random() * 0.85,
  vx: (Math.random() - 0.5) * 0.35,
  a: 0.2 + Math.random() * 0.6,
}));

function drawGrid(t) {
  const horizon = H * 0.66;
  ctx.save();
  ctx.strokeStyle = "rgba(0, 230, 118, 0.09)";
  ctx.lineWidth = 1;
  for (let i = -10; i <= 10; i++) {
    ctx.beginPath();
    ctx.moveTo(W * 0.5 + i * 28, horizon);
    ctx.lineTo(W * 0.5 + i * 160, H);
    ctx.stroke();
  }
  const offset = (t * 0.028) % 1;
  for (let j = 0; j < 10; j++) {
    const p = (j + offset) / 10;
    const y = horizon + p * p * (H - horizon);
    ctx.globalAlpha = 0.03 + p * 0.16;
    ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
  }
  ctx.restore();
}

function drawArc() {
  if (Math.random() > 0.03) return;
  const cx = W * 0.78, cy = H * 0.42;
  const ang = Math.random() * Math.PI * 2;
  let x = cx + Math.cos(ang) * 112;
  let y = cy + Math.sin(ang) * 112;
  ctx.save();
  ctx.beginPath();
  ctx.moveTo(x, y);
  for (let i = 0; i < 6; i++) {
    x += (Math.random() - 0.5) * 42;
    y += (Math.random() - 0.5) * 42;
    ctx.lineTo(x, y);
  }
  ctx.strokeStyle = Math.random() > 0.35 ? "#69F0AE" : "#00E5FF";
  ctx.lineWidth = 1.5;
  ctx.shadowColor = "#00E676";
  ctx.shadowBlur = 13;
  ctx.globalAlpha = 0.72;
  ctx.stroke();
  ctx.restore();
}

function frame(t) {
  ctx.clearRect(0, 0, W, H);
  drawGrid(t);
  drawArc();
  sparks.forEach(s => {
    s.y -= s.vy; s.x += s.vx;
    if (s.y < -10) { s.y = H + 10; s.x = Math.random() * W; }
    ctx.save();
    ctx.beginPath();
    ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
    ctx.fillStyle = "#00E676";
    ctx.globalAlpha = s.a;
    ctx.shadowColor = "#00E676";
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
    components.html(_HOME_HTML, height=height, scrolling=False)
