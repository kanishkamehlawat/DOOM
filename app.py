import math
import os
import random
from datetime import datetime
import networkx as nx
import streamlit as st
import importlib
from radar_canvas import render_doomsday_radar
import home_screen
importlib.reload(home_screen)
from home_screen import render_home_screen

# ------------------------------------------------------------------
# Auto-detect custom logo (PNG / JPG / WEBP)
# ------------------------------------------------------------------
def find_logo():
    for path in ("assets/logo.png", "assets/logo.jpg", "assets/logo.jpeg", "assets/logo.webp"):
        if os.path.exists(path):
            return path
    return None

LOGO_PATH = find_logo()

st.set_page_config(
    page_title="DOOM",
    page_icon=LOGO_PATH if LOGO_PATH else "☣️",
    layout="wide",
)
if "view" not in st.session_state:
    st.session_state.view = "home"
if "operator" not in st.session_state:
    st.session_state.operator = "GUEST ANALYST"
if "log" not in st.session_state:
    st.session_state.log = []

if st.session_state.view == "home":
    st.markdown(
        """
        <style>
        .stApp { background: #000000 !important; }
        header[data-testid="stHeader"] { background: transparent !important; }
        section[data-testid="stSidebar"] { display: none; }
        .block-container { padding-top: 0.6rem !important; padding-bottom: 1rem !important; max-width: 1380px !important; }
        div[data-testid="stTextInput"] input {
            background: #07050E !important;
            color: #F5F3FF !important;
            border: 1px solid rgba(196, 181, 253, 0.48) !important;
            border-radius: 10px !important;
            font-family: Consolas, 'Courier New', monospace !important;
            font-size: 0.92rem !important;
            padding: 0.72rem 1rem !important;
            letter-spacing: 0.06em !important;
        }
        div[data-testid="stTextInput"] input:focus {
            border-color: #34D399 !important;
            box-shadow: 0 0 16px rgba(52, 211, 153, 0.35) !important;
        }
        div.stButton > button[kind="primary"] {
            font-family: Consolas, 'Courier New', monospace !important;
            font-size: 0.96rem !important;
            font-weight: 800 !important;
            letter-spacing: 0.14em !important;
            padding: 0.72rem 1.8rem !important;
            background: linear-gradient(90deg, #34D399, #8B5CF6, #C4B5FD) !important;
            color: #05030A !important;
            border: 1px solid #E9D5FF !important;
            border-radius: 10px !important;
            box-shadow: 0 0 26px rgba(167, 139, 250, 0.48), 0 0 14px rgba(52, 211, 153, 0.25) !important;
        }
        div.stButton > button[kind="primary"]:hover {
            box-shadow: 0 0 38px rgba(196, 181, 253, 0.82), 0 0 20px rgba(52, 211, 153, 0.45) !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    render_home_screen(height=635)
    _, name_col, btn_col, _ = st.columns([0.8, 1.5, 1.3, 0.8])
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
    st.stop()

# ------------------------------------------------------------------
# Offline-Safe Doomsday CSS + Animations
# ------------------------------------------------------------------
st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(circle at 18% 12%, rgba(0, 230, 118, 0.09), transparent 36%),
            radial-gradient(circle at 86% 18%, rgba(0, 230, 118, 0.05), transparent 32%),
            linear-gradient(180deg, #050A07 0%, #07110C 55%, #040806 100%);
    }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #060E09 0%, #0A1710 100%);
        border-right: 1px solid rgba(0, 230, 118, 0.25);
        box-shadow: 4px 0 24px rgba(0, 0, 0, 0.55);
    }
    h1, h2, h3, .doom-title {
        font-family: 'Bahnschrift', 'Segoe UI', sans-serif !important;
        letter-spacing: 0.06em !important;
    }
    .doom-title {
        font-size: 2.25rem;
        font-weight: 800;
        margin: 0;
        color: #E6F4EC;
        text-shadow: 0 0 20px rgba(0, 230, 118, 0.45);
        line-height: 1.1;
    }
    .doom-accent { color: #00E676; }
    .doom-sub {
        font-family: Consolas, 'Courier New', monospace;
        font-size: 0.78rem;
        color: #7FA893;
        margin-top: 5px;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }

    @keyframes doomPulse {
        0%, 100% { box-shadow: 0 0 12px rgba(255, 42, 75, 0.35); transform: scale(1); }
        50%      { box-shadow: 0 0 28px rgba(255, 42, 75, 0.85); transform: scale(1.02); }
    }
    .defcon-pill {
        font-family: Consolas, 'Courier New', monospace;
        font-size: 0.82rem;
        font-weight: 700;
        padding: 11px 16px;
        border-radius: 8px;
        text-align: center;
        letter-spacing: 0.1em;
        border: 1px solid;
        text-transform: uppercase;
    }
    .defcon-safe  { background: rgba(0,230,118,0.10); color: #00E676; border-color: rgba(0,230,118,0.5); box-shadow: 0 0 16px rgba(0,230,118,0.18); }
    .defcon-alert { background: rgba(255,42,75,0.16); color: #FF4D6A; border-color: rgba(255,42,75,0.8); animation: doomPulse 1.3s ease-in-out infinite; }
    .defcon-decoy { background: rgba(0,229,255,0.12); color: #00E5FF; border-color: rgba(0,229,255,0.6); box-shadow: 0 0 18px rgba(0,229,255,0.25); }
    .defcon-warn  { background: rgba(245,158,11,0.14); color: #FBBF24; border-color: rgba(245,158,11,0.6); box-shadow: 0 0 18px rgba(245,158,11,0.22); }

    div[data-testid="stMetric"] {
        background: rgba(11, 21, 16, 0.85);
        border: 1px solid rgba(0, 230, 118, 0.22);
        border-left: 3px solid #00E676;
        border-radius: 10px;
        padding: 12px 16px;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
    }
    div[data-testid="stMetric"] label {
        font-family: Consolas, 'Courier New', monospace !important;
        font-size: 0.72rem !important;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #7FA893 !important;
    }

    /* Kill-Chain bar */
    .killchain { display: flex; gap: 8px; margin: 10px 0 10px 0; }
    .kc-step {
        flex: 1; text-align: center; padding: 7px 6px; border-radius: 6px;
        font-family: Consolas, 'Courier New', monospace; font-size: 0.72rem;
        border: 1px solid rgba(127, 168, 147, 0.25);
        color: #5C7C6B; background: rgba(11, 21, 16, 0.72);
        letter-spacing: 0.06em;
    }
    .kc-active {
        border-color: #FF2A4B; color: #FF4D6A; font-weight: 700;
        background: rgba(255, 42, 75, 0.14);
        box-shadow: 0 0 12px rgba(255, 42, 75, 0.28);
    }
    .kc-safe {
        border-color: #00E676; color: #00E676; font-weight: 700;
        background: rgba(0, 230, 118, 0.10);
    }

    /* Multiverse Timeline Cards */
    .timeline-card {
        background: rgba(10, 20, 15, 0.9);
        border: 1px solid rgba(127, 168, 147, 0.25);
        border-radius: 12px; padding: 14px; margin-bottom: 8px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.42);
    }
    .timeline-rec {
        border: 1.5px solid #00E676;
        background: linear-gradient(180deg, rgba(0, 230, 118, 0.11), rgba(10, 20, 15, 0.95));
        box-shadow: 0 0 22px rgba(0, 230, 118, 0.24);
    }
    .tc-title { font-family: 'Bahnschrift', 'Segoe UI', sans-serif; font-size: 0.92rem; font-weight: 700; color: #E6F4EC; margin-bottom: 4px; }
    .tc-badge { display: inline-block; font-family: Consolas, monospace; font-size: 0.66rem; font-weight: 700; color: #050A07; background: #00E676; padding: 2px 7px; border-radius: 4px; margin-bottom: 8px; }
    .tc-badge-muted { display: inline-block; font-family: Consolas, monospace; font-size: 0.66rem; color: #7FA893; border: 1px solid rgba(127, 168, 147, 0.35); padding: 1px 6px; border-radius: 4px; margin-bottom: 8px; }
    .tc-score { font-family: Consolas, monospace; font-size: 1.55rem; font-weight: 800; line-height: 1.1; }
    .tc-meta { font-family: Consolas, monospace; font-size: 0.72rem; color: #B4CEBF; margin-top: 6px; line-height: 1.45; }
    .risk-bar-bg { height: 6px; border-radius: 99px; background: rgba(255,255,255,0.08); margin: 3px 0 6px 0; overflow: hidden; }
    .risk-bar-fill { height: 100%; border-radius: 99px; }
    .tc-note { font-size: 0.77rem; color: #84A694; margin-top: 6px; min-height: 36px; }

    div.stButton > button {
        font-family: Consolas, 'Courier New', monospace !important;
        font-size: 0.78rem !important;
        letter-spacing: 0.06em !important;
        border-radius: 8px !important;
        border: 1px solid rgba(0, 230, 118, 0.35) !important;
    }
    div.stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #00C853, #00E676) !important;
        color: #041009 !important;
        font-weight: 700 !important;
        border: none !important;
        box-shadow: 0 0 16px rgba(0, 230, 118, 0.32) !important;
    }
    .legend-bar {
        font-family: Consolas, 'Courier New', monospace;
        font-size: 0.72rem; color: #7FA893;
        background: rgba(11, 21, 16, 0.72);
        border: 1px solid rgba(0, 230, 118, 0.16);
        border-radius: 8px; padding: 7px 12px;
        text-align: center; letter-spacing: 0.04em;
    }
    hr { border-color: rgba(0, 230, 118, 0.18) !important; }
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
G = nx.Graph(LINKS)

# ------------------------------------------------------------------
# 2. Traffic profiles
# ------------------------------------------------------------------
LABELS = ["Requests/sec", "Failed logins", "Data out (MB)"]
NORMAL = [100, 3, 10]
ATTACKS = {
    "DDoS Spike": [900, 3, 12],
    "Brute Force": [130, 80, 10],
    "Data Exfiltration": [110, 3, 140],
    "Stealth Zero-Day": [260, 8, 28],  # every single metric < 3x normal!
}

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

# ------------------------------------------------------------------
# 4. Graph propagation + Multiverse Timeline Simulator
# ------------------------------------------------------------------
def nodes_within_hops(graph: nx.Graph, source: str, hops: int):
    if source not in graph:
        return set()
    return set(nx.single_source_shortest_path_length(graph, source, cutoff=hops).keys())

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
    hops = delay_sec // 15
    exposed_now = nodes_within_hops(G, target, hops)
    all_reachable = nodes_within_hops(G, target, 3)

    cut_edge = highest_crit_edge(target)
    gb = G.copy()
    if cut_edge:
        gb.remove_edge(*cut_edge)
    breach_b = exposed_now | nodes_within_hops(gb, target, 1)

    off_c = offline_if_isolated(target)
    breach_d = {target} if hops < 2 else exposed_now

    raw = [
        ("none", "Do Nothing", all_reachable, [], "Lets lateral spread continue uncontested."),
        ("ratelimit", "Block", breach_b, [], f"Cuts link to {cut_edge[1]} only; partial spread remains." if cut_edge else "No link to cut."),
        ("isolate", "Isolate", exposed_now, off_c, f"Halts spread at T+{delay_sec}s; {len(off_c)} device(s) offline."),
        ("honeypot", "Decoy", breach_d, [], "0 devices offline — simulates diverting attacker to decoy." if hops < 2 else "Too late — attack already pivoted ≥2 hops!"),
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
if "attacked" not in st.session_state:
    st.session_state.attacked = None
    st.session_state.kind = None
    st.session_state.action = None
    st.session_state.cut_edge = None

def log_event(msg: str):
    st.session_state.log.insert(0, f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")

def trigger_attack():
    st.session_state.attacked = st.session_state.target
    st.session_state.kind = st.session_state.attack_type
    st.session_state.action = None
    st.session_state.cut_edge = None
    log_event(f"BREACH // {st.session_state.kind} injected on {st.session_state.attacked}")

def apply_timeline(action_key: str, title: str, cut_edge=None):
    st.session_state.action = action_key
    st.session_state.cut_edge = cut_edge
    log_event(f"PROTOCOL // Applied {title} on {st.session_state.attacked}")

def reset_all():
    st.session_state.attacked = None
    st.session_state.kind = None
    st.session_state.action = None
    st.session_state.cut_edge = None
    log_event("RESET // Grid restored to nominal baseline.")

# ------------------------------------------------------------------
# 6. Sidebar Command Deck
# ------------------------------------------------------------------
with st.sidebar:
    if LOGO_PATH:
        st.image(LOGO_PATH, width=105)
    st.markdown("### 🛡 COMMAND DECK")
    st.caption("DOOM // BACHALE • SIMULATED TRAFFIC")
    st.caption(f"OPERATOR: `{st.session_state.operator}`")
    st.divider()

    st.selectbox("TARGET DEVICE", DEVICES, key="target")
    st.selectbox("ATTACK TYPE", list(ATTACKS), key="attack_type")

    c1, c2 = st.columns(2)
    c1.button("LAUNCH ATTACK", on_click=trigger_attack, use_container_width=True, type="primary")
    c2.button("RESET", on_click=reset_all, use_container_width=True)

    st.divider()
    st.markdown("### ⏱ WHAT-IF CONTROLS")
    delay_sec = st.slider("WHAT IF WE RESPOND LATE?", 0, 45, 0, step=15, help="Simulated delay (seconds) before responding.")
    sec_priority = st.slider("UPTIME ↔ SECURITY BIAS", 0.0, 1.0, 0.7, step=0.1)
    mode_lbl = "SECURITY-FIRST" if sec_priority >= 0.6 else "BALANCED" if sec_priority >= 0.4 else "UPTIME-FIRST"
    st.caption(f"ACTIVE DOCTRINE: `{mode_lbl}`")
    st.divider()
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
        return ATTACKS[kind]
    return NORMAL

now = node_traffic(watch)
attacked_info = classify_attack(node_traffic(attacked)) if attacked else None
detected = bool(attacked and attacked_info["anomaly"])

hops = delay_sec // 15
exposed_now = nodes_within_hops(G, attacked, hops) if attacked else set()
next_wave = (nodes_within_hops(G, attacked, hops + 1) - exposed_now) if detected and action != "isolate" else set()
offline_now = set(offline_if_isolated(attacked)) if (attacked and action == "isolate") else set()

# ------------------------------------------------------------------
# 8. Header Bar + Pulsing DEFCON Pill
# ------------------------------------------------------------------
if action == "isolate":
    defcon_text, defcon_cls = "CONTAINED // ISOLATED", "defcon-safe"
elif action == "honeypot":
    defcon_text, defcon_cls = "DECOY ACTIVE // TRAPPED", "defcon-decoy"
elif action == "ratelimit":
    defcon_text, defcon_cls = "DEFCON 2 // LINK CUT", "defcon-warn"
elif detected:
    defcon_text, defcon_cls = "DEFCON 1 // BREACH", "defcon-alert"
else:
    defcon_text, defcon_cls = "DEFCON 4 // NOMINAL", "defcon-safe"

h1, h2, h3 = st.columns([0.85, 7.6, 3.0])
with h1:
    if LOGO_PATH:
        st.image(LOGO_PATH, width=72)
    else:
        st.markdown("<div style='font-size:2.6rem;text-align:center;'>🛡</div>", unsafe_allow_html=True)
with h2:
    st.markdown(
        """
        <div class='doom-title'>DOOM <span class='doom-accent'>// BACHALE</span></div>
        <div class='doom-sub'>Cyber Defense Simulator &bull; Test every response before you make it &bull; All traffic is simulated</div>
        """,
        unsafe_allow_html=True,
    )
with h3:
    st.markdown(f"<div class='defcon-pill {defcon_cls}'>{defcon_text}</div>", unsafe_allow_html=True)

st.markdown("<hr/>", unsafe_allow_html=True)

# KPI Strip
k1, k2, k3, k4 = st.columns(4)
k1.metric("NETWORK STATUS", "LOCKED" if action == "isolate" else "TRAPPED" if action == "honeypot" else "ALERT" if detected else "CLEAR")
k2.metric(
    "SUSPICION SCORE",
    f"{attacked_info['score']:.2f}" if attacked_info else f"{anomaly_score(NORMAL):.2f}",
    delta="Alert > 0.62 (or > 3× normal)",
    delta_color="off",
)
k3.metric("DEVICES AT RISK", len(exposed_now) if detected else 0)
k4.metric("SERVICES OFFLINE", len(offline_now))

# Alert Strip
if action == "isolate":
    st.success(f"ISOLATED — `{attacked}` disconnected. Services offline: **{', '.join(sorted(offline_now))}**")
elif action == "honeypot":
    st.info(f"DECOY ACTIVE — `{attacked}` attacker traffic simulated as diverted to `Decoy Trap` (0 devices offline).")
elif action == "ratelimit":
    st.warning(f"BLOCKED LINK — `{st.session_state.cut_edge[0]} ↔ {st.session_state.cut_edge[1]}` cut.")
elif detected:
    st.error(f"⚠ **{attacked_info['name'].upper()}** on **{attacked}** — {attacked_info['reason']}  |  *Detector: {attacked_info['engine']}*")
    st.caption("Honest signal: suspicion scores highlight unusual behaviour, not proof of breach. Compare the 4 responses below before acting.")
else:
    st.success("All 8 simulated devices are operating inside normal baseline traffic.")

# ------------------------------------------------------------------
# 9. Response Comparison Cards (Directly below alert)
# ------------------------------------------------------------------
if attacked:
    st.markdown("### ⚖ COMPARE 4 RESPONSES — TEST BEFORE YOU ACT")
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
            sc_col = "#00E676" if t["recommended"] else "#E6F4EC"
            st.markdown(
                f"""
                <div class='{cls}'>
                    <div class='tc-title'>{t['title']}</div>
                    {badge}
                    <div class='tc-score' style='color:{sc_col};'>{t['risk']}</div>
                    <div class='tc-meta'>RISK SCORE (lower = better)</div>
                    <div class='tc-meta'>DEVICES SAVED: <b>{devices_saved}/{len(DEVICES)}</b></div>
                    <div class='tc-meta'>BREACH IMPACT: <b>{t['breach_cost']}</b> ({len(t['breach'])} at risk)</div>
                    <div class='risk-bar-bg'><div class='risk-bar-fill' style='width:{b_pct}%;background:#FF2A4B;'></div></div>
                    <div class='tc-meta'>SERVICES LOST: <b>{services_lost}</b> (impact: {t['downtime_cost']})</div>
                    <div class='risk-bar-bg'><div class='risk-bar-fill' style='width:{d_pct}%;background:#F59E0B;'></div></div>
                    <div class='tc-note'>{t['note']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.button(
                "APPLY RESPONSE",
                key=f"btn_{t['key']}",
                type="primary" if t["recommended"] else "secondary",
                use_container_width=True,
                on_click=apply_timeline,
                args=(t["key"], t["title"], t["cut_edge"]),
            )
else:
    st.caption("Select a device and attack type in the sidebar, then click **LAUNCH ATTACK** to compare **Do Nothing**, **Block**, **Isolate**, and **Decoy**.")

# ------------------------------------------------------------------
# 10. Kill-Chain Tracker + Animated Network Map
# ------------------------------------------------------------------
kc_stages = ["1 // RECON", "2 // INITIAL ACCESS", "3 // LATERAL MOVE", "4 // EXFILTRATION"]
active_stage = -1 if not detected else (0 if action in ("isolate", "honeypot") else min(3, 1 + hops))
kc_html = "<div class='killchain'>"
for idx, label in enumerate(kc_stages):
    if action in ("isolate", "honeypot") and detected and idx == 1:
        kc_html += f"<div class='kc-step kc-safe'>{label} [BLOCKED]</div>"
    elif detected and idx <= active_stage and action not in ("isolate", "honeypot"):
        kc_html += f"<div class='kc-step kc-active'>{label}</div>"
    else:
        kc_html += f"<div class='kc-step'>{label}</div>"
kc_html += "</div>"
st.markdown(kc_html, unsafe_allow_html=True)

def node_color(d: str) -> str:
    if d in offline_now: return "#475569"
    if action == "honeypot" and d == attacked: return "#FACC15"
    if detected and d == attacked: return "#FF2A4B"
    if detected and d in exposed_now and action not in ("isolate", "honeypot"): return "#F97316"
    if detected and d in next_wave: return "#FBBF24"
    return "#00E676"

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
render_doomsday_radar(radar_payload, height=470)
st.markdown(
    "<div class='legend-bar'>🟢 NORMAL &nbsp;•&nbsp; 🟡 NEXT HOP / DIVERTED &nbsp;•&nbsp; 🟠 AT RISK &nbsp;•&nbsp; 🔴 COMPROMISED &nbsp;•&nbsp; ⚫ OFFLINE &nbsp;•&nbsp; 💎 DECOY TRAP<br/>"
    "<b>Circle number (1–10)</b> = Device importance (10 = most critical, e.g. Finance DB &nbsp;|&nbsp; 2 = least critical, e.g. IoT Cam). Simulated traffic only.</div>",
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# 11. Live Telemetry + Incident Blackbox
# ------------------------------------------------------------------
st.markdown("<hr/>", unsafe_allow_html=True)
left, right = st.columns([3, 2])
with left:
    st.markdown(f"### 📡 LIVE TELEMETRY // `{watch}`")
    mcols = st.columns(3)
    for col, lbl, val, norm in zip(mcols, LABELS, now, NORMAL):
        delta = f"{val / norm:.1f}× baseline" if val > 0 else "OFFLINE"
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
    st.caption(f"SIGNAL: {LABELS[chart_idx]}")
    st.line_chart(hist, color="#00E676")

with right:
    st.markdown("### 🧾 INCIDENT BLACKBOX")
    if st.session_state.log:
        header = f"DOOM - BACHALE // INCIDENT REPORT\nOPERATOR: {st.session_state.operator}\n" + ("-" * 42) + "\n"
        report = header + "\n".join(st.session_state.log)
        st.code(report, language="text")
        st.download_button(
            "⬇ EXPORT INCIDENT LOG",
            data=report,
            file_name="doom_bachale_incident_log.txt",
            mime="text/plain",
            use_container_width=True,
        )
    else:
        st.caption("No incidents yet. Click LAUNCH ATTACK in the sidebar to simulate an attack.")