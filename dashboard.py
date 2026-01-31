
import streamlit as st
import pandas as pd
import json
import os
import time
import re
from datetime import datetime

# -----------------------------------------------------------------------------
# DYNAMIC DASHBOARD ENGINE (OTOMATİK GÜNCELLEYİCİ)
# Bu script, backend'deki .py dosyalarında yapılan değişikliklere (log formatları)
# otomatik uyum sağlar. Manuel güncelleme gerektirmez.
# -----------------------------------------------------------------------------

st.set_page_config(
    page_title="MT5 Neural Command Center Ultimate",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Cyberpunk UI Styles
st.markdown("""
<style>
    .stApp > header {visibility: hidden;}
    .block-container {padding-top: 1rem; padding-bottom: 0rem;}
    .st-emotion-cache-1wmy9hl {display: none;} /* Loading overlay hack */
    
    .stApp { background-color: #050505; color: #00ff41; }
    
    .metric-card {
        background-color: #12141c; border: 1px solid #2a2f45;
        padding: 5px; border-radius: 6px; text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.5);
    }
    .log-terminal {
        background-color: #000000; color: #00ff00;
        font-family: 'Consolas', 'Courier New', monospace; font-size: 10px;
        padding: 5px; border-radius: 4px; height: 180px; overflow-y: auto;
        border: 1px solid #333; margin-bottom: 10px;
    }
    
    /* Dynamic Borders */
    .b-blue { border-top: 3px solid #00aaff; } 
    .b-pink { border-top: 3px solid #ff00ff; } 
    .b-purple { border-top: 3px solid #aa00ff; } 
    .b-cyan { border-top: 3px solid #00ffff; } 
    .b-gold { border-top: 3px solid #ffd700; } 
    .b-orange { border-top: 3px solid #ff5500; } 
    .b-white { border-top: 3px solid #ffffff; } 
    .b-twitter { border-top: 3px solid #1DA1F2; } 
    .b-binance { border-top: 3px solid #f3ba2f; }
    .b-green { border-top: 3px solid #00ff7f; }
    
    h3 { margin-bottom: 5px; font-size: 12px; color: #aaa; text-transform: uppercase; letter-spacing: 1px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    @media only screen and (max-width: 1400px) { h3 { font-size: 10px; } }
    ::-webkit-scrollbar { width: 8px; } ::-webkit-scrollbar-track { background: #111; } ::-webkit-scrollbar-thumb { background: #333; border-radius: 4px; }
</style>
""", unsafe_allow_html=True)

st.title("🧠 NEURAL COMMAND CENTER V4.0 [DYNAMIC ARCHITECTURE]")

# ----------------------------------------------------
# CONFIGURATION: MODÜL TANIMLARI
# Yeni bir modül eklerseniz, buraya eklemeniz yeterli.
# Dashboard otomatik olarak logları tarayıp kutusunu oluşturur.
# ----------------------------------------------------
MODULES = [
    {"id": "ai",       "title": "🧠 AI V3 (BRAIN)",          "keywords": ["AI V3", "AI:", "StrategyEvolver"], "color": "#00aaff", "border": "b-blue", "col": 0},
    {"id": "chaos",    "title": "🌀 CHAOS (FRACTAL)",        "keywords": ["CHAOS", "Fractal", "Entropy"],     "color": "#ff00ff", "border": "b-pink", "col": 1},
    {"id": "quantum",  "title": "⚛️ QUANTUM (PHYSICS)",      "keywords": ["QUANTUM", "Physics", "Kalman"],    "color": "#aa00ff", "border": "b-purple", "col": 2},
    
    {"id": "whale",    "title": "🐋 WHALE (INSTITUTIONAL)",  "keywords": ["WHALE", "Balina"],                 "color": "#00ffff", "border": "b-cyan", "col": 0},
    {"id": "smc",      "title": "🏛️ SMC (MARKET STRUCTURE)", "keywords": ["SMC", "Structure", "FVG"],         "color": "#ffd700", "border": "b-gold", "col": 1},
    {"id": "flow",     "title": "📊 ORDER FLOW (DEPTH)",     "keywords": ["ORDER FLOW", "CVD", "Delta", "FLOW"], "color": "#ff5500", "border": "b-orange", "col": 2},
    
    {"id": "news",     "title": "📰 NEWS (PREDICTIVE)",      "keywords": ["NEWS", "Haber", "Impulse"],        "color": "#ffffff", "border": "b-white", "col": 0},
    {"id": "social",   "title": "🐦 SOCIAL SENTIMENT",       "keywords": ["SOCIAL", "SOC", "Sentiment"],             "color": "#1DA1F2", "border": "b-twitter", "col": 1},
    {"id": "binance",  "title": "⚡ BINANCE ARBITRAGE",      "keywords": ["BINANCE", "Arbitrage"],            "color": "#f3ba2f", "border": "b-binance", "col": 2},
    
    # Yeni Ensemble Paneli (Burası dinamik olarak doluyor zaten)
    {"id": "ensemble", "title": "🧩 ENSEMBLE / COORDINATOR", "keywords": ["ENSEMBLE", "COORDINATOR", "Combined"], "color": "#00ff7f", "border": "b-green", "col": 0, "width": 2} 
]

# ----------------------------------------------------
# LAYOUT GENERATION
# ----------------------------------------------------

# Metrics Row
m1, m2, m3, m4 = st.columns(4)
metrics = [m1.empty(), m2.empty(), m3.empty(), m4.empty()]

st.markdown("<br>", unsafe_allow_html=True)

# Dynamic Grid
# Satır satır placeholder oluşturuyoruz
rows = []
placeholders = {}

# 1. Satır (AI, Chaos, Quantum)
r1c1, r1c2, r1c3 = st.columns(3)
rows.append([r1c1, r1c2, r1c3])

# 2. Satır (Whale, SMC, Flow)
r2c1, r2c2, r2c3 = st.columns(3)
rows.append([r2c1, r2c2, r2c3])

# 3. Satır (News, Social, Binance)
r3c1, r3c2, r3c3 = st.columns(3)
rows.append([r3c1, r3c2, r3c3])

# 4. Satır (Ensemble - Geniş)
r4c1, r4c2 = st.columns([2, 1])
rows.append([r4c1, r4c2]) # r4c2 will be active strategy

# Placeholder'ları map'le
idx_counter = 0
for mod in MODULES:
    if mod["id"] == "ensemble":
         placeholders[mod["id"]] = rows[3][0].empty()
    else:
        # Basit matematiksel yerleştirme
        row_idx = idx_counter // 3
        col_idx = idx_counter % 3
        if row_idx < 3:
            placeholders[mod["id"]] = rows[row_idx][col_idx].empty()
        idx_counter += 1

ph_active_strategy = rows[3][1].empty()
st.markdown("### 🌍 GLOBAL EXECUTION LOGS")
ph_global = st.empty()

# ----------------------------------------------------
# LOGIC
# ----------------------------------------------------

def read_log_generic(file_path, keywords, lines=15):
    """
    Evrensel Log Okuyucu.
    Dosya değişse bile, kelime bazlı tarama yaparak veri çeker.
    """
    if not os.path.exists(file_path): return ["Log yok..."]
    try:
        # Son 5000 satırı oku (performans için)
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            # Seek to end roughly to avoid reading massive files
            f.seek(0, 2)
            f_size = f.tell()
            f.seek(max(f_size - 100000, 0)) # Son 100KB oku
            all_lines = f.readlines()
            
            filtered = []
            for line in reversed(all_lines):
                # Herhangi bir keyword eşleşiyor mu?
                if any(k.lower() in line.lower() for k in keywords):
                    filtered.append(line.strip())
                if len(filtered) >= lines: break
            return filtered
    except Exception as e: return [f"Okuma hatası: {e}"]

def format_html(title, logs, border_class, text_color="#ccc"):
    html = ""
    for l in logs:
        color = text_color
        # Otomatik Renklendirme (Regex olmadan, hızlı string check)
        upper_l = l.upper()
        if "SINYAL" in upper_l or "BUY" in upper_l or "ALIŞ" in upper_l: color = "#00ff00"
        elif "SELL" in upper_l or "SATIŞ" in upper_l: color = "#ff0055" # Sell daha belirgin
        elif "ERROR" in upper_l or "HATA" in upper_l or "İPTAL" in upper_l or "BLOK" in upper_l: color = "#ff0000"
        elif "WARNING" in upper_l or "UYARI" in upper_l: color = "#ffaa00"
        
        # Timestamp ayırıcı
        parts = l.split(' - ')
        if len(parts) > 1:
            start = parts[0] # Tarih kısmı
            rest = " - ".join(parts[1:])
            # Sadece saati al (2026-01-16 21:00 -> 21:00)
            time_part = start.split(' ')[1] if ' ' in start else start
            html += f"<div style='color:{color}; margin-bottom:2px;'><span style='color:#555; font-size:9px;'>{time_part}</span> {rest}</div>"
        else:
            html += f"<div style='color:{color}; margin-bottom:2px;'>{l}</div>"
    
    return f"<h3>{title}</h3><div class='log-terminal {border_class}'>{html}</div>"

# ----------------------------------------------------
# MAIN LOOP
# ----------------------------------------------------
while True:
    # 1. Update Metrics (Stats)
    try:
        stats_file = "logs/strategy_stats_persistent.json"
        total_profit, win_rate, total_trades, best_strat = 0.0, 0.0, 0, "N/A"
        
        if os.path.exists(stats_file):
            with open(stats_file, 'r') as f:
                stats = json.load(f)
                total_wins = sum(s['wins'] for s in stats.values())
                total_trades = sum(s['trades'] for s in stats.values())
                total_profit = sum(s['profit'] for s in stats.values())
                win_rate = (total_wins / total_trades * 100) if total_trades > 0 else 0
                if stats: best_strat = max(stats.items(), key=lambda x: x[1]['profit'])[0]
                
        c_prof = "#00ff00" if total_profit >= 0 else "#ff0000"
        metrics[0].markdown(f"<div class='metric-card'><h3>NET PnL</h3><div style='color:{c_prof}; font-size:20px'>${total_profit:.2f}</div></div>", unsafe_allow_html=True)
        metrics[1].markdown(f"<div class='metric-card'><h3>WIN RATE</h3><div style='color:#00aaff; font-size:20px'>%{win_rate:.1f}</div></div>", unsafe_allow_html=True)
        metrics[2].markdown(f"<div class='metric-card'><h3>TRADES</h3><div style='font-size:20px'>{total_trades}</div></div>", unsafe_allow_html=True)
        metrics[3].markdown(f"<div class='metric-card'><h3>MVP AGENT</h3><div style='color:#ff00ff; font-size:20px'>{best_strat}</div></div>", unsafe_allow_html=True)
    except: pass

    # 2. Update Modules (Dynamic Loop)
    for mod in MODULES:
        if mod["id"] in placeholders:
            logs = read_log_generic("logs/main.log", mod["keywords"])
            html = format_html(mod["title"], logs, mod["border"], mod["color"])
            placeholders[mod["id"]].markdown(html, unsafe_allow_html=True)

    # 3. Active Strategy Panel
    ph_active_strategy.markdown("### 🏆 ACTIVE STRATEGY", unsafe_allow_html=True)
    ph_active_strategy.markdown(f"<div class='metric-card' style='height:180px; display:flex; align-items:center; justify-content:center; color:#00ff7f; font-size:24px; font-weight:bold;'>{best_strat}</div>", unsafe_allow_html=True)

    # 4. Global Logs
    glob_logs = read_log_generic("logs/execution.log", ["ORDER", "DEAL", "PROFIT", "LOSS", "ERROR", "İşlem"], 10)
    html_glob = ""
    for l in glob_logs:
        color = "#888888"
        if "PROFIT" in l or "Kar" in l: color = "#00ff00"
        if "LOSS" in l or "Zarar" in l: color = "#ff0000"
        if "ALIŞ" in l or "BUY" in l: color = "#00ff00"
        if "SATIŞ" in l or "SELL" in l: color = "#ff0055"
        html_glob += f"<div style='color:{color}; font-family:monospace;'>{l}</div>"
    ph_global.markdown(f"<div class='log-terminal' style='height:140px; border-top: 1px solid #444;'>{html_glob}</div>", unsafe_allow_html=True)

    time.sleep(1) # Refresh rate
