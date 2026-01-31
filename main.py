import time
import concurrent.futures
import signal as sys_signal
import sys
import pandas as pd
import numpy as np
import MetaTrader5 as mt5
import json
import os
from datetime import datetime
import pytz
from modules.mt5_connector import MT5Connector
from modules.data_manager import DataManager
# from modules.strategy import AIStrategy # Legacy, removed.
from modules.execution import ExecutionEngine
from modules.risk_manager import RiskManager
from modules.news_manager import NewsManager
from modules.smc_analyzer import SMCAnalyzer
from modules.whale_manager import WhaleManager
from modules.arbiter import SignalArbiter
from modules.social_manager import SocialMediaManager
from modules.order_flow_manager import OrderFlowManager
# from modules.strategy_coordinator import StrategyCoordinator # Imported below or usage
from modules.strategy_coordinator import StrategyCoordinator
from modules.position_manager import PositionManager
from modules.reporting import Reporting
from modules.auto_optimizer import AutoOptimizer
from modules.trade_diagnostic_analyzer import TradeDiagnosticAnalyzer
from modules.strategy_evolver import StrategyEvolver
from modules.utils import setup_logger
import config

logger = setup_logger('main', 'logs/main.log')

class TradingBot:
    def __init__(self):
        self.connector = MT5Connector()
        self.data_manager = DataManager(self.connector)
        
        # --- NEW: AI V3 INTEGRATION (AUTONOMOUS) ---
        try:
            from modules.ai_signal_v3 import AiSignalV3
            logger.info("🧠 AI V3 (GEN 3) Modülü Yüklendi: Otonom Kodlama Başarılı.")
            self.strategy = AiSignalV3()
        except ImportError:
            logger.warning("⚠️ AI V3 Modülü bulunamadı, yedek (Legacy) modüle geçiliyor.")
            from modules.strategy import AIStrategy
            self.strategy = AIStrategy()
        except Exception as e:
            logger.error(f"❌ AI V3 Yükleme Hatası: {e}. Legacy modül kullanılıyor.")
            from modules.strategy import AIStrategy
            self.strategy = AIStrategy()
        # -------------------------------------------
        
        self.execution = ExecutionEngine(self.connector)
        self.risk_manager = RiskManager(self.connector)
        self.news_manager = NewsManager()
        self.smc_analyzer = SMCAnalyzer()
        
        # --- DYNAMIC STRATEGY LOADER (V3 CHECK) ---
        
        # 1. WHALE SIGNAL
        try:
            from modules.whale_signal_v3 import WhaleSignalV3
            self.whale_signal = WhaleSignalV3()
            logger.info("🐋 Whale Signal V3 (AI) Yüklendi.")
            self.whale_manager = None # Legacy manager devre dışı
        except ImportError:
            logger.warning("Whale Signal V3 Yok, Legacy Kullanılıyor.")
            from modules.whale_manager import WhaleManager
            self.whale_manager = WhaleManager() 
            self.whale_signal = None 

        self.arbiter = SignalArbiter()
        self.social_manager = SocialMediaManager()
        self.order_flow_manager = OrderFlowManager()

        # 2. ORDER FLOW SIGNAL
        try:
            from modules.order_flow_signal_v3 import Order_flowSignalV3
            self.order_flow_signal = Order_flowSignalV3()
            logger.info("🌊 Order Flow Signal V3 (AI) Yüklendi.")
        except ImportError:
            self.order_flow_signal = OrderFlowSignalGenerator()

        # 3. BINANCE SIGNAL
        try:
            from modules.binance_signal_v3 import BinanceSignalV3
            self.binance_signal = BinanceSignalV3()
            logger.info("⚡ Binance Signal V3 (AI) Yüklendi.")
        except ImportError:
            from modules.binance_signal import BinanceSignalGenerator
            self.binance_signal = BinanceSignalGenerator(self.connector, self.order_flow_manager)

        # 4. CHAOS SIGNAL (Varsa)
        try:
            from modules.chaos_signal_v3 import ChaosSignalV3
            self.chaos_signal = ChaosSignalV3()
            logger.info("🌀 Chaos Signal V3 (AI) Yüklendi.")
        except ImportError:
            pass
        
        # --- NEW: ADVANCED BINANCE V2 (CHALLENGER MODE) ---
        from modules.binance_signal_advanced import BinanceSignalAdvanced
        self.binance_advanced = BinanceSignalAdvanced(self.connector, self.order_flow_manager, smc_analyzer=self.smc_analyzer)
        # --------------------------------------------------

        # --------------------------------------------------

        from modules.social_signal import SocialSignalGenerator
        self.social_signal = SocialSignalGenerator(self.execution, self.risk_manager, self.order_flow_manager, self.data_manager)  # Bağımsız Sosyal Medya Sinyal Sistemi
        
        # --- NEW: SOCIAL V2 ---
        # from modules.social_signal_v2 import SocialSignalV2
        self.social_v2 = None # SocialSignalV2(self.execution, self.risk_manager, self.social_manager)
        # ----------------------
        if self.whale_signal is None:
            try:
                from modules.whale_signal import WhaleSignalGenerator
                self.whale_signal = WhaleSignalGenerator(self.execution, self.risk_manager, self.smc_analyzer)
            except ImportError:
                logger.warning("Whale Signal modülü tamamen eksik.")
        from modules.post_news_signal import PostNewsSignalGenerator
        self.post_news_signal = PostNewsSignalGenerator(self.execution, self.risk_manager, self.news_manager, self.data_manager)  # Bağımsız Post-News Sinyal Sistemi
        from modules.pre_news_signal import PreNewsSignalGenerator
        self.pre_news_signal = PreNewsSignalGenerator(self.execution, self.risk_manager, self.news_manager, self.data_manager)  # Bağımsız Pre-News Sinyal Sistemi (Gelişmiş)
        from modules.quantum_signal import QuantumSignalGenerator
        self.quantum_signal = QuantumSignalGenerator(self.execution, self.risk_manager, self.data_manager)  # Bağımsız Quantum Sinyal Sistemi
        # from modules.chaos_trading_signal import ChaosTradingSignalGenerator
        # self.chaos_signal = ChaosTradingSignalGenerator(self.execution, self.risk_manager, self.order_flow_manager, self.data_manager)  # LEGACY
        
        # --- NEW: CHAOS V3 INTEGRATION ---
        try:
            from modules.chaos_signal_v3 import ChaosSignalV3
            logger.info("🌀 CHAOS V3 Modülü Yüklendi: Fraktal Analiz Devrede.")
            self.chaos_signal = ChaosSignalV3()
        except Exception as e:
            logger.warning(f"⚠️ Chaos V3 Modülü yüklenemedi ({e}). Legacy modül kullanılıyor.")
            from modules.chaos_trading_signal import ChaosTradingSignalGenerator
            self.chaos_signal = ChaosTradingSignalGenerator(self.execution, self.risk_manager, self.order_flow_manager, self.data_manager)
        # ---------------------------------
        
        # --- NEW: CHAOS V2 ---
        # from modules.chaos_trading_v2 import ChaosTradingV2
        self.chaos_v2 = None # ChaosTradingV2(self.execution, self.risk_manager)
        # ---------------------

        # --- NEW: NEWS V2 ---
        from modules.news_signal_v2 import NewsSignalV2
        self.news_v2 = NewsSignalV2(self.execution, self.risk_manager, self.news_manager)
        # --------------------

        # --- NEW: QUANTUM V2 ---
        # from modules.quantum_signal_v2 import QuantumSignalV2
        self.quantum_v2 = None # QuantumSignalV2(self.execution, self.risk_manager, self.data_manager, self.order_flow_manager, smc_analyzer=self.smc_analyzer)
        # -----------------------

        # --- NEW: WHALE V2 ---
        # from modules.whale_signal_v2 import WhaleSignalV2
        self.whale_v2 = None # WhaleSignalV2(self.execution, self.risk_manager)
        # ---------------------

        # --- NEW: ORDER FLOW V2 ---
        # from modules.order_flow_signal_v2 import OrderFlowSignalV2
        self.order_flow_v2 = None # OrderFlowSignalV2(self.execution, self.risk_manager, self.order_flow_manager, smc_analyzer=self.smc_analyzer)
        # --------------------------

        # --- GLOBAL MARKET HEALTH MONITOR (VIX/DXY) ---
        from modules.market_health import MarketHealthMonitor
        self.market_health = MarketHealthMonitor()
        self.market_health.start()
        # ----------------------------------------------

        from modules.reversal_detector import ReversalDetector
        self.reversal_detector = ReversalDetector(self.data_manager, self.order_flow_manager, None)  # Önce None, sonra auto-optimizer bağlanacak
        
        from modules.signal_tracker import SignalConflictTracker
        self.signal_tracker = SignalConflictTracker()  # AI vs Quantum sinyal takip sistemi
        
        # Reversal Detector ve Signal Tracker'ı Strategy'ye bağla
        self.strategy.reversal_detector = self.reversal_detector
        self.strategy.signal_tracker = self.signal_tracker
        
        # Modüller
        self.position_manager = PositionManager(self)
        self.strategy_coordinator = StrategyCoordinator(self)
        self.reporting = Reporting(self)
        self.auto_optimizer = AutoOptimizer(self.reporting)  # Otomatik optimizasyon sistemi
        from modules.strategy_failure_analyzer import StrategyFailureAnalyzer
        self.failure_analyzer = StrategyFailureAnalyzer(self.data_manager, self.social_manager, self.order_flow_manager)  # Strateji başarısızlık analizcisi
        self.diagnostic_analyzer = TradeDiagnosticAnalyzer(self)  # İşlem tanılama analizcisi
        from modules.exit_strategy_analyzer import ExitStrategyAnalyzer
        self.exit_strategy_analyzer = ExitStrategyAnalyzer(self)  # Kapatma stratejisi analizcisi
        from modules.profit_protection_manager import ProfitProtectionManager
        self.profit_protection = ProfitProtectionManager(self)  # Karlı pozisyon koruması ve erken kar alma
        

        
        # Erken Sinyal Tespit Sistemi (Geç kalma sorununu çözmek için)
        from modules.early_signal_detector import EarlySignalDetector
        self.early_signal_detector = EarlySignalDetector(self.data_manager, self)  # Erken sinyal tespiti (bot instance'ı da geçir)
        
        # Reversal detector'a auto-optimizer'ı bağla (optimize edilmiş parametreler için)
        self.reversal_detector.auto_optimizer = self.auto_optimizer
        
        # Strateji takibi: {symbol: {'strategy': str, 'ticket': int, 'entry_time': datetime}}
        self.strategy_positions = {}  # Her strateji için ayrı pozisyon takibi
        self.strategy_stats = {  # Strateji performans istatistikleri
            'AI': {'trades': 0, 'wins': 0, 'losses': 0, 'profit': 0.0},
            'WHALE': {'trades': 0, 'wins': 0, 'losses': 0, 'profit': 0.0},
            'NEWS': {'trades': 0, 'wins': 0, 'losses': 0, 'profit': 0.0},
            'ORDER_FLOW': {'trades': 0, 'wins': 0, 'losses': 0, 'profit': 0.0},
            'BINANCE': {'trades': 0, 'wins': 0, 'losses': 0, 'profit': 0.0},
            'SOCIAL': {'trades': 0, 'wins': 0, 'losses': 0, 'profit': 0.0},
            'POST_NEWS': {'trades': 0, 'wins': 0, 'losses': 0, 'profit': 0.0},
            'PRE_NEWS': {'trades': 0, 'wins': 0, 'losses': 0, 'profit': 0.0},
            'QUANTUM': {'trades': 0, 'wins': 0, 'losses': 0, 'profit': 0.0},
            'CHAOS': {'trades': 0, 'wins': 0, 'losses': 0, 'profit': 0.0}
        }
        
        # Load persistent stats if available to prevent amnesia
        self.stats_file = 'logs/strategy_stats_persistent.json'
        self._load_strategy_stats()

        
        # Strategy Evolver (Self-Coding capability) - Initialized fast statistics are ready
        self.strategy_evolver = StrategyEvolver(self)

        self.last_report_time = 0  # Son rapor zamanı
        self.running = True
        
        # Tracking for periodic updates and validation
        self.last_training_time = 0
        self.retrain_interval = 3600 # 1 hour in seconds
        
        # Store last prediction for validation: {symbol: {'price': float, 'signal': int, 'time': timestamp}}
        self.last_predictions = {}
        self.last_news_trade_time = {} # Track last news trade time to prevent spam
        self.last_trade_candle_time = {} # Prevent trading the same candle twice
        self.last_whale_trade_time = {} # Track last whale trade time to prevent spam: {symbol: timestamp}
        self.whale_open_positions = {} # Track whale positions: {symbol: {'ticket': int, 'type': int, 'time': timestamp}}
        self.last_sentiment = {} # Track last sentiment to avoid spam: {symbol: {'score': float, 'reason': str}}
        
        # Store data for correlation analysis: {symbol: {'close_series': pd.Series, 'signal': int}}
        self.market_data = {}
        
        # Sector Collapse Protection
        self.cool_down_until = 0
        
        # Günlük Bakım Zamanlayıcısı (Başlangıçtan 24 saat sonra)
        self.last_maintenance_time = time.time()

    def check_correlation_risk(self, symbol, df):
        """
        Checks if opening a trade on 'symbol' creates excessive exposure 
        due to high correlation with existing positions.
        """
        positions = self.execution.get_positions()
        if not positions:
            return False
            
        open_symbols = set([p.symbol for p in positions])
        if symbol in open_symbols:
            return False # Already handled by 'Position already exists' check
            
        # Prepare returns for current symbol
        current_returns = np.log(df['close'] / df['close'].shift(1)).dropna()
        
        for open_sym in open_symbols:
            # Skip if same symbol (sanity check)
            if open_sym == symbol: continue
            
            # Get data for open position
            # Use same timeframe
            timeframe = config.TIMEFRAMES["M15"]
            other_df = self.data_manager.get_historical_data(open_sym, timeframe, num_candles=len(df))
            
            if other_df is None or len(other_df) < 30:
                continue
                
            # Align indices
            df_corr = pd.DataFrame({
                symbol: current_returns,
                open_sym: np.log(other_df['close'] / other_df['close'].shift(1)).dropna()
            }).dropna()
            
            if len(df_corr) < 30: continue
            
            corr = df_corr[symbol].corr(df_corr[open_sym])
            
            if corr > 0.80:
                if config.BLOCK_CORRELATED_TRADES:
                    logger.warning(f"\033[93m🚫 RİSK LİMİTİ: {symbol} işlemi engellendi. {open_sym} ile yüksek korelasyon ({corr:.2f}). Sistemik Risk Yönetimi.\033[0m")
                    return True
                else:
                    logger.info(f"⚠️ KORELASYON UYARISI: {symbol}, {open_sym} ile yüksek korelasyonlu ({corr:.2f}) ancak araştırma için işleme İZİN VERİLDİ.")
                    return False
                
        return False

    def analyze_market_context(self):
        """
        Analyzes correlations, signal divergence, and trade outcomes (Forensics).
        """
        if len(self.market_data) < 2:
            return

        logger.info("Piyasa Bağlamı ve Adli Analiz Çalıştırılıyor...")
        symbols = list(self.market_data.keys())
        
        import itertools
        for sym1, sym2 in itertools.combinations(symbols, 2):
            data1 = self.market_data[sym1]
            data2 = self.market_data[sym2]
            
            # 1. Calculate Correlation
            try:
                # Need common timeframe data for correlation
                if 'close' not in data1 or 'close' not in data2: 
                    continue
                    
                s1 = data1['close']
                s2 = data2['close']
                
                df_corr = pd.DataFrame({sym1: s1, sym2: s2}).dropna()
                if len(df_corr) < 30: continue
                    
                df_returns = np.log(df_corr / df_corr.shift(1)).dropna()
                corr = df_returns[sym1].corr(df_returns[sym2])
                
                # --- A. Signal Divergence Check ---
                sig1 = data1.get('signal', 0)
                sig2 = data2.get('signal', 0)
                
                # Case 1: Positive Correlation (e.g. BTC-ETH, Gold-Silver) -> Should move SAME
                if corr > 0.7:
                    if (sig1 == 1 and sig2 == -1) or (sig1 == -1 and sig2 == 1):
                         msg = f"POZİTİF UYUMSUZLUK: {sym1} & {sym2} korele ({corr:.2f}) fakat Sinyaller ZIT ({sig1} vs {sig2})!"
                         logger.warning(f"\033[91m⚠️ {msg}\033[0m")
                         self.reporting.save_alert(f"Uyumsuzluk: {sym1}-{sym2}", msg, "WARNING")

                # Case 2: Negative Correlation (e.g. EURUSD-USDJPY) -> Should move OPPOSITE
                elif corr < -0.7:
                    if (sig1 == 1 and sig2 == 1) or (sig1 == -1 and sig2 == -1):
                         msg = f"TERS KORELASYON KIRILIMI: {sym1} & {sym2} ters korele ({corr:.2f}) fakat Sinyaller AYNI ({sig1})!"
                         logger.warning(f"\033[91m⚠️ {msg}\033[0m")
                         self.reporting.save_alert(f"Korelasyon Kırılımı: {sym1}-{sym2}", msg, "DANGER")

                # --- B. Trade Forensics (Outcome Analysis) ---
                out1 = data1.get('outcome', 'NEUTRAL')
                out2 = data2.get('outcome', 'NEUTRAL')
                
                if out1 != 'NEUTRAL' and out2 != 'NEUTRAL':
                    # If high correlation, we expect same outcome
                    if abs(corr) > 0.5: # Moderate correlation enough for trend comparison
                        if out1 == 'FAIL' and out2 == 'FAIL':
                            logger.info(f"📉 SEKTÖR ÇÖKÜŞÜ ({sym1} & {sym2}): Korelasyona ({corr:.2f}) rağmen ikisi de başarısız. Piyasa muhtemelen terse döndü.")
                        elif out1 == 'SUCCESS' and out2 == 'SUCCESS':
                            logger.info(f"🚀 SEKTÖR MOMENTUMU ({sym1} & {sym2}): İkisi de başarılı. Güçlü trend onaylandı.")
                        elif out1 != out2:
                            winner = sym1 if out1 == 'SUCCESS' else sym2
                            loser = sym1 if out1 == 'FAIL' else sym2
                            
                            # --- DIAGNOSIS START ---
                            loser_data = data1 if out1 == 'FAIL' else data2
                            ohlcv = loser_data.get('ohlcv', {})
                            reason = "Bilinmeyen Teknik Faktörler"
                            
                            try:
                                vol = ohlcv.get('volume', 0)
                                avg_vol = ohlcv.get('avg_volume', 1)
                                op = ohlcv.get('open', 0)
                                cl = ohlcv.get('close', 0)
                                hi = ohlcv.get('high', 0)
                                lo = ohlcv.get('low', 0)
                                body = abs(cl - op)
                                total_range = hi - lo
                                
                                # 1. Volume Shock (News/Panic)
                                if avg_vol > 0 and vol > avg_vol * 3.0:
                                    reason = "🗞️ PANİK SATIŞI/ALIŞI (Hacim Patlaması > 3x)"
                                
                                # 2. Stop Hunt (Wick Analysis)
                                elif total_range > body * 3.0:
                                     reason = "🎯 STOP PATLATMA / KARARSIZLIK (Uzun Fitiller)"
                                     
                                # 3. Low Liquidity
                                elif avg_vol > 0 and vol < avg_vol * 0.5:
                                    reason = "💧 DÜŞÜK LİKİDİTE (Hacim Kurudu)"
                                
                                # 4. Trend Reversal (Big Body against signal)
                                elif body > total_range * 0.8:
                                    reason = "🌊 GÜÇLÜ MOMENTUM TERSİNE DÖNÜŞ"
                                    
                            except Exception as diag_err:
                                reason = f"Teşhis Hatası: {diag_err}"
                            
                            # --- DIAGNOSIS END ---
                            
                            logger.warning(f"🔍 SPESİFİK ZAYIFLIK: {winner} kazandı ama {loser} kaybetti! Korelasyon {corr:.2f}. Sebep: {reason}")

            except Exception as e:
                logger.error(f"Bağlam analizi hatası {sym1}-{sym2}: {e}")

    def run(self):
        logger.info("Bot Başlatılıyor...")
        
        if not self.connector.initialize():
            logger.error("MT5 başlatılamadı. Çıkılıyor.")
            return

        # Simple graceful shutdown handler
        def signal_handler(sig, frame):
            logger.info("Kapatma sinyali alındı.")
            self.running = False
        
        sys_signal.signal(sys_signal.SIGINT, signal_handler)

        # Main Loop

        while self.running:
            try:
                # Reset market data for this cycle
                self.market_data = {}
                
                # --- GÜNLÜK BAKIM KONTROLÜ ---
                # 24 saatte bir (86400 saniye) terminali temizle ve yeniden başlat
                if time.time() - self.last_maintenance_time > 86400:
                    self.perform_daily_maintenance()
                    self.last_maintenance_time = time.time()
                    # Bakım sonrası kısa bir bekleme ve döngü başına dönüş
                    time.sleep(10)
                    continue
                # -----------------------------
                
                # Periodic Retraining Check
                if time.time() - self.last_training_time > self.retrain_interval:
                    logger.info("Periyodik yeniden eğitim tetiklendi...")
                    self.strategy.reset_training_status()
                    self.last_training_time = time.time()

                # Phase 0: Conflict Sweeper (Clean up existing mess)
                self.scan_and_clean_conflicts()

                # Phase 1: Batch Analysis (Gather Proposals)
                proposals = []
                
                # --- Consolidated News Check ---
                paused_symbols = set()
                news_reasons = {} # {reason: [symbols]}
                
                # Haber takvimini güncelle
                self.news_manager.refresh_calendar()
                
                for symbol in config.SYMBOLS:
                     if not self.running: break
                     
                     # Returns: is_danger, msg, bias, trade_signal (dict or None)
                     is_danger, news_reason, news_bias, trade_signal = self.news_manager.check_news_impact(symbol)
                     
                     if is_danger:
                         # 🚨 TRADING OP CHECK 🚨
                         # If we have a strong signal (Offensive Mode), we do NOT pause. We ATTACK.
                         if trade_signal:
                             # COOLDOWN CHECK
                             last_time = self.last_news_trade_time.get(symbol, 0)
                             if time.time() - last_time < 900: # 15 Minutes
                                 logger.info(f"⏳ HABER BEKLEME SÜRESİ: {symbol} için son haber işleminden bu yana 15 dk geçmedi.")
                                 continue
                             
                             logger.info(f"⚡ HABER FIRSATI ({symbol}): {trade_signal['reason']} (Güven: {trade_signal['confidence']:.0%})")
                             
                             # Update time immediately to prevent duplicate signals in this window
                             self.last_news_trade_time[symbol] = time.time()
                             
                             # Calculate Size & Prices
                             tick_info = mt5.symbol_info_tick(symbol)
                             if tick_info is None:
                                 logger.warning(f"⚠️ {symbol} için fiyat verisi alınamadı (Tick None). Haber fırsatı atlanıyor.")
                                 continue
                                 
                             current_price = tick_info.ask if trade_signal['signal'] == 1 else tick_info.bid
                             sl_dist = trade_signal['sl_dist'] # Already in Price units
                             tp_dist = trade_signal['tp_dist'] # Already in Price units
                             
                             sl = current_price - sl_dist if trade_signal['signal'] == 1 else current_price + sl_dist
                             tp = current_price + tp_dist if trade_signal['signal'] == 1 else current_price - tp_dist
                             
                             # Calculate Lot Size using Risk Manager (Pass absolute price distance for SL)
                             lot_size = self.risk_manager.calculate_lot_size(symbol, sl_dist)
                             
                             prop = {
                                 'symbol': symbol,
                                 'signal': trade_signal['signal'],
                                 'action': 'BUY' if trade_signal['signal'] == 1 else 'SELL',
                                 'confidence': trade_signal['confidence'],
                                 'reason': f"HABER_SALDIRISI: {trade_signal['reason']}",
                                 'lot_size': lot_size,
                                 'sl_price': sl,
                                 'tp_price': tp,
                                 'strategy': 'NEWS_SCALP'
                             }
                             proposals.append(prop)
                             # Do NOT add to paused_symbols
                             continue
                             
                         # If no signal (Defensive Mode), we suspend.
                         paused_symbols.add(symbol)
                         if news_reason not in news_reasons:
                             news_reasons[news_reason] = []
                         news_reasons[news_reason].append(symbol)

                # Log consolidated warnings for PAUSED symbols
                for reason, examples in news_reasons.items():
                    count = len(examples)
                    ex_str = ", ".join(examples[:3]) + ("..." if count > 3 else "")
                    # Using explicit ANSI codes
                    logger.warning(f"\033[93m[HABER] {count} sembol için İŞLEM DURAKLATILDI ({ex_str}). {reason}\033[0m")
                
                # 3.5 Fetch Global Leader Trend (BTC)
                # We assume BTC drives the crypto market.
                # If BTC H1 Trend is Strong, we pass this context to ETH/Alts.
                global_trend = 0 # Neutral default
                try:
                    # Quick fetch of BTC H1
                    btc_df = self.data_manager.get_multi_timeframe_data("BTCUSDm", config.TIMEFRAMES["M15"], num_candles=500)
                    if btc_df is not None and len(btc_df) > 0:
                        # --- INSTITUTIONAL UPDATE: SMC STRUCTURE ANALYSIS ---
                        # SMA gibi gecikmeli indikatörler yerine, Fiyat Yapısını (SMC) kullanıyoruz.
                        # BTC'nin yapısı (Structure) tüm piyasaya yön verir.
                        smc_trend = self.smc_analyzer.analyze(btc_df, symbol="BTCUSDm")
                        structure = smc_trend.get('structure', 'RANGE')
                        
                        if structure == 'UP':
                            global_trend = 1
                            trend_msg = "YÜKSELİŞ (Higher Highs)"
                        elif structure == 'DOWN':
                            global_trend = -1
                            trend_msg = "DÜŞÜŞ (Lower Lows)"
                        else:
                            global_trend = 0
                            trend_msg = "YATAY/RANGE (Belirsiz)"
                        
                        logger.info(f"🌍 KÜRESEL BAĞLAM (SMC): BTC M15 Yapısı = {trend_msg}")
                except Exception as e:
                    logger.error(f"Küresel Trend alınamadı: {e}")

                # 4. Analyze Symbols (Sequential to prevent MT5 Freeze)
                cycle_start_time = time.time()
                
                # Filter symbols that are NOT paused
                active_symbols = [s for s in config.SYMBOLS if s not in paused_symbols]
                
                for sym in active_symbols:
                    if not self.running: break
                    try:
                        # Extract Sentiment from News Manager Check
                        _, _, sentiment_score, _ = self.news_manager.check_news_impact(sym)
                        
                        # UNIFIED ANALYSIS (THE COUNCIL)
                        # All strategies (AI, Whale, Quantum, Binance, etc.) now vote INSIDE this function.
                        # No external loops allowed.
                        proposal = self.strategy_coordinator.analyze_symbol(
                            sym, 
                            global_context={
                                'leader_trend': global_trend,
                                'news_sentiment': sentiment_score
                            }
                        )
                        
                        if proposal:
                            proposals.append(proposal)
                        
                        # CRITICAL: Sleep slightly to prevent MT5 GUI freeze due to IPC overload
                        time.sleep(0.05) 
                        
                    except Exception as e:
                        import traceback
                        logger.error(f"{sym} analizinde hata: {e}\n{traceback.format_exc()}")
                        
                cycle_duration = time.time() - cycle_start_time
                logger.info(f"⚡ Analiz Döngüsü {len(active_symbols)} sembol için {cycle_duration:.2f}s sürdü.")
                
                # Phase 2: Conflict Resolution (The Referee)
                final_proposals = self.arbiter.resolve_conflicts(proposals, self.market_data)
                
                # Phase 3: Execution
                for prop in final_proposals:
                    if not self.running: break
                    # AI stratejisi için etiket ekle
                    prop['strategy'] = 'AI'
                    self.strategy_coordinator.execute_proposal(prop)
                
                # Perform Market Analysis (Forensics)
                self.analyze_market_context()
                
                # Pozisyon Yönetimi (TP1, TP2, TP3, BE, Trailing Stop) - TÜM STRATEJİLER İÇİN
                for symbol in active_symbols:
                    if not self.running: break
                    try:
                        df = self.data_manager.get_multi_timeframe_data(symbol, config.TIMEFRAMES["M15"], num_candles=100)
                        if df is not None and len(df) >= 20:
                            atr = self.risk_manager.calculate_atr(df)
                            if atr > 0:
                                self.position_manager.manage_positions(symbol, atr)
                    except Exception as e:
                        logger.error(f"⚠️ {symbol} için pozisyon yönetimi hatası: {e}")
                
                # Karlı Pozisyon Koruması
                try:
                    self.profit_protection.check_and_protect_profits()
                except Exception as e:
                    logger.error(f"⚠️ Profit protection hatası: {e}")
                
                # --- ENSEMBLE DASHBOARD FEED ---
                q_status = "ON" if hasattr(self, 'quantum_v2') else "OFF"
                f_status = "ON" if hasattr(self, 'order_flow_v2') else "OFF"
                total_pos = len(self.execution.get_positions())
                logger.info(f"🧩 ENSEMBLE DURUMU: Konsey Aktif | Açık İşlem: {total_pos} | Piyasa: AKTİF")
                
                # Strateji Performans Raporu (Saatte bir)
                current_time = time.time()
                if current_time - self.last_report_time >= 3600:  # 1 saat
                    self.reporting.generate_strategy_report()
                    self.auto_optimizer.analyze_and_optimize()
                    self.diagnostic_analyzer.run_comprehensive_analysis()
                    self.exit_strategy_analyzer.analyze_exit_strategies()
                    self.strategy_evolver.evaluate_and_evolve()
                    self.last_report_time = current_time
                
                
                # Sleep before next cycle (e.g. 1 minute)
                # Sleep before next cycle (Faster loop for crypto volatility)
                # 60s -> 5s. Crypto moves fast.
                loop_count = getattr(self, 'loop_count', 0) + 1
                self.loop_count = loop_count
                
                # Periodically save strategy stats (every 5 mins roughly - assuming 5s loop)
                if loop_count % 60 == 0:
                     self._save_strategy_stats()
                
                if loop_count % 6 == 0: # Log every check
                     logger.info("Döngü tamamlandı. 12 saniye bekleniyor...")
                
                if not self.running: break
                
                # CPU ve MT5 yükünü azaltmak için bekleme süresi artırıldı (Lag Problemi)
                time.sleep(12)
                    
            except Exception as e:
                logger.error(f"Ana döngü hatası: {e}", exc_info=True)
                time.sleep(10)

        self.connector.shutdown()
        logger.info("Bot durduruldu.")

    def perform_daily_maintenance(self):
        """
        Günde bir kez çalışır:
        1. MT5 Terminalini kapatır.
        2. Cache dosyalarını siler (şişmeyi önler).
        3. Terminali yeniden başlatır.
        """
        logger.info("🛠️ GÜNLÜK BAKIM ZAMANI: Terminal optimize ediliyor...")
        
        # 1. Mevcut bağlantıyı kapat
        self.connector.shutdown()
        time.sleep(2)
        
        # 2. Terminal Sürecini Zorla Sonlandır (Dosyaları serbest bırakmak için)
        logger.info("Terminal süreci sonlandırılıyor (TaskKill)...")
        os.system("taskkill /F /IM terminal64.exe >nul 2>&1")
        time.sleep(5) # Tam kapanma için bekle
        
        # 3. Cache Temizliği
        self.clean_mt5_cache()
        
        # 4. Log Rotasyonu (İsteğe bağlı, dosya boyutu çok büyürse)
        # main.log şu an kullanımda olduğu için silinemez, ama diğerlerini temizleyebiliriz
        
        # 5. Yeniden Başlatma
        logger.info("🔄 Terminal yeniden başlatılıyor...")
        if self.connector.initialize():
            logger.info("✅ Günlük bakım başarıyla tamamlandı. İşlemlere devam ediliyor.")
        else:
            logger.critical("❌ BAKIM SONRASI TERNİNAL BAŞLATILAMADI! Bot tekrar deneyecek...")

    def clean_mt5_cache(self):
        """
        Deletes MT5 history cache files (*.hc) to force a fresh download.
        This fixes the 'stuck candles' issue reported by the user.
        """
        import glob
        try:
            # Common path pattern for MT5 Data Folder (User specific)
            # We assume terminal was running before, so path check might fail if we killed it first
            # But we can try to find it from a hardcoded guess or previous session info if available.
            # actually, mt5.terminal_info() requires MT5 to be running.
            # So we should have got the path BEFORE killing it. 
            # But since we are inside 'TradingBot', let's assume standard paths or rely on re-init if path is lost.
            
            # Strateji: Path'i MT5Connector saklıyorsa oradan alabiliriz, ama connector sadece EXE path'ini biliyor.
            # Data path, AppData içindedir.
            
            # En güvenli yol: AppData içinde MetaQuotes klasörünü taramak.
            appdata = os.getenv('APPDATA')
            if appdata:
                # C:\Users\User\AppData\Roaming\MetaQuotes\Terminal\...\bases
                # Note: MetaQuotes folder is usually in Roaming.
                base_search_path = os.path.join(appdata, "MetaQuotes", "Terminal")
                
                if os.path.exists(base_search_path):
                    # bases klasörlerini bul
                    hc_files = glob.glob(os.path.join(base_search_path, "*", "bases", "**", "*.hc"), recursive=True)
                    
                    if hc_files:
                        logger.info(f"🧹 MT5 Önbellek Temizliği: {len(hc_files)} önbellek dosyası (.hc) siliniyor...")
                        count = 0
                        for f in hc_files:
                            try:
                                os.remove(f)
                                count += 1
                            except Exception as e:
                                logger.warning(f"Silinemedi: {f} ({e})")
                                pass
                        logger.info(f"✅ {count} dosya temizlendi.")
                    else:
                        logger.info("Temizlenecek cache dosyası bulunamadı (Zaten temiz olabilir).")
                        
        except Exception as e:
            logger.warning(f"Cache temizliği yapılamadı: {e}")

    def scan_and_clean_conflicts(self):
        """
        Uses the Arbiter to find and close conflicting open positions.
        """
        try:
            # Get all open positions
            all_positions = self.execution.get_positions()
            if all_positions is None or len(all_positions) == 0:
                return

            # Ask Arbiter to find conflicts
            tickets_to_close = self.arbiter.find_conflicts_in_positions(all_positions)
            
            if tickets_to_close:
                logger.warning(f"🧹 TEMİZLEYİCİ: {len(tickets_to_close)} çakışan pozisyon bulundu ve kapatılıyor.")
                for ticket in tickets_to_close:
                    self.execution.close_position(ticket=ticket)
                    
        except Exception as e:
            logger.error(f"Çakışma Temizleyicide Hata: {e}")

    def _load_strategy_stats(self):
        """Loads strategy statistics from a persistent JSON file."""
        if os.path.exists(self.stats_file):
            try:
                with open(self.stats_file, 'r') as f:
                    saved_stats = json.load(f)
                    # Merge with default structure to ensure new strategies are included
                    for key, val in saved_stats.items():
                        if key in self.strategy_stats:
                            self.strategy_stats[key] = val
                logger.info("💾 Strateji istatistikleri başarıyla yüklendi.")
            except Exception as e:
                logger.error(f"İstatistik yükleme hatası: {e}")

    def _save_strategy_stats(self):
        """Saves strategy statistics to a persistent JSON file."""
        try:
            with open(self.stats_file, 'w') as f:
                json.dump(self.strategy_stats, f, indent=4)
        except Exception as e:
            logger.error(f"İstatistik kaydetme hatası: {e}")

if __name__ == "__main__":
    import subprocess
    import sys
    
    # ---------------------------------------------------------
    # 🌐 AUTO-LAUNCH DASHBOARD
    # Bot ile birlikte Web Arayüzünü de Başlat
    # ---------------------------------------------------------
    try:
        logger.info("🚀 Web Dashboard başlatılıyor...")
        # stdout/stderr'i, botun konsolunu kirletmemesi için yutuyoruz (veya ayrı loga yönlendirebiliriz)
        # Ancak kullanıcı browser'da görecek.
        dash_process = subprocess.Popen(
            [sys.executable, "-m", "streamlit", "run", "dashboard.py"],
            cwd=os.path.dirname(os.path.abspath(__file__)),
            stderr=subprocess.DEVNULL, # Log kirliliğini önle
            stdout=subprocess.DEVNULL
        )
        logger.info(f"✅ Dashboard Aktif: http://localhost:8501 (PID: {dash_process.pid})")
    except Exception as e:
        logger.error(f"❌ Dashboard başlatılamadı: {e}")

    # ---------------------------------------------------------
    
    bot = TradingBot()
    try:
        bot.run()
    finally:
        # Bot durduğunda Dashboard'u da kapatmaya çalış (Temizlik)
        if 'dash_process' in locals():
            logger.info("🛑 Bot kapatılıyor, Dashboard sonlandırılıyor...")
            dash_process.terminate()
