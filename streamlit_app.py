import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import time
import html as htmllib

st.set_page_config(
    page_title="ProTrader Intelligence Platform",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

def init_state():
    defaults = {
        "ready":        False,
        "results":      [],
        "messages":     [],
        "alarms":       [],
        "tickers_input":"AAPL, NVDA, TSLA",
        "portfolio":    [],
        "watchlist":    ["AAPL","NVDA","TSLA","MSFT","AMZN","GOOGL","META","AMD"],
        "wl_data":      {},
        "wl_loaded":    False,
        "market_results": [],
        "market_scanned": False,
        "risk_profile": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v
init_state()

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;600;700;800&display=swap');
html,body,.stApp,.stApp>div,[data-testid="stAppViewContainer"],[data-testid="stAppViewBlockContainer"],.main,.block-container,.stMarkdown,.element-container{background-color:#f1f5f9!important;color:#1a202c!important;font-family:'Inter',sans-serif!important;}
section[data-testid="stSidebar"]{background:#fff!important;border-right:1px solid #e2e8f0!important;}
section[data-testid="stSidebar"] *{color:#1a202c!important;background:transparent!important;}
section[data-testid="stSidebar"] .stButton>button{background:#1e3a8a!important;color:#fff!important;}
.stMarkdown p,.stMarkdown span{color:#1a202c!important;}
.pro-header{background:linear-gradient(135deg,#0f172a 0%,#1e3a8a 52%,#0284c7 100%);padding:28px 34px;border-radius:20px;text-align:center;margin-bottom:20px;box-shadow:0 8px 28px rgba(15,23,42,.18);}
.pro-header h1{color:#fff;font-size:30px;font-weight:800;margin:0 0 5px;letter-spacing:-.5px;}
.pro-header p{color:#bae6fd;font-size:13px;margin:0;}
.badges{display:flex;gap:7px;justify-content:center;margin-top:11px;flex-wrap:wrap;}
.badge{background:rgba(255,255,255,.14);color:#e0f2fe;padding:3px 12px;border-radius:20px;font-size:11px;font-weight:600;border:1px solid rgba(255,255,255,.22);}
.panel{background:#fff;border-radius:14px;padding:22px;border:1px solid #e2e8f0;box-shadow:0 1px 3px rgba(0,0,0,.05),0 4px 14px rgba(0,0,0,.04);margin-bottom:14px;}

/* ── TIMEFRAME SIGNAL CARDS ── */
.tf-grid{display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px;margin:14px 0;}
.tf-card{border-radius:16px;padding:18px 20px;border:1px solid #e2e8f0;background:#fff;box-shadow:0 2px 10px rgba(0,0,0,.05);}
.tf-card-buy{border-left:5px solid #16a34a;background:linear-gradient(135deg,#f0fdf4,#fff);}
.tf-card-sell{border-left:5px solid #dc2626;background:linear-gradient(135deg,#fff1f2,#fff);}
.tf-card-hold{border-left:5px solid #d97706;background:linear-gradient(135deg,#fffbeb,#fff);}
.tf-label{font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:.8px;color:#64748b;margin-bottom:8px;}
.tf-action-buy{font-size:18px;font-weight:800;color:#15803d;}
.tf-action-sell{font-size:18px;font-weight:800;color:#b91c1c;}
.tf-action-hold{font-size:18px;font-weight:800;color:#92400e;}
.tf-score{font-size:12px;color:#64748b;margin-top:4px;}
.tf-indicators{font-size:11px;color:#475569;margin-top:8px;line-height:1.7;}
.tf-fa{font-family:'Vazirmatn',Tahoma,sans-serif;font-size:13px;font-weight:600;direction:rtl;unicode-bidi:isolate;color:#334155;margin-top:4px;display:block;}

/* ── MARKET SCANNER ── */
.scanner-hero{background:linear-gradient(135deg,#0f172a,#1e3a8a,#0369a1);border-radius:18px;padding:26px 30px;margin-bottom:18px;color:#fff;}
.scanner-hero h2{font-size:22px;font-weight:800;margin:0 0 6px;}
.scanner-hero p{font-size:13px;color:#bae6fd;margin:0;}
.mkt-card{background:#fff;border-radius:14px;padding:16px 20px;border:1px solid #e2e8f0;margin-bottom:8px;box-shadow:0 1px 4px rgba(0,0,0,.05);display:flex;align-items:center;gap:16px;}
.mkt-rank{width:28px;height:28px;border-radius:50%;background:#1e3a8a;color:#fff;font-size:12px;font-weight:800;display:flex;align-items:center;justify-content:center;flex-shrink:0;}
.mkt-ticker{font-size:16px;font-weight:800;color:#0f172a;min-width:70px;}
.mkt-name{font-size:12px;color:#64748b;flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;}
.mkt-price{font-size:15px;font-weight:700;color:#0f172a;min-width:80px;text-align:right;}
.mkt-chg-up{color:#16a34a;font-size:13px;font-weight:700;min-width:70px;text-align:right;}
.mkt-chg-dn{color:#dc2626;font-size:13px;font-weight:700;min-width:70px;text-align:right;}
.mkt-sig{font-size:11px;padding:4px 10px;border-radius:8px;font-weight:700;white-space:nowrap;}
.mkt-sig-b{background:#dcfce7;color:#15803d;}
.mkt-sig-s{background:#fee2e2;color:#b91c1c;}
.mkt-sig-h{background:#fef3c7;color:#92400e;}
.mkt-score{font-size:12px;color:#64748b;min-width:55px;text-align:center;}
.mkt-sector{font-size:11px;background:#f1f5f9;color:#475569;padding:3px 8px;border-radius:6px;white-space:nowrap;}
.mkt-filter-bar{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px;}
.mkt-filter-chip{background:#fff;border:1px solid #e2e8f0;border-radius:20px;padding:5px 14px;font-size:12px;font-weight:600;color:#475569;cursor:pointer;}
.mkt-filter-chip-active{background:#1e3a8a;color:#fff;border-color:#1e3a8a;}
.sector-badge{display:inline-block;padding:3px 10px;border-radius:12px;font-size:11px;font-weight:700;}
.sector-tech{background:#dbeafe;color:#1d4ed8;}
.sector-health{background:#dcfce7;color:#166534;}
.sector-energy{background:#fef3c7;color:#92400e;}
.sector-finance{background:#f3e8ff;color:#7e22ce;}
.sector-consumer{background:#ffedd5;color:#9a3412;}
.sector-industrial{background:#e0f2fe;color:#075985;}
.sector-other{background:#f1f5f9;color:#475569;}

/* ── RISK ANALYZER ── */
.risk-hero{background:linear-gradient(135deg,#1e1b4b,#3730a3,#4f46e5);border-radius:18px;padding:26px 30px;margin-bottom:18px;color:#fff;}
.risk-hero h2{font-size:22px;font-weight:800;margin:0 0 6px;}
.risk-hero p{font-size:13px;color:#c7d2fe;margin:0;}
.risk-meter{background:#fff;border-radius:16px;padding:22px;border:1px solid #e2e8f0;box-shadow:0 2px 12px rgba(0,0,0,.06);margin-bottom:16px;}
.risk-profile-cons{background:linear-gradient(135deg,#f0fdf4,#dcfce7);border:2px solid #16a34a;border-radius:16px;padding:20px 24px;margin-bottom:14px;}
.risk-profile-mod{background:linear-gradient(135deg,#fffbeb,#fef3c7);border:2px solid #d97706;border-radius:16px;padding:20px 24px;margin-bottom:14px;}
.risk-profile-agg{background:linear-gradient(135deg,#fff1f2,#ffe4e6);border:2px solid #dc2626;border-radius:16px;padding:20px 24px;margin-bottom:14px;}
.risk-q{background:#fff;border:1px solid #e2e8f0;border-radius:13px;padding:18px 22px;margin-bottom:12px;box-shadow:0 1px 4px rgba(0,0,0,.04);}
.risk-q-title{font-size:14px;font-weight:700;color:#1e293b;margin-bottom:12px;}
.risk-q-fa{font-family:'Vazirmatn',Tahoma,sans-serif;font-size:13px;color:#475569;direction:rtl;unicode-bidi:isolate;display:block;margin-bottom:8px;}
.risk-bar-wrap{margin:8px 0;}
.risk-bar-track{background:#e2e8f0;border-radius:8px;height:10px;overflow:hidden;}
.risk-bar-cons{background:linear-gradient(90deg,#16a34a,#4ade80);height:100%;border-radius:8px;}
.risk-bar-mod{background:linear-gradient(90deg,#d97706,#fbbf24);height:100%;border-radius:8px;}
.risk-bar-agg{background:linear-gradient(90deg,#dc2626,#f87171);height:100%;border-radius:8px;}
.risk-rec-card{background:#fff;border-radius:13px;padding:18px 22px;border:1px solid #e2e8f0;margin-bottom:10px;box-shadow:0 1px 4px rgba(0,0,0,.04);}
.risk-rec-title{font-size:13px;font-weight:700;color:#1e3a8a;margin-bottom:6px;}
.risk-rec-body{font-size:13px;color:#334155;line-height:1.8;}
.risk-rec-fa{font-family:'Vazirmatn',Tahoma,sans-serif;font-size:13px;color:#475569;direction:rtl;unicode-bidi:isolate;text-align:right;line-height:2;margin-top:8px;padding-top:8px;border-top:1px solid #f1f5f9;}

/* ── ORIGINAL STYLES ── */
.sig-buy{background:linear-gradient(135deg,#f0fdf4,#dcfce7);border-left:6px solid #16a34a;border-radius:16px;padding:22px 26px;margin:10px 0;box-shadow:0 2px 10px rgba(22,163,74,.08);}
.sig-sell{background:linear-gradient(135deg,#fff1f2,#ffe4e6);border-left:6px solid #dc2626;border-radius:16px;padding:22px 26px;margin:10px 0;box-shadow:0 2px 10px rgba(220,38,38,.08);}
.sig-hold{background:linear-gradient(135deg,#fffbeb,#fef3c7);border-left:6px solid #d97706;border-radius:16px;padding:22px 26px;margin:10px 0;box-shadow:0 2px 10px rgba(217,119,6,.08);}
.sig-ticker{font-size:24px;font-weight:800;color:#0f172a;margin:0 0 3px;}
.sig-action-buy{color:#15803d;font-size:17px;font-weight:700;margin:0;}
.sig-action-sell{color:#b91c1c;font-size:17px;font-weight:700;margin:0;}
.sig-action-hold{color:#92400e;font-size:17px;font-weight:700;margin:0;}
.sig-meta{display:flex;gap:22px;margin-top:14px;flex-wrap:wrap;}
.sig-meta span{font-size:13px;color:#475569;font-weight:500;}
.sig-meta b{color:#1e293b;}
.chips{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0;}
.chip{background:#fff;border:1px solid #e2e8f0;border-radius:11px;padding:10px 16px;text-align:center;min-width:90px;box-shadow:0 1px 4px rgba(0,0,0,.04);}
.chip-lbl{font-size:10px;color:#64748b;font-weight:700;text-transform:uppercase;letter-spacing:.5px;margin-bottom:3px;}
.chip-val{font-size:19px;font-weight:800;color:#0f172a;}
.chip-sub{font-size:10px;color:#94a3b8;margin-top:2px;}
.sbar-track{background:#e2e8f0;border-radius:8px;height:9px;width:100%;margin-top:8px;overflow:hidden;}
.sbar-buy{background:linear-gradient(90deg,#16a34a,#4ade80);height:100%;border-radius:8px;}
.sbar-sell{background:linear-gradient(90deg,#dc2626,#f87171);height:100%;border-radius:8px;}
.sbar-hold{background:linear-gradient(90deg,#d97706,#fbbf24);height:100%;border-radius:8px;}
.adv-wrap{background:#fff;border-radius:18px;border:1px solid #e2e8f0;box-shadow:0 2px 18px rgba(0,0,0,.06);overflow:hidden;margin:14px 0;}
.adv-head{background:linear-gradient(135deg,#1e3a8a,#3b82f6);padding:16px 24px;display:flex;align-items:center;gap:12px;}
.adv-head-en{color:#fff;font-size:16px;font-weight:700;font-family:'Inter',sans-serif!important;direction:ltr;unicode-bidi:isolate;}
.adv-head-fa{color:#bfdbfe;font-size:13px;font-weight:500;font-family:'Vazirmatn',Tahoma,sans-serif!important;direction:rtl;unicode-bidi:isolate;display:block;margin-top:3px;}
.adv-body{display:grid;grid-template-columns:1fr 1fr;}
.adv-en{padding:22px 26px;border-right:1px solid #f0f4f8;font-family:'Inter',sans-serif!important;font-size:13.5px;line-height:1.85;color:#334155;direction:ltr!important;unicode-bidi:isolate!important;text-align:left!important;}
.adv-en *{font-family:'Inter',sans-serif!important;direction:ltr!important;}
.adv-en h4{font-size:11px;font-weight:700;color:#1e40af;text-transform:uppercase;letter-spacing:.6px;margin:0 0 7px;border-bottom:2px solid #dbeafe;padding-bottom:4px;}
.adv-en p{margin:0 0 16px;}
.adv-en strong{color:#1e293b;}
.adv-fa{padding:22px 26px;background:#f8faff;font-family:'Vazirmatn',Tahoma,Arial,sans-serif!important;font-size:14px;line-height:2.1;color:#334155;direction:rtl!important;unicode-bidi:isolate!important;text-align:right!important;}
.adv-fa *{font-family:'Vazirmatn',Tahoma,Arial,sans-serif!important;direction:rtl!important;}
.adv-fa h4{font-size:12px;font-weight:700;color:#1e40af;margin:0 0 7px;border-bottom:2px solid #dbeafe;padding-bottom:4px;text-transform:none;letter-spacing:0;}
.adv-fa p{margin:0 0 16px;}
.adv-fa strong{color:#1e293b;}
.num{display:inline-block!important;direction:ltr!important;unicode-bidi:isolate!important;font-family:'Inter',sans-serif!important;font-weight:600;color:#1e293b;font-style:normal;font-size:inherit;}
.wl-header{display:flex;align-items:center;padding:8px 14px;background:#1e3a8a;color:#fff;border-radius:10px;margin-bottom:7px;font-size:12px;font-weight:700;}
.wl-row{display:flex;align-items:center;justify-content:space-between;padding:10px 14px;border-radius:10px;background:#f8fafc;border:1px solid #e2e8f0;margin-bottom:5px;font-size:13px;color:#1e293b;font-family:'Inter',sans-serif;}
.wl-ticker{font-weight:700;font-size:14px;min-width:62px;}
.wl-name{color:#64748b;font-size:12px;flex:1;padding:0 10px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis;}
.wl-price{font-weight:700;font-size:14px;min-width:72px;text-align:right;}
.wl-up{color:#16a34a;font-weight:700;min-width:68px;text-align:right;}
.wl-dn{color:#dc2626;font-weight:700;min-width:68px;text-align:right;}
.wl-sig{font-size:11px;padding:3px 9px;border-radius:7px;font-weight:700;white-space:nowrap;}
.wl-sig-b{background:#dcfce7;color:#15803d;}
.wl-sig-s{background:#fee2e2;color:#b91c1c;}
.wl-sig-h{background:#fef3c7;color:#92400e;}
.news-item{background:#fff;border:1px solid #e2e8f0;border-radius:11px;padding:12px 15px;margin-bottom:6px;display:flex;align-items:flex-start;gap:11px;font-family:'Inter',sans-serif;}
.nd-pos{width:9px;height:9px;border-radius:50%;background:#16a34a;margin-top:5px;flex-shrink:0;}
.nd-neg{width:9px;height:9px;border-radius:50%;background:#dc2626;margin-top:5px;flex-shrink:0;}
.nd-neu{width:9px;height:9px;border-radius:50%;background:#94a3b8;margin-top:5px;flex-shrink:0;}
.news-title{font-size:13px;color:#1e293b;font-weight:500;line-height:1.5;}
.news-pub{font-size:11px;color:#94a3b8;margin-top:3px;}
.news-empty{background:#eff6ff;border:1px solid #bfdbfe;border-radius:11px;padding:14px 18px;color:#1e40af;font-size:13px;text-align:center;}
.news-section-hdr{background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:9px 14px;font-weight:700;font-size:13px;color:#1e293b;margin-bottom:8px;margin-top:12px;display:flex;align-items:center;gap:8px;}
.sent-pos{background:#dcfce7;color:#15803d;padding:2px 9px;border-radius:6px;font-size:11px;font-weight:700;}
.sent-neg{background:#fee2e2;color:#b91c1c;padding:2px 9px;border-radius:6px;font-size:11px;font-weight:700;}
.sent-neu{background:#f1f5f9;color:#64748b;padding:2px 9px;border-radius:6px;font-size:11px;font-weight:700;}
.alarm-fire{background:linear-gradient(135deg,#fee2e2,#fecaca);color:#7f1d1d;padding:15px 20px;border-radius:13px;border:2px solid #ef4444;margin-bottom:12px;font-weight:700;text-align:center;font-size:14px;}
.alarm-card{background:#fff;border:1px solid #e2e8f0;border-radius:9px;padding:9px 13px;margin-bottom:6px;font-size:12px;color:#334155;}
.sec-lbl{font-size:12px;font-weight:700;color:#64748b;text-transform:uppercase;letter-spacing:.6px;margin:16px 0 8px;}
.chat-tip{background:#eff6ff;border:1px solid #bfdbfe;border-radius:11px;padding:12px 16px;color:#1e40af;font-size:13px;margin-bottom:12px;line-height:1.8;}

/* ── TABS — light clean style, NO dark background ── */
.stTabs [data-baseweb="tab-list"]{
    background:#ffffff!important;
    border-radius:13px!important;
    padding:5px!important;
    gap:3px!important;
    box-shadow:0 1px 4px rgba(0,0,0,.06)!important;
    border:1px solid #e2e8f0!important;
}
.stTabs [data-baseweb="tab"]{
    border-radius:9px!important;
    font-weight:600!important;
    color:#475569!important;
    background:transparent!important;
    border:none!important;
}
.stTabs [data-baseweb="tab"]:hover{
    background:#f1f5f9!important;
    color:#1e293b!important;
}
.stTabs [aria-selected="true"]{
    background:#e0e7ff!important;
    color:#1e3a8a!important;
    font-weight:700!important;
}
.stTabs [data-baseweb="tab-highlight"]{
    display:none!important;
}
.stTabs [data-baseweb="tab-border"]{
    display:none!important;
}

.stDataFrame{border-radius:11px;overflow:hidden;}
.stButton>button{border-radius:9px!important;font-weight:600!important;}
hr{border-color:#e2e8f0!important;}
.stMetric label{color:#64748b!important;font-size:12px!important;}
.stMetric [data-testid="stMetricValue"]{color:#0f172a!important;font-size:22px!important;font-weight:800!important;}
</style>
"""

# ─────────────────────────── MARKET UNIVERSE ───────────────────────────
US_UNIVERSE = {
    "Technology":    ["AAPL","MSFT","NVDA","AMD","INTC","QCOM","AVGO","TXN","MU","AMAT","LRCX","KLAC","MRVL","SNPS","CDNS","ORCL","CRM","ADBE","NOW","WDAY","TEAM","SNOW","PLTR","DDOG","ZS","CRWD","PANW","FTNT","NET","MDB"],
    "Consumer":      ["AMZN","TSLA","HD","MCD","SBUX","NKE","TGT","COST","WMT","LOW","BKNG","MAR","HLT","YUM","CMG","LULU","TPR","RL","PVH","VFC"],
    "Healthcare":    ["JNJ","UNH","PFE","ABBV","LLY","MRK","ABT","BMY","AMGN","GILD","BIIB","VRTX","REGN","ISRG","MDT","SYK","BDX","ZBH","EW","DXCM"],
    "Finance":       ["JPM","BAC","GS","MS","WFC","C","BLK","SCHW","AXP","V","MA","PYPL","COF","USB","PNC","TFC","MTB","FITB","KEY","CFG"],
    "Communication": ["GOOGL","META","NFLX","DIS","CMCSA","T","VZ","TMUS","CHTR","WBD","FOXA","PARA","SNAP","PINS","MTCH","ZM","RBLX","EA","TTWO","ATVI"],
    "Industrial":    ["GE","BA","CAT","HON","MMM","UPS","FDX","LMT","RTX","NOC","GD","DE","EMR","ETN","PH","ROK","AME","IEX","XYL","FAST"],
    "Energy":        ["XOM","CVX","COP","SLB","EOG","PXD","MPC","VLO","PSX","OXY","HAL","BKR","DVN","FANG","HES","APA","MRO","OVV","CTRA","PR"],
    "Materials":     ["LIN","APD","ECL","SHW","PPG","NEM","FCX","NUE","VMC","MLM","ALB","CF","MOS","FMC","IFF","CE","OLN","HUN","WRK","PKG"],
    "Utilities":     ["NEE","DUK","SO","D","AEP","EXC","XEL","ES","ED","PEG","WEC","DTE","ETR","FE","PPL","CMS","AEE","LNT","EVRG","NI"],
    "Real Estate":   ["AMT","PLD","CCI","EQIX","PSA","DLR","O","WELL","AVB","EQR","SPG","VTR","BXP","ARE","KIM","REG","NNN","WPC","STOR","COLD"],
}

CA_UNIVERSE = {
    "Technology":    ["SHOP.TO","CSU.TO","OTEX.TO","BB.TO","ENGH.TO","KXS.TO","LSPD.TO","DCBO.TO"],
    "Finance":       ["RY.TO","TD.TO","BNS.TO","BMO.TO","CM.TO","NA.TO","MFC.TO","SLF.TO","GWO.TO","IAG.TO"],
    "Energy":        ["CNQ.TO","SU.TO","CVE.TO","IMO.TO","MEG.TO","TRP.TO","ENB.TO","PPL.TO","KEY.TO","PEY.TO"],
    "Mining":        ["ABX.TO","AEM.TO","K.TO","WPM.TO","FM.TO","CS.TO","LUN.TO","HBM.TO","ELD.TO","OR.TO"],
    "Consumer":      ["MRU.TO","L.TO","ATD.TO","DOL.TO","CTC-A.TO","GIL.TO","QSR.TO","MTY.TO"],
    "Industrial":    ["CNR.TO","CP.TO","WCN.TO","TIH.TO","STN.TO","SNC.TO","CAE.TO","NFI.TO","TFI.TO","CJT.TO"],
    "Healthcare":    ["NVO.TO","ACO-X.TO","CLS.TO","HLS.TO","WELL.TO","CURA.TO"],
    "Utilities":     ["FTS.TO","H.TO","EMA.TO","AQN.TO","BIP-UN.TO","INE.TO","CPX.TO","ALA.TO"],
}

def clamp(x,lo=0,hi=100): return max(lo,min(hi,x))
def is_num(x):
    try: return x is not None and not pd.isna(x) and np.isfinite(float(x))
    except: return False
def money(x):  return f"${float(x):,.2f}"   if is_num(x) else "N/A"
def fmt(x,d=2):return f"{float(x):,.{d}f}"  if is_num(x) else "N/A"
def pct(x):    return f"{float(x)*100:.2f}%" if is_num(x) else "N/A"
def big(x):
    if not is_num(x): return "N/A"
    x=float(x)
    if x>=1e12: return f"${x/1e12:.2f}T"
    if x>=1e9:  return f"${x/1e9:.2f}B"
    if x>=1e6:  return f"${x/1e6:.2f}M"
    return f"${x:,.0f}"
def esc(v): return htmllib.escape(str(v)) if v else "—"
def N(v):   return f'<span class="num">{esc(v)}</span>'

FA_ACTION={
    "STRONG BUY":"خرید قوی","BUY":"خرید","HOLD":"نگهداری",
    "SELL":"فروش","STRONG SELL":"فروش قوی"
}

def add_indicators(df):
    df=df.copy(); c=df["Close"]
    for span,nm in [(9,"EMA9"),(20,"EMA20"),(50,"EMA50"),(200,"EMA200")]:
        df[nm]=c.ewm(span=span,adjust=False).mean()
    df["SMA50"]=c.rolling(50).mean(); df["SMA200"]=c.rolling(200).mean()
    d=c.diff(); ag=d.clip(lower=0).rolling(14).mean(); al=(-d.clip(upper=0)).rolling(14).mean()
    df["RSI"]=100-100/(1+ag/al.replace(0,np.nan))
    rsi=df["RSI"]
    df["StochRSI"]=(rsi-rsi.rolling(14).min())/(rsi.rolling(14).max()-rsi.rolling(14).min()+1e-9)*100
    df["MACD"]=c.ewm(span=12).mean()-c.ewm(span=26).mean()
    df["MACD_S"]=df["MACD"].ewm(span=9).mean(); df["MACD_H"]=df["MACD"]-df["MACD_S"]
    mid=c.rolling(20).mean(); std=c.rolling(20).std()
    df["BB_U"]=mid+2*std; df["BB_L"]=mid-2*std; df["BB_M"]=mid
    tr=pd.concat([df["High"]-df["Low"],(df["High"]-c.shift()).abs(),(df["Low"]-c.shift()).abs()],axis=1).max(axis=1)
    df["ATR"]=tr.rolling(14).mean()
    df["AvgVol"]=df["Volume"].rolling(20).mean(); df["RVOL"]=df["Volume"]/df["AvgVol"].replace(0,np.nan)
    df["OBV"]=(np.sign(c.diff())*df["Volume"]).fillna(0).cumsum()
    df["ROC5"]=( c/c.shift(5)-1)*100
    df["ROC20"]=(c/c.shift(20)-1)*100
    df["ROC60"]=(c/c.shift(60)-1)*100
    df["HVOL30"]=c.pct_change().rolling(30).std()*np.sqrt(252)*100
    return df

def compute_timeframe_signals(r):
    df=r["df"]; lt=df.iloc[-1]; price=r["price"]
    rsi=float(lt["RSI"]); stoch=float(lt["StochRSI"])
    macd=float(lt["MACD"]); macd_s=float(lt["MACD_S"])
    ema9=float(lt["EMA9"]); ema20=float(lt["EMA20"])
    ema50=float(lt["EMA50"]); ema200=float(lt["EMA200"])
    bb_pct=r["bb_pct"]; rvol=r["rvol"]
    roc5=float(lt["ROC5"]) if is_num(lt["ROC5"]) else 0
    roc20=float(lt["ROC20"]) if is_num(lt["ROC20"]) else 0
    roc60=float(lt["ROC60"]) if is_num(lt["ROC60"]) else 0

    ss=0
    ss += 20 if ema9>ema20 else -20
    ss += 15 if rsi<35 else (-15 if rsi>72 else 0)
    ss += 12 if stoch<20 else (-12 if stoch>80 else 0)
    ss += 10 if rvol>2.0 else (5 if rvol>1.5 else 0)
    ss += 8  if bb_pct<0.15 else (-8 if bb_pct>0.85 else 0)
    ss += 6  if roc5>2 else (-6 if roc5<-2 else 0)
    short_score=clamp(50+ss)
    short_action=_score_to_action(short_score)
    short_indicators=[
        f"EMA9 {'>' if ema9>ema20 else '<'} EMA20",
        f"RSI {rsi:.1f}",f"StochRSI {stoch:.1f}",
        f"RVOL {rvol:.2f}x",f"BB% {bb_pct*100:.0f}%",f"ROC5 {roc5:+.1f}%",
    ]

    ms=0
    ms += 20 if ema20>ema50 else -20
    ms += 12 if macd>macd_s else -12
    ms += 10 if rsi<40 else (-10 if rsi>68 else 0)
    ms += 8  if bb_pct<0.25 else (-8 if bb_pct>0.75 else 0)
    ms += 8  if rvol>1.5 else 0
    ms += 6  if roc20>5 else (-6 if roc20<-5 else 0)
    ms += r["ns"]*0.8
    medium_score=clamp(50+ms)
    medium_action=_score_to_action(medium_score)
    medium_indicators=[
        f"EMA20 {'>' if ema20>ema50 else '<'} EMA50",
        f"MACD {'Bull' if macd>macd_s else 'Bear'}",
        f"RSI {rsi:.1f}",f"ROC20 {roc20:+.1f}%",f"Sentiment {r['ns']:+.0f}",
    ]

    ls=0
    ls += 22 if price>ema200 else -22
    ls += 15 if ema50>ema200 else -15
    ls += 10 if roc60>10 else (-10 if roc60<-10 else 4 if roc60>0 else -4)
    ls += r["fs"]*1.2
    ls += r["ns"]*0.5
    long_score=clamp(50+ls)
    long_action=_score_to_action(long_score)
    long_indicators=[
        f"Price {'>' if price>ema200 else '<'} EMA200",
        f"EMA50 {'>' if ema50>ema200 else '<'} EMA200",
        f"ROC60 {roc60:+.1f}%",f"Fund Score {r['fs']:+.0f}",f"Sent Score {r['ns']:+.0f}",
    ]

    return {
        "short":  {"score":short_score,  "action":short_action,  "indicators":short_indicators,  "label":"Short-Term (1–5 Days)"},
        "medium": {"score":medium_score, "action":medium_action, "indicators":medium_indicators, "label":"Medium-Term (1–4 Weeks)"},
        "long":   {"score":long_score,   "action":long_action,   "indicators":long_indicators,   "label":"Long-Term (1–6 Months)"},
    }

def _score_to_action(s):
    if s>=80: return "STRONG BUY"
    if s>=62: return "BUY"
    if s<=20: return "STRONG SELL"
    if s<=38: return "SELL"
    return "HOLD"

def _tf_card_cls(action):
    if "BUY"  in action: return "tf-card tf-card-buy"
    if "SELL" in action: return "tf-card tf-card-sell"
    return "tf-card tf-card-hold"

def _tf_action_cls(action):
    if "BUY"  in action: return "tf-action-buy"
    if "SELL" in action: return "tf-action-sell"
    return "tf-action-hold"

def render_timeframe_signals(r):
    tf=compute_timeframe_signals(r)
    rows=[]
    for key in ["short","medium","long"]:
        d=tf[key]
        card_cls=_tf_card_cls(d["action"])
        act_cls=_tf_action_cls(d["action"])
        fa_act=FA_ACTION.get(d["action"],d["action"])
        inds=" &nbsp;·&nbsp; ".join(d["indicators"])
        rows.append(
            f'<div class="{card_cls}">'
            f'<div class="tf-label">{d["label"]}</div>'
            f'<div class="{act_cls}">{d["action"]}</div>'
            f'<span class="tf-fa">{fa_act}</span>'
            f'<div class="tf-score">Confidence: {d["score"]:.0f}/100</div>'
            f'<div class="tf-indicators">{inds}</div>'
            f'</div>'
        )
    st.markdown(f'<div class="tf-grid">{"".join(rows)}</div>', unsafe_allow_html=True)

def quick_market_scan(ticker, sector="Unknown", market="US"):
    try:
        s=yf.Ticker(ticker)
        df=s.history(period="6mo")
        if df.empty or len(df)<60: return None
        df=add_indicators(df)
        lt=df.iloc[-1]; prev=df.iloc[-2]
        price=float(lt["Close"])
        info={}
        try: info=s.info or {}
        except: pass
        rsi=float(lt["RSI"]) if is_num(lt["RSI"]) else 50
        ema20=float(lt["EMA20"]); ema50=float(lt["EMA50"])
        macd=float(lt["MACD"]); macd_s=float(lt["MACD_S"])
        bb_pct=(price-float(lt["BB_L"]))/(float(lt["BB_U"])-float(lt["BB_L"])+1e-9)
        rvol=float(lt["RVOL"]) if is_num(lt["RVOL"]) else 1.0
        roc20=float(lt["ROC20"]) if is_num(lt["ROC20"]) else 0
        sc=50
        sc += 12 if price>float(lt["EMA200"]) else -12
        sc += 10 if ema20>ema50 else -10
        sc += 8  if macd>macd_s else -8
        sc += 8  if rsi<38 else (-8 if rsi>70 else 0)
        sc += 6  if rvol>1.5 else 0
        sc += 5  if bb_pct<0.2 else (-5 if bb_pct>0.8 else 0)
        sc += 5  if roc20>5 else (-5 if roc20<-5 else 0)
        pe=info.get("trailingPE"); growth=info.get("revenueGrowth",0) or 0
        margin=info.get("profitMargins",0) or 0
        sc += 6 if is_num(pe) and 0<float(pe)<20 else (-4 if is_num(pe) and float(pe)>60 else 0)
        sc += 5 if growth>0.15 else (2 if growth>0.05 else -3)
        sc += 4 if margin>0.15 else 0
        sc=clamp(sc)
        action=_score_to_action(sc)
        dchg=(price-float(prev["Close"]))/float(prev["Close"])*100 if is_num(prev["Close"]) else 0
        name=(info.get("shortName","") or info.get("longName","") or ticker)[:28]
        mktcap=info.get("marketCap")
        atr=float(lt["ATR"]) if is_num(lt["ATR"]) else price*0.02
        return dict(
            ticker=ticker, name=name, sector=sector, market=market,
            price=price, dchg=dchg, score=sc, action=action,
            rsi=rsi, rvol=rvol, roc20=roc20, macd_bull=(macd>macd_s),
            above_ema200=(price>float(lt["EMA200"])),
            mktcap=mktcap, pe=pe, growth=growth, margin=margin,
            atr=atr, entry=round(price*0.99,2),
            stop=round(price-atr*2,2), t1=round(price+atr*2,2),
        )
    except: return None

def run_market_scanner(markets=("US","CA"), sectors_filter=None, min_score=62, max_stocks=120):
    universe={}
    if "US" in markets:
        for sec,tks in US_UNIVERSE.items():
            universe[sec]=universe.get(sec,[])+[(t,"US") for t in tks]
    if "CA" in markets:
        for sec,tks in CA_UNIVERSE.items():
            universe[sec]=universe.get(sec,[])+[(t,"CA") for t in tks]
    if sectors_filter:
        universe={k:v for k,v in universe.items() if k in sectors_filter}
    results=[]; total=sum(len(v) for v in universe.values()); done=0
    prog=st.progress(0, text="🔍 Scanning market universe…")
    status_txt=st.empty()
    for sec,stocks in universe.items():
        for ticker,mkt in stocks:
            done+=1
            status_txt.markdown(f'<div style="font-size:12px;color:#64748b;">Scanning {ticker} ({sec})…</div>', unsafe_allow_html=True)
            prog.progress(done/total, text=f"Scanning {ticker}…")
            res=quick_market_scan(ticker, sec, mkt)
            if res and res["score"]>=min_score:
                results.append(res)
            if len(results)>=max_stocks: break
        if len(results)>=max_stocks: break
    prog.progress(1.0, text="Done!"); time.sleep(0.3); prog.empty(); status_txt.empty()
    results.sort(key=lambda x: x["score"], reverse=True)
    return results

def render_market_scanner():
    st.markdown(
        '<div class="scanner-hero">'
        '<h2>🌐 Full Market Scanner — US & Canada</h2>'
        '<p>Scans 200+ stocks across all sectors · Technical + Fundamental + Sentiment · Real-time data</p>'
        '<p style="font-family:\'Vazirmatn\',Tahoma,sans-serif;direction:rtl;margin-top:6px;color:#bae6fd;">'
        'اسکن کامل بازار آمریکا و کانادا · تمام بخش‌ها · سیگنال رشد بر اساس تکنیکال + بنیادی + اخبار'
        '</p></div>', unsafe_allow_html=True
    )
    col1,col2,col3,col4=st.columns([2,2,1,1])
    with col1:
        mkts=st.multiselect("Market / بازار",["US","CA"],default=["US","CA"])
    with col2:
        all_secs=sorted(set(list(US_UNIVERSE.keys())+list(CA_UNIVERSE.keys())))
        secs=st.multiselect("Sectors / بخش‌ها",all_secs,default=all_secs[:5])
    with col3:
        min_sc=st.slider("Min Score",50,85,62)
    with col4:
        st.write("")
        st.write("")
        scan_btn=st.button("🚀 Scan Now",type="primary",use_container_width=True)
    if scan_btn:
        if not mkts: st.warning("Select at least one market."); return
        with st.spinner("Scanning… this may take 2–4 minutes for full universe."):
            res=run_market_scanner(markets=mkts,sectors_filter=secs if secs else None,min_score=min_sc,max_stocks=80)
        st.session_state.market_results=res
        st.session_state.market_scanned=True
        st.toast(f"✅ Found {len(res)} opportunities!")
    if st.session_state.market_scanned and st.session_state.market_results:
        results=st.session_state.market_results
        buys=[r for r in results if "BUY" in r["action"]]
        sb=[r for r in results if r["action"]=="STRONG BUY"]
        m1,m2,m3,m4=st.columns(4)
        m1.metric("Stocks Scanned",len(results))
        m2.metric("Buy Signals",len(buys))
        m3.metric("Strong Buys",len(sb))
        m4.metric("Top Score",f"{results[0]['score']:.0f}/100" if results else "—")
        if results:
            c_left,c_right=st.columns(2)
            with c_left:
                sec_counts={}
                for r in results: sec_counts[r["sector"]]=sec_counts.get(r["sector"],0)+1
                fig_sec=go.Figure(go.Bar(x=list(sec_counts.keys()),y=list(sec_counts.values()),marker_color="#3b82f6",text=list(sec_counts.values()),textposition="outside"))
                fig_sec.update_layout(title="Opportunities by Sector",height=260,margin=dict(l=0,r=0,t=36,b=0),paper_bgcolor="#fff",plot_bgcolor="#fff",font=dict(family="Inter",size=11,color="#334155"))
                st.plotly_chart(fig_sec,use_container_width=True)
            with c_right:
                act_counts={"STRONG BUY":0,"BUY":0,"HOLD":0,"SELL":0,"STRONG SELL":0}
                for r in results: act_counts[r["action"]]=act_counts.get(r["action"],0)+1
                colors={"STRONG BUY":"#15803d","BUY":"#4ade80","HOLD":"#fbbf24","SELL":"#f87171","STRONG SELL":"#b91c1c"}
                fig_act=go.Figure(go.Pie(labels=list(act_counts.keys()),values=list(act_counts.values()),marker_colors=[colors[k] for k in act_counts],hole=0.45))
                fig_act.update_layout(title="Signal Distribution",height=260,margin=dict(l=0,r=0,t=36,b=0),paper_bgcolor="#fff",font=dict(family="Inter",size=11))
                st.plotly_chart(fig_act,use_container_width=True)
        if len(results)>=3:
            fig_sc=go.Figure()
            for sec in set(r["sector"] for r in results):
                sub=[r for r in results if r["sector"]==sec]
                fig_sc.add_trace(go.Scatter(x=[r["roc20"] for r in sub],y=[r["score"] for r in sub],mode="markers+text",text=[r["ticker"] for r in sub],textposition="top center",name=sec,marker=dict(size=10,opacity=0.8)))
            fig_sc.update_layout(title="Score vs 20-Day Return",xaxis_title="20-Day Return (%)",yaxis_title="Composite Score",height=360,margin=dict(l=0,r=0,t=40,b=0),paper_bgcolor="#fff",plot_bgcolor="#fff",font=dict(family="Inter",size=11,color="#334155"),legend=dict(orientation="h",y=-0.18))
            fig_sc.add_hline(y=min_sc,line=dict(color="#ef4444",dash="dash",width=1))
            st.plotly_chart(fig_sc,use_container_width=True)
        st.markdown('<p class="sec-lbl">📋 Ranked Opportunities — سهام آماده رشد</p>',unsafe_allow_html=True)
        fc1,fc2=st.columns([2,3])
        with fc1: sig_filter=st.selectbox("Filter by signal",["All","STRONG BUY","BUY","HOLD"])
        with fc2: sec_filter2=st.multiselect("Filter by sector",sorted(set(r["sector"] for r in results)),key="sec_f2")
        displayed=results
        if sig_filter!="All": displayed=[r for r in displayed if r["action"]==sig_filter]
        if sec_filter2: displayed=[r for r in displayed if r["sector"] in sec_filter2]
        for i,r in enumerate(displayed[:60]):
            sig_cls="mkt-sig-b" if "BUY" in r["action"] else("mkt-sig-s" if "SELL" in r["action"] else "mkt-sig-h")
            chg_cls="mkt-chg-up" if r["dchg"]>=0 else "mkt-chg-dn"
            sec_badge_cls={"Technology":"sector-tech","Healthcare":"sector-health","Energy":"sector-energy","Finance":"sector-finance","Consumer":"sector-consumer","Industrial":"sector-industrial"}.get(r["sector"],"sector-other")
            mkt_flag="🇺🇸" if r["market"]=="US" else "🇨🇦"
            fa_act=FA_ACTION.get(r["action"],r["action"])
            above_s="✅ Above EMA200" if r.get("above_ema200") else "⚠️ Below EMA200"
            pe_s=f"P/E {fmt(r['pe'],1)}" if is_num(r.get("pe")) else ""
            gr_s=f"Gr {fmt(r['growth']*100,1)}%" if is_num(r.get("growth")) else ""
            st.markdown(
                f'<div class="mkt-card">'
                f'<div class="mkt-rank">{i+1}</div>'
                f'<div style="display:flex;flex-direction:column;min-width:70px;"><span class="mkt-ticker">{mkt_flag} {esc(r["ticker"])}</span><span style="font-size:10px;color:#94a3b8;">{r["market"]}</span></div>'
                f'<div style="display:flex;flex-direction:column;flex:1;overflow:hidden;"><span class="mkt-name">{esc(r["name"])}</span><span style="font-size:11px;color:#94a3b8;">{above_s} &nbsp;·&nbsp; RSI {r["rsi"]:.1f} &nbsp;·&nbsp; RVOL {r["rvol"]:.1f}x &nbsp;·&nbsp; {pe_s} &nbsp;{gr_s}</span></div>'
                f'<span class="sector-badge {sec_badge_cls}">{esc(r["sector"])}</span>'
                f'<div style="text-align:center;min-width:50px;"><div style="font-size:15px;font-weight:800;color:#1e3a8a;">{r["score"]:.0f}</div><div style="font-size:10px;color:#94a3b8;">/100</div></div>'
                f'<span class="mkt-price">{money(r["price"])}</span>'
                f'<span class="{chg_cls}">{r["dchg"]:+.2f}%</span>'
                f'<div style="text-align:right;min-width:100px;"><span class="mkt-sig {sig_cls}">{esc(r["action"])}</span><div style="font-family:\'Vazirmatn\',Tahoma,sans-serif;font-size:11px;color:#64748b;direction:rtl;margin-top:3px;">{fa_act}</div></div>'
                f'</div>', unsafe_allow_html=True
            )
        if displayed:
            st.markdown('<p class="sec-lbl">📊 Export Data</p>',unsafe_allow_html=True)
            df_exp=pd.DataFrame([{"Ticker":r["ticker"],"Market":r["market"],"Name":r["name"],"Sector":r["sector"],"Price":money(r["price"]),"Change":f"{r['dchg']:+.2f}%","Score":f"{r['score']:.0f}/100","Signal":r["action"],"RSI":f"{r['rsi']:.1f}","RVOL":f"{r['rvol']:.2f}x","ROC20":f"{r['roc20']:+.1f}%","Mkt Cap":big(r.get("mktcap")),"Entry":money(r["entry"]),"Stop":money(r["stop"]),"T1":money(r["t1"])} for r in displayed[:60]])
            st.dataframe(df_exp,use_container_width=True,hide_index=True)

RISK_QUESTIONS = [
    {"id":"horizon","en":"What is your investment time horizon?","fa":"افق زمانی سرمایه‌گذاری شما چقدر است؟","options":["Less than 1 month","1–6 months","6–12 months","1–3 years","More than 3 years"],"opts_fa":["کمتر از یک ماه","۱ تا ۶ ماه","۶ تا ۱۲ ماه","۱ تا ۳ سال","بیش از ۳ سال"],"weights":[1,2,3,4,5]},
    {"id":"loss_tolerance","en":"If your portfolio drops 20% in one month, what do you do?","fa":"اگر پرتفوی شما در یک ماه ۲۰٪ افت کند، چه می‌کنید؟","options":["Sell everything immediately","Sell half","Hold and wait","Buy a little more","Buy aggressively"],"opts_fa":["همه را فوری می‌فروشم","نیمی را می‌فروشم","صبر می‌کنم","کمی بیشتر می‌خرم","به شدت می‌خرم"],"weights":[1,2,3,4,5]},
    {"id":"experience","en":"What is your trading/investing experience?","fa":"تجربه معامله‌گری یا سرمایه‌گذاری شما چقدر است؟","options":["Beginner (< 1 year)","Intermediate (1–3 years)","Experienced (3–5 years)","Advanced (5–10 years)","Professional (10+ years)"],"opts_fa":["مبتدی (کمتر از ۱ سال)","متوسط (۱ تا ۳ سال)","باتجربه (۳ تا ۵ سال)","پیشرفته (۵ تا ۱۰ سال)","حرفه‌ای (بیش از ۱۰ سال)"],"weights":[1,2,3,4,5]},
    {"id":"capital_pct","en":"What % of your total savings do you invest in stocks?","fa":"چه درصدی از کل پس‌اندازتان را در سهام سرمایه‌گذاری می‌کنید؟","options":["Less than 10%","10–25%","25–50%","50–75%","More than 75%"],"opts_fa":["کمتر از ۱۰٪","۱۰ تا ۲۵٪","۲۵ تا ۵۰٪","۵۰ تا ۷۵٪","بیش از ۷۵٪"],"weights":[5,4,3,2,1]},
    {"id":"volatility","en":"How do you feel about high-volatility stocks (e.g. TSLA, NVDA)?","fa":"نسبت به سهام با نوسان بالا (مثل TSLA، NVDA) چه احساسی دارید؟","options":["Very uncomfortable","Slightly uncomfortable","Neutral","Comfortable","Very comfortable"],"opts_fa":["خیلی ناراحت می‌شوم","کمی ناراحت می‌شوم","بی‌تفاوت هستم","راحت هستم","خیلی راحت هستم"],"weights":[1,2,3,4,5]},
    {"id":"goal","en":"What is your primary investment goal?","fa":"هدف اصلی سرمایه‌گذاری شما چیست؟","options":["Capital preservation","Stable income (dividends)","Moderate growth","Aggressive growth","Maximum returns (speculation)"],"opts_fa":["حفظ سرمایه","درآمد پایدار (سود سهام)","رشد متعادل","رشد تهاجمی","حداکثر بازده (سفته‌بازی)"],"weights":[1,2,3,4,5]},
    {"id":"max_loss","en":"What is the maximum single-trade loss you can accept?","fa":"حداکثر ضرر در یک معامله که می‌توانید بپذیرید چقدر است؟","options":["1–2%","2–5%","5–10%","10–20%","More than 20%"],"opts_fa":["۱ تا ۲٪","۲ تا ۵٪","۵ تا ۱۰٪","۱۰ تا ۲۰٪","بیش از ۲۰٪"],"weights":[1,2,3,4,5]},
    {"id":"diversification","en":"How many different stocks/assets do you typically hold at once?","fa":"معمولاً چند سهام/دارایی مختلف به طور همزمان نگه می‌دارید؟","options":["1–2","3–5","6–10","11–20","More than 20"],"opts_fa":["۱ تا ۲","۳ تا ۵","۶ تا ۱۰","۱۱ تا ۲۰","بیش از ۲۰"],"weights":[1,2,3,4,5]},
]

def compute_risk_profile(answers):
    total=sum(answers.values())
    max_s=len(RISK_QUESTIONS)*5
    pct_score=total/max_s*100
    if pct_score<=35:
        profile="Conservative"; profile_fa="محافظه‌کار"; color="#16a34a"; cls="risk-profile-cons"
    elif pct_score<=65:
        profile="Moderate"; profile_fa="متعادل"; color="#d97706"; cls="risk-profile-mod"
    else:
        profile="Aggressive"; profile_fa="تهاجمی"; color="#dc2626"; cls="risk-profile-agg"
    horizon_w=answers.get("horizon",3); loss_tol_w=answers.get("loss_tolerance",3)
    exp_w=answers.get("experience",3); vol_w=answers.get("volatility",3)
    if profile=="Conservative":
        pos_size="1–2% per trade"; pos_fa="۱ تا ۲٪ از سرمایه در هر معامله"
        max_drawdown="5–10%"; dd_fa="۵ تا ۱۰٪"
        asset_mix="70% large-cap, 20% bonds/ETFs, 10% cash"; mix_fa="۷۰٪ سهام بزرگ، ۲۰٪ اوراق/صندوق، ۱۰٪ نقد"
        signals_ok=["BUY","HOLD"]; sigs_fa="خرید و نگهداری بر اساس سیگنال میان‌مدت و بلندمدت"
        stop_pref="Tight stop-loss: 1×ATR"; stop_fa="حد ضرر تنگ: ۱ برابر ATR"
        tf_pref="Focus on Long-Term signals"; tf_fa="تمرکز بر سیگنال‌های بلندمدت (۱ تا ۶ ماه)"
    elif profile=="Moderate":
        pos_size="2–5% per trade"; pos_fa="۲ تا ۵٪ از سرمایه در هر معامله"
        max_drawdown="10–20%"; dd_fa="۱۰ تا ۲۰٪"
        asset_mix="60% diversified stocks, 25% ETFs, 15% growth"; mix_fa="۶۰٪ سهام متنوع، ۲۵٪ صندوق، ۱۵٪ رشدی"
        signals_ok=["STRONG BUY","BUY","HOLD"]; sigs_fa="سیگنال‌های خرید قوی، خرید، و نگهداری بر اساس میان‌مدت"
        stop_pref="Standard stop-loss: 2×ATR"; stop_fa="حد ضرر استاندارد: ۲ برابر ATR"
        tf_pref="Focus on Medium-Term signals"; tf_fa="تمرکز بر سیگنال‌های میان‌مدت (۱ تا ۴ هفته)"
    else:
        pos_size="3–8% per trade"; pos_fa="۳ تا ۸٪ از سرمایه در هر معامله"
        max_drawdown="20–35%"; dd_fa="۲۰ تا ۳۵٪"
        asset_mix="80% growth stocks, 15% high-beta, 5% speculative"; mix_fa="۸۰٪ سهام رشدی، ۱۵٪ بتای بالا، ۵٪ سفته‌بازانه"
        signals_ok=["STRONG BUY","BUY"]; sigs_fa="سیگنال‌های خرید قوی و خرید بر اساس کوتاه‌مدت و میان‌مدت"
        stop_pref="Wide stop-loss: 2–3×ATR"; stop_fa="حد ضرر گشاد: ۲ تا ۳ برابر ATR"
        tf_pref="Focus on Short & Medium-Term signals"; tf_fa="تمرکز بر سیگنال‌های کوتاه‌مدت و میان‌مدت"
    matched=[]
    for r in st.session_state.results:
        tf=compute_timeframe_signals(r)
        m_action=tf["medium"]["action"] if profile=="Moderate" else(tf["short"]["action"] if profile=="Aggressive" else tf["long"]["action"])
        if m_action in signals_ok: matched.append(r)
    return dict(profile=profile,profile_fa=profile_fa,color=color,cls=cls,score=total,max_score=max_s,pct=pct_score,pos_size=pos_size,pos_fa=pos_fa,max_drawdown=max_drawdown,dd_fa=dd_fa,asset_mix=asset_mix,mix_fa=mix_fa,signals_ok=signals_ok,sigs_fa=sigs_fa,stop_pref=stop_pref,stop_fa=stop_fa,tf_pref=tf_pref,tf_fa=tf_fa,matched=matched,horizon_w=horizon_w,loss_tol_w=loss_tol_w,exp_w=exp_w,vol_w=vol_w)

def render_risk_analyzer():
    st.markdown(
        '<div class="risk-hero"><h2>🧠 Risk Profile Analyzer</h2>'
        '<p>Discover your risk tolerance · Get personalized trading recommendations</p>'
        '<p style="font-family:\'Vazirmatn\',Tahoma,sans-serif;direction:rtl;margin-top:6px;color:#c7d2fe;">تحلیل ریسک‌پذیری شما · توصیه‌های شخصی‌سازی‌شده برای معامله‌گری</p></div>',
        unsafe_allow_html=True
    )
    st.markdown('<p class="sec-lbl">📋 Risk Assessment Questionnaire — پرسشنامه ریسک‌سنجی</p>', unsafe_allow_html=True)
    answers={}
    with st.form("risk_form"):
        for q in RISK_QUESTIONS:
            st.markdown(f'<div class="risk-q"><div class="risk-q-title">❓ {esc(q["en"])}</div><div class="risk-q-fa">{q["fa"]}</div></div>', unsafe_allow_html=True)
            chosen=st.radio(label=q["en"],options=range(len(q["options"])),format_func=lambda i,q=q: f"{q['options'][i]}  ·  {q['opts_fa'][i]}",horizontal=True,key=f"rq_{q['id']}",label_visibility="collapsed")
            answers[q["id"]]=q["weights"][chosen]
            st.write("")
        submitted=st.form_submit_button("🧠 Analyze My Risk Profile — تحلیل پروفایل ریسک من",type="primary",use_container_width=True)
    if submitted:
        rp=compute_risk_profile(answers)
        st.session_state.risk_profile=rp
    if st.session_state.risk_profile:
        rp=st.session_state.risk_profile
        st.markdown(f'<div class="{rp["cls"]}">', unsafe_allow_html=True)
        pc1,pc2=st.columns([1,2])
        with pc1:
            gauge=go.Figure(go.Indicator(mode="gauge+number",value=rp["pct"],title={"text":"Risk Score","font":{"size":13}},gauge={"axis":{"range":[0,100],"tickfont":{"size":10}},"bar":{"color":rp["color"]},"steps":[{"range":[0,35],"color":"#dcfce7"},{"range":[35,65],"color":"#fef3c7"},{"range":[65,100],"color":"#fee2e2"}],"threshold":{"line":{"color":rp["color"],"width":3},"thickness":0.75,"value":rp["pct"]}},number={"suffix":"/100","font":{"size":22}}))
            gauge.update_layout(height=200,margin=dict(l=10,r=10,t=30,b=10),paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(gauge,use_container_width=True)
        with pc2:
            st.markdown(f'<div style="padding:16px 0;"><div style="font-size:28px;font-weight:800;color:{rp["color"]};">{rp["profile"]} Investor</div><div style="font-family:\'Vazirmatn\',Tahoma,sans-serif;font-size:18px;font-weight:700;color:{rp["color"]};direction:rtl;margin-top:4px;">سرمایه‌گذار {rp["profile_fa"]}</div><div style="font-size:13px;color:#475569;margin-top:10px;line-height:1.8;">Score: <strong>{rp["score"]}/{rp["max_score"]}</strong> &nbsp;·&nbsp; Risk Tolerance: <strong>{rp["pct"]:.0f}%</strong></div></div>',unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('<p class="sec-lbl">📊 Risk Dimensions — ابعاد ریسک</p>', unsafe_allow_html=True)
        dims=[("Time Horizon","افق زمانی",rp["horizon_w"]),("Loss Tolerance","تحمل ضرر",rp["loss_tol_w"]),("Experience","تجربه",rp["exp_w"]),("Volatility Comfort","راحتی با نوسان",rp["vol_w"])]
        d1,d2=st.columns(2)
        for i,(en_l,fa_l,w) in enumerate(dims):
            bar_w=w/5*100
            bar_cls="risk-bar-cons" if w<=2 else("risk-bar-mod" if w<=3 else "risk-bar-agg")
            html_bar=(f'<div style="margin-bottom:14px;"><div style="display:flex;justify-content:space-between;font-size:12px;font-weight:700;color:#1e293b;margin-bottom:4px;"><span>{en_l}</span><span style="font-family:\'Vazirmatn\',Tahoma,sans-serif;direction:rtl;">{fa_l}</span><span style="color:#64748b;">{w}/5</span></div><div class="risk-bar-track"><div class="{bar_cls}" style="width:{bar_w}%;"></div></div></div>')
            (d1 if i%2==0 else d2).markdown(html_bar, unsafe_allow_html=True)
        st.markdown('<p class="sec-lbl">💡 Personalized Recommendations — توصیه‌های شخصی</p>', unsafe_allow_html=True)
        recs=[
            ("Position Sizing","اندازه موقعیت",f"Keep each trade to <strong>{rp['pos_size']}</strong> of your total capital.",f"هر معامله را به <strong>{rp['pos_fa']}</strong> از کل سرمایه محدود کنید."),
            ("Max Drawdown Tolerance","حداکثر افت قابل تحمل",f"Set a portfolio-level stop at <strong>{rp['max_drawdown']}</strong> drawdown before reassessing.",f"در صورت افت پرتفوی بیش از <strong>{rp['dd_fa']}</strong> وضعیت را مجدداً بررسی کنید."),
            ("Asset Allocation","تخصیص دارایی",f"Recommended mix: <strong>{rp['asset_mix']}</strong>",f"ترکیب پیشنهادی: <strong>{rp['mix_fa']}</strong>"),
            ("Signal Selection","انتخاب سیگنال",f"Focus on: <strong>{', '.join(rp['signals_ok'])}</strong> signals.",rp["sigs_fa"]),
            ("Stop-Loss Strategy","استراتژی حد ضرر",f"<strong>{rp['stop_pref']}</strong> — never risk more than your position limit.",f"<strong>{rp['stop_fa']}</strong> — هرگز بیشتر از حد موقعیت ریسک نکنید."),
            ("Timeframe Focus","تمرکز زمانی",f"<strong>{rp['tf_pref']}</strong> from the Signals tab.",f"<strong>{rp['tf_fa']}</strong> را از تب سیگنال‌ها دنبال کنید."),
        ]
        r1,r2=st.columns(2)
        for i,(en_t,fa_t,en_b,fa_b) in enumerate(recs):
            html_rec=(f'<div class="risk-rec-card"><div class="risk-rec-title">💼 {en_t} / {fa_t}</div><div class="risk-rec-body">{en_b}</div><div class="risk-rec-fa">{fa_b}</div></div>')
            (r1 if i%2==0 else r2).markdown(html_rec, unsafe_allow_html=True)
        if rp["matched"]:
            st.markdown('<p class="sec-lbl">✅ Stocks Matching Your Risk Profile — سهام متناسب با پروفایل شما</p>',unsafe_allow_html=True)
            for r in rp["matched"]:
                tf=compute_timeframe_signals(r)
                key_tf="long" if rp["profile"]=="Conservative" else("short" if rp["profile"]=="Aggressive" else "medium")
                d=tf[key_tf]
                box_cls="sig-buy" if "BUY" in d["action"] else "sig-hold"
                st.markdown(f'<div class="{box_cls}" style="padding:14px 20px;"><div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;"><div><span style="font-size:18px;font-weight:800;color:#0f172a;">{esc(r["ticker"])}</span><span style="font-size:12px;color:#64748b;margin-left:8px;">{esc(r["name"][:30])}</span></div><div style="display:flex;gap:12px;align-items:center;flex-wrap:wrap;"><span style="font-size:14px;font-weight:700;color:#0f172a;">{money(r["price"])}</span><span style="font-size:12px;color:#64748b;">{d["label"]}: <strong>{d["action"]}</strong> ({d["score"]:.0f}/100)</span><span style="font-size:12px;color:#64748b;">Stop: {money(r["stop"])} · T1: {money(r["t1"])}</span></div></div></div>',unsafe_allow_html=True)
        else:
            st.info("ℹ️ Run the Deep Analysis first to see stocks matching your risk profile.")
        st.markdown('<p class="sec-lbl">🕸️ Risk Radar — نمودار عنکبوتی ریسک</p>', unsafe_allow_html=True)
        categories=["Time Horizon","Loss Tolerance","Experience","Capital %","Volatility","Goal","Max Loss","Diversif."]
        vals=[answers.get(q["id"],3) for q in RISK_QUESTIONS if q["id"] in answers]
        if not vals: vals=[3]*8
        vals=vals+[vals[0]]; cats=categories+[categories[0]]
        fig_radar=go.Figure(go.Scatterpolar(r=vals,theta=cats,fill="toself",fillcolor=f"rgba({'220,38,38' if rp['profile']=='Aggressive' else '217,119,6' if rp['profile']=='Moderate' else '22,163,74'},0.15)",line=dict(color=rp["color"],width=2),name=rp["profile"]))
        fig_radar.update_layout(polar=dict(radialaxis=dict(visible=True,range=[0,5],tickfont=dict(size=9)),angularaxis=dict(tickfont=dict(size=10))),height=340,margin=dict(l=30,r=30,t=30,b=30),paper_bgcolor="#fff",font=dict(family="Inter",size=11),showlegend=False)
        st.plotly_chart(fig_radar,use_container_width=True)

_POS={"beat","upgrade","growth","record","surge","strong","buy","outperform","raise","positive","profit","exceed","bullish","rally","gain"}
_NEG={"miss","downgrade","drop","risk","loss","weak","cut","below","warn","decline","negative","bearish","fall","crash","lawsuit","recall"}

def fetch_news(ticker_obj):
    news_list=[]; ns=0
    try:
        raw=ticker_obj.news or []
        for item in raw[:12]:
            title=publisher=""
            if isinstance(item,dict) and "content" in item:
                c=item["content"]
                if isinstance(c,dict):
                    title=c.get("title","") or c.get("headline","")
                    prov=c.get("provider",{}) or c.get("publisher",{})
                    publisher=(prov.get("displayName","") or prov.get("name","")) if isinstance(prov,dict) else str(prov)
            if not title and isinstance(item,dict):
                title=item.get("title","") or item.get("headline","")
                publisher=item.get("publisher","") or item.get("source","")
            if not title: continue
            title=str(title).strip(); publisher=str(publisher).strip()
            words=set(title.lower().replace(","," ").replace("."," ").split())
            sent="NEUTRAL"
            if words&_POS: ns+=3; sent="POSITIVE"
            elif words&_NEG: ns-=4; sent="NEGATIVE"
            news_list.append({"title":title,"publisher":publisher,"sentiment":sent})
    except: pass
    return news_list,ns

def fetch_quick(ticker):
    try:
        s=yf.Ticker(ticker); df=s.history(period="5d")
        if df.empty or len(df)<2: return None
        price=float(df["Close"].iloc[-1]); prev=float(df["Close"].iloc[-2])
        info={}
        try: info=s.info or {}
        except: pass
        return {"ticker":ticker,"name":(info.get("shortName","") or info.get("longName","") or ticker)[:22],"price":price,"dchg":(price-prev)/prev*100,"mktcap":info.get("marketCap"),"action":"—","final":0}
    except: return None

def analyze_stock(ticker):
    try:
        s=yf.Ticker(ticker); df=s.history(period="2y")
        if df.empty or len(df)<100: return None
        df=add_indicators(df); lt=df.iloc[-1]; prev=df.iloc[-2]
        price=float(lt["Close"])
        info={}
        try: info=s.info or {}
        except: pass
        rsi=float(lt["RSI"])
        bb_pct=(price-float(lt["BB_L"]))/(float(lt["BB_U"])-float(lt["BB_L"])+1e-9)
        ts=0
        ts+=15 if rsi<35 else(-15 if rsi>70 else 0)
        ts+=12 if price>float(lt["EMA200"]) else -12
        ts+=8  if float(lt["MACD"])>float(lt["MACD_S"]) else -8
        ts+=6  if float(lt["EMA20"])>float(lt["EMA50"]) else -6
        ts+=5  if(is_num(lt["RVOL"]) and float(lt["RVOL"])>1.5) else 0
        ts+=5  if bb_pct<0.2 else(-5 if bb_pct>0.8 else 0)
        pe=info.get("trailingPE"); growth=info.get("revenueGrowth",0) or 0
        margin=info.get("profitMargins",0) or 0; roe=info.get("returnOnEquity",0) or 0
        fs=0
        fs+=8 if is_num(pe) and 0<float(pe)<25 else(-5 if is_num(pe) and float(pe)>50 else 0)
        fs+=8 if growth>0.15 else(4 if growth>0.05 else -4)
        fs+=5 if margin>0.15 else(2 if margin>0.05 else -3)
        fs+=5 if roe>0.15 else 0
        news_list,ns=fetch_news(s)
        final=clamp(50+ts+fs+ns*1.2)
        action=_score_to_action(final)
        atr=float(lt["ATR"]) if is_num(lt["ATR"]) else price*0.02
        dchg=(price-float(prev["Close"]))/float(prev["Close"])*100 if is_num(prev["Close"]) else 0
        return dict(ticker=ticker,name=info.get("longName",ticker),price=price,dchg=dchg,
            rsi=rsi,stochrsi=float(lt["StochRSI"]),macd=float(lt["MACD"]),macd_s=float(lt["MACD_S"]),
            bb_u=float(lt["BB_U"]),bb_l=float(lt["BB_L"]),bb_pct=bb_pct,
            rvol=float(lt["RVOL"]) if is_num(lt["RVOL"]) else 1.0,
            hvol=float(lt["HVOL30"]) if is_num(lt["HVOL30"]) else 0,
            atr=atr,risk_pct=atr/price*100,action=action,final=final,ts=ts,fs=fs,ns=ns,
            df=df,lt=lt,info=info,news=news_list,
            ema9=float(lt["EMA9"]),ema20=float(lt["EMA20"]),ema50=float(lt["EMA50"]),ema200=float(lt["EMA200"]),
            entry_lo=round(price*0.99,2),entry_hi=round(price*1.005,2),
            stop=round(price-atr*2,2),t1=round(price+atr*2,2),t2=round(price+atr*4,2),t3=round(price+atr*6,2),
            hi52=info.get("fiftyTwoWeekHigh",price),lo52=info.get("fiftyTwoWeekLow",price),
            mktcap=info.get("marketCap"),pe=pe,fwd_pe=info.get("forwardPE"),
            pb=info.get("priceToBook"),ps=info.get("priceToSalesTrailingTwelveMonths"),
            growth=growth,margin=margin,roe=roe,debt_eq=info.get("debtToEquity"),
            div_yield=info.get("dividendYield"),beta=info.get("beta"),
            sector=info.get("sector","N/A"),industry=info.get("industry","N/A"),
            news_en="Positive" if ns>5 else("Negative" if ns<-5 else "Neutral"),
            news_fa="مثبت" if ns>5 else("منفی" if ns<-5 else "خنثی"))
    except: return None

def build_chart(r):
    df=r["df"].tail(180)
    fig=make_subplots(rows=4,cols=1,shared_xaxes=True,vertical_spacing=0.032,row_heights=[0.52,0.18,0.15,0.15],subplot_titles=("Price · EMAs · Bollinger Bands","Volume","RSI (14)","MACD"))
    fig.add_trace(go.Candlestick(x=df.index,open=df["Open"],high=df["High"],low=df["Low"],close=df["Close"],name="Price",increasing_fillcolor="#dcfce7",increasing_line_color="#16a34a",decreasing_fillcolor="#fee2e2",decreasing_line_color="#dc2626"),row=1,col=1)
    for col,color,w in [("EMA9","#10b981",1.2),("EMA20","#3b82f6",1.5),("EMA50","#f59e0b",1.5),("EMA200","#7c3aed",2)]:
        fig.add_trace(go.Scatter(x=df.index,y=df[col],name=col,line=dict(color=color,width=w)),row=1,col=1)
    fig.add_trace(go.Scatter(x=df.index,y=df["BB_U"],line=dict(color="#94a3b8",width=1,dash="dash"),showlegend=False),row=1,col=1)
    fig.add_trace(go.Scatter(x=df.index,y=df["BB_L"],line=dict(color="#94a3b8",width=1,dash="dash"),showlegend=False,fill="tonexty",fillcolor="rgba(148,163,184,0.07)"),row=1,col=1)
    fig.add_hline(y=r["stop"],line=dict(color="#ef4444",width=1.5,dash="dot"),row=1,annotation_text="SL",annotation_font_color="#ef4444",annotation_position="left")
    fig.add_hline(y=r["t1"],line=dict(color="#16a34a",width=1.5,dash="dot"),row=1,annotation_text="T1",annotation_font_color="#16a34a",annotation_position="left")
    fig.add_hline(y=r["t2"],line=dict(color="#0ea5e9",width=1.5,dash="dot"),row=1,annotation_text="T2",annotation_font_color="#0ea5e9",annotation_position="left")
    vc=["#dcfce7" if c>=o else "#fee2e2" for c,o in zip(df["Close"],df["Open"])]
    fig.add_trace(go.Bar(x=df.index,y=df["Volume"],marker_color=vc,showlegend=False),row=2,col=1)
    fig.add_trace(go.Scatter(x=df.index,y=df["AvgVol"],line=dict(color="#f59e0b",width=1.5),showlegend=False),row=2,col=1)
    fig.add_trace(go.Scatter(x=df.index,y=df["RSI"],line=dict(color="#7c3aed",width=2),showlegend=False),row=3,col=1)
    fig.add_hline(y=70,line=dict(color="#ef4444",width=1,dash="dash"),row=3)
    fig.add_hline(y=30,line=dict(color="#16a34a",width=1,dash="dash"),row=3)
    fig.add_hrect(y0=30,y1=70,fillcolor="rgba(148,163,184,0.07)",line_width=0,row=3,col=1)
    mc=["#16a34a" if v>=0 else "#ef4444" for v in df["MACD_H"]]
    fig.add_trace(go.Bar(x=df.index,y=df["MACD_H"],marker_color=mc,showlegend=False),row=4,col=1)
    fig.add_trace(go.Scatter(x=df.index,y=df["MACD"],line=dict(color="#3b82f6",width=1.5),showlegend=False),row=4,col=1)
    fig.add_trace(go.Scatter(x=df.index,y=df["MACD_S"],line=dict(color="#f59e0b",width=1.5),showlegend=False),row=4,col=1)
    fig.update_layout(template="plotly_white",height=720,margin=dict(l=0,r=0,t=36,b=0),paper_bgcolor="#ffffff",plot_bgcolor="#ffffff",font=dict(family="Inter",size=12,color="#334155"),xaxis_rangeslider_visible=False,legend=dict(orientation="h",y=1.02,x=0,font=dict(size=11)))
    for i in range(1,5):
        fig.update_xaxes(showgrid=True,gridcolor="#f1f5f9",linecolor="#e2e8f0",row=i,col=1)
        fig.update_yaxes(showgrid=True,gridcolor="#f1f5f9",linecolor="#e2e8f0",row=i,col=1)
    return fig

def render_advisor(r):
    t=r["ticker"]; name=esc(r["name"]); price=r["price"]; rsi=r["rsi"]; action=r["action"]
    trend_en=("bullish — above the 200-day moving average" if price>r["ema200"] else "bearish — below the 200-day moving average")
    rsi_en=("overbought (short-term pullback possible)" if rsi>70 else "oversold (potential buying opportunity)" if rsi<35 else "neutral — no extreme reading")
    macd_en=("bullish crossover — upward momentum" if r["macd"]>r["macd_s"] else "bearish crossover — downward momentum")
    bb_en=("near upper band — stretched, caution on new longs" if r["bb_pct"]>0.8 else "near lower band — mean-reversion opportunity" if r["bb_pct"]<0.2 else "mid-range — within normal Bollinger territory")
    fund_en="solid" if r["fs"]>5 else("mixed" if r["fs"]>-5 else "weak")
    pe_s=(fmt(r["pe"],1)+"x") if is_num(r["pe"]) else "N/A"
    gr_s=(fmt(r["growth"]*100,1)+"%") if is_num(r["growth"]) else "N/A"
    pm_s=(fmt(r["margin"]*100,1)+"%") if is_num(r["margin"]) else "N/A"
    rvol_s=fmt(r["rvol"],2)+"x"; rvol_lbl="elevated" if r["rvol"]>1.5 else "normal"
    atr_s=money(r["atr"]); rp_s=fmt(r["risk_pct"],1)+"%"
    sector_s=esc(r["sector"]); ind_s=esc(r["industry"])
    ns_s=f"{r['ns']:+.0f}"; sc_s=f"{r['final']:.0f}/100"; final_s=f"{r['final']:.0f}"
    smart_en=("Smart money appears to accumulate at current levels." if rsi<50 else "Short-term traders may look to take profits near current levels.")
    rr_val=round((r["t1"]-price)/(price-r["stop"]),2) if price-r["stop"]>0 else "N/A"; rr_s=str(rr_val)
    trend_fa=("صعودی — بالاتر از میانگین ۲۰۰ روزه" if price>r["ema200"] else "نزولی — پایین‌تر از میانگین ۲۰۰ روزه")
    rsi_fa=("اشباع خرید — احتمال اصلاح کوتاه‌مدت" if rsi>70 else "اشباع فروش — فرصت احتمالی خرید" if rsi<35 else "متعادل — بدون سیگنال افراطی")
    macd_fa=("کراس صعودی — مومنتوم مثبت" if r["macd"]>r["macd_s"] else "کراس نزولی — مومنتوم منفی")
    bb_fa=("نزدیک باند بالایی — احتیاط در ورود" if r["bb_pct"]>0.8 else "نزدیک باند پایینی — فرصت برگشت" if r["bb_pct"]<0.2 else "در محدوده میانی — وضعیت عادی")
    fund_fa="قوی" if r["fs"]>5 else("متوسط" if r["fs"]>-5 else "ضعیف")
    rvol_lbl_fa="بالاتر از میانگین" if r["rvol"]>1.5 else "عادی"
    smart_fa=("سرمایه هوشمند در حال انباشت به نظر می‌رسد." if rsi<50 else "معامله‌گران کوتاه‌مدت ممکن است سود شناسایی کنند.")
    action_fa=FA_ACTION.get(action,action)
    news_en_s=esc(r["news_en"]); news_fa_s=r["news_fa"]
    el_s=money(r["entry_lo"]); eh_s=money(r["entry_hi"]); sl_s=money(r["stop"])
    t1_s=money(r["t1"]); t2_s=money(r["t2"]); t3_s=money(r["t3"])
    html_block=(
        '<div class="adv-wrap"><div class="adv-head"><span style="font-size:22px;">🎩</span><div>'
        f'<div class="adv-head-en">Senior Advisor Report — {name} ({t})</div>'
        f'<div class="adv-head-fa">گزارش مشاور ارشد — {name} ({t})</div>'
        '</div></div><div class="adv-body"><div class="adv-en">'
        '<h4>1 — Technical Analysis</h4>'
        f'<p><strong>{t}</strong> is in a <strong>{trend_en}</strong> structure. RSI at <strong>{rsi:.1f}</strong> — <strong>{rsi_en}</strong>. MACD: <strong>{macd_en}</strong>. Bollinger: <strong>{bb_en}</strong>. RVOL: <strong>{rvol_s}</strong> ({rvol_lbl}). ATR: <strong>{atr_s}</strong> ({rp_s} of price).</p>'
        '<h4>2 — Fundamental Analysis</h4>'
        f'<p>Exhibits <strong>{fund_en} fundamentals</strong>. P/E: <strong>{pe_s}</strong> &nbsp;·&nbsp; Revenue growth: <strong>{gr_s}</strong> &nbsp;·&nbsp; Net margin: <strong>{pm_s}</strong>. Sector: <strong>{sector_s}</strong> ({ind_s}).</p>'
        '<h4>3 — Sentiment & News</h4>'
        f'<p>News: <strong>{news_en_s}</strong> (score: <strong>{ns_s}</strong>). {smart_en}</p>'
        '<h4>4 — Trade Plan</h4>'
        f'<p>Signal: <strong>{action}</strong> &nbsp;·&nbsp; Confidence: <strong>{sc_s}</strong><br>Entry: <strong>{el_s} – {eh_s}</strong><br>Stop-loss: <strong>{sl_s}</strong> (2×ATR)<br>T1: <strong>{t1_s}</strong> &nbsp;|&nbsp; T2: <strong>{t2_s}</strong> &nbsp;|&nbsp; T3: <strong>{t3_s}</strong><br>Risk/Reward: <strong>{rr_s}</strong></p>'
        '</div><div class="adv-fa">'
        '<h4>۱ — تحلیل تکنیکال</h4>'
        f'<p>سهم {N(t)} در ساختاری <strong>{trend_fa}</strong> قرار دارد. RSI برابر {N(f"{rsi:.1f}")} — وضعیت <strong>{rsi_fa}</strong>. MACD: <strong>{macd_fa}</strong>. بولینگر: <strong>{bb_fa}</strong>. حجم نسبی {N(rvol_s)} ({rvol_lbl_fa}). ATR: {N(atr_s)} ({N(rp_s)} از قیمت).</p>'
        '<h4>۲ — تحلیل بنیادی</h4>'
        f'<p>بنیادی <strong>{fund_fa}</strong>. P/E: {N(pe_s)} &nbsp;·&nbsp; رشد درآمد: {N(gr_s)} &nbsp;·&nbsp; حاشیه: {N(pm_s)}. بخش: <strong>{sector_s}</strong> ({ind_s}).</p>'
        '<h4>۳ — روانشناسی و اخبار</h4>'
        f'<p>اخبار: <strong>{news_fa_s}</strong> (امتیاز: {N(ns_s)}). {smart_fa}</p>'
        '<h4>۴ — برنامه معاملاتی</h4>'
        f'<p>سیگنال: <strong>{action_fa}</strong> &nbsp;·&nbsp; اطمینان: {N(f"{final_s}/۱۰۰")}<br>ورود: {N(f"{el_s} – {eh_s}")}<br>حد ضرر: {N(sl_s)} (۲×ATR)<br>T1: {N(t1_s)} &nbsp;|&nbsp; T2: {N(t2_s)} &nbsp;|&nbsp; T3: {N(t3_s)}<br>ریسک/ریوارد: {N(rr_s)}</p>'
        '</div></div></div>'
    )
    st.markdown(html_block, unsafe_allow_html=True)

def chat_respond(q,results):
    if not results: return "⚠️ Please run the analysis first."
    ql=q.lower()
    focus=next((r for r in results if r["ticker"].lower() in ql),results[-1]); t=focus["ticker"]
    tf=compute_timeframe_signals(focus)
    if any(w in ql for w in ["short","کوتاه"]):
        d=tf["short"]; return f"⚡ **{t}** Short-Term: **{d['action']}** ({d['score']:.0f}/100). {' · '.join(d['indicators'][:3])}"
    if any(w in ql for w in ["medium","میان"]):
        d=tf["medium"]; return f"📅 **{t}** Medium-Term: **{d['action']}** ({d['score']:.0f}/100). {' · '.join(d['indicators'][:3])}"
    if any(w in ql for w in ["long","بلند"]):
        d=tf["long"]; return f"📆 **{t}** Long-Term: **{d['action']}** ({d['score']:.0f}/100). {' · '.join(d['indicators'][:3])}"
    if any(w in ql for w in ["buy","خرید","بخر"]):
        if "BUY" in focus["action"]: return f"✅ **{t}** — {focus['action']} ({focus['final']:.0f}/100). Entry: **{money(focus['entry_lo'])}** · Stop: **{money(focus['stop'])}**."
        return f"⚠️ **{t}** signal is **{focus['action']}** — not a buy right now."
    if any(w in ql for w in ["sell","فروش","بفروش"]):
        if "SELL" in focus["action"]: return f"🔴 **{t}** — {focus['action']}. Stop: **{money(focus['stop'])}**."
        return f"🟢 **{t}** trend intact. Stop at **{money(focus['stop'])}**."
    if any(w in ql for w in ["best","بهترین","compare","مقایسه"]):
        b=max(results,key=lambda x:x["final"]); return f"🏆 **{b['ticker']}** scores **{b['final']:.0f}/100** — {b['action']}."
    if any(w in ql for w in ["stop","حد ضرر","استاپ"]):
        return f"🛑 **{t}** stop: **{money(focus['stop'])}** (ATR={money(focus['atr'])})."
    if any(w in ql for w in ["target","هدف","tp"]):
        return f"🎯 **{t}** — T1:{money(focus['t1'])} · T2:{money(focus['t2'])} · T3:{money(focus['t3'])}."
    if "rsi" in ql:
        s="overbought" if focus["rsi"]>70 else("oversold" if focus["rsi"]<35 else "neutral")
        return f"📊 **{t}** RSI: **{focus['rsi']:.1f}** — {s}."
    if any(w in ql for w in ["sector","بخش","industry"]):
        return f"🏢 **{t}** — {focus['sector']} / {focus['industry']}."
    if any(w in ql for w in ["score","امتیاز"]):
        return f"🔢 **{t}** Score: **{focus['final']:.0f}/100** (Tech:{focus['ts']:+.0f} · Fund:{focus['fs']:+.0f} · Sent:{focus['ns']:+.0f})"
    if any(w in ql for w in ["timeframe","زمان","horizon"]):
        return (f"⏱️ **{t}** Timeframes:\n- Short: **{tf['short']['action']}** ({tf['short']['score']:.0f}/100)\n- Medium: **{tf['medium']['action']}** ({tf['medium']['score']:.0f}/100)\n- Long: **{tf['long']['action']}** ({tf['long']['score']:.0f}/100)")
    return (f"📌 **{t}** — {focus['action']} · Score:{focus['final']:.0f}/100 · Price:{money(focus['price'])} · RSI:{focus['rsi']:.1f} · S:{tf['short']['action']} · M:{tf['medium']['action']} · L:{tf['long']['action']} · Entry:{money(focus['entry_lo'])} · Stop:{money(focus['stop'])} · T1:{money(focus['t1'])}")

def main():
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(
        '<div class="pro-header"><h1>📈 ProTrader Intelligence Platform</h1>'
        '<p>Institutional-grade · Technical · Fundamental · Sentiment · Risk Management</p>'
        '<div class="badges">'
        '<span class="badge">Real-Time Data</span><span class="badge">10+ Indicators</span>'
        '<span class="badge">Short/Medium/Long Signals</span><span class="badge">EN / فارسی Reports</span>'
        '<span class="badge">Market Scanner 200+</span><span class="badge">Risk Analyzer</span>'
        '<span class="badge">Portfolio P&L</span><span class="badge">AI Chat</span>'
        '</div></div>', unsafe_allow_html=True
    )

    with st.sidebar:
        st.markdown("### 🔍 Scanner")
        tickers_input=st.text_area("Tickers (comma-separated)",value=st.session_state.tickers_input,placeholder="AAPL, NVDA, TSLA, SHOP.TO",height=76)
        analyze_btn=st.button("🚀 Run Deep Analysis",type="primary",use_container_width=True)
        st.divider()
        st.markdown("### 👁 Watchlist")
        col_a,col_b=st.columns([3,1])
        wl_add=col_a.text_input("Add ticker",placeholder="e.g. ORCL",label_visibility="collapsed")
        if col_b.button("＋",use_container_width=True) and wl_add.strip():
            sym=wl_add.strip().upper()
            if sym not in st.session_state.watchlist:
                st.session_state.watchlist.append(sym); st.session_state.wl_loaded=False; st.toast(f"Added {sym}")
        if not st.session_state.wl_loaded:
            with st.spinner("Loading watchlist…"):
                for sym in st.session_state.watchlist:
                    if sym not in st.session_state.wl_data:
                        q=fetch_quick(sym)
                        if q: st.session_state.wl_data[sym]=q
            st.session_state.wl_loaded=True
        if st.button("🔄 Refresh Watchlist",use_container_width=True):
            with st.spinner("Refreshing…"):
                for sym in st.session_state.watchlist:
                    q=fetch_quick(sym)
                    if q: st.session_state.wl_data[sym]=q
            st.toast("Watchlist refreshed!")
        st.divider()
        st.markdown("### ⏰ Price Alarms")
        alarm_options=[r["ticker"] for r in st.session_state.results] or ["(run analysis first)"]
        alarm_t=st.selectbox("Ticker",options=alarm_options,key="alarm_tk")
        alarm_p=st.number_input("Target ($)",value=0.0,step=0.5)
        alarm_d=st.selectbox("Direction",["Above","Below"])
        if st.button("🔔 Set Alarm",use_container_width=True) and alarm_p>0:
            st.session_state.alarms.append({"ticker":alarm_t,"target":alarm_p,"dir":alarm_d,"active":True})
            st.toast(f"Alarm: {alarm_t} {alarm_d} {money(alarm_p)}")
        for a in [x for x in st.session_state.alarms if x["active"]]:
            st.markdown(f'<div class="alarm-card">🔔 {a["ticker"]} {a["dir"]} {money(a["target"])}</div>',unsafe_allow_html=True)
        st.divider()
        st.markdown("### 💼 Add Position")
        pf_t=st.text_input("Ticker",placeholder="AAPL",key="pf_t")
        pf_s=st.number_input("Shares",value=0.0,step=1.0,key="pf_s")
        pf_c=st.number_input("Avg Cost ($)",value=0.0,step=0.01,key="pf_c")
        if st.button("➕ Add Position",use_container_width=True):
            if pf_t and pf_s>0 and pf_c>0:
                st.session_state.portfolio.append({"ticker":pf_t.upper(),"shares":pf_s,"cost":pf_c})
                st.toast(f"Added {pf_t.upper()}")

    if analyze_btn:
        st.session_state.tickers_input=tickers_input
        tickers=[x.strip().upper() for x in tickers_input.split(",") if x.strip()]
        st.session_state.results=[]
        prog=st.progress(0,text="Initializing…")
        for i,t in enumerate(tickers):
            prog.progress((i+0.5)/len(tickers),text=f"Analyzing {t}…")
            res=analyze_stock(t)
            if res:
                st.session_state.results.append(res)
                st.session_state.wl_data[t]={"ticker":t,"name":res["name"][:22],"price":res["price"],"dchg":res["dchg"],"mktcap":res["mktcap"],"action":res["action"],"final":res["final"]}
        prog.progress(1.0,text="Done!"); time.sleep(0.35); prog.empty()
        if st.session_state.results:
            st.session_state.ready=True; st.toast(f"✅ {len(st.session_state.results)} stocks analyzed!")
        else:
            st.error("⚠️ Could not fetch data. Check ticker symbols.")

    for alarm in st.session_state.alarms:
        if alarm["active"]:
            for r in st.session_state.results:
                if alarm["ticker"]==r["ticker"]:
                    hit=((alarm["dir"]=="Above" and r["price"]>=alarm["target"]) or (alarm["dir"]=="Below" and r["price"]<=alarm["target"]))
                    if hit:
                        st.markdown(f'<div class="alarm-fire">🔔 ALARM — {alarm["ticker"]} {alarm["dir"]} {money(alarm["target"])} | Now: {money(r["price"])}</div>',unsafe_allow_html=True)
                        alarm["active"]=False

    if st.session_state.ready and st.session_state.results:
        tabs=st.tabs(["📊 Signals","🎩 Advisor EN/FA","📈 Charts","🏢 Fundamentals","📰 News","👁 Watchlist","💼 Portfolio","🌐 Market Scanner","🧠 Risk Analyzer","💬 AI Chat"])

        with tabs[0]:
            results=st.session_state.results
            if len(results)>1:
                st.markdown('<p class="sec-lbl">Quick Comparison</p>',unsafe_allow_html=True)
                comp=[{"Ticker":r["ticker"],"Name":r["name"][:24],"Price":money(r["price"]),"Change":f"{r['dchg']:+.2f}%","Signal":r["action"],"Score":f"{r['final']:.0f}/100","RSI":f"{r['rsi']:.1f}","Mkt Cap":big(r["mktcap"])} for r in results]
                st.dataframe(pd.DataFrame(comp),use_container_width=True,hide_index=True)
            for r in results:
                box="sig-buy" if "BUY" in r["action"] else("sig-sell" if "SELL" in r["action"] else "sig-hold")
                acls="sig-action-buy" if "BUY" in r["action"] else("sig-action-sell" if "SELL" in r["action"] else "sig-action-hold")
                fcls="sbar-buy" if "BUY" in r["action"] else("sbar-sell" if "SELL" in r["action"] else "sbar-hold")
                chg_c="#16a34a" if r["dchg"]>=0 else "#dc2626"
                fa_act=FA_ACTION.get(r["action"],"")
                st.markdown(
                    f'<div class="{box}"><div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:10px;"><div><p class="sig-ticker">{r["ticker"]}<span style="font-size:14px;font-weight:500;color:#64748b;">&nbsp;{esc(r["name"][:30])}</span></p><p class="{acls}">{r["action"]}<span style="font-family:\'Vazirmatn\',Tahoma,sans-serif;font-size:15px;font-weight:600;direction:rtl;unicode-bidi:isolate;">&nbsp;{fa_act}</span></p></div><div style="text-align:right;"><p style="font-size:26px;font-weight:800;color:#0f172a;margin:0;">{money(r["price"])}</p><p style="font-size:13px;color:{chg_c};font-weight:600;margin:0;">{r["dchg"]:+.2f}% today</p></div></div>'
                    f'<div class="chips"><div class="chip"><div class="chip-lbl">Score</div><div class="chip-val">{r["final"]:.0f}</div><div class="chip-sub">/100</div></div><div class="chip"><div class="chip-lbl">RSI</div><div class="chip-val">{r["rsi"]:.1f}</div></div><div class="chip"><div class="chip-lbl">RVOL</div><div class="chip-val">{r["rvol"]:.2f}x</div></div><div class="chip"><div class="chip-lbl">HVol</div><div class="chip-val">{r["hvol"]:.0f}%</div></div><div class="chip"><div class="chip-lbl">ATR</div><div class="chip-val" style="font-size:14px;">{money(r["atr"])}</div></div><div class="chip"><div class="chip-lbl">Beta</div><div class="chip-val">{fmt(r["beta"],2) if is_num(r["beta"]) else "N/A"}</div></div></div>'
                    f'<div class="sig-meta"><span><b>📍 Entry:</b> {money(r["entry_lo"])} – {money(r["entry_hi"])}</span><span><b style="color:#b91c1c;">🛑 Stop:</b> {money(r["stop"])}</span><span><b style="color:#16a34a;">🎯 T1:</b> {money(r["t1"])}</span><span><b style="color:#0ea5e9;">🎯 T2:</b> {money(r["t2"])}</span><span><b style="color:#7c3aed;">🎯 T3:</b> {money(r["t3"])}</span></div>'
                    f'<div style="margin-top:10px;"><div style="font-size:11px;color:#64748b;margin-bottom:3px;">Confidence — {r["final"]:.0f}/100</div><div class="sbar-track"><div class="{fcls}" style="width:{r["final"]}%;"></div></div></div></div>',
                    unsafe_allow_html=True
                )
                st.markdown('<div style="margin:-6px 0 16px 0;padding:0 4px;"><div style="font-size:11px;font-weight:700;color:#64748b;text-transform:uppercase;letter-spacing:.6px;margin-bottom:8px;">⏱️ Timeframe Breakdown — تفکیک سیگنال بر اساس بازه زمانی</div></div>',unsafe_allow_html=True)
                render_timeframe_signals(r)
                st.markdown('<hr style="margin:18px 0;"/>',unsafe_allow_html=True)

        with tabs[1]:
            st.markdown('<p class="sec-lbl">Bilingual Advisor Reports — English (left) · گزارش فارسی (راست)</p>',unsafe_allow_html=True)
            for r in st.session_state.results: render_advisor(r)

        with tabs[2]:
            sel=st.selectbox("Select ticker",[r["ticker"] for r in st.session_state.results])
            r=next((x for x in st.session_state.results if x["ticker"]==sel),None)
            if r:
                st.plotly_chart(build_chart(r),use_container_width=True)
                st.markdown('<p class="sec-lbl">Indicator Snapshot</p>',unsafe_allow_html=True)
                idata={"Indicator":["EMA 9","EMA 20","EMA 50","EMA 200","RSI (14)","Stoch RSI","MACD","MACD Signal","BB Upper","BB Lower","ATR","RVOL","HVol (30d ann.)"],"Value":[money(r["ema9"]),money(r["ema20"]),money(r["ema50"]),money(r["ema200"]),f"{r['rsi']:.2f}",f"{r['stochrsi']:.2f}",f"{r['macd']:.4f}",f"{r['macd_s']:.4f}",money(r["bb_u"]),money(r["bb_l"]),money(r["atr"]),f"{r['rvol']:.2f}x",f"{r['hvol']:.1f}%"]}
                st.dataframe(pd.DataFrame(idata),use_container_width=True,hide_index=True)
                st.markdown('<p class="sec-lbl">⏱️ Timeframe Signal Breakdown</p>',unsafe_allow_html=True)
                render_timeframe_signals(r)

        with tabs[3]:
            st.markdown('<p class="sec-lbl">Fundamental Data</p>',unsafe_allow_html=True)
            frows=[{"Ticker":r["ticker"],"Name":r["name"][:22],"Mkt Cap":big(r["mktcap"]),"P/E":fmt(r["pe"],1) if is_num(r["pe"]) else "N/A","Fwd P/E":fmt(r["fwd_pe"],1) if is_num(r["fwd_pe"]) else "N/A","P/B":fmt(r["pb"],2) if is_num(r["pb"]) else "N/A","P/S":fmt(r["ps"],2) if is_num(r["ps"]) else "N/A","Rev Gr":pct(r["growth"]),"Net Mrg":pct(r["margin"]),"ROE":pct(r["roe"]),"D/E":fmt(r["debt_eq"],2) if is_num(r["debt_eq"]) else "N/A","Div Yld":pct(r["div_yield"]),"Beta":fmt(r["beta"],2) if is_num(r["beta"]) else "N/A","52W Hi":money(r["hi52"]),"52W Lo":money(r["lo52"]),"Sector":r["sector"]} for r in st.session_state.results]
            st.dataframe(pd.DataFrame(frows),use_container_width=True,hide_index=True)
            st.markdown('<p class="sec-lbl">52-Week Range Gauges</p>',unsafe_allow_html=True)
            gcols=st.columns(min(len(st.session_state.results),3))
            for i,r in enumerate(st.session_state.results):
                lo,hi,p=float(r["lo52"]),float(r["hi52"]),r["price"]; rng=hi-lo if hi!=lo else 1
                with gcols[i%len(gcols)]:
                    fg=go.Figure(go.Indicator(mode="gauge+number",value=p,title={"text":r["ticker"],"font":{"size":14}},gauge={"axis":{"range":[lo,hi]},"bar":{"color":"#3b82f6"},"steps":[{"range":[lo,lo+rng*0.33],"color":"#fee2e2"},{"range":[lo+rng*0.33,lo+rng*0.66],"color":"#fef3c7"},{"range":[lo+rng*0.66,hi],"color":"#dcfce7"}]}))
                    fg.update_layout(height=200,margin=dict(l=14,r=14,t=34,b=6),paper_bgcolor="#fff",font=dict(color="#1e293b"))
                    st.plotly_chart(fg,use_container_width=True)

        with tabs[4]:
            st.markdown('<p class="sec-lbl">News Feed & Sentiment Analysis</p>',unsafe_allow_html=True)
            for r in st.session_state.results:
                sent_cls="sent-pos" if r["news_en"]=="Positive" else("sent-neg" if r["news_en"]=="Negative" else "sent-neu")
                st.markdown(f'<div class="news-section-hdr"><span style="font-size:16px;">📰</span><span><strong>{esc(r["ticker"])}</strong> — {esc(r["name"][:30])}</span><span class="{sent_cls}">{esc(r["news_en"])}</span><span style="color:#94a3b8;font-size:12px;margin-left:auto;">score: {r["ns"]:+.0f}</span></div>',unsafe_allow_html=True)
                if r["news"]:
                    for n in r["news"]:
                        dot={"POSITIVE":"nd-pos","NEGATIVE":"nd-neg"}.get(n["sentiment"],"nd-neu")
                        sc={"POSITIVE":"sent-pos","NEGATIVE":"sent-neg"}.get(n["sentiment"],"sent-neu")
                        st.markdown(f'<div class="news-item"><div class="{dot}"></div><div style="flex:1;"><div class="news-title">{esc(n["title"])}</div><div class="news-pub">{esc(n["publisher"])} &nbsp;·&nbsp; <span class="{sc}">{n["sentiment"]}</span></div></div></div>',unsafe_allow_html=True)
                else:
                    st.markdown('<div class="news-empty">📡 News unavailable — try again in a few minutes.</div>',unsafe_allow_html=True)
                st.write("")

        with tabs[5]:
            st.markdown('<p class="sec-lbl">Watchlist</p>',unsafe_allow_html=True)
            merged={}
            for sym in st.session_state.watchlist:
                full=next((r for r in st.session_state.results if r["ticker"]==sym),None)
                if full: merged[sym]={"ticker":sym,"name":full["name"][:24],"price":full["price"],"dchg":full["dchg"],"mktcap":full["mktcap"],"action":full["action"],"final":full["final"]}
                elif sym in st.session_state.wl_data: merged[sym]={**st.session_state.wl_data[sym]}
            if merged:
                st.markdown('<div class="wl-header"><span style="min-width:62px;">Ticker</span><span style="flex:1;padding:0 10px;">Company</span><span style="min-width:72px;text-align:right;">Price</span><span style="min-width:72px;text-align:right;">Change</span><span style="min-width:90px;text-align:right;">Mkt Cap</span><span style="min-width:88px;text-align:right;">Signal</span></div>',unsafe_allow_html=True)
                for sym,d in merged.items():
                    chg_c="wl-up" if d.get("dchg",0)>=0 else "wl-dn"
                    sig_cls="wl-sig-b" if "BUY" in str(d.get("action","")) else("wl-sig-s" if "SELL" in str(d.get("action","")) else "wl-sig-h")
                    st.markdown(f'<div class="wl-row"><span class="wl-ticker">{esc(d["ticker"])}</span><span class="wl-name">{esc(d.get("name","—"))}</span><span class="wl-price">{money(d.get("price"))}</span><span class="{chg_c}">{d.get("dchg",0):+.2f}%</span><span style="min-width:90px;text-align:right;font-size:12px;color:#64748b;">{big(d.get("mktcap"))}</span><span style="min-width:88px;text-align:right;"><span class="wl-sig {sig_cls}">{esc(str(d.get("action","—")))}</span></span></div>',unsafe_allow_html=True)
                rm=st.selectbox("Remove from watchlist",["—"]+st.session_state.watchlist,key="wl_rm")
                if st.button("🗑 Remove",key="wl_rm_btn") and rm!="—":
                    st.session_state.watchlist.remove(rm); st.session_state.wl_data.pop(rm,None); st.rerun()
                in_wl=[r for r in st.session_state.results if r["ticker"] in merged]
                if len(in_wl)>=2:
                    st.markdown('<p class="sec-lbl">Normalized Performance — last 60 days (base 100)</p>',unsafe_allow_html=True)
                    fig_wl=go.Figure()
                    for r in in_wl:
                        s60=r["df"]["Close"].tail(60)
                        fig_wl.add_trace(go.Scatter(x=s60.index,y=s60/s60.iloc[0]*100,name=r["ticker"],mode="lines",line=dict(width=2)))
                    fig_wl.update_layout(template="plotly_white",height=300,margin=dict(l=0,r=0,t=16,b=0),paper_bgcolor="#fff",plot_bgcolor="#fff",font=dict(family="Inter",size=12,color="#334155"),yaxis_title="Index (100=start)",legend=dict(orientation="h",y=1.02,x=0))
                    st.plotly_chart(fig_wl,use_container_width=True)
            else:
                st.info("Watchlist loading… Click 🔄 Refresh Watchlist in the sidebar if empty.")

        with tabs[6]:
            st.markdown('<p class="sec-lbl">Portfolio Tracker</p>',unsafe_allow_html=True)
            if not st.session_state.portfolio:
                st.info("Add positions via the sidebar.")
            else:
                rows=[]; tv=tc=0
                for pos in st.session_state.portfolio:
                    live=next((r for r in st.session_state.results if r["ticker"]==pos["ticker"]),None)
                    lp=live["price"] if live else None
                    cv=pos["shares"]*pos["cost"]; mv=pos["shares"]*lp if lp else cv
                    pnl=mv-cv; pnlp=pnl/cv*100 if cv else 0
                    tv+=mv; tc+=cv
                    rows.append({"Ticker":pos["ticker"],"Shares":f"{pos['shares']:,.0f}","Avg Cost":money(pos["cost"]),"Live Price":money(lp) if lp else "—","Mkt Value":money(mv),"Cost Basis":money(cv),"P&L ($)":f"${pnl:+,.2f}","P&L (%)":f"{pnlp:+.2f}%","Signal":live["action"] if live else "—"})
                st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
                if tc>0:
                    pnl_tot=tv-tc; c1,c2,c3=st.columns(3)
                    c1.metric("Total Market Value",money(tv))
                    c2.metric("Total Cost Basis",money(tc))
                    c3.metric("Total P&L",f"${pnl_tot:+,.2f}",f"{pnl_tot/tc*100:+.2f}%")
                    if len(rows)>1:
                        st.markdown('<p class="sec-lbl">Allocation</p>',unsafe_allow_html=True)
                        fig_pie=go.Figure(go.Pie(labels=[p["ticker"] for p in st.session_state.portfolio],values=[p["shares"]*(next((r["price"] for r in st.session_state.results if r["ticker"]==p["ticker"]),p["cost"])) for p in st.session_state.portfolio],hole=0.45,textinfo="label+percent"))
                        fig_pie.update_layout(height=280,margin=dict(l=0,r=0,t=10,b=0),paper_bgcolor="#fff",font=dict(family="Inter",size=12))
                        st.plotly_chart(fig_pie,use_container_width=True)

        with tabs[7]: render_market_scanner()
        with tabs[8]: render_risk_analyzer()

        with tabs[9]:
            st.markdown('<div class="chat-tip"><strong>🤖 Ask me:</strong><br>"Should I buy NVDA?" &nbsp;·&nbsp; "TSLA short-term signal?" &nbsp;·&nbsp; "AAPL long-term?" &nbsp;·&nbsp; "Which stock is best?" &nbsp;·&nbsp; "MSFT timeframe breakdown?" &nbsp;·&nbsp; "Score breakdown TSLA?"</div>',unsafe_allow_html=True)
            for msg in st.session_state.messages:
                with st.chat_message(msg["role"]): st.markdown(msg["content"])
            if uq:=st.chat_input("Ask about any analyzed stock…"):
                st.session_state.messages.append({"role":"user","content":uq})
                with st.chat_message("user"): st.markdown(uq)
                resp=chat_respond(uq,st.session_state.results)
                st.session_state.messages.append({"role":"assistant","content":resp})
                with st.chat_message("assistant"): st.markdown(resp)

    else:
        st.markdown(
            '<div class="panel" style="text-align:center;padding:52px 32px;">'
            '<div style="font-size:56px;margin-bottom:12px;">📈</div>'
            '<h2 style="color:#1e3a8a;font-weight:800;margin-bottom:6px;">Ready to Analyze</h2>'
            '<p style="color:#64748b;font-size:14px;max-width:560px;margin:0 auto 20px;">'
            'Enter tickers in the sidebar (e.g. <strong>AAPL, NVDA, TSLA</strong>) and click <strong>Run Deep Analysis</strong>. '
            'Use the <strong>🌐 Market Scanner</strong> tab to discover opportunities across all US & Canadian sectors. '
            'Use <strong>🧠 Risk Analyzer</strong> to get a personalized trading profile.</p>'
            '<div style="display:flex;gap:12px;justify-content:center;flex-wrap:wrap;">'
            '<div class="chip" style="min-width:130px;"><div class="chip-lbl">Indicators</div><div class="chip-val">10+</div><div class="chip-sub">RSI·MACD·BB·ATR</div></div>'
            '<div class="chip" style="min-width:130px;"><div class="chip-lbl">Timeframes</div><div class="chip-val">3</div><div class="chip-sub">Short·Medium·Long</div></div>'
            '<div class="chip" style="min-width:130px;"><div class="chip-lbl">Market Scan</div><div class="chip-val">200+</div><div class="chip-sub">US & Canada stocks</div></div>'
            '<div class="chip" style="min-width:130px;"><div class="chip-lbl">Risk IQ</div><div class="chip-val">8Q</div><div class="chip-sub">Personalized profile</div></div>'
            '</div></div>', unsafe_allow_html=True
        )

if __name__=="__main__":
    main()