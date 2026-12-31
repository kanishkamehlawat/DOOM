import base64
import csv
import io
import math
import os
import random
from datetime import datetime
import networkx as nx
import streamlit as st
from radar_canvas import render_doomsday_radar
from home_screen import render_home_screen
from doom_figure import render_doom_figure

# ------------------------------------------------------------------
# Auto-detect custom logo (PNG / JPG / WEBP)
# ------------------------------------------------------------------
@st.cache_data
def load_asset_uri(*rels):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    for rel in rels:
        full = os.path.join(base_dir, rel)
        if os.path.exists(full):
            ext = os.path.splitext(full)[1].lower().lstrip(".")
            mime = "jpeg" if ext in ("jpg", "jpeg") else ext
            with open(full, "rb") as f:
                return f"data:image/{mime};base64,{base64.b64encode(f.read()).decode('ascii')}"
    return ""

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SIDEBAR_ICON_PATH = os.path.join(_BASE_DIR, "assets", "sidebar_emblem.jpg")
DOOM_HEADER_URI = load_asset_uri("assets/doom_logo.jpg", "assets/doom_logo.png", "assets/doom_logo.webp")
SIDEBAR_EMBLEM_URI = load_asset_uri("assets/sidebar_emblem.jpg", "assets/sidebar_emblem.png", "assets/sidebar_emblem.webp")

st.set_page_config(
    page_title="DOOM",
    page_icon=SIDEBAR_ICON_PATH if os.path.exists(SIDEBAR_ICON_PATH) else "⏱",
    layout="wide",
)

# Always-on sci-fi button beep SFX (Web Audio API, fires instantly on pointerdown)
import streamlit.components.v1 as _st_components
_st_components.html(
    """
    <script>
    try {
      const doc = window.parent.document;
      // Clean up any previously injected custom cursor element
      const oldC = doc.getElementById("doom-invert-cursor");
      if (oldC) oldC.remove();
      const oldS = doc.getElementById("doom-invert-cursor-style");
      if (oldS) oldS.remove();

      if (!doc.defaultView.__doomSfxInstalled) {
        doc.defaultView.__doomSfxInstalled = true;
        let _ac = null;
        function getAC() {
          const AC = doc.defaultView.AudioContext || doc.defaultView.webkitAudioContext;
          if (!AC) return null;
          if (!_ac || _ac.state === "closed") _ac = new AC();
          if (_ac.state === "suspended") _ac.resume().catch(() => {});
          return _ac;
        }
        function tone(freq, endFreq, dur, type, vol, delay, cutoff) {
          const ac = getAC();
          if (!ac) return;
          const t0 = ac.currentTime + (delay || 0);
          const o = ac.createOscillator();
          const lp = ac.createBiquadFilter();
          const g = ac.createGain();
          lp.type = "lowpass";
          lp.frequency.value = cutoff || 420;
          o.type = type || "triangle";
          o.frequency.setValueAtTime(freq, t0);
          if (endFreq) o.frequency.exponentialRampToValueAtTime(endFreq, t0 + dur);
          g.gain.setValueAtTime(0.0001, t0);
          g.gain.linearRampToValueAtTime(vol || 0.16, t0 + 0.008);
          g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
          o.connect(lp); lp.connect(g); g.connect(ac.destination);
          o.start(t0); o.stop(t0 + dur + 0.04);
        }
        function playBtnSfx(label) {
          const txt = (label || "").toUpperCase();
          if (txt.includes("LAUNCH")) {
            // Massive dark cinematic impact drop ("THOOM")
            tone(145, 36, 0.36, "sawtooth", 0.22, 0, 260);
            tone(88, 32, 0.42, "sine", 0.26, 0.01, 200);
          } else if (txt.includes("APPLY")) {
            // Heavy armored bolt-lock confirm
            tone(190, 95, 0.08, "triangle", 0.17, 0, 380);
            tone(110, 55, 0.22, "sawtooth", 0.13, 0.05, 240);
          } else if (txt.includes("RESET")) {
            // Deep power-down exhale
            tone(185, 52, 0.22, "triangle", 0.16, 0, 300);
          } else if (txt.includes("HOME")) {
            tone(160, 72, 0.11, "sine", 0.14, 0, 320);
          } else if (txt.includes("EXPORT")) {
            tone(220, 146, 0.12, "triangle", 0.14, 0, 420);
            tone(146, 110, 0.18, "sine", 0.13, 0.09, 320);
          } else {
            // Subtle dark mechanical HUD tick
            tone(180, 78, 0.055, "triangle", 0.11, 0, 360);
          }
        }
        doc.addEventListener("pointerdown", e => {
          const btn = e.target && e.target.closest ? e.target.closest("button, [role='button'], [data-baseweb='select']") : null;
          if (!btn) return;
          playBtnSfx(btn.innerText || btn.textContent || "");
        }, true);
      }
    } catch (e) {}
    </script>
    """,
    height=0,
)
if "view" not in st.session_state:
    st.session_state.view = "home"
if "operator" not in st.session_state:
    st.session_state.operator = "GUEST ANALYST"
if "log" not in st.session_state:
    st.session_state.log = []
if "theme" not in st.session_state:
    st.session_state.theme = "dark"

THEME = st.session_state.theme
IS_LIGHT = THEME == "light"

def toggle_theme():
    st.session_state.theme = "light" if st.session_state.theme == "dark" else "dark"

if st.session_state.view == "home":
    home_bg = "#C8D3CC" if IS_LIGHT else "#000000"
    inp_bg = "#E8EEEA" if IS_LIGHT else "#07050E"
    inp_fg = "#0C1712" if IS_LIGHT else "#F5F3FF"
    inp_bd = "#7E9488" if IS_LIGHT else "rgba(196, 181, 253, 0.48)"
    st.markdown(
        f"""
        <style>
        .stApp {{ background: {home_bg} !important; }}
        header[data-testid="stHeader"] {{ background: transparent !important; }}
        section[data-testid="stSidebar"] {{ display: none; }}
        .block-container {{ padding-top: 0.6rem !important; padding-bottom: 1rem !important; max-width: 1380px !important; }}
        div[data-testid="stTextInput"] input {{
            background: {inp_bg} !important;
            color: {inp_fg} !important;
            border: 1px solid {inp_bd} !important;
            border-radius: 10px !important;
            font-family: Consolas, 'Courier New', monospace !important;
            font-size: 0.92rem !important;
            padding: 0.72rem 1rem !important;
            letter-spacing: 0.06em !important;
        }}
        div[data-testid="stTextInput"] input:focus {{
            border-color: #059669 !important;
            box-shadow: 0 0 14px rgba(5, 150, 105, 0.28) !important;
        }}
        div.stButton > button {{
            font-family: Consolas, 'Courier New', monospace !important;
            font-size: 0.86rem !important; font-weight: 700 !important;
            border-radius: 10px !important;
            padding: 0.72rem 1rem !important;
            background: {'#E8EEEA' if IS_LIGHT else '#0B0814'} !important;
            color: {'#0C1712' if IS_LIGHT else '#F5F3FF'} !important;
            border: 1px solid {'#7E9488' if IS_LIGHT else 'rgba(196,181,253,0.42)'} !important;
        }}
        div.stButton > button[kind="primary"] {{
            font-family: Consolas, 'Courier New', monospace !important;
            font-size: 0.96rem !important;
            font-weight: 800 !important;
            letter-spacing: 0.14em !important;
            padding: 0.72rem 1.8rem !important;
            background: {'linear-gradient(90deg, #047857, #4C1D95)' if IS_LIGHT else 'linear-gradient(90deg, #34D399, #8B5CF6, #C4B5FD)'} !important;
            color: {'#FFFFFF' if IS_LIGHT else '#05030A'} !important;
            border: 1px solid {'#0C1712' if IS_LIGHT else '#E9D5FF'} !important;
            border-radius: 10px !important;
            box-shadow: 0 0 22px rgba(109, 40, 217, 0.35) !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
    render_home_screen(height=635, theme=THEME)
    _, name_col, btn_col, theme_col, _ = st.columns([0.55, 1.5, 1.25, 0.75, 0.55])
    with name_col:
        entered_name = st.text_input(
            "Operator Name",
            value="" if st.session_state.operator == "GUEST ANALYST" else st.session_state.operator,
            placeholder="Enter operator name (optional)",
            label_visibility="collapsed",
        )
    with btn_col:
        if st.button("LAUNCH AN ATTACK", type="primary", use_container_width=True):
            op = entered_name.strip().upper() or "GUEST ANALYST"
            st.session_state.operator = op
            ts = datetime.now().strftime("%H:%M:%S")
            st.session_state.log.insert(0, f"[{ts}] ACCESS // Operator {op} entered Command Center.")
            st.session_state.view = "dashboard"
            st.rerun()
    with theme_col:
        st.button(
            "🌙 OBSIDIAN" if IS_LIGHT else "⚙ STEEL",
            on_click=toggle_theme,
            use_container_width=True,
        )
    st.stop()

# ------------------------------------------------------------------
# Offline-Safe Doomsday CSS + Animations
# ------------------------------------------------------------------
st.markdown(
    """
    <style>
    /* Unified Ace-Card Theme: Pure Black + Lavender-Violet + Emerald (Red ONLY for danger) */
    .stApp {
        background: #000000 !important;
    }
    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    section[data-testid="stSidebar"] {
        background: #000000 !important;
        border-right: 1px solid rgba(196, 181, 253, 0.25);
        box-shadow: 4px 0 28px rgba(0, 0, 0, 0.85);
    }
    section[data-testid="stSidebar"] .block-container,
    section[data-testid="stSidebar"] > div:first-child {
        padding-top: 1.2rem !important;
    }
    .sb-emblem-wrap {
        display: flex; flex-direction: column; align-items: center;
        margin-bottom: 10px;
    }
    .sb-emblem-img {
        width: 152px; height: 152px; object-fit: contain;
        mix-blend-mode: lighten;
        display: block;
    }
    .sb-heading {
        font-family: 'Bahnschrift', 'Segoe UI', sans-serif;
        font-size: 1.05rem; font-weight: 800; letter-spacing: 0.18em;
        color: #F5F3FF; text-align: center;
        margin: -6px 0 8px 0;
    }
    .sb-operator {
        width: 100%;
        display: flex; align-items: center; justify-content: center; gap: 7px;
        font-family: Consolas, monospace; font-size: 0.72rem; letter-spacing: 0.10em;
        color: #DDD6FE;
        background: #090612;
        border: 1px solid rgba(196, 181, 253, 0.34);
        border-radius: 8px; padding: 6px 10px;
    }
    .sb-dot {
        width: 7px; height: 7px; border-radius: 50%; background: #34D399;
        box-shadow: 0 0 8px #34D399; display: inline-block;
    }
    .sb-mode {
        font-family: Consolas, monospace; font-size: 0.72rem; letter-spacing: 0.10em;
        color: #34D399; text-align: center;
        background: rgba(52, 211, 153, 0.08);
        border: 1px solid rgba(52, 211, 153, 0.32);
        border-radius: 6px; padding: 5px 8px; margin-top: 2px;
    }
    section[data-testid="stSidebar"] label p {
        font-family: Consolas, 'Courier New', monospace !important;
        font-size: 0.72rem !important; font-weight: 700 !important;
        letter-spacing: 0.10em !important;
        color: #C4B5FD !important;
    }
    section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
        background: #090612 !important;
        border: 1px solid rgba(196, 181, 253, 0.36) !important;
        border-radius: 8px !important;
        color: #F5F3FF !important;
    }
    h1, h2, h3 {
        font-family: 'Bahnschrift', 'Segoe UI', sans-serif !important;
        letter-spacing: 0.05em !important;
        color: #F5F3FF !important;
    }

    /* Floating no-box DOOM flame wordmark + SIMULATED TRAFFIC stacked below */
    .flame-header {
        display: flex; flex-direction: column; align-items: flex-start;
        gap: 0px; margin-top: -22px; margin-bottom: 12px;
    }
    .doom-logo-img {
        height: 196px; width: auto;
        display: block;
        mix-blend-mode: lighten;
        margin-left: -52px;
        margin-bottom: -28px;
        pointer-events: none;
    }
    .sim-pill {
        display: inline-block; margin-left: 2px;
        font-family: Consolas, monospace; font-size: 0.68rem;
        letter-spacing: 0.14em; color: #34D399;
        background: rgba(52, 211, 153, 0.08);
        border: 1px solid rgba(52, 211, 153, 0.35);
        padding: 3px 10px; border-radius: 999px;
    }

    /* 3-step guide strip */
    .steps-bar { display: flex; gap: 10px; margin: 4px 0 14px 0; }
    .step-pill {
        flex: 1; text-align: center; padding: 8px 10px; border-radius: 8px;
        font-family: Consolas, monospace; font-size: 0.75rem; letter-spacing: 0.06em;
        background: #08060F; color: #7C739C;
        border: 1px solid rgba(196, 181, 253, 0.18);
    }
    .step-on {
        color: #F5F3FF; font-weight: 700;
        border-color: #C4B5FD;
        background: linear-gradient(90deg, rgba(52,211,153,0.12), rgba(167,139,250,0.18));
        box-shadow: 0 0 16px rgba(167, 139, 250, 0.25);
    }
    .step-done {
        color: #34D399; border-color: rgba(52, 211, 153, 0.45);
        background: rgba(52, 211, 153, 0.08);
    }

    @keyframes doomPulse {
        0%, 100% { box-shadow: 0 0 12px rgba(255, 42, 75, 0.35); transform: scale(1); }
        50%      { box-shadow: 0 0 28px rgba(255, 42, 75, 0.85); transform: scale(1.02); }
    }
    .defcon-pill {
        font-family: Consolas, 'Courier New', monospace;
        font-size: 0.78rem; font-weight: 700;
        padding: 8px 14px; border-radius: 10px;
        text-align: center; letter-spacing: 0.1em;
        border: 1px solid; text-transform: uppercase;
        margin-top: 6px;
    }
    .defcon-safe  { background: rgba(52,211,153,0.10); color: #34D399; border-color: rgba(52,211,153,0.5); box-shadow: 0 0 14px rgba(52,211,153,0.16); }
    .defcon-alert { background: rgba(255,42,75,0.16); color: #FF4D6A; border-color: rgba(255,42,75,0.82); animation: doomPulse 1.3s ease-in-out infinite; }
    .defcon-decoy { background: rgba(0,229,255,0.12); color: #00E5FF; border-color: rgba(0,229,255,0.6); box-shadow: 0 0 18px rgba(0,229,255,0.25); }
    .defcon-warn  { background: rgba(245,158,11,0.14); color: #FBBF24; border-color: rgba(245,158,11,0.6); }

    div[data-testid="stMetric"] {
        background: #07050D;
        border: 1px solid rgba(196, 181, 253, 0.28);
        border-top: 2px solid #C4B5FD;
        border-radius: 12px;
        padding: 12px 16px;
        box-shadow: 0 6px 22px rgba(0, 0, 0, 0.65);
    }
    div[data-testid="stMetric"] label {
        font-family: Consolas, 'Courier New', monospace !important;
        font-size: 0.72rem !important;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #A69AC9 !important;
    }

    /* Compact Kill-Chain bar */
    .killchain { display: flex; gap: 8px; margin: 12px 0 8px 0; }
    .kc-step {
        flex: 1; text-align: center; padding: 6px 6px; border-radius: 6px;
        font-family: Consolas, 'Courier New', monospace; font-size: 0.70rem;
        border: 1px solid rgba(196, 181, 253, 0.20);
        color: #6B6287; background: #07050D; letter-spacing: 0.06em;
    }
    .kc-active {
        border-color: #FF2A4B; color: #FF4D6A; font-weight: 700;
        background: rgba(255, 42, 75, 0.14);
        box-shadow: 0 0 12px rgba(255, 42, 75, 0.28);
    }
    .kc-safe {
        border-color: #34D399; color: #34D399; font-weight: 700;
        background: rgba(52, 211, 153, 0.10);
    }

    /* 4 Response Cards matching Ace card theme */
    .timeline-card {
        background: linear-gradient(160deg, #0B0814, #040308);
        border: 1px solid rgba(196, 181, 253, 0.30);
        border-top: 2px solid #A78BFA;
        border-radius: 12px; padding: 14px; margin-bottom: 8px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.65);
    }
    .timeline-rec {
        border: 1.5px solid #34D399;
        border-top: 2.5px solid #34D399;
        background: linear-gradient(180deg, rgba(52, 211, 153, 0.12), #05040A);
        box-shadow: 0 0 22px rgba(52, 211, 153, 0.24);
    }
    .tc-title { font-family: 'Bahnschrift', 'Segoe UI', sans-serif; font-size: 1rem; font-weight: 800; color: #F5F3FF; margin-bottom: 4px; }
    .tc-badge { display: inline-block; font-family: Consolas, monospace; font-size: 0.65rem; font-weight: 700; color: #041009; background: #34D399; padding: 2px 7px; border-radius: 4px; margin-bottom: 8px; }
    .tc-badge-muted { display: inline-block; font-family: Consolas, monospace; font-size: 0.65rem; color: #9F94C4; border: 1px solid rgba(196, 181, 253, 0.32); padding: 1px 6px; border-radius: 4px; margin-bottom: 8px; }
    .tc-score { font-family: Consolas, monospace; font-size: 1.55rem; font-weight: 800; line-height: 1.1; }
    .tc-meta { font-family: Consolas, monospace; font-size: 0.72rem; color: #C2B8DF; margin-top: 5px; line-height: 1.45; }
    .risk-bar-bg { height: 6px; border-radius: 99px; background: rgba(255,255,255,0.08); margin: 3px 0 6px 0; overflow: hidden; }
    .risk-bar-fill { height: 100%; border-radius: 99px; }
    .tc-note { font-size: 0.76rem; color: #9F94C4; margin-top: 6px; min-height: 34px; }

    div.stButton > button {
        font-family: Consolas, 'Courier New', monospace !important;
        font-size: 0.78rem !important; letter-spacing: 0.06em !important;
        border-radius: 8px !important;
        border: 1px solid rgba(196, 181, 253, 0.38) !important;
        background: #0B0814 !important; color: #F5F3FF !important;
    }
    div.stButton > button:hover {
        border-color: #C4B5FD !important;
        box-shadow: 0 0 14px rgba(167, 139, 250, 0.35) !important;
    }
    div.stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #34D399, #8B5CF6, #C4B5FD) !important;
        color: #05030A !important; font-weight: 800 !important;
        border: none !important;
        box-shadow: 0 0 18px rgba(167, 139, 250, 0.38) !important;
    }
    hr { border-color: rgba(196, 181, 253, 0.16) !important; margin: 0.8rem 0 !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

if IS_LIGHT:
    st.markdown(
        """
        <style>
        /* Brushed Sage-Titanium Steel Mode — zero stark white! */
        .stApp { background: linear-gradient(160deg, #D3DCD6 0%, #BFCCC4 100%) !important; color: #0C1712 !important; }
        section[data-testid="stSidebar"] {
            background: #B8C6BE !important;
            border-right: 1px solid #8FA297 !important;
            box-shadow: 4px 0 22px rgba(12, 23, 18, 0.14) !important;
        }
        h1, h2, h3, h4, p, span, div[data-testid="stMarkdownContainer"] {
            color: #0C1712;
        }
        .sb-emblem-wrap {
            background: #05030A !important;
            border-radius: 14px !important;
            padding: 12px 10px 14px 10px !important;
            border: 1.5px solid #4C1D95 !important;
            box-shadow: 0 8px 22px rgba(12, 23, 18, 0.28) !important;
        }
        .sb-heading { color: #F5F3FF !important; }
        .sb-operator { background: #0E0A1B !important; color: #EDE9FE !important; border-color: #7C3AED !important; }
        .sb-mode { background: #0C1712 !important; color: #34D399 !important; border-color: #047857 !important; }
        section[data-testid="stSidebar"] label p { color: #16261E !important; }
        section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
            background: #E8EEEA !important; border: 1px solid #7E9488 !important; color: #0C1712 !important;
        }
        .sim-pill { background: #0C1712 !important; color: #34D399 !important; border-color: #047857 !important; }
        .step-pill { background: #E3EAE6 !important; color: #3A4D43 !important; border-color: #9FB0A7 !important; }
        .step-on {
            color: #FFFFFF !important;
            background: linear-gradient(90deg, #047857, #4C1D95) !important;
            border-color: #0C1712 !important;
            box-shadow: 0 4px 14px rgba(12, 23, 18, 0.22) !important;
        }
        .step-done { background: #CBE0D5 !important; color: #064E3B !important; border-color: #047857 !important; }
        .defcon-safe { background: #CBE0D5 !important; color: #064E3B !important; border-color: #047857 !important; box-shadow: none !important; }
        .defcon-alert { background: #F5D5DC !important; color: #991B1B !important; border-color: #B91C1C !important; }
        .defcon-decoy { background: #CBE4EA !important; color: #155E75 !important; border-color: #0E7490 !important; }
        .defcon-warn { background: #EFE4C8 !important; color: #92400E !important; border-color: #B45309 !important; }
        div[data-testid="stMetric"] {
            background: #E8EEEA !important;
            border: 1px solid #9FB0A7 !important;
            border-top: 3px solid #4C1D95 !important;
            box-shadow: 0 6px 18px rgba(12, 23, 18, 0.10) !important;
        }
        div[data-testid="stMetric"] label { color: #37206B !important; }
        div[data-testid="stMetricValue"] { color: #0C1712 !important; }
        .timeline-card {
            background: #E8EEEA !important;
            border: 1px solid #9FB0A7 !important;
            border-top: 3px solid #4C1D95 !important;
            box-shadow: 0 8px 20px rgba(12, 23, 18, 0.11) !important;
        }
        .timeline-rec {
            background: #CFE2D8 !important;
            border: 1.8px solid #047857 !important;
            border-top: 3px solid #047857 !important;
            box-shadow: 0 8px 24px rgba(4, 120, 87, 0.20) !important;
        }
        .tc-title { color: #0C1712 !important; }
        .tc-badge { background: #047857 !important; color: #FFFFFF !important; }
        .tc-badge-muted { color: #37206B !important; border-color: #8CA095 !important; }
        .tc-meta { color: #1E3128 !important; }
        .tc-note { color: #35493F !important; }
        .risk-bar-bg { background: rgba(12, 23, 18, 0.14) !important; }
        .kc-step { background: #E3EAE6 !important; color: #3A4D43 !important; border-color: #9FB0A7 !important; }
        .kc-active { background: #F5D5DC !important; color: #991B1B !important; border-color: #B91C1C !important; }
        .kc-safe { background: #CBE0D5 !important; color: #064E3B !important; border-color: #047857 !important; }
        div.stButton > button {
            background: #E8EEEA !important; color: #0C1712 !important;
            border: 1px solid #7E9488 !important;
        }
        div.stButton > button[kind="primary"] {
            background: linear-gradient(90deg, #047857, #4C1D95) !important;
            color: #FFFFFF !important; border: none !important;
        }
        hr { border-color: #96A89E !important; }
        div[data-testid="stExpander"] {
            background: #E8EEEA !important;
            border: 1px solid #9FB0A7 !important;
            border-radius: 10px !important;
        }
        div[data-testid="stExpander"] summary,
        div[data-testid="stExpander"] summary p,
        div[data-testid="stExpander"] summary svg {
            color: #0C1712 !important;
            fill: #0C1712 !important;
        }
        div[data-testid="stCaptionContainer"],
        div[data-testid="stCaptionContainer"] p,
        label p {
            color: #2B3E35 !important;
        }
        div[data-testid="stTable"] table,
        div[data-testid="stTable"] th,
        div[data-testid="stTable"] td {
            color: #0C1712 !important;
            border-color: #9FB0A7 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

# ------------------------------------------------------------------
# 1. Network topology + criticality
# ------------------------------------------------------------------
POS = {
    "Admin Laptop": (-3.0, 2.0),
    "Auth Gateway": (-1.0, 2.0),
    "User Portal": (-3.0, 0.0),
    "API Router": (0.0, 0.0),
    "IoT Cam": (-1.0, -2.0),
    "Main Server": (2.0, 0.0),
    "Finance DB": (4.0, 1.0),
    "Backup Node": (4.0, -1.0),
}
CRIT = {
    "Finance DB": 10,
    "Auth Gateway": 9,
    "API Router": 8,
    "Backup Node": 8,
    "Main Server": 7,
    "Admin Laptop": 6,
    "User Portal": 5,
    "IoT Cam": 2,
}
RESIST = {
    "IoT Cam": 0.6,
    "User Portal": 0.8,
    "Admin Laptop": 1.0,
    "API Router": 1.0,
    "Main Server": 1.3,
    "Backup Node": 1.4,
    "Finance DB": 1.5,
    "Auth Gateway": 1.7,
}
TOTAL_CRIT = sum(CRIT.values())
DEVICES = list(POS)
LINKS = [
    ("API Router", "Main Server"),
    ("API Router", "Auth Gateway"),
    ("API Router", "User Portal"),
    ("API Router", "IoT Cam"),
    ("Main Server", "Finance DB"),
    ("Main Server", "Backup Node"),
    ("Auth Gateway", "Admin Laptop"),
    ("Finance DB", "Backup Node"),
]
G = nx.Graph()
for _a, _b in LINKS:
    G.add_edge(_a, _b, weight=round((RESIST[_a] + RESIST[_b]) / 2.0, 2))

# ------------------------------------------------------------------
# 2. Stochastic traffic distributions (no flat hardcoded snapshots!)
# ------------------------------------------------------------------
LABELS = ["Requests/sec", "Failed logins", "Data out (MB)"]
NORMAL = [100, 3, 10]
# (mean, std) per metric for realistic noisy telemetry generation
NORMAL_DIST = [(100, 14), (3.0, 0.9), (10.0, 1.9)]
ATTACK_DISTS = {
    "DDoS Spike":        [(920, 120), (3.2, 1.1), (12.5, 2.5)],
    "Brute Force":       [(132, 18),  (78, 14),   (10.5, 2.2)],
    "Data Exfiltration": [(112, 16),  (3.1, 1.0), (142, 22)],
    "Stealth Zero-Day":  [(258, 14),  (7.9, 0.4), (27.5, 1.2)],  # stays <3x per metric
}
ATTACKS = {k: [m for m, _ in v] for k, v in ATTACK_DISTS.items()}

def sample_normal(rng: random.Random):
    return [
        round(min(185, max(20, rng.gauss(NORMAL_DIST[0][0], NORMAL_DIST[0][1]))), 1),
        round(min(6.5, max(0.0, rng.gauss(NORMAL_DIST[1][0], NORMAL_DIST[1][1]))), 1),
        round(min(17.0, max(1.5, rng.gauss(NORMAL_DIST[2][0], NORMAL_DIST[2][1]))), 1),
    ]

def sample_attack(kind_name: str, rng: random.Random):
    dist = ATTACK_DISTS[kind_name]
    vals = [round(max(0.5, rng.gauss(m, s)), 1) for m, s in dist]
    if kind_name == "Stealth Zero-Day":
        # Keep each individual metric strictly below 3x normal to prove multi-metric ML detection
        vals = [
            round(min(285, max(220, vals[0])), 1),
            round(min(8.6, max(6.8, vals[1])), 1),
            round(min(28.9, max(24.0, vals[2])), 1),
        ]
    return vals

# ------------------------------------------------------------------
# 3. Pure-Python Isolation Forest (zero sklearn DLL issues)
# ------------------------------------------------------------------
def _c_factor(n: int) -> float:
    if n <= 1:
        return 0.0
    if n == 2:
        return 1.0
    return 2.0 * (math.log(n - 1) + 0.5772156649) - (2.0 * (n - 1) / n)

def _build_tree(points, depth: int, max_depth: int, rng: random.Random):
    if depth >= max_depth or len(points) <= 1:
        return ("leaf", len(points))
    feat = rng.randrange(len(points[0]))
    vals = [p[feat] for p in points]
    lo, hi = min(vals), max(vals)
    if lo == hi:
        return ("leaf", len(points))
    split = rng.uniform(lo, hi)
    left = [p for p in points if p[feat] < split]
    right = [p for p in points if p[feat] >= split]
    if not left or not right:
        return ("leaf", len(points))
    return ("node", feat, split, _build_tree(left, depth + 1, max_depth, rng), _build_tree(right, depth + 1, max_depth, rng))

def _path_len(x, node, depth: int = 0) -> float:
    if node[0] == "leaf":
        return depth + _c_factor(node[1])
    _, feat, split, left, right = node
    return _path_len(x, left if x[feat] < split else right, depth + 1)

@st.cache_resource
def train_iforest(n_trees: int = 100, sample_size: int = 64):
    rng = random.Random(42)
    baseline = [
        [
            min(200, max(10, rng.gauss(NORMAL[0], 15))),
            min(7, max(0, rng.gauss(NORMAL[1], 1.0))),
            min(18, max(1, rng.gauss(NORMAL[2], 2.0))),
        ]
        for _ in range(300)
    ]
    max_depth = math.ceil(math.log2(sample_size))
    trees = [_build_tree(rng.sample(baseline, sample_size), 0, max_depth, rng) for _ in range(n_trees)]
    return trees, _c_factor(sample_size)

FOREST, C_NORM = train_iforest()

def anomaly_score(x) -> float:
    return 2.0 ** (-(sum(_path_len(x, t) for t in FOREST) / len(FOREST)) / C_NORM)

def classify_attack(values):
    ratios = [v / n for v, n in zip(values, NORMAL)]
    max_r = max(ratios)
    score = anomaly_score(values)
    rule_hit = max_r > 3.0
    if rule_hit:
        idx = ratios.index(max_r)
        name = ["DDoS Spike", "Brute Force", "Data Exfiltration"][idx]
        reason = f"{LABELS[idx]} is {values[idx]} ({max_r:.1f}× normal)"
        engine = "Rule + Isolation Forest"
    elif score > 0.62:
        name = "Stealth Zero-Day"
        reason = f"No single metric > 3×, combined shift ({', '.join(f'{r:.1f}×' for r in ratios)}) flagged by Isolation Forest"
        engine = "Isolation Forest ONLY (3× rule missed it!)"
    else:
        name, reason, engine = "Normal", "All metrics within baseline range", "Clear"
    return {"anomaly": rule_hit or score > 0.62, "score": score, "name": name, "reason": reason, "engine": engine}

@st.cache_data
def evaluate_detectors():
    """Evaluate Isolation Forest vs static 3x rule on a held-out 240-sample labeled test set."""
    rng = random.Random(999)
    samples = [(sample_normal(rng), 0, "Normal") for _ in range(120)]
    for atk_name in ATTACK_DISTS:
        for _ in range(30):
            samples.append((sample_attack(atk_name, rng), 1, atk_name))

    def calc_metrics(preds):
        tp = sum(1 for (_, y, _), p in zip(samples, preds) if y == 1 and p == 1)
        fp = sum(1 for (_, y, _), p in zip(samples, preds) if y == 0 and p == 1)
        fn = sum(1 for (_, y, _), p in zip(samples, preds) if y == 1 and p == 0)
        tn = sum(1 for (_, y, _), p in zip(samples, preds) if y == 0 and p == 0)
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
        stealth_hit = sum(1 for (_, _, lbl), p in zip(samples, preds) if lbl == "Stealth Zero-Day" and p == 1)
        return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "prec": prec, "rec": rec, "f1": f1, "stealth_hit": stealth_hit}

    if_preds = [1 if anomaly_score(x) > 0.62 else 0 for x, _, _ in samples]
    rule_preds = [1 if max(v / n for v, n in zip(x, NORMAL)) > 3.0 else 0 for x, _, _ in samples]
    hybrid_preds = [1 if (i == 1 or r == 1) else 0 for i, r in zip(if_preds, rule_preds)]
    return {
        "n_total": len(samples),
        "iforest": calc_metrics(if_preds),
        "rule": calc_metrics(rule_preds),
        "hybrid": calc_metrics(hybrid_preds),
    }

@st.cache_data
def generate_sample_csv() -> str:
    rng = random.Random(2026)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["device", "requests_per_sec", "failed_logins", "data_out_mb"])
    for _ in range(22):
        w.writerow([rng.choice(DEVICES)] + sample_normal(rng))
    for atk in ("DDoS Spike", "Brute Force", "Data Exfiltration", "Stealth Zero-Day"):
        for _ in range(2):
            w.writerow([rng.choice(DEVICES)] + sample_attack(atk, rng))
    return buf.getvalue()

# ------------------------------------------------------------------
# 4. Weighted Dijkstra graph propagation + 4-Response Simulator
# ------------------------------------------------------------------
def nodes_within_budget(graph: nx.Graph, source: str, budget: float):
    if source not in graph:
        return set()
    dists = nx.single_source_dijkstra_path_length(graph, source, cutoff=budget, weight="weight")
    return set(dists.keys())

def critical_attack_path(source: str):
    if source not in G or source == "Finance DB":
        return None, 0.0
    try:
        path = nx.dijkstra_path(G, source, "Finance DB", weight="weight")
        cost = nx.dijkstra_path_length(G, source, "Finance DB", weight="weight")
        return path, round(cost, 2)
    except nx.NetworkXNoPath:
        return None, 0.0

def offline_if_isolated(target: str):
    rest = G.copy()
    rest.remove_node(target)
    comps = list(nx.connected_components(rest))
    if not comps:
        return [target]
    core = max(comps, key=lambda c: sum(CRIT[d] for d in c))
    return [target] + sorted(d for d in rest if d not in core)

def highest_crit_edge(target: str):
    nbrs = list(G.neighbors(target))
    return (target, max(nbrs, key=lambda d: CRIT[d])) if nbrs else None

def simulate_timelines(target: str, delay_sec: int, security_priority: float):
    # Weighted Dijkstra traversal budget (1.05 cost per 15s delay)
    budget = (delay_sec / 15.0) * 1.05
    exposed_now = nodes_within_budget(G, target, budget)
    all_reachable = nodes_within_budget(G, target, 4.5)

    cut_edge = highest_crit_edge(target)
    gb = G.copy()
    if cut_edge:
        gb.remove_edge(*cut_edge)
    breach_b = exposed_now | nodes_within_budget(gb, target, 1.35)

    off_c = offline_if_isolated(target)
    hops_eq = delay_sec // 15
    breach_d = {target} if hops_eq < 2 else exposed_now

    raw = [
        ("none", "Do Nothing", all_reachable, [], "Lets lateral spread follow lowest-resistance path."),
        ("ratelimit", "Block", breach_b, [], f"Cuts link to {cut_edge[1]} only; partial spread remains." if cut_edge else "No link to cut."),
        ("isolate", "Isolate", exposed_now, off_c, f"Halts spread at T+{delay_sec}s; {len(off_c)} device(s) offline."),
        ("honeypot", "Decoy", breach_d, [], "0 devices offline — simulates diverting attacker to decoy." if hops_eq < 2 else "Too late — attack already pivoted ≥2 steps!"),
    ]
    results = []
    for key, title, breach, off, note in raw:
        b_cost = sum(CRIT[d] for d in breach)
        d_cost = sum(CRIT[d] for d in off)
        risk = security_priority * b_cost + (1.0 - security_priority) * d_cost
        results.append({
            "key": key, "title": title,
            "breach": sorted(breach), "offline": sorted(off),
            "breach_cost": b_cost, "downtime_cost": d_cost,
            "risk": round(risk, 1), "note": note,
            "cut_edge": cut_edge if key == "ratelimit" else None,
        })
    best = min(results, key=lambda r: r["risk"])
    for r in results:
        r["recommended"] = r["key"] == best["key"]
    return results

# ------------------------------------------------------------------
# 5. Session state
# ------------------------------------------------------------------
def _fresh_baseline_map():
    rng = random.Random()
    return {d: sample_normal(rng) for d in DEVICES}

if "attacked" not in st.session_state:
    st.session_state.attacked = None
    st.session_state.kind = None
    st.session_state.action = None
    st.session_state.cut_edge = None
if "node_samples" not in st.session_state:
    st.session_state.node_samples = _fresh_baseline_map()
if "attack_sample" not in st.session_state:
    st.session_state.attack_sample = None

def log_event(msg: str):
    st.session_state.log.insert(0, f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")

def trigger_attack():
    rng = random.Random()
    st.session_state.attacked = st.session_state.target
    st.session_state.kind = st.session_state.attack_type
    st.session_state.action = None
    st.session_state.cut_edge = None
    st.session_state.node_samples = {d: sample_normal(rng) for d in DEVICES}
    st.session_state.attack_sample = sample_attack(st.session_state.kind, rng)
    log_event(
        f"BREACH // {st.session_state.kind} on {st.session_state.attacked} "
        f"({', '.join(f'{v}' for v in st.session_state.attack_sample)})"
    )

def apply_timeline(action_key: str, title: str, cut_edge=None):
    st.session_state.action = action_key
    st.session_state.cut_edge = cut_edge
    log_event(f"PROTOCOL // Applied {title} on {st.session_state.attacked}")

def reset_all():
    st.session_state.attacked = None
    st.session_state.kind = None
    st.session_state.action = None
    st.session_state.cut_edge = None
    st.session_state.node_samples = _fresh_baseline_map()
    st.session_state.attack_sample = None
    log_event("RESET // Fresh baseline telemetry generated.")

# ------------------------------------------------------------------
# 6. Sidebar Command Deck
# ------------------------------------------------------------------
with st.sidebar:
    emblem_html = (
        f"<img class='sb-emblem-img' src='{SIDEBAR_EMBLEM_URI}' alt='Doomsday Clock' />"
        if SIDEBAR_EMBLEM_URI else ""
    )
    st.markdown(
        f"""
        <div class='sb-emblem-wrap'>
          {emblem_html}
          <div class='sb-heading'>COMMAND DECK</div>
          <div class='sb-operator'><span class='sb-dot'></span> {st.session_state.operator}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.divider()

    st.selectbox("TARGET DEVICE", DEVICES, key="target")
    st.selectbox("ATTACK TYPE", list(ATTACKS), key="attack_type")

    c1, c2 = st.columns(2)
    c1.button("LAUNCH ATTACK", on_click=trigger_attack, use_container_width=True, type="primary")
    c2.button("RESET", on_click=reset_all, use_container_width=True)

    st.divider()
    delay_sec = st.slider("WHAT IF WE RESPOND LATE?", 0, 45, 0, step=15, help="Simulated seconds before responding.")
    sec_priority = st.slider("PRIORITY: UPTIME ↔ SECURITY", 0.0, 1.0, 0.7, step=0.1)
    mode_lbl = "SECURITY-FIRST" if sec_priority >= 0.6 else "BALANCED" if sec_priority >= 0.4 else "UPTIME-FIRST"
    st.markdown(f"<div class='sb-mode'>MODE: {mode_lbl}</div>", unsafe_allow_html=True)
    st.divider()
    st.button(
        "🌙 OBSIDIAN MODE" if IS_LIGHT else "⚙ STEEL MODE",
        on_click=toggle_theme,
        use_container_width=True,
    )
    if st.button("← HOME SCREEN", use_container_width=True):
        st.session_state.view = "home"
        st.rerun()
# ------------------------------------------------------------------
# 7. Live state
# ------------------------------------------------------------------
attacked = st.session_state.attacked
kind = st.session_state.kind
action = st.session_state.action
watch = st.session_state.target

def node_traffic(dev: str):
    if action == "isolate" and attacked and dev in offline_if_isolated(attacked):
        return [0, 0, 0]
    if attacked == dev and action not in ("isolate", "honeypot"):
        return st.session_state.get("attack_sample") or ATTACKS[kind]
    return st.session_state.get("node_samples", {}).get(dev, NORMAL)

now = node_traffic(watch)
attacked_info = classify_attack(node_traffic(attacked)) if attacked else None
detected = bool(attacked and attacked_info["anomaly"])

hops = delay_sec // 15
budget_now = (delay_sec / 15.0) * 1.05
exposed_now = nodes_within_budget(G, attacked, budget_now) if attacked else set()
next_wave = (nodes_within_budget(G, attacked, budget_now + 1.1) - exposed_now) if detected and action != "isolate" else set()
offline_now = set(offline_if_isolated(attacked)) if (attacked and action == "isolate") else set()
dijk_path, dijk_cost = critical_attack_path(attacked) if detected else (None, 0.0)

# ------------------------------------------------------------------
# 8. Header Bar: DOOM inside Ace-Card Flame Bubble + BACHALO
# ------------------------------------------------------------------
if action == "isolate":
    defcon_text, defcon_cls = "CONTAINED", "defcon-safe"
elif action == "honeypot":
    defcon_text, defcon_cls = "DECOY ACTIVE", "defcon-decoy"
elif action == "ratelimit":
    defcon_text, defcon_cls = "LINK BLOCKED", "defcon-warn"
elif detected:
    defcon_text, defcon_cls = "ATTACK DETECTED", "defcon-alert"
else:
    defcon_text, defcon_cls = "SYSTEM CLEAR", "defcon-safe"

h1, h2 = st.columns([8.4, 3.0])
with h1:
    fig_mode = (
        "decoy" if action == "honeypot"
        else "distress" if (detected and action != "isolate")
        else "power"
    )
    render_doom_figure(mode=fig_mode, height=224, show_wordmark=True, show_caption=False, borderless=False)
with h2:
    st.markdown(
        f"""
        <div style='display:flex;flex-direction:column;justify-content:center;gap:10px;height:218px;'>
          <div class='defcon-pill {defcon_cls}' style='margin-top:0;padding:12px 16px;'>{defcon_text}</div>
          <div style='text-align:center;'><span class='sim-pill' style='margin:0;'>SIMULATED TRAFFIC</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# Easy 3-step visual flow guide
s1_cls = "step-done" if attacked else "step-on"
s2_cls = "step-done" if action else ("step-on" if attacked else "")
s3_cls = "step-done" if action else ""
st.markdown(
    f"""
    <div class='steps-bar'>
      <div class='step-pill {s1_cls}'>① PICK ATTACK</div>
      <div class='step-pill {s2_cls}'>② COMPARE 4 RESPONSES</div>
      <div class='step-pill {s3_cls}'>③ APPLY BEST MOVE</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# KPI Strip
k1, k2, k3, k4 = st.columns(4)
k1.metric("NETWORK STATUS", "LOCKED" if action == "isolate" else "TRAPPED" if action == "honeypot" else "ALERT" if detected else "CLEAR")
k2.metric(
    "SUSPICION SCORE",
    f"{attacked_info['score']:.2f}" if attacked_info else f"{anomaly_score(NORMAL):.2f}",
    delta="Alert > 0.62 (or > 3×)",
    delta_color="off",
)
k3.metric("DEVICES AT RISK", len(exposed_now) if detected else 0)
k4.metric("SERVICES OFFLINE", len(offline_now))

# Alert Strip (short & crisp)
if action == "isolate":
    st.success(f"Isolated `{attacked}`. Offline: **{', '.join(sorted(offline_now))}**")
elif action == "honeypot":
    st.info(f"Simulated decoy active for `{attacked}` (0 devices offline).")
elif action == "ratelimit":
    st.warning(f"Blocked link: `{st.session_state.cut_edge[0]} ↔ {st.session_state.cut_edge[1]}`")
elif detected:
    path_note = f"  |  Dijkstra path to Finance DB: `{' → '.join(dijk_path)}` (cost `{dijk_cost}`)" if dijk_path else ""
    st.error(f"**{attacked_info['name']}** on **{attacked}** — {attacked_info['reason']}{path_note}")
else:
    st.success("All 8 devices look normal.")

# ------------------------------------------------------------------
# 9. Response Comparison Cards (Directly below alert)
# ------------------------------------------------------------------
if attacked:
    st.markdown("### Compare 4 Responses")
    timelines = simulate_timelines(attacked, delay_sec, sec_priority)
    cols = st.columns(4)
    for col, t in zip(cols, timelines):
        devices_saved = len(DEVICES) - len(t["breach"])
        services_lost = len(t["offline"])
        b_pct = int(t["breach_cost"] / TOTAL_CRIT * 100)
        d_pct = int(t["downtime_cost"] / TOTAL_CRIT * 100)
        with col:
            cls = "timeline-card timeline-rec" if t["recommended"] else "timeline-card"
            badge = "<span class='tc-badge'>★ RECOMMENDED</span>" if t["recommended"] else "<span class='tc-badge-muted'>OPTION</span>"
            sc_col = "#34D399" if t["recommended"] else "#F5F3FF"
            st.markdown(
                f"""
                <div class='{cls}'>
                    <div class='tc-title'>{t['title']}</div>
                    {badge}
                    <div class='tc-score' style='color:{sc_col};'>{t['risk']}</div>
                    <div class='tc-meta'>RISK (lower = better)</div>
                    <div class='tc-meta'>SAVED: <b>{devices_saved}/{len(DEVICES)}</b> &nbsp;|&nbsp; LOST: <b>{services_lost}</b></div>
                    <div class='tc-meta'>BREACH IMPACT: <b>{t['breach_cost']}</b></div>
                    <div class='risk-bar-bg'><div class='risk-bar-fill' style='width:{b_pct}%;background:#FF2A4B;'></div></div>
                    <div class='tc-meta'>OFFLINE IMPACT: <b>{t['downtime_cost']}</b></div>
                    <div class='risk-bar-bg'><div class='risk-bar-fill' style='width:{d_pct}%;background:#F59E0B;'></div></div>
                    <div class='tc-note'>{t['note']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.button(
                "APPLY",
                key=f"btn_{t['key']}",
                type="primary" if t["recommended"] else "secondary",
                use_container_width=True,
                on_click=apply_timeline,
                args=(t["key"], t["title"], t["cut_edge"]),
            )
else:
    st.caption("Click **LAUNCH ATTACK** in the sidebar to compare **Do Nothing**, **Block**, **Isolate**, and **Decoy**.")

# ------------------------------------------------------------------
# 10. Kill-Chain Strip + Enhanced Network Map
# ------------------------------------------------------------------
kc_stages = ["1 RECON", "2 ACCESS", "3 LATERAL", "4 EXFILTRATION"]
active_stage = -1 if not detected else (0 if action in ("isolate", "honeypot") else min(3, 1 + hops))
kc_html = "<div class='killchain'>"
for idx, label in enumerate(kc_stages):
    if action in ("isolate", "honeypot") and detected and idx == 1:
        kc_html += f"<div class='kc-step kc-safe'>{label} [STOPPED]</div>"
    elif detected and idx <= active_stage and action not in ("isolate", "honeypot"):
        kc_html += f"<div class='kc-step kc-active'>{label}</div>"
    else:
        kc_html += f"<div class='kc-step'>{label}</div>"
kc_html += "</div>"
st.markdown(kc_html, unsafe_allow_html=True)

def node_color(d: str) -> str:
    if d in offline_now: return "#64748B"
    if action == "honeypot" and d == attacked: return "#FACC15"
    if detected and d == attacked: return "#FF2A4B"
    if detected and d in exposed_now and action not in ("isolate", "honeypot"): return "#F97316"
    if detected and d in next_wave: return "#FBBF24"
    return "#34D399"

def node_status(d: str) -> str:
    if d in offline_now: return "OFFLINE / ISOLATED"
    if action == "honeypot" and d == attacked: return "DIVERTED TO DECOY"
    if detected and d == attacked: return "COMPROMISED"
    if detected and d in exposed_now and action not in ("isolate", "honeypot"): return "AT RISK"
    if detected and d in next_wave: return "NEXT HOP RISK"
    return "NORMAL"

radar_mode = "decoy" if action == "honeypot" else ("alert" if (detected and action != "isolate") else "safe")
radar_payload = {
    "mode": radar_mode,
    "theme": THEME,
    "nodes": [
        {
            "id": d, "x": POS[d][0], "y": POS[d][1], "crit": CRIT[d],
            "color": node_color(d), "status": node_status(d),
            "score": anomaly_score(node_traffic(d)),
            "pulse": bool(detected and action != "isolate" and d == attacked),
        }
        for d in DEVICES
    ],
    "edges": [
        {
            "a": a, "b": b,
            "cut": bool(
                (action == "isolate" and attacked in (a, b))
                or (action == "ratelimit" and st.session_state.cut_edge and {a, b} == set(st.session_state.cut_edge))
            ),
            "hot": bool(detected and action not in ("isolate", "honeypot") and (a in exposed_now or b in exposed_now)),
        }
        for a, b in G.edges()
    ],
    "decoy": {"from": attacked, "x": POS[attacked][0] + 1.15, "y": POS[attacked][1] + 1.0} if (action == "honeypot" and attacked) else None,
}
render_doomsday_radar(radar_payload, height=478)

# ------------------------------------------------------------------
# 11. Live Telemetry + Incident Blackbox
# ------------------------------------------------------------------
st.markdown("<hr/>", unsafe_allow_html=True)
left, right = st.columns([3, 2])
with left:
    st.markdown(f"### Traffic — `{watch}`")
    mcols = st.columns(3)
    for col, lbl, val, norm in zip(mcols, LABELS, now, NORMAL):
        delta = f"{val / norm:.1f}× normal" if val > 0 else "OFFLINE"
        col.metric(lbl, val, delta=delta, delta_color="inverse" if val > norm * 2 else "normal")

    rng = random.Random(hash(watch) & 0xFFFF)
    chart_idx = 2 if (attacked == watch and kind == "Data Exfiltration") else (1 if (attacked == watch and kind == "Brute Force") else 0)
    hist = [NORMAL[chart_idx] * rng.uniform(0.85, 1.15) for _ in range(20)]
    if attacked == watch:
        hist += [ATTACKS[kind][chart_idx] * rng.uniform(0.9, 1.1) for _ in range(10)]
    if action == "isolate" and watch in offline_now:
        hist += [0] * 8
    elif action == "honeypot" and attacked == watch:
        hist += [NORMAL[chart_idx] * rng.uniform(0.9, 1.1) for _ in range(8)]
    chart_col = "#FF4D6A" if (detected and attacked == watch and action not in ("isolate", "honeypot")) else ("#00E5FF" if action == "honeypot" else "#34D399")
    st.caption(LABELS[chart_idx])
    st.line_chart(hist, color=chart_col)

with right:
    st.markdown("### Incident Log")
    if st.session_state.log:
        header = f"DOOM BACHALO — INCIDENT REPORT\nOPERATOR: {st.session_state.operator}\n" + ("-" * 42) + "\n"
        report = header + "\n".join(st.session_state.log)
        st.code(report, language="text")
        st.download_button(
            "EXPORT LOG (.txt)",
            data=report,
            file_name="doom_bachalo_incident_log.txt",
            mime="text/plain",
            use_container_width=True,
        )
    else:
        st.caption("No events yet.")

# ------------------------------------------------------------------
# 12. Technical Depth Expanders: Real CSV Scanner + Live ML Benchmark
# ------------------------------------------------------------------
st.markdown("<hr/>", unsafe_allow_html=True)
exp_csv, exp_ml = st.columns(2)

with exp_csv:
    with st.expander("📂 Upload Traffic CSV (Batch Anomaly Scanner)"):
        st.download_button(
            "Download Sample CSV (30 rows)",
            data=generate_sample_csv(),
            file_name="sample_network_traffic.csv",
            mime="text/csv",
            use_container_width=True,
        )
        uploaded = st.file_uploader(
            "CSV columns: requests_per_sec, failed_logins, data_out_mb (optional: device)",
            type=["csv"],
            key="csv_upload",
        )
        if uploaded is not None:
            try:
                text = uploaded.getvalue().decode("utf-8-sig")
                reader = csv.DictReader(io.StringIO(text))
                rows = list(reader)
                flagged = []
                missed_by_rule = 0
                for idx, row in enumerate(rows, start=1):
                    norm_row = {k.strip().lower(): (v or "").strip() for k, v in row.items() if k}
                    rps = float(norm_row.get("requests_per_sec") or norm_row.get("rps") or 0)
                    fl = float(norm_row.get("failed_logins") or 0)
                    do = float(norm_row.get("data_out_mb") or 0)
                    dev = norm_row.get("device") or f"Row {idx}"
                    res = classify_attack([rps, fl, do])
                    if res["anomaly"]:
                        if max(rps / NORMAL[0], fl / NORMAL[1], do / NORMAL[2]) <= 3.0:
                            missed_by_rule += 1
                        flagged.append({
                            "Row": idx,
                            "Device": dev,
                            "RPS": rps,
                            "Failed": fl,
                            "MB Out": do,
                            "Score": round(res["score"], 2),
                            "Type": res["name"],
                        })
                m1, m2, m3 = st.columns(3)
                m1.metric("Rows Scanned", len(rows))
                m2.metric("Anomalies Found", len(flagged))
                m3.metric("3× Rule Missed", missed_by_rule)
                if flagged:
                    st.dataframe(flagged, use_container_width=True, hide_index=True)
                else:
                    st.success("All uploaded rows fall within normal baseline.")
            except Exception as err:
                st.error(f"Could not parse CSV: {err}")

with exp_ml:
    with st.expander("📊 Live Model Benchmark (Hybrid vs IF vs 3× Rule)"):
        ev = evaluate_detectors()
        im, rm, hm = ev["iforest"], ev["rule"], ev["hybrid"]
        st.caption(f"Computed live on a held-out {ev['n_total']}-sample labeled test set (seed 999, separate from training).")
        st.table(
            [
                {
                    "Detector": "DOOM Hybrid (IF > 0.62 OR 3×)",
                    "Precision": f"{hm['prec']*100:.1f}%",
                    "Recall": f"{hm['rec']*100:.1f}%",
                    "F1-Score": f"{hm['f1']*100:.1f}%",
                    "Stealth": f"{hm['stealth_hit']}/30",
                    "TP/FP/FN/TN": f"{hm['tp']}/{hm['fp']}/{hm['fn']}/{hm['tn']}",
                },
                {
                    "Detector": "Isolation Forest alone (> 0.62)",
                    "Precision": f"{im['prec']*100:.1f}%",
                    "Recall": f"{im['rec']*100:.1f}%",
                    "F1-Score": f"{im['f1']*100:.1f}%",
                    "Stealth": f"{im['stealth_hit']}/30",
                    "TP/FP/FN/TN": f"{im['tp']}/{im['fp']}/{im['fn']}/{im['tn']}",
                },
                {
                    "Detector": "Static 3× Rule alone",
                    "Precision": f"{rm['prec']*100:.1f}%",
                    "Recall": f"{rm['rec']*100:.1f}%",
                    "F1-Score": f"{rm['f1']*100:.1f}%",
                    "Stealth": f"{rm['stealth_hit']}/30",
                    "TP/FP/FN/TN": f"{rm['tp']}/{rm['fp']}/{rm['fn']}/{rm['tn']}",
                },
            ]
        )
        bars_html = ""
        for label, val, col in [
            ("DOOM Hybrid F1", hm["f1"] * 100, "#34D399"),
            ("Isolation Forest F1", im["f1"] * 100, "#00E5FF"),
            ("Static 3× Rule F1", rm["f1"] * 100, "#A78BFA"),
        ]:
            bars_html += (
                f"<div style='font-family:Consolas,monospace;font-size:11px;color:#C2B8DF;margin-top:8px;'>"
                f"{label}: <b style='color:{col};'>{val:.1f}%</b></div>"
                f"<div style='height:7px;border-radius:99px;background:rgba(255,255,255,0.08);overflow:hidden;margin-top:3px;'>"
                f"<div style='height:100%;width:{val:.1f}%;background:{col};border-radius:99px;'></div></div>"
            )
        st.markdown(bars_html, unsafe_allow_html=True)