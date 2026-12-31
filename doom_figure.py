import base64
import json
import os
import streamlit.components.v1 as components

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def _load_uri(*rels) -> str:
    for rel in rels:
        full = os.path.join(_BASE_DIR, rel)
        if os.path.exists(full):
            ext = os.path.splitext(full)[1].lower().lstrip(".")
            mime = "jpeg" if ext in ("jpg", "jpeg") else ext
            with open(full, "rb") as f:
                return f"data:image/{mime};base64,{base64.b64encode(f.read()).decode('ascii')}"
    return ""


_FIGURE_HTML = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 100%; height: 100%; overflow: hidden;
    background: transparent;
    font-family: Consolas, 'Courier New', monospace;
  }

  .fig-stage {
    position: relative;
    width: 100%; height: __HEIGHT__px;
    border-radius: 14px;
    background: #000000;
    border: 1px solid rgba(196, 181, 253, 0.22);
    overflow: hidden;
    display: flex; align-items: center; justify-content: center;
  }
  .fig-stage.power {
    border-color: rgba(52, 211, 153, 0.30);
    box-shadow: inset 0 0 42px rgba(52, 211, 153, 0.08), 0 0 24px rgba(139, 92, 246, 0.14);
  }
  .fig-stage.distress {
    border-color: rgba(255, 42, 75, 0.72);
    box-shadow: inset 0 0 54px rgba(255, 42, 75, 0.22), 0 0 28px rgba(255, 42, 75, 0.30);
    animation: stageShake 0.18s linear infinite;
  }
  .fig-stage.decoy {
    border-color: rgba(0, 229, 255, 0.58);
    box-shadow: inset 0 0 44px rgba(0, 229, 255, 0.14), 0 0 24px rgba(0, 229, 255, 0.22);
  }
  .fig-stage.borderless {
    border: none;
    border-radius: 0;
    box-shadow: none;
  }
  @keyframes stageShake {
    0%   { transform: translate(0px, 0px); }
    25%  { transform: translate(-1.5px, 1px); }
    50%  { transform: translate(1.5px, -1px); }
    75%  { transform: translate(-1px, -1.5px); }
    100% { transform: translate(1px, 1px); }
  }

  /* Main lockup: Figure + overlapping floating DOOM flame wordmark */
  .lockup {
    position: relative; z-index: 3;
    display: flex; align-items: flex-end; justify-content: center;
    height: 100%;
    padding: 0 20px;
  }

  .actor {
    position: relative;
    height: 112%;
    aspect-ratio: 3 / 4.8;
    display: flex; align-items: center; justify-content: center;
    animation: breathePower 3.8s ease-in-out infinite;
    transition: margin 0.12s ease-out;
  }
  .fig-stage.distress .actor {
    animation: breatheDistress 0.65s ease-in-out infinite;
  }
  @keyframes breathePower {
    0%, 100% { transform: translateY(10px) scale(1.0); }
    50%      { transform: translateY(0px) scale(1.03); }
  }
  @keyframes breatheDistress {
    0%, 100% { transform: translateY(6px) scale(1.03) rotate(-1deg); }
    50%      { transform: translateY(1px) scale(1.06) rotate(1.2deg); }
  }

  .fig-img {
    width: 100%; height: 100%;
    object-fit: cover;
    object-position: center 22%;
    clip-path: inset(0 0 8% 0);
    -webkit-mask-image: radial-gradient(ellipse 56% 58% at 50% 44%, #000 54%, transparent 98%);
    mask-image: radial-gradient(ellipse 56% 58% at 50% 44%, #000 54%, transparent 98%);
    filter: contrast(1.12) saturate(1.15) brightness(0.96);
    transition: filter 0.35s ease;
    pointer-events: none;
  }
  .fig-stage.distress .fig-img {
    filter: hue-rotate(-135deg) saturate(1.75) contrast(1.28) brightness(1.06);
    animation: glitchFlash 1.4s steps(2, end) infinite;
  }
  .fig-stage.decoy .fig-img {
    filter: hue-rotate(42deg) saturate(1.25) contrast(1.12);
  }
  @keyframes glitchFlash {
    0%, 88%, 100% { opacity: 1; }
    90% { opacity: 0.72; }
    93% { opacity: 1; }
    96% { opacity: 0.80; }
  }

  .eye-glow {
    position: absolute;
    top: 29.2%; width: 10px; height: 4.5px; border-radius: 50%;
    background: #34D399;
    box-shadow: 0 0 14px 4px #34D399, 0 0 26px 8px rgba(167, 139, 250, 0.55);
    animation: eyePulse 2.2s ease-in-out infinite;
    pointer-events: none;
  }
  .eye-l { left: 42.6%; }
  .eye-r { left: 53.0%; }
  .fig-stage.distress .eye-glow {
    background: #FF2A4B;
    box-shadow: 0 0 16px 5px #FF2A4B, 0 0 30px 10px rgba(255, 42, 75, 0.7);
    animation: eyeAlarm 0.45s ease-in-out infinite;
  }
  .fig-stage.decoy .eye-glow {
    background: #00E5FF;
    box-shadow: 0 0 14px 4px #00E5FF;
  }
  @keyframes eyePulse {
    0%, 100% { opacity: 0.65; transform: scale(0.92); }
    50%      { opacity: 1;    transform: scale(1.22); }
  }
  @keyframes eyeAlarm {
    0%, 100% { opacity: 0.7; transform: scale(1.0); }
    50%      { opacity: 1;   transform: scale(1.45); }
  }

  .gauntlet-orb {
    position: absolute;
    left: 44%; top: 48%;
    width: 34px; height: 34px; border-radius: 50%;
    transform: translate(-50%, -50%);
    background: radial-gradient(circle, #FFFFFF 0%, #34D399 35%, rgba(167, 139, 250, 0.55) 68%, transparent 100%);
    filter: blur(2px);
    animation: orbPower 1.9s ease-in-out infinite;
    pointer-events: none;
  }
  .fig-stage.distress .gauntlet-orb {
    background: radial-gradient(circle, #FFFFFF 0%, #FF2A4B 38%, rgba(167, 139, 250, 0.65) 72%, transparent 100%);
    animation: orbDistress 0.35s ease-in-out infinite;
  }
  .fig-stage.decoy .gauntlet-orb {
    background: radial-gradient(circle, #FFFFFF 0%, #00E5FF 40%, transparent 100%);
  }
  @keyframes orbPower {
    0%, 100% { opacity: 0.55; transform: translate(-50%, -50%) scale(0.85); }
    50%      { opacity: 1;    transform: translate(-50%, -50%) scale(1.32); }
  }
  @keyframes orbDistress {
    0%, 100% { opacity: 0.6;  transform: translate(-50%, -50%) scale(0.95); }
    50%      { opacity: 1;    transform: translate(-50%, -50%) scale(1.55); }
  }

  /* Overlapping DOOM flame wordmark matching user mockup */
  .wordmark-overlap {
    position: relative; z-index: 5;
    height: 76%;
    width: auto;
    margin-left: -110px;
    margin-bottom: -4px;
    mix-blend-mode: lighten;
    pointer-events: none;
    animation: wordFloat 3.6s ease-in-out infinite;
  }
  .fig-stage.distress .wordmark-overlap {
    filter: hue-rotate(-135deg) saturate(1.45) brightness(1.08);
  }
  .fig-stage.decoy .wordmark-overlap {
    filter: hue-rotate(36deg) saturate(1.2);
  }
  @keyframes wordFloat {
    0%, 100% { transform: translateY(0px); }
    50%      { transform: translateY(-3px); }
  }

  canvas#fx {
    position: absolute; inset: 0; width: 100%; height: 100%;
    z-index: 4; pointer-events: none;
  }

  .hud-top {
    position: absolute; top: 10px; left: 12px; right: 12px; z-index: 6;
    display: flex; justify-content: space-between; align-items: center;
    pointer-events: none;
  }
  .state-pill {
    font-size: 9.5px; font-weight: 700; letter-spacing: 0.12em;
    padding: 3px 9px; border-radius: 999px;
    background: rgba(5, 4, 10, 0.85);
    border: 1px solid rgba(52, 211, 153, 0.55); color: #34D399;
  }
  .fig-stage.distress .state-pill {
    border-color: rgba(255, 42, 75, 0.85); color: #FF4D6A;
  }
  .fig-stage.decoy .state-pill {
    border-color: rgba(0, 229, 255, 0.72); color: #67E8F9;
  }
  .sfx-btn {
    pointer-events: auto;
    cursor: pointer;
    font-family: Consolas, monospace; font-size: 10px; font-weight: 700;
    letter-spacing: 0.08em;
    padding: 5px 11px; border-radius: 999px;
    background: rgba(10, 7, 18, 0.90);
    color: #DDD6FE;
    border: 1px solid rgba(196, 181, 253, 0.45);
    transition: all 0.2s ease;
  }
  .sfx-btn:hover {
    border-color: #34D399;
    box-shadow: 0 0 12px rgba(52, 211, 153, 0.4);
  }
  .sfx-btn.on {
    background: linear-gradient(90deg, #34D399, #8B5CF6);
    color: #05030A; border-color: #E9D5FF;
  }
  .fig-stage.distress .sfx-btn.on {
    background: linear-gradient(90deg, #FF2A4B, #A78BFA);
    color: #FFFFFF;
  }

  .hud-bottom {
    position: absolute; bottom: 8px; left: 0; right: 0; z-index: 6;
    text-align: center;
    font-size: 9.5px; letter-spacing: 0.14em; color: rgba(196, 181, 253, 0.72);
    pointer-events: none;
  }
</style>
</head>
<body>
<div id="stage" class="fig-stage __MODE__ __EXTRA_CLS__">
  <div class="hud-top">
    <span id="statePill" class="state-pill">__LABEL__</span>
    <button id="sfxBtn" class="sfx-btn" onclick="toggleAudio()">🔇 AUDIO</button>
  </div>

  <div class="lockup">
    <div id="actor" class="actor">
      <img class="fig-img" src="__IMG_URI__" alt="Animated armored figure" />
      <div class="eye-glow eye-l"></div>
      <div class="eye-glow eye-r"></div>
      <div class="gauntlet-orb"></div>
    </div>
    __WORDMARK_HTML__
  </div>

  <canvas id="fx"></canvas>
  __BOTTOM_HTML__
</div>

<script>
const CFG = __CFG__;
const stage = document.getElementById("stage");
const actor = document.getElementById("actor");
const canvas = document.getElementById("fx");
const ctx = canvas.getContext("2d");
const sfxBtn = document.getElementById("sfxBtn");

let W = 600, H = CFG.height;
function resize() {
  const r = stage.getBoundingClientRect();
  W = r.width || 600; H = r.height || CFG.height;
  const dpr = window.devicePixelRatio || 1;
  canvas.width = W * dpr; canvas.height = H * dpr;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}
resize();
window.addEventListener("resize", resize);

stage.addEventListener("mousemove", e => {
  const r = stage.getBoundingClientRect();
  const nx = (e.clientX - r.left) / r.width - 0.5;
  const ny = (e.clientY - r.top) / r.height - 0.5;
  actor.style.marginLeft = (nx * 14) + "px";
  actor.style.marginTop = (ny * 8) + "px";
});
stage.addEventListener("mouseleave", () => {
  actor.style.marginLeft = "0px";
  actor.style.marginTop = "0px";
});

const isDistress = CFG.mode === "distress";
const isDecoy = CFG.mode === "decoy";
const mainCol = isDistress ? "#FF2A4B" : isDecoy ? "#00E5FF" : "#34D399";
const altCol  = isDistress ? "#FF6B81" : "#A78BFA";

const sparks = Array.from({ length: isDistress ? 46 : 30 }, (_, i) => ({
  x: Math.random() * 800,
  y: Math.random() * CFG.height,
  r: 1 + Math.random() * (isDistress ? 2.5 : 1.9),
  vy: (isDistress ? 1.1 : 0.45) + Math.random() * 0.9,
  vx: (Math.random() - 0.5) * (isDistress ? 1.1 : 0.35),
  col: i % 2 === 0 ? mainCol : altCol,
  a: 0.25 + Math.random() * 0.65,
}));

function drawLightning() {
  const chance = isDistress ? 0.24 : 0.08;
  if (Math.random() > chance) return;
  let x = W * (0.28 + Math.random() * 0.24);
  let y = H * (0.38 + Math.random() * 0.22);
  ctx.save();
  ctx.beginPath();
  ctx.moveTo(x, y);
  const segs = isDistress ? 7 : 5;
  for (let i = 0; i < segs; i++) {
    x += (Math.random() - 0.5) * (isDistress ? 54 : 38);
    y += (Math.random() - 0.5) * (isDistress ? 46 : 34);
    ctx.lineTo(x, y);
  }
  ctx.strokeStyle = Math.random() > 0.35 ? mainCol : altCol;
  ctx.lineWidth = isDistress ? 2.0 : 1.4;
  ctx.globalAlpha = 0.85;
  ctx.stroke();
  ctx.restore();
}

function frame() {
  if (document.hidden) { requestAnimationFrame(frame); return; }
  ctx.clearRect(0, 0, W, H);
  drawLightning();
  sparks.forEach(s => {
    s.y -= s.vy; s.x += s.vx;
    if (s.y < -10) { s.y = H + 10; s.x = Math.random() * W; }
    if (s.x < -10) s.x = W + 10;
    if (s.x > W + 10) s.x = -10;
    ctx.globalAlpha = s.a * 0.30;
    ctx.fillStyle = s.col;
    ctx.beginPath(); ctx.arc(s.x, s.y, s.r * 2.2, 0, Math.PI * 2); ctx.fill();
    ctx.globalAlpha = s.a;
    ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2); ctx.fill();
  });
  ctx.globalAlpha = 1;
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);

// Dark Cinematic Doom Synth (Hans Zimmer-style sub-bass, dark brass swell & war-drum heartbeat)
let audioCtx = null, masterGain = null, playing = false, pulseTimer = null, swellTimer = null;

function stopAudio() {
  playing = false;
  if (pulseTimer) { clearInterval(pulseTimer); pulseTimer = null; }
  if (swellTimer) { clearInterval(swellTimer); swellTimer = null; }
  if (audioCtx) { try { audioCtx.close(); } catch (e) {} audioCtx = null; }
  sfxBtn.classList.remove("on");
  sfxBtn.textContent = "🔇 AUDIO";
}

function makeBrassChord(ac, dest, freqs, cutoff, vol, dur) {
  const t = ac.currentTime;
  const lp = ac.createBiquadFilter();
  lp.type = "lowpass";
  lp.Q.value = 2.8;
  lp.frequency.setValueAtTime(75, t);
  lp.frequency.exponentialRampToValueAtTime(cutoff, t + dur * 0.42);
  lp.frequency.exponentialRampToValueAtTime(68, t + dur);

  const g = ac.createGain();
  g.gain.setValueAtTime(0.0001, t);
  g.gain.linearRampToValueAtTime(vol, t + dur * 0.28);
  g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  lp.connect(g); g.connect(dest);

  freqs.forEach(f => {
    [-0.5, 0, 0.5].forEach(det => {
      const o = ac.createOscillator();
      o.type = "sawtooth";
      o.frequency.value = f + det;
      o.connect(lp);
      o.start(t); o.stop(t + dur + 0.05);
    });
  });
}

function drumHit(ac, dest, startF, endF, vol, dur, delay) {
  const t = ac.currentTime + (delay || 0);
  const o = ac.createOscillator();
  const g = ac.createGain();
  o.type = "sine";
  o.frequency.setValueAtTime(startF, t);
  o.frequency.exponentialRampToValueAtTime(endF, t + dur);
  g.gain.setValueAtTime(vol, t);
  g.gain.exponentialRampToValueAtTime(0.0001, t + dur + 0.06);
  o.connect(g); g.connect(dest);
  o.start(t); o.stop(t + dur + 0.08);
}

function startAudio() {
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) return;
  audioCtx = new AC();
  masterGain = audioCtx.createGain();
  masterGain.gain.value = 0.24;
  masterGain.connect(audioCtx.destination);

  // Continuous ominous dark sub-bass + detuned drone bed
  const bedFilter = audioCtx.createBiquadFilter();
  bedFilter.type = "lowpass";
  bedFilter.frequency.value = isDistress ? 155 : 118;
  bedFilter.Q.value = 1.6;
  const bedGain = audioCtx.createGain();
  bedGain.gain.value = 0.34;
  bedFilter.connect(bedGain); bedGain.connect(masterGain);

  // Distress uses dissonant tritone (D2 + Ab2) for dread; Power uses massive dark fifth (D1 + D2 + A2)
  const bedFreqs = isDistress
    ? [36.7, 73.4, 73.9, 103.8]
    : [36.7, 73.4, 73.9, 110.0];
  bedFreqs.forEach((f, i) => {
    const o = audioCtx.createOscillator();
    o.type = i === 0 ? "triangle" : "sawtooth";
    o.frequency.value = f;
    o.connect(bedFilter);
    o.start();
  });

  // Slow breathing filter modulation
  const lfo = audioCtx.createOscillator();
  const lfoAmt = audioCtx.createGain();
  lfo.frequency.value = isDistress ? 0.45 : 0.16;
  lfoAmt.gain.value = isDistress ? 80 : 48;
  lfo.connect(lfoAmt); lfoAmt.connect(bedFilter.frequency);
  lfo.start();

  // Opening dark brass "BWAAAM" immediately on start
  makeBrassChord(audioCtx, masterGain, isDistress ? [73.4, 103.8, 146.8] : [55, 73.4, 110], isDistress ? 360 : 280, isDistress ? 0.20 : 0.17, 2.8);

  if (isDistress) {
    // Urgent double war-drum heartbeat (dum-dum)
    pulseTimer = setInterval(() => {
      if (!audioCtx) return;
      drumHit(audioCtx, masterGain, 98, 34, 0.48, 0.22, 0);
      drumHit(audioCtx, masterGain, 84, 30, 0.34, 0.20, 0.22);
    }, 950);
    swellTimer = setInterval(() => {
      if (!audioCtx) return;
      makeBrassChord(audioCtx, masterGain, [73.4, 103.8, 146.8], 380, 0.18, 2.4);
    }, 3400);
  } else {
    // Deep slow imposing taiko pulse + dark Doom brass swell
    pulseTimer = setInterval(() => {
      if (!audioCtx) return;
      drumHit(audioCtx, masterGain, 92, 32, 0.44, 0.34, 0);
    }, 1800);
    swellTimer = setInterval(() => {
      if (!audioCtx) return;
      makeBrassChord(audioCtx, masterGain, [55, 73.4, 110], 270, 0.15, 3.4);
    }, 4800);
  }

  playing = true;
  sfxBtn.classList.add("on");
  sfxBtn.textContent = isDistress ? "🔊 ALARM ON" : "🔊 DOOM ON";
}

function toggleAudio() {
  if (playing) stopAudio(); else startAudio();
}

// Heavy dark tactical button click inside figure widget
document.addEventListener("pointerdown", e => {
  if (!e.target.closest("button")) return;
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) return;
  const ac = new AC();
  const t = ac.currentTime;
  const o = ac.createOscillator(), g = ac.createGain();
  o.type = "triangle";
  o.frequency.setValueAtTime(160, t);
  o.frequency.exponentialRampToValueAtTime(48, t + 0.08);
  g.gain.setValueAtTime(0.18, t);
  g.gain.exponentialRampToValueAtTime(0.0001, t + 0.09);
  o.connect(g); g.connect(ac.destination);
  o.start(t); o.stop(t + 0.10);
  setTimeout(() => ac.close().catch(() => {}), 220);
}, true);
</script>
</body>
</html>
"""


def render_doom_figure(mode: str = "power", height: int = 230, show_wordmark: bool = False, show_caption: bool = False, borderless: bool = False):
    fig_uri = _load_uri("assets/doom_figure.jpg", "assets/doom_figure.jpeg", "assets/doom_figure.png", "assets/doom_figure.webp")
    logo_uri = _load_uri("assets/doom_logo.jpg", "assets/doom_logo.png", "assets/doom_logo.webp")

    if mode == "distress":
        label = "DISTRESS // OVERLOAD"
        caption = "BREACH ACTIVE — SYSTEMS STRAINED"
    elif mode == "decoy":
        label = "DECOY ENGAGED"
        caption = "ATTACKER DIVERTED TO TRAP"
    else:
        label = "POWER // ARMED"
        caption = "CLICK AUDIO FOR SYNTH HUM"

    wm_html = f'<img class="wordmark-overlap" src="{logo_uri}" alt="DOOM" />' if (show_wordmark and logo_uri) else ""
    bottom_html = f'<div class="hud-bottom">{caption}</div>' if show_caption else ""

    cfg = json.dumps({"mode": mode, "height": height})
    html = (
        _FIGURE_HTML
        .replace("__HEIGHT__", str(height))
        .replace("__MODE__", mode)
        .replace("__EXTRA_CLS__", "borderless" if borderless else "")
        .replace("__LABEL__", label)
        .replace("__IMG_URI__", fig_uri)
        .replace("__WORDMARK_HTML__", wm_html)
        .replace("__BOTTOM_HTML__", bottom_html)
        .replace("__CFG__", cfg)
    )
    components.html(html, height=height + 6, scrolling=False)
