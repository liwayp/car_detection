import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
from streamlit_autorefresh import st_autorefresh
import datetime
import os

# ─────────────────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────────────────

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

# ─────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────

st.set_page_config(
    page_title="ASSBI · Surveillance Intelligence",
    layout="wide",
    page_icon="🎯",
    initial_sidebar_state="expanded"
)

st_autorefresh(interval=10000, key="refresh")

# ─────────────────────────────────────────────────────────
# DESIGN SYSTEM — Modern Glassmorphism UI
# ─────────────────────────────────────────────────────────

st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">

<style>

:root {
  --bg-primary: #0a0a0f;
  --bg-secondary: #12121a;
  --bg-tertiary: #1a1a25;
  --bg-card: rgba(18, 18, 26, 0.6);
  --bg-card-hover: rgba(26, 26, 37, 0.8);
  
  --border-subtle: rgba(255, 255, 255, 0.06);
  --border-medium: rgba(255, 255, 255, 0.1);
  --border-strong: rgba(255, 255, 255, 0.15);
  
  --text-primary: #ffffff;
  --text-secondary: #b4b4c0;
  --text-tertiary: #6b6b7b;
  --text-muted: #4a4a5a;
  
  --accent-primary: #8b5cf6;
  --accent-secondary: #a78bfa;
  --accent-tertiary: #c4b5fd;
  --accent-glow: rgba(139, 92, 246, 0.15);
  --accent-glow-strong: rgba(139, 92, 246, 0.3);
  
  --success: #10b981;
  --success-bg: rgba(16, 185, 129, 0.1);
  --success-border: rgba(16, 185, 129, 0.2);
  
  --warning: #f59e0b;
  --warning-bg: rgba(245, 158, 11, 0.1);
  --warning-border: rgba(245, 158, 11, 0.2);
  
  --danger: #ef4444;
  --danger-bg: rgba(239, 68, 68, 0.1);
  --danger-border: rgba(239, 68, 68, 0.2);
  
  --info: #3b82f6;
  --info-bg: rgba(59, 130, 246, 0.1);
  --info-border: rgba(59, 130, 246, 0.2);
  
  --radius-sm: 8px;
  --radius-md: 12px;
  --radius-lg: 16px;
  --radius-xl: 20px;
  
  --shadow-sm: 0 2px 8px rgba(0, 0, 0, 0.3);
  --shadow-md: 0 4px 16px rgba(0, 0, 0, 0.4);
  --shadow-lg: 0 8px 32px rgba(0, 0, 0, 0.5);
  --shadow-glow: 0 0 40px var(--accent-glow);
}

*, *::before, *::after { 
  box-sizing: border-box; 
  margin: 0; 
  padding: 0; 
}

html, body, [class*="css"], .stApp {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
  background: var(--bg-primary) !important;
  color: var(--text-primary) !important;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* Animated background gradient */
.stApp::before {
  content: '';
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: 
    radial-gradient(ellipse at 20% 20%, rgba(139, 92, 246, 0.08) 0%, transparent 50%),
    radial-gradient(ellipse at 80% 80%, rgba(59, 130, 246, 0.06) 0%, transparent 50%),
    radial-gradient(ellipse at 50% 50%, rgba(16, 185, 129, 0.04) 0%, transparent 70%);
  pointer-events: none;
  z-index: -1;
}

/* Custom scrollbar */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { 
  background: var(--border-medium); 
  border-radius: 3px; 
  transition: background 0.2s;
}
::-webkit-scrollbar-thumb:hover { background: var(--border-strong); }

/* ════════════════════════════════════════
   SIDEBAR — Premium Navigation
════════════════════════════════════════ */

section[data-testid="stSidebar"] {
  background: var(--bg-secondary) !important;
  border-right: 1px solid var(--border-subtle) !important;
  min-width: 260px !important;
  max-width: 260px !important;
  padding-top: 0 !important;
  backdrop-filter: blur(20px);
}

section[data-testid="stSidebar"] > div {
  background: var(--bg-secondary) !important;
  padding-top: 0 !important;
}

/* Logo & Brand */
.sb-header {
  padding: 24px 20px 20px;
  border-bottom: 1px solid var(--border-subtle);
  margin-bottom: 8px;
}

.sb-brand {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.sb-logo {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, var(--accent-primary) 0%, var(--info) 100%);
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  font-weight: 700;
  color: white;
  box-shadow: var(--shadow-glow);
  flex-shrink: 0;
}

.sb-title {
  font-family: 'Inter', sans-serif;
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: -0.02em;
  line-height: 1;
}

.sb-subtitle {
  font-size: 10px;
  color: var(--text-tertiary);
  letter-spacing: 0.08em;
  text-transform: uppercase;
  font-weight: 500;
  margin-top: 4px;
}

/* Status indicator */
.sb-status {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: var(--success-bg);
  border: 1px solid var(--success-border);
  border-radius: var(--radius-sm);
}

.sb-status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--success);
  animation: pulse 2s ease-in-out infinite;
  flex-shrink: 0;
}

@keyframes pulse {
  0%, 100% { opacity: 1; box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.4); }
  50% { opacity: 0.8; box-shadow: 0 0 0 6px rgba(16, 185, 129, 0); }
}

.sb-status-text {
  font-size: 11px;
  color: var(--success);
  font-weight: 500;
}

/* Navigation */
.sb-nav-section {
  font-size: 10px;
  font-weight: 600;
  color: var(--text-muted);
  letter-spacing: 0.1em;
  text-transform: uppercase;
  padding: 16px 20px 8px;
}

/* Custom radio buttons for navigation */
section[data-testid="stSidebar"] .stRadio > div {
  padding: 0 12px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

section[data-testid="stSidebar"] .stRadio label {
  font-family: 'Inter', sans-serif !important;
  font-size: 13px !important;
  font-weight: 400 !important;
  color: var(--text-secondary) !important;
  padding: 10px 12px !important;
  border-radius: var(--radius-sm) !important;
  margin: 0 !important;
  border: 1px solid transparent !important;
  cursor: pointer !important;
  display: flex !important;
  align-items: center !important;
  gap: 10px !important;
  transition: all 0.15s ease !important;
}

section[data-testid="stSidebar"] .stRadio label:hover {
  color: var(--text-primary) !important;
  background: var(--bg-tertiary) !important;
  border-color: var(--border-subtle) !important;
}

section[data-testid="stSidebar"] .stRadio [aria-checked="true"] label {
  color: var(--accent-primary) !important;
  background: var(--accent-glow) !important;
  border-color: var(--accent-glow-strong) !important;
  font-weight: 500 !important;
}

/* Hide default radio elements */
section[data-testid="stSidebar"] .stRadio > label { display: none !important; }
section[data-testid="stSidebar"] .stRadio input[type="radio"] { display: none !important; }
section[data-testid="stSidebar"] .stRadio svg { display: none !important; }

/* Sidebar footer */
.sb-footer {
  padding: 16px 20px;
  border-top: 1px solid var(--border-subtle);
  margin-top: 12px;
}

.sb-endpoint {
  font-family: 'JetBrains Mono', monospace;
  font-size: 10px;
  color: var(--text-muted);
  word-break: break-all;
  padding: 8px 10px;
  background: var(--bg-tertiary);
  border-radius: var(--radius-sm);
  border: 1px solid var(--border-subtle);
}

/* ════════════════════════════════════════
   TOP BAR
════════════════════════════════════════ */

.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 4px 24px;
  margin-bottom: 28px;
  background: var(--bg-card);
  backdrop-filter: blur(20px);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  padding: 16px 20px;
}

.topbar-left { display: flex; flex-direction: column; gap: 4px; }

.topbar-page {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: -0.02em;
  line-height: 1;
}

.topbar-desc {
  font-size: 13px;
  color: var(--text-tertiary);
  font-weight: 400;
}

.topbar-right { display: flex; align-items: center; gap: 10px; }

.chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: var(--radius-sm);
  font-size: 11px;
  font-weight: 500;
  border: 1px solid var(--border-medium);
  background: var(--bg-tertiary);
  color: var(--text-secondary);
  font-family: 'JetBrains Mono', monospace;
}

.chip-live {
  background: var(--success-bg);
  border-color: var(--success-border);
  color: var(--success);
}

.chip-live::before {
  content: '';
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--success);
  animation: pulse 2s ease-in-out infinite;
}

/* ════════════════════════════════════════
   KPI CARDS
════════════════════════════════════════ */

.kpi-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 16px;
  margin-bottom: 28px;
}

.kpi {
  background: var(--bg-card);
  backdrop-filter: blur(20px);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  padding: 24px;
  position: relative;
  overflow: hidden;
  transition: all 0.2s ease;
}

.kpi:hover { 
  border-color: var(--border-medium);
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.kpi-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}

.kpi-icon {
  width: 44px;
  height: 44px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  border: 1px solid var(--border-medium);
  background: var(--bg-tertiary);
}

.kpi-badge {
  font-size: 10px;
  font-weight: 600;
  padding: 4px 10px;
  border-radius: 6px;
  font-family: 'JetBrains Mono', monospace;
  letter-spacing: 0.05em;
  text-transform: uppercase;
}

.kpi-badge-success { 
  background: var(--success-bg); 
  color: var(--success); 
  border: 1px solid var(--success-border); 
}

.kpi-badge-info { 
  background: var(--info-bg); 
  color: var(--info); 
  border: 1px solid var(--info-border); 
}

.kpi-badge-warning { 
  background: var(--warning-bg); 
  color: var(--warning); 
  border: 1px solid var(--warning-border); 
}

.kpi-value {
  font-size: 42px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1;
  letter-spacing: -0.03em;
  margin-bottom: 6px;
}

.kpi-label {
  font-size: 13px;
  color: var(--text-tertiary);
  font-weight: 400;
}

.kpi-glow {
  position: absolute;
  bottom: -30px;
  right: -30px;
  width: 100px;
  height: 100px;
  border-radius: 50%;
  opacity: 0.08;
  filter: blur(30px);
}

/* ════════════════════════════════════════
   SECTION HEADERS
════════════════════════════════════════ */

.section-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 32px 0 16px;
}

.section-title {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-tertiary);
  text-transform: uppercase;
  letter-spacing: 0.1em;
  white-space: nowrap;
}

.section-line {
  flex: 1;
  height: 1px;
  background: var(--border-subtle);
}

/* ════════════════════════════════════════
   CARDS
════════════════════════════════════════ */

.card {
  background: var(--bg-card);
  backdrop-filter: blur(20px);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  padding: 20px 24px;
  transition: all 0.2s ease;
}

.card:hover {
  border-color: var(--border-medium);
}

/* ════════════════════════════════════════
   STATUS PILLS
════════════════════════════════════════ */

.status-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 12px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 500;
  letter-spacing: 0.02em;
}

.status-pill::before { 
  content: '';
  width: 6px;
  height: 6px;
  border-radius: 50%;
}

.status-active { 
  color: var(--success);  
  background: var(--success-bg); 
  border: 1px solid var(--success-border); 
}

.status-active::before { background: var(--success); }

.status-inactive { 
  color: var(--danger);     
  background: var(--danger-bg);          
  border: 1px solid var(--danger-border); 
}

.status-inactive::before { background: var(--danger); }

.status-maintenance { 
  color: var(--warning);   
  background: var(--warning-bg);        
  border: 1px solid var(--warning-border); 
}

.status-maintenance::before { background: var(--warning); }

/* ════════════════════════════════════════
   CAMERA ROWS
════════════════════════════════════════ */

.cam-row {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 20px;
  background: var(--bg-card);
  backdrop-filter: blur(20px);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  margin-bottom: 10px;
  transition: all 0.15s ease;
}

.cam-row:hover {
  border-color: var(--border-medium);
  background: var(--bg-card-hover);
  transform: translateX(4px);
}

.cam-icon {
  width: 48px;
  height: 48px;
  border-radius: var(--radius-md);
  background: linear-gradient(135deg, var(--accent-glow) 0%, var(--info-bg) 100%);
  border: 1px solid var(--border-medium);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  flex-shrink: 0;
}

.cam-info { flex: 1; min-width: 0; }

.cam-name {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.cam-meta {
  font-family: 'JetBrains Mono', monospace;
  font-size: 11px;
  color: var(--text-tertiary);
  letter-spacing: 0.02em;
}

/* ════════════════════════════════════════
   FORM ELEMENTS
════════════════════════════════════════ */

.stTextInput input,
.stNumberInput input {
  background: var(--bg-tertiary) !important;
  border: 1px solid var(--border-medium) !important;
  border-radius: var(--radius-sm) !important;
  color: var(--text-primary) !important;
  font-family: 'Inter', sans-serif !important;
  font-size: 14px !important;
  padding: 12px 16px !important;
  transition: all 0.15s ease !important;
}

.stTextInput input:focus,
.stNumberInput input:focus {
  border-color: var(--accent-primary) !important;
  box-shadow: 0 0 0 3px var(--accent-glow) !important;
  outline: none !important;
}

.stTextInput input::placeholder { color: var(--text-muted) !important; }

.stTextInput label,
.stNumberInput label,
.stSelectbox label,
.stFileUploader label {
  font-family: 'Inter', sans-serif !important;
  font-size: 11px !important;
  font-weight: 600 !important;
  letter-spacing: 0.06em !important;
  text-transform: uppercase !important;
  color: var(--text-tertiary) !important;
  margin-bottom: 6px !important;
}

.stSelectbox > div > div {
  background: var(--bg-tertiary) !important;
  border: 1px solid var(--border-medium) !important;
  border-radius: var(--radius-sm) !important;
  color: var(--text-primary) !important;
  font-family: 'Inter', sans-serif !important;
  font-size: 14px !important;
}

/* ════════════════════════════════════════
   BUTTONS
════════════════════════════════════════ */

.stButton > button {
  background: var(--bg-tertiary) !important;
  border: 1px solid var(--border-medium) !important;
  color: var(--text-secondary) !important;
  border-radius: var(--radius-sm) !important;
  font-family: 'Inter', sans-serif !important;
  font-size: 13px !important;
  font-weight: 500 !important;
  padding: 10px 20px !important;
  width: auto !important;
  transition: all 0.15s ease !important;
}

.stButton > button:hover {
  background: var(--bg-card-hover) !important;
  border-color: var(--border-strong) !important;
  color: var(--text-primary) !important;
  transform: translateY(-1px);
}

.stButton > button:focus {
  box-shadow: 0 0 0 3px var(--accent-glow) !important;
  outline: none !important;
}

.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, var(--accent-primary) 0%, var(--info) 100%) !important;
  border-color: var(--accent-primary) !important;
  color: white !important;
  font-weight: 600 !important;
  box-shadow: var(--shadow-glow);
}

.stButton > button[kind="primary"]:hover {
  box-shadow: 0 0 30px var(--accent-glow-strong) !important;
  transform: translateY(-2px) !important;
}

/* ════════════════════════════════════════
   DATA TABLE
════════════════════════════════════════ */

[data-testid="stDataFrame"] {
  border: 1px solid var(--border-subtle) !important;
  border-radius: var(--radius-lg) !important;
  background: var(--bg-card) !important;
  backdrop-filter: blur(20px);
  overflow: hidden !important;
}

[data-testid="stDataFrame"] th {
  background: var(--bg-tertiary) !important;
  color: var(--text-tertiary) !important;
  font-family: 'Inter', sans-serif !important;
  font-size: 11px !important;
  font-weight: 600 !important;
  letter-spacing: 0.08em !important;
  text-transform: uppercase !important;
  border-bottom: 1px solid var(--border-subtle) !important;
}

[data-testid="stDataFrame"] td {
  background: var(--bg-card) !important;
  color: var(--text-secondary) !important;
  font-family: 'JetBrains Mono', monospace !important;
  font-size: 12px !important;
  border-bottom: 1px solid var(--border-subtle) !important;
}

/* ════════════════════════════════════════
   ALERTS
════════════════════════════════════════ */

.stAlert {
  background: var(--bg-card) !important;
  border: 1px solid var(--border-subtle) !important;
  border-left: 3px solid var(--accent-primary) !important;
  border-radius: var(--radius-md) !important;
  font-family: 'Inter', sans-serif !important;
  font-size: 13px !important;
  color: var(--text-secondary) !important;
  backdrop-filter: blur(20px);
}

/* ════════════════════════════════════════
   EXPANDERS
════════════════════════════════════════ */

[data-testid="stExpander"] {
  background: var(--bg-card) !important;
  border: 1px solid var(--border-subtle) !important;
  border-radius: var(--radius-md) !important;
  backdrop-filter: blur(20px);
}

[data-testid="stExpander"] summary {
  font-family: 'Inter', sans-serif !important;
  font-size: 13px !important;
  color: var(--text-secondary) !important;
  font-weight: 500 !important;
}

/* ════════════════════════════════════════
   METRIC
════════════════════════════════════════ */

[data-testid="stMetric"] {
  background: var(--bg-card) !important;
  border: 1px solid var(--border-subtle) !important;
  border-radius: var(--radius-md) !important;
  padding: 16px 20px !important;
  backdrop-filter: blur(20px);
}

[data-testid="stMetricLabel"] {
  font-family: 'Inter', sans-serif !important;
  font-size: 11px !important;
  font-weight: 600 !important;
  letter-spacing: 0.06em !important;
  color: var(--text-tertiary) !important;
  text-transform: uppercase !important;
}

[data-testid="stMetricValue"] {
  font-size: 32px !important;
  font-weight: 700 !important;
  color: var(--text-primary) !important;
  letter-spacing: -0.02em !important;
}

/* ════════════════════════════════════════
   VIDEO PLACEHOLDER
════════════════════════════════════════ */

.vid-ph {
  background: var(--bg-card);
  backdrop-filter: blur(20px);
  border: 1px dashed var(--border-medium);
  border-radius: var(--radius-lg);
  padding: 80px 40px;
  text-align: center;
  color: var(--text-tertiary);
  font-size: 12px;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

.vid-icon { font-size: 36px; margin-bottom: 16px; opacity: 0.2; }

/* ════════════════════════════════════════
   MISC
════════════════════════════════════════ */

.stCaption {
  font-family: 'JetBrains Mono', monospace !important;
  font-size: 10px !important;
  color: var(--text-muted) !important;
  letter-spacing: 0.04em !important;
}

hr {
  border: none !important;
  border-top: 1px solid var(--border-subtle) !important;
  margin: 24px 0 !important;
}

/* Chat message styling */
.stChatMessage {
  background: var(--bg-card) !important;
  border: 1px solid var(--border-subtle) !important;
  border-radius: var(--radius-md) !important;
  backdrop-filter: blur(20px);
}

</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────
# PLOTLY THEME
# ─────────────────────────────────────────────────────────

PLOT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(18, 18, 26, 0.8)",
    font=dict(family="Inter, sans-serif", color="#6b6b7b", size=11),
    margin=dict(l=10, r=10, t=40, b=10),
    xaxis=dict(
        gridcolor="rgba(255,255,255,0.04)", 
        linecolor="rgba(255,255,255,0.06)", 
        zeroline=False, 
        tickfont=dict(color="#6b6b7b", size=10)
    ),
    yaxis=dict(
        gridcolor="rgba(255,255,255,0.04)", 
        linecolor="rgba(255,255,255,0.06)", 
        zeroline=False, 
        tickfont=dict(color="#6b6b7b", size=10)
    ),
    title_font=dict(family="Inter, sans-serif", size=13, color="#b4b4c0", weight=600),
)

# ─────────────────────────────────────────────────────────
# API HELPERS
# ─────────────────────────────────────────────────────────

def fetch(endpoint):
    """GET request — returns list or dict."""
    try:
        url = f"{API_URL}/{endpoint.strip('/')}/"
        r = requests.get(url, timeout=5)
        if r.status_code == 200:
            return r.json()
        st.warning(f"[{r.status_code}] {url}")
        return []
    except Exception as e:
        st.error(f"Backend offline: {e}")
        return []


def post_query(endpoint, params: dict):
    """POST with query params (cities, streets)."""
    try:
        url = f"{API_URL}/{endpoint.strip('/')}/"
        r = requests.post(url, params=params, timeout=10)
        return r
    except Exception as e:
        st.error(f"POST error: {e}")
        return None


def post_form(endpoint, data: dict, files=None):
    """POST with form data (locations, cameras)."""
    try:
        url = f"{API_URL}/{endpoint.strip('/')}/"
        r = requests.post(url, data=data, files=files, timeout=30)
        return r
    except Exception as e:
        st.error(f"POST error: {e}")
        return None


# ─────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("""
    <div class="sb-header">
        <div class="sb-brand">
            <div class="sb-logo">🎯</div>
            <div>
                <div class="sb-title">ASSBI</div>
                <div class="sb-subtitle">Surveillance Intelligence</div>
            </div>
        </div>
        <div class="sb-status">
            <div class="sb-status-dot"></div>
            <span class="sb-status-text">All systems operational</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sb-nav-section">Navigation</div>', unsafe_allow_html=True)

    menu = st.radio(
        "nav",
        ["📊 Dashboard", "🌍 Locations", "📍 Points", "📹 Cameras", "📡 Live Feed", "📈 Traffic Logs", "💬 Chatbot"],
        label_visibility="collapsed"
    )

    st.markdown('<div class="sb-nav-section" style="margin-top:16px;">Tools</div>', unsafe_allow_html=True)

    with st.expander("🔍 Backend Probe"):
        if st.button("Ping API", use_container_width=True):
            try:
                r = requests.get(f"{API_URL}/cameras/", timeout=5)
                st.success(f"HTTP {r.status_code}")
                try:
                    st.json(r.json())
                except Exception:
                    st.text(r.text)
            except Exception as e:
                st.error(str(e))

    st.markdown(f"""
    <div class="sb-footer">
        <div class="sb-endpoint">API: {API_URL}</div>
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────
# PAGE HEADER HELPER
# ─────────────────────────────────────────────────────────

ts = datetime.datetime.now().strftime("%b %d, %Y  %H:%M")

PAGE_META = {
    "📊 Dashboard":    ("Dashboard",     "Real-time surveillance overview"),
    "🌍 Locations":    ("Locations",     "Manage cities and street registry"),
    "📍 Points":       ("Points",        "Configure monitoring points"),
    "📹 Cameras":      ("Cameras",       "Deploy and manage camera fleet"),
    "📡 Live Feed":    ("Live Feed",     "YOLO-annotated vehicle detection stream"),
    "📈 Traffic Logs": ("Traffic Logs",  "Vehicle detection logs and analytics"),
    "💬 Chatbot":      ("Chatbot",       "AI assistant for data queries"),
}

title, desc = PAGE_META.get(menu, ("ASSBI", ""))

st.markdown(f"""
<div class="topbar">
    <div class="topbar-left">
        <div class="topbar-page">{title}</div>
        <div class="topbar-desc">{desc}</div>
    </div>
    <div class="topbar-right">
        <div class="chip">{ts}</div>
        <div class="chip chip-live">Live</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────
# DASHBOARD
# ─────────────────────────────────────────────────────────

if menu == "📊 Dashboard":

    cameras   = fetch("cameras")
    locations = fetch("locations")
    streets   = fetch("streets")
    cities    = fetch("cities")

    active_c  = len([c for c in cameras if c.get("status") == "active"])
    inactive_c = len([c for c in cameras if c.get("status") == "inactive"])
    maint_c = len([c for c in cameras if c.get("status") == "maintenance"])

    st.markdown(f"""
    <div class="kpi-grid">
        <div class="kpi">
            <div class="kpi-header">
                <div class="kpi-icon">📹</div>
                <span class="kpi-badge kpi-badge-info">Fleet</span>
            </div>
            <div class="kpi-value">{len(cameras)}</div>
            <div class="kpi-label">Total cameras deployed</div>
            <div class="kpi-glow" style="background:#3b82f6;"></div>
        </div>
        <div class="kpi">
            <div class="kpi-header">
                <div class="kpi-icon">🟢</div>
                <span class="kpi-badge kpi-badge-success">Online</span>
            </div>
            <div class="kpi-value">{active_c}</div>
            <div class="kpi-label">Active feeds</div>
            <div class="kpi-glow" style="background:#10b981;"></div>
        </div>
        <div class="kpi">
            <div class="kpi-header">
                <div class="kpi-icon">🌍</div>
                <span class="kpi-badge kpi-badge-warning">Network</span>
            </div>
            <div class="kpi-value">{len(cities)}</div>
            <div class="kpi-label">Cities monitored</div>
            <div class="kpi-glow" style="background:#f59e0b;"></div>
        </div>
        <div class="kpi">
            <div class="kpi-header">
                <div class="kpi-icon">📍</div>
                <span class="kpi-badge kpi-badge-info">Points</span>
            </div>
            <div class="kpi-value">{len(locations)}</div>
            <div class="kpi-label">Monitoring points</div>
            <div class="kpi-glow" style="background:#8b5cf6;"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Charts ──
    if cameras:
        st.markdown('<div class="section-header"><div class="section-title">Fleet Analytics</div><div class="section-line"></div></div>', unsafe_allow_html=True)

        c1, c2 = st.columns(2)

        with c1:
            status_counts = {}
            for cam in cameras:
                s = cam.get("status", "unknown")
                status_counts[s] = status_counts.get(s, 0) + 1

            fig = go.Figure(go.Bar(
                x=list(status_counts.keys()),
                y=list(status_counts.values()),
                marker_color=["#10b981" if k == "active" else "#ef4444" if k == "inactive" else "#f59e0b"
                              for k in status_counts.keys()],
                marker_line_color="rgba(0,0,0,0.3)",
                marker_line_width=1,
            ))
            fig.update_layout(title="Camera Status Breakdown", **PLOT)
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            loc_map = {l["location_id"]: l["name"] for l in locations} if locations else {}
            loc_counts = {}
            for cam in cameras:
                lid = cam.get("location_id")
                label = loc_map.get(lid, f"Loc {lid}")
                loc_counts[label] = loc_counts.get(label, 0) + 1

            if loc_counts:
                fig2 = go.Figure(go.Bar(
                    x=list(loc_counts.keys()),
                    y=list(loc_counts.values()),
                    marker_color="#8b5cf6",
                    marker_line_color="rgba(0,0,0,0.3)",
                    marker_line_width=1,
                ))
                fig2.update_layout(title="Cameras per Location", **PLOT)
                st.plotly_chart(fig2, use_container_width=True)

    # ── Quick stats row ──
    st.markdown('<div class="section-header"><div class="section-title">Infrastructure</div><div class="section-line"></div></div>', unsafe_allow_html=True)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("🌍 Cities", len(cities))
    m2.metric("🛣️ Streets", len(streets))
    m3.metric("📍 Locations", len(locations))
    m4.metric("⚠️ Inactive", inactive_c)

# ─────────────────────────────────────────────────────────
# LOCATIONS  (cities + streets)
# ─────────────────────────────────────────────────────────

elif menu == "🌍 Locations":

    st.markdown('<div class="section-header"><div class="section-title">Register City</div><div class="section-line"></div></div>', unsafe_allow_html=True)

    with st.form("city_form", clear_on_submit=True):
        col1, col2 = st.columns([3, 1])
        with col1:
            city_name = st.text_input("City name", placeholder="e.g. Tashkent")
        with col2:
            st.markdown("<div style='padding-top:24px;'></div>", unsafe_allow_html=True)
            submitted = st.form_submit_button("Add City", type="primary", use_container_width=True)
        
        if submitted:
            if not city_name.strip():
                st.warning("City name is required.")
            else:
                res = post_query("cities", {"name": city_name.strip()})
                if res and res.status_code in [200, 201]:
                    st.success(f"✅ '{city_name}' registered successfully.")
                    st.rerun()
                elif res:
                    st.error(f"[{res.status_code}] {res.text}")

    st.markdown('<div class="section-header"><div class="section-title">Register Street</div><div class="section-line"></div></div>', unsafe_allow_html=True)

    cities   = fetch("cities")
    city_map = {c["name"]: c["city_id"] for c in cities} if cities else {}

    if not city_map:
        st.info("No cities yet — register one above first.")
    else:
        with st.form("street_form", clear_on_submit=True):
            col1, col2, col3 = st.columns([2, 2, 1])
            with col1:
                street_name = st.text_input("Street name", placeholder="e.g. Amir Temur St.")
            with col2:
                selected_city = st.selectbox("City", list(city_map.keys()))
            with col3:
                st.markdown("<div style='padding-top:24px;'></div>", unsafe_allow_html=True)
                submitted = st.form_submit_button("Add Street", type="primary", use_container_width=True)
            
            if submitted:
                if not street_name.strip():
                    st.warning("Street name is required.")
                else:
                    res = post_query("streets", {
                        "name": street_name.strip(),
                        "city_id": city_map[selected_city]
                    })
                    if res and res.status_code in [200, 201]:
                        st.success(f"✅ '{street_name}' registered successfully.")
                        st.rerun()
                    elif res:
                        st.error(f"[{res.status_code}] {res.text}")

    st.markdown('<div class="section-header"><div class="section-title">Directory</div><div class="section-line"></div></div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.caption("🌍 CITIES")
        st.dataframe(pd.DataFrame(fetch("cities")), use_container_width=True, hide_index=True)
    with c2:
        st.caption("🛣️ STREETS")
        st.dataframe(pd.DataFrame(fetch("streets")), use_container_width=True, hide_index=True)

# ─────────────────────────────────────────────────────────
# POINTS  (locations)
# ─────────────────────────────────────────────────────────

elif menu == "📍 Points":

    st.markdown('<div class="section-header"><div class="section-title">Add Monitoring Point</div><div class="section-line"></div></div>', unsafe_allow_html=True)

    streets    = fetch("streets")
    street_map = {s["name"]: s["street_id"] for s in streets} if streets else {}

    if not street_map:
        st.warning("No streets found — add streets first in Locations.")
    else:
        with st.form("loc_form", clear_on_submit=True):
            col1, col2, col3 = st.columns([2, 2, 1])
            with col1:
                loc_name = st.text_input("Point name", placeholder="e.g. Intersection A")
            with col2:
                sel_street = st.selectbox("Street", list(street_map.keys()))
            with col3:
                st.markdown("<div style='padding-top:24px;'></div>", unsafe_allow_html=True)
                submitted = st.form_submit_button("Add Point", type="primary", use_container_width=True)
            
            if submitted:
                if not loc_name.strip():
                    st.warning("Name required.")
                else:
                    res = post_form("locations", {
                        "name": loc_name.strip(),
                        "street_id": street_map[sel_street],
                    })
                    if res and res.status_code in [200, 201]:
                        st.success(f"✅ '{loc_name}' added successfully.")
                        st.rerun()
                    elif res:
                        st.error(f"[{res.status_code}] {res.text}")

    st.markdown('<div class="section-header"><div class="section-title">All Points</div><div class="section-line"></div></div>', unsafe_allow_html=True)

    locations = fetch("locations")
    if not locations:
        st.info("No monitoring points on record.")
    else:
        df = pd.DataFrame(locations)
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.markdown('<div class="section-header"><div class="section-title">Remove Point</div><div class="section-line"></div></div>', unsafe_allow_html=True)
        loc_del_map = {f"{l['name']} (ID:{l['location_id']})": l["location_id"] for l in locations}
        col1, col2 = st.columns([3, 1])
        with col1:
            sel_del = st.selectbox("Select point to delete", list(loc_del_map.keys()), key="del_loc")
        with col2:
            st.markdown("<div style='padding-top:24px;'></div>", unsafe_allow_html=True)
            if st.button("Delete", key="del_loc_btn", type="primary", use_container_width=True):
                try:
                    r = requests.delete(f"{API_URL}/locations/{loc_del_map[sel_del]}/", timeout=5)
                    if r.status_code in [200, 204]:
                        st.success("Point removed.")
                        st.rerun()
                    else:
                        st.error(f"[{r.status_code}] {r.text}")
                except Exception as e:
                    st.error(str(e))

# ─────────────────────────────────────────────────────────
# CAMERAS
# ─────────────────────────────────────────────────────────

elif menu == "📹 Cameras":

    st.markdown('<div class="section-header"><div class="section-title">Deploy Camera</div><div class="section-line"></div></div>', unsafe_allow_html=True)

    locations = fetch("locations")
    l_opts    = {f"{l['name']} (ID:{l['location_id']})": l["location_id"] for l in locations} if locations else {}

    if not l_opts:
        st.warning("No locations — add monitoring points first.")
    else:
        with st.form("cam_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                cam_name = st.text_input("Camera name", placeholder="e.g. CAM-001")
                status = st.selectbox("Status", ["active", "inactive", "maintenance"])
            with col2:
                sel_loc = st.selectbox("Location", list(l_opts.keys()))
                video_url = st.text_input("Stream URL (RTSP / HTTP / YouTube)", placeholder="rtsp://...")
            
            line_y = st.slider(
                "Detection Line Y Position",
                min_value=50,
                max_value=600,
                value=220,
                step=10,
                help="Vertical position of the counting line (0=top, 600=bottom). Adjust based on your camera angle."
            )
            
            uploaded = st.file_uploader("Upload MP4 (optional)", type=["mp4"])
            submitted = st.form_submit_button("Deploy Camera", type="primary")

            if submitted:
                if not cam_name.strip():
                    st.warning("Camera name required.")
                else:
                    form_data = {
                        "camera_name": cam_name.strip(),
                        "location_id": l_opts[sel_loc],
                        "status": status,
                        "video_url": video_url or "",
                        "line_y": str(line_y),
                    }
                    files = None
                    if uploaded:
                        files = {"video_file": (uploaded.name, uploaded.read(), "video/mp4")}

                    res = post_form("cameras", form_data, files=files)
                    if res and res.status_code in [200, 201]:
                        st.success("✅ Camera deployed successfully.")
                        st.rerun()
                    elif res:
                        st.error(f"[{res.status_code}] {res.text}")

    st.markdown('<div class="section-header"><div class="section-title">Camera Fleet</div><div class="section-line"></div></div>', unsafe_allow_html=True)

    cameras = fetch("cameras")
    if not cameras:
        st.info("No cameras deployed.")
    else:
        for cam in cameras:
            s = cam.get("status", "unknown")
            pc = {"active": "status-active", "inactive": "status-inactive", "maintenance": "status-maintenance"}.get(s, "status-maintenance")
            src = cam.get("video_url") or cam.get("video_file") or "—"
            line_y_val = cam.get("line_y", 220) or 220
            st.markdown(f"""
            <div class="cam-row">
                <div class="cam-icon">📹</div>
                <div class="cam-info">
                    <div class="cam-name">{cam.get('camera_name', 'Unknown')}</div>
                    <div class="cam-meta">ID: {cam.get('camera_id','—')} · Location: {cam.get('location_id','—')} · Line Y: {line_y_val} · Source: {src}</div>
                </div>
                <span class="status-pill {pc}">{s}</span>
            </div>
            """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────
# LIVE FEED
# ─────────────────────────────────────────────────────────

elif menu == "📡 Live Feed":

    cameras = fetch("cameras")
    if not cameras:
        st.warning("No cameras deployed.")
        st.stop()

    cam_map = {f"CAM·{c['camera_id']}  {c.get('camera_name', '')}": c for c in cameras}
    sel_name = st.selectbox("Select camera", list(cam_map.keys()))
    cam = cam_map[sel_name]
    cam_id = cam["camera_id"]
    source = cam.get("video_url") or cam.get("video_file")

    st.caption(
        f"Source: {source or 'not configured'} · Status: {cam.get('status','—')} · Location ID: {cam.get('location_id','—')}"
    )

    if not source:
        st.error("Camera source not configured — set a URL or upload an MP4 in the Cameras page.")
        st.stop()

    ws_base = API_URL.replace("https://", "wss://").replace("http://", "ws://")
    ws_url = f"{ws_base}/ws/stream/{cam_id}"

    col_b1, col_b2, _ = st.columns([1, 1, 5])
    with col_b1:
        show = st.button("▶ Show Stream", type="primary", use_container_width=True)
    with col_b2:
        hide = st.button("■ Hide", use_container_width=True)

    if "show_stream" not in st.session_state:
        st.session_state.show_stream = False
    if "stream_cam_id" not in st.session_state:
        st.session_state.stream_cam_id = None

    if show:
        st.session_state.show_stream = True
        st.session_state.stream_cam_id = cam_id
    if hide:
        st.session_state.show_stream = False
        st.session_state.stream_cam_id = None

    if st.session_state.show_stream and st.session_state.stream_cam_id == cam_id:

        st.components.v1.html(f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: transparent;
    font-family: 'Inter', 'Segoe UI', sans-serif;
    color: #ffffff;
  }}

  #wrapper {{
    position: relative;
    width: 100%;
    background: #12121a;
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 16px;
    overflow: hidden;
    min-height: 400px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.5);
  }}

  #feed {{
    width: 100%;
    display: block;
    border-radius: 16px;
  }}

  #placeholder {{
    width: 100%;
    min-height: 400px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    color: #6b6b7b;
    font-size: 12px;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    gap: 16px;
  }}
  #placeholder .icon {{ font-size: 36px; opacity: 0.2; }}

  #overlay {{
    position: absolute;
    top: 16px;
    left: 16px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    pointer-events: none;
  }}
  .chip {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(0,0,0,0.75);
    border: 1px solid rgba(139, 92, 246, 0.3);
    border-radius: 10px;
    padding: 8px 14px;
    font-size: 12px;
    font-weight: 500;
    color: #a78bfa;
    backdrop-filter: blur(10px);
    white-space: nowrap;
  }}
  .chip .lbl {{ color: #b4b4c0; font-weight: 400; font-size: 11px; }}
  .chip .num {{ font-variant-numeric: tabular-nums; font-size: 14px; font-weight: 600; }}

  #statusbar {{
    position: absolute;
    bottom: 0; left: 0; right: 0;
    background: rgba(0,0,0,0.65);
    border-top: 1px solid rgba(255,255,255,0.06);
    padding: 8px 16px;
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 11px;
    color: #6b6b7b;
    backdrop-filter: blur(6px);
    font-family: 'JetBrains Mono', monospace;
  }}
  #dot {{
    width: 7px; height: 7px;
    border-radius: 50%;
    background: #6b6b7b;
    flex-shrink: 0;
    transition: background 0.3s;
  }}
  #dot.live {{
    background: #10b981;
    animation: blink 2s ease-in-out infinite;
  }}
  @keyframes blink {{
    0%,100% {{ opacity:1; box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.4); }}
    50%      {{ opacity:.8; box-shadow: 0 0 0 6px rgba(16, 185, 129, 0); }}
  }}
  #fps {{ margin-left: auto; }}
</style>
</head>
<body>
<div id="wrapper">
  <div id="placeholder">
    <div class="icon">📡</div>
    Connecting to detection stream…
  </div>
  <img id="feed" style="display:none;" alt="YOLO stream" />
  <div id="overlay"></div>
  <div id="statusbar">
    <div id="dot"></div>
    <span id="status">Connecting · {ws_url}</span>
    <span id="fps"></span>
  </div>
</div>

<script>
  const WS_URL    = "{ws_url}";
  const feed      = document.getElementById('feed');
  const overlay   = document.getElementById('overlay');
  const dot       = document.getElementById('dot');
  const statusEl  = document.getElementById('status');
  const fpsEl     = document.getElementById('fps');
  const ph        = document.getElementById('placeholder');

  let frameCount = 0, lastTick = Date.now(), ws = null, retryTimer = null;

  function renderCounts(counts, total) {{
    overlay.innerHTML = '';

    if (counts && typeof counts === 'object') {{
      for (const [cls, n] of Object.entries(counts)) {{
        if (!n) continue;
        const c = document.createElement('div');
        c.className = 'chip';
        c.innerHTML = '<span class="lbl">' + cls + '</span><span class="num">' + n + '</span>';
        overlay.appendChild(c);
      }}
    }}
  }}

  function tick() {{
    frameCount++;
    const now = Date.now();
    if (now - lastTick >= 1000) {{
      fpsEl.textContent = frameCount + ' fps';
      frameCount = 0;
      lastTick = now;
    }}
  }}

  function connect() {{
    if (ws) {{ try {{ ws.close(); }} catch(_) {{}} }}

    ws = new WebSocket(WS_URL);

    ws.onopen = () => {{
      dot.classList.add('live');
      statusEl.textContent = 'Live · ' + WS_URL;
      if (retryTimer) {{ clearTimeout(retryTimer); retryTimer = null; }}
    }};

    ws.onmessage = (evt) => {{
      let data;
      try {{ data = JSON.parse(evt.data); }}
      catch {{ return; }}

      if (data.frame) {{
        feed.src = 'data:image/jpeg;base64,' + data.frame;
        if (ph.style.display !== 'none') {{
          ph.style.display  = 'none';
          feed.style.display = 'block';
        }}
      }}

      renderCounts(data.counts ?? {{}}, data.total ?? 0);
      tick();
    }};

    ws.onerror = () => {{
      dot.classList.remove('live');
      statusEl.textContent = 'Connection error — retrying…';
    }};

    ws.onclose = (evt) => {{
      dot.classList.remove('live');
      statusEl.textContent = 'Disconnected (code ' + evt.code + ') — reconnecting in 3 s…';
      fpsEl.textContent = '';
      retryTimer = setTimeout(connect, 3000);
    }};
  }}

  connect();
</script>
</body>
</html>
""", height=560, scrolling=False)

        st.caption(f"WebSocket stream · {ws_url} · YOLO vehicle detection active")

    else:
        st.markdown("""
        <div class="vid-ph">
            <div class="vid-icon">📡</div>
            Select a camera and press Show Stream
        </div>
        """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────
# TRAFFIC LOGS
# ─────────────────────────────────────────────────────────

elif menu == "📈 Traffic Logs":

    cameras = fetch("cameras")
    cam_id_map = {f"CAM·{c['camera_id']}  {c.get('camera_name', '')}": c["camera_id"] for c in cameras} if cameras else {}

    stats_raw = fetch("traffic-logs/stats/total-cars")
    stats_data = stats_raw.get("data", []) if isinstance(stats_raw, dict) else []
    total_cars_all = sum(r.get("total_cars") or 0 for r in stats_data)

    logs_all = fetch("traffic-logs")
    logs_list = logs_all if isinstance(logs_all, list) else []

    st.markdown(f"""
    <div class="kpi-grid">
        <div class="kpi">
            <div class="kpi-header">
                <div class="kpi-icon">🚗</div>
                <span class="kpi-badge kpi-badge-success">All time</span>
            </div>
            <div class="kpi-value">{total_cars_all:,}</div>
            <div class="kpi-label">Total cars detected</div>
            <div class="kpi-glow" style="background:#10b981;"></div>
        </div>
        <div class="kpi">
            <div class="kpi-header">
                <div class="kpi-icon">📋</div>
                <span class="kpi-badge kpi-badge-info">Records</span>
            </div>
            <div class="kpi-value">{len(logs_list)}</div>
            <div class="kpi-label">Log entries (last 100)</div>
            <div class="kpi-glow" style="background:#3b82f6;"></div>
        </div>
        <div class="kpi">
            <div class="kpi-header">
                <div class="kpi-icon">📹</div>
                <span class="kpi-badge kpi-badge-warning">Cameras</span>
            </div>
            <div class="kpi-value">{len(stats_data)}</div>
            <div class="kpi-label">Cameras with detections</div>
            <div class="kpi-glow" style="background:#f59e0b;"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if stats_data:
        st.markdown('<div class="section-header"><div class="section-title">Cars per Camera</div><div class="section-line"></div></div>', unsafe_allow_html=True)
        cam_name_map = {c["camera_id"]: c.get("camera_name", f"CAM·{c['camera_id']}") for c in cameras} if cameras else {}
        labels = [cam_name_map.get(r["camera_id"], f"CAM·{r['camera_id']}") for r in stats_data]
        values = [r.get("total_cars") or 0 for r in stats_data]
        fig_cars = go.Figure(go.Bar(
            x=labels,
            y=values,
            marker_color="#8b5cf6",
            marker_line_color="rgba(0,0,0,0.3)",
            marker_line_width=1,
        ))
        fig_cars.update_layout(title="Total Cars Detected per Camera", **PLOT)
        st.plotly_chart(fig_cars, use_container_width=True)

    st.markdown('<div class="section-header"><div class="section-title">Browse Logs</div><div class="section-line"></div></div>', unsafe_allow_html=True)

    f1, f2, f3 = st.columns(3)
    with f1:
        sel_cam_filter = st.selectbox("Filter by camera", ["All cameras"] + list(cam_id_map.keys()), key="tl_cam_filter")
    with f2:
        from_dt = st.date_input("From date", value=None, key="tl_from")
    with f3:
        to_dt = st.date_input("To date", value=None, key="tl_to")

    params = {}
    if sel_cam_filter != "All cameras":
        params["camera_id"] = cam_id_map[sel_cam_filter]
    if from_dt:
        params["from_time"] = datetime.datetime.combine(from_dt, datetime.time.min).isoformat()
    if to_dt:
        params["to_time"] = datetime.datetime.combine(to_dt, datetime.time.max).isoformat()

    try:
        url = f"{API_URL}/traffic-logs/"
        r = requests.get(url, params=params, timeout=5)
        filtered_logs = r.json() if r.status_code == 200 else []
    except Exception:
        filtered_logs = []

    if not filtered_logs:
        st.info("No traffic logs match the current filter.")
    else:
        df_logs = pd.DataFrame(filtered_logs)
        st.dataframe(df_logs, use_container_width=True, hide_index=True)

        if "timestamp" in df_logs.columns and "cars_count" in df_logs.columns:
            st.markdown('<div class="section-header"><div class="section-title">Detection Timeline</div><div class="section-line"></div></div>', unsafe_allow_html=True)
            df_t = df_logs.copy()
            df_t["timestamp"] = pd.to_datetime(df_t["timestamp"], errors="coerce")
            df_t = df_t.dropna(subset=["timestamp"]).sort_values("timestamp")
            fig_t = go.Figure(go.Scatter(
                x=df_t["timestamp"],
                y=df_t["cars_count"],
                mode="lines+markers",
                line=dict(color="#8b5cf6", width=2),
                marker=dict(color="#8b5cf6", size=5),
                fill="tozeroy",
                fillcolor="rgba(139, 92, 246, 0.08)",
            ))
            fig_t.update_layout(title="Cars Detected Over Time", **PLOT)
            st.plotly_chart(fig_t, use_container_width=True)

    st.markdown('<div class="section-header"><div class="section-title">Create Log Entry</div><div class="section-line"></div></div>', unsafe_allow_html=True)

    if not cam_id_map:
        st.warning("No cameras found — deploy a camera first.")
    else:
        with st.form("tl_create_form", clear_on_submit=True):
            col1, col2, col3 = st.columns(3)
            with col1:
                tl_cam = st.selectbox("Camera", list(cam_id_map.keys()), key="tl_create_cam")
            with col2:
                tl_cars = st.number_input("Cars count", min_value=0, step=1, key="tl_cars")
            with col3:
                tl_ts = st.text_input("Timestamp (ISO, leave blank for now)", placeholder="2024-01-15T14:30:00", key="tl_ts")
            
            tl_submit = st.form_submit_button("Create Log", type="primary")
            
            if tl_submit:
                payload = {
                    "camera_id": cam_id_map[tl_cam],
                    "cars_count": int(tl_cars),
                }
                if tl_ts.strip():
                    payload["timestamp"] = tl_ts.strip()
                try:
                    res = requests.post(f"{API_URL}/traffic-logs/", json=payload, timeout=10)
                    if res.status_code in [200, 201]:
                        st.success("✅ Log entry created successfully.")
                        st.rerun()
                    else:
                        st.error(f"[{res.status_code}] {res.text}")
                except Exception as e:
                    st.error(str(e))

    if filtered_logs:
        st.markdown('<div class="section-header"><div class="section-title">Delete Log Entry</div><div class="section-line"></div></div>', unsafe_allow_html=True)
        del_map = {f"ID:{l['logs_id']}  cam·{l.get('camera_id','?')}  {l.get('timestamp','')[:16]}": l["logs_id"] for l in filtered_logs}
        col1, col2 = st.columns([3, 1])
        with col1:
            sel_del = st.selectbox("Select entry to delete", list(del_map.keys()), key="tl_del_sel")
        with col2:
            st.markdown("<div style='padding-top:24px;'></div>", unsafe_allow_html=True)
            if st.button("Delete", key="tl_del_btn", type="primary", use_container_width=True):
                try:
                    r = requests.delete(f"{API_URL}/traffic-logs/{del_map[sel_del]}/", timeout=5)
                    if r.status_code in [200, 204]:
                        st.success("Log entry deleted.")
                        st.rerun()
                    else:
                        st.error(f"[{r.status_code}] {r.text}")
                except Exception as e:
                    st.error(str(e))

# ─────────────────────────────────────────────────────────
# CHATBOT
# ─────────────────────────────────────────────────────────

elif menu == "💬 Chatbot":

    import json as _json

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    col_title, col_btn = st.columns([8, 1])
    with col_btn:
        if st.button("🗑 Clear", key="cb_clear"):
            st.session_state.chat_history = []
            st.rerun()

    st.markdown('<div class="section-header"><div class="section-title">Ask About Your Data</div><div class="section-line"></div></div>', unsafe_allow_html=True)

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_input = st.chat_input("e.g. Which camera detected the most cars? Any inactive cameras?")

    if user_input:
        with st.chat_message("user"):
            st.markdown(user_input)
        st.session_state.chat_history.append({"role": "user", "content": user_input})

        with st.chat_message("assistant"):
            with st.spinner("Fetching your data…"):

                try:
                    cameras_data   = fetch("cameras")   or []
                    locations_data = fetch("locations") or []
                    streets_data   = fetch("streets")   or []
                    cities_data    = fetch("cities")    or []
                    logs_data      = fetch("traffic-logs") or []
                    stats_raw      = fetch("traffic-logs/stats/total-cars")
                    stats_data     = stats_raw.get("data", []) if isinstance(stats_raw, dict) else []
                except Exception:
                    cameras_data = locations_data = streets_data = cities_data = logs_data = stats_data = []

                data_context = f"""
You are ASSBI Data Analyst. You ONLY analyze the surveillance data provided below.
Do not invent numbers. If data is empty, say so clearly.
Answer in a clear, concise way. Use bullet points or tables when helpful.

=== LIVE DATA SNAPSHOT ===

CAMERAS ({len(cameras_data)} total):
{_json.dumps(cameras_data, default=str, indent=2)[:3000]}

LOCATIONS ({len(locations_data)} total):
{_json.dumps(locations_data, default=str, indent=2)[:1000]}

STREETS ({len(streets_data)} total):
{_json.dumps(streets_data, default=str, indent=2)[:800]}

CITIES ({len(cities_data)} total):
{_json.dumps(cities_data, default=str, indent=2)[:500]}

TRAFFIC LOGS — last 100 entries ({len(logs_data)} shown):
{_json.dumps(logs_data, default=str, indent=2)[:4000]}

CARS TOTAL PER CAMERA:
{_json.dumps(stats_data, default=str, indent=2)[:1000]}
""".strip()

                try:
                    api_resp = requests.post(
                        f"{API_URL}/ai/chat",
                        json={
                            "message": user_input,
                            "context": {
                                "cameras": cameras_data,
                                "logs": logs_data,
                                "locations": locations_data,
                            }
                        },
                        timeout=60,
                    )

                    if api_resp.status_code == 200:
                        reply = api_resp.json()["reply"]
                        st.markdown(reply)
                        st.session_state.chat_history.append({"role": "assistant", "content": reply})
                    else:
                        err = api_resp.json()
                        st.error(f"API error [{api_resp.status_code}]: {err.get('error', {}).get('message', api_resp.text)}")

                except requests.exceptions.Timeout:
                    st.error("Request timed out.")
                except Exception as e:
                    st.error(f"Error: {e}")

    if not st.session_state.chat_history:
        st.markdown("""
        <div class="vid-ph" style="padding:40px;">
            <div class="vid-icon">💬</div>
            Ask anything — the AI reads your live cameras, locations, and traffic logs to answer.
        </div>
        """, unsafe_allow_html=True)
