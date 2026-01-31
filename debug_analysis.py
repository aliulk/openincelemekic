import sys
import os
import MetaTrader5 as mt5
import pandas as pd
import time
from modules.mt5_connector import MT5Connector
from modules.data_manager import DataManager
from modules.strategy import AIStrategy
from modules.smc_analyzer import SMCAnalyzer
import config
from modules.utils import setup_logger

# Setup Logger to Console
logger = setup_logger('debug', 'logs/debug_analysis.log')

def run_debug_analysis(symbol="BTCUSDm"):
    print(f"\n{'='*50}")
    print(f"🔬 RUNNING DEEP DIAGNOSTIC FOR {symbol}")
    print(f"{'='*50}\n")
    
    # 1. Connect
    connector = MT5Connector()
    if not connector.initialize():
        print("❌ MT5 Init Failed")
        return

    # 2. Get Data
    data_manager = DataManager(connector)
    print("⏳ Fetching Data (2000 candles)...")
    df = data_manager.get_multi_timeframe_data(symbol, mt5.TIMEFRAME_M15, num_candles=2000)
    
    if df is None:
        print("❌ Failed to get data.")
        return

    current_price = df['close'].iloc[-1]
    print(f"💰 Current Price: {current_price}")
    
    # 3. Strategy Analysis
    strategy = AIStrategy()
    
    print("\n🧠 TRAINING AI MODEL (Real-time)...")
    success = strategy.train_model(df, symbol)
    if not success:
        print("⚠️ Training failed (Not enough data?)")
    
    print("\n🔮 GENERATING SIGNAL DETAILS...")
    # Hack to access internal logic by mimicking get_signal steps
    # Or just call get_signal and interpret logs? 
    # Let's call get_signal but we also want to peek at the components.
    
    action, conf = strategy.get_signal(df, symbol)
    
    print(f"\n📢 FINAL DECISION: {'BUY' if action==1 else 'SELL' if action==-1 else 'NEUTRAL (HOLD)'}")
    print(f"📊 Confidence: {conf:.2%} (Threshold: ~60-70%)")
    
    # 3.5 HTF Context
    try:
        df_proc = strategy.prepare_features(df)
        last_row = df_proc.iloc[-1]
        h1 = last_row.get('h1_trend', 0)
        h4 = last_row.get('h4_trend', 0)
        
        print("\n🌍 QUANTUM CONTEXT (HTF):")
        print(f"   • H1 Kalman Slope: {h1} ({'BULLISH (Up)' if h1>0 else 'BEARISH (Down)' if h1<0 else 'NEUTRAL'})")
        print(f"   • H4 Kalman Slope: {h4} ({'BULLISH (Up)' if h4>0 else 'BEARISH (Down)' if h4<0 else 'NEUTRAL'})")
    except Exception as e:
        print(f"   ! Failed to read HTF trends: {e}")

    # 3.6 Institutional Data (DOM & Flow)
    try:
        from modules.order_flow_manager import OrderFlowManager
        ofm = OrderFlowManager()
        dom = ofm.get_dom_snapshot(symbol)
        flow = ofm.get_order_flow_snapshot(symbol)
        
        print("\n🌊 INSTITUTIONAL DATA:")
        print(f"   • {dom['msg']}")
        print(f"   • {flow['msg']}")
    except Exception as e:
        print(f"   ! Failed to fetch Inst. Data: {e}")
    
    # 4. Deep Dive into Quantum Metrics
    print("\n⚛️  QUANTUM METRICS (Why?):")
    # Access private methods for debug
    kf_signal, kf_conf, kf_reason = strategy._get_quantum_signal(symbol, df)
    
    hurst = strategy.last_hurst.get(symbol, 0.5)
    print(f"   • Hurst Exponent: {hurst:.2f} ( >0.55=Trend, <0.45=Revert )")
    print(f"   • Kalman Signal:  {kf_signal} ({kf_reason})")
    
    if action == 0:
        print("\n❌ REJECTION REASON:")
        if hurst > 0.45 and hurst < 0.55:
            print("   -> Market is RANDOM/CHOPPY (Hurst between 0.45-0.55).")
            print("   -> AI waits for clear Regime.")
        elif conf < 0.60:
            print(f"   -> Confidence {conf:.2f} is too low (Needs >0.60).")
    
    print(f"\n{'='*50}")
    print("DONE. This explains why the bot is waiting.")
    print(f"{'='*50}\n")
    
    connector.shutdown()

if __name__ == "__main__":
    target = "BTCUSDm"
    if len(sys.argv) > 1:
        target = sys.argv[1]
    run_debug_analysis(target)
