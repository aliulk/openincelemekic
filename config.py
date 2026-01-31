import MetaTrader5 as mt5

# MT5 Terminal Settings
MT5_PATH = r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe"

# API Keys for Autonomous Coding (Strategy Evolver)
OPENAI_API_KEY = "" # Buraya OpenAI API anahtarınızı girin
ANTHROPIC_API_KEY = ""   # Veya Anthropic API anahtarı

# Telegram Settings (Optional)
TELEGRAM_BOT_TOKEN = ""


# Symbol Settings
SYMBOLS = [
    "EURUSDm", 
    "XAUUSDm", 
    "GBPUSDm", 
    "BTCUSDm", 
    "ETHUSDm", 
    "USDJPYm", 
    "XAGUSDm"
]

# Timeframe Settings
TIMEFRAMES = {
    "M1": mt5.TIMEFRAME_M1,
    "M5": mt5.TIMEFRAME_M5,
    "M15": mt5.TIMEFRAME_M15,
    "H1": mt5.TIMEFRAME_H1,
    "H4": mt5.TIMEFRAME_H4,
    "D1": mt5.TIMEFRAME_D1
}

# Consensus Engine Settings (The Central Brain)
# Strategy Weights (Total must reach threshold)
# Based on Historical Performance Analysis (2026-01-11)
STRATEGY_WEIGHTS = {
    'AI': 0.5,          # Low Win Rate (46%) - Needs confirmation
    'BINANCE': 0.5,     # Low Win Rate (37.5%) - Needs confirmation
    'QUANTUM': 1.0,     # Neutral
    'SOCIAL': 0.1,      # Poor Performance (12%)
    'CHAOS': 0.7,       # Neutral (reduced weight)
    'WHALE': 1.5,       # 🏆 TOP PERFORMER (85% Win Rate) - High Authority (reduced weight)
    'POST_NEWS': 1.5,   # Good Potential (63% Win Rate)
    'ORDER_FLOW': 0.5   # Instant Pressure (reduced weight)
}

# Voting Thresholds
# Voting Thresholds
CONSENSUS_THRESHOLD_BUY = 0.70   # Stricter Threshold (Was 0.65)
CONSENSUS_THRESHOLD_SELL = -0.70 # Stricter Threshold (Was -0.65)
MIN_VOTES_REQUIRED = 2           # Require at least two agreeing strategies

# Market Regime Thresholds (Hurst)
REGIME_TRENDING = 0.58       # Above this: Trend strategies dominate
REGIME_MEAN_REVERSION = 0.42 # Below this: Reversal strategies dominate

# Risk Management Settings
MAX_RISK_PER_TRADE = 0.5  # Percentage of account balance
RISK_REWARD_RATIO = 2.0   # Target Risk/Reward ratio

# Dynamic ATR Settings
USE_ATR = True
ATR_PERIOD = 14
ATR_MULTIPLIER_SL = 1.5   # Balanced Stop Loss
ATR_MULTIPLIER_TP = 10.0

# Trailing Stop Settings
USE_TRAILING_STOP = True
TRAILING_STOP_TRIGGER = 1.5   # Start trailing earlier (Was 2.0)
TRAILING_STOP_DIST = 1.0      # Tighter trail (Was 1.5)

# Break Even Settings
USE_BREAK_EVEN = True
BE_TRIGGER = 0.0002
BE_OFFSET = 0.2

# Partial Take Profit Settings
USE_PARTIAL_TP = True
TP1_ATR_MULT = 1.5   # First Bank
TP1_LOT_PCT = 0.5    # Secure half
TP2_ATR_MULT = 3.0   # Final Target
TP2_LOT_PCT = 0.5

# Risk Filters
BLOCK_CORRELATED_TRADES = True

# Fallback defaults
DEFAULT_SL_PIPS = 30      
DEFAULT_TP_PIPS = 60

# Trading Settings
MAGIC_NUMBER = 123456
DEVIATION = 20
MAX_OPEN_POSITIONS = 3    # Slightly relaxed (Was 2)
USE_INVERSE_LOGIC = False 
MIN_CONFIDENCE = 0.9
MAX_LOT_SIZE = 0.5        # Normalized Cap

# Profit Protection Settings (Erken Kar Alma)
USE_PROFIT_PROTECTION = True  # Çoklu karlı pozisyonlarda erken kar alma aktif
PROFIT_PROTECTION_MIN_POSITIONS = 3  # En az kaç karlı pozisyon olmalı
PROFIT_PROTECTION_TOTAL_TARGET = 200.0  # Toplam kar hedefi (USD) - Bu seviyeye ulaşınca en karlıları kapat
PROFIT_PROTECTION_STRATEGY_TARGET = 100.0  # Strateji başına kar hedefi (USD) - Her strateji için ayrı kontrol (AI, BINANCE, QUANTUM, etc.)
PROFIT_PROTECTION_CLOSE_PERCENTAGE = 0.50  # Kapatılacak pozisyon yüzdesi (%50 = en karlı yarısı)
PROFIT_PROTECTION_MIN_PROFIT = 40.0  # Kapatmak için minimum kar (USD)
PROFIT_PROTECTION_MIN_HOLD_TIME = 30  # Minimum tutma süresi (dakika) - Çok yeni pozisyonları kapatma
PROFIT_PROTECTION_MIN_RR = 1.5  # Minimum Risk/Reward oranı - Yüksek R:R olanları koru
PROFIT_PROTECTION_USE_TP1_FILTER = True # [YENİ] Sadece TP1 seviyesine yaklaşan karlı işlemleri kapat
PROFIT_PROTECTION_TP1_RATIO = 0.9 # [YENİ] TP1'in %90'ına gelmeden "küçük karları" kapatma

# Smart Exit Settings (Zero-Lag & Proximity)
SMART_EXIT_ENABLED = True
PROXIMITY_TIGHTEN_TRIGGER = 0.80 # Hedefe %80 yaklaşıldığında SL sıkılaştırma başlar
MOMENTUM_EXIT_TRIGGER = 0.70 # Hedefe %70 yaklaşıldığında Momentum kaybı kontrolü başlar

FAILURE_ANALYZER_ENABLED = False
FAILURE_COOLDOWN_CRITICAL_HOURS = 4
FAILURE_COOLDOWN_NORMAL_HOURS = 2
