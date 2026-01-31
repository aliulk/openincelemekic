import backtrader as bt
import backtrader.analyzers as btanalyzers
import pandas as pd
import numpy as np
import random
import matplotlib.pyplot as plt
import datetime

# --- CONFIG ---
DATA_FILE = "logs/stress_test_data.csv"
INITIAL_CASH = 10000.0
COMMISSION = 0.001 # 0.1%
STAKE = 1.0 # 1 BTC (or fraction)

# --- STRATEGY ---
class MockAIStrategy(bt.Strategy):
    """
    Simulates the AI Strategy using similar indicators (RSI, ATR, Trend)
    to generate trades for Stress Testing.
    """
    params = (
        ('rsi_period', 14),
        ('atr_period', 14),
        ('sl_atr_mult', 0.5),
        ('tp_atr_mult', 1.0),
        ('risk_per_trade', 0.02), # 2% Risk
    )

    def __init__(self):
        self.rsi = bt.indicators.RSI(period=self.params.rsi_period)
        self.atr = bt.indicators.ATR(period=self.params.atr_period)
        self.sma200 = bt.indicators.SMA(period=200)
        self.order = None

    def next(self):
        if self.order:
            return

        # Risk Calculation
        atr_value = self.atr[0]
        # print(f"Date: {self.data.datetime.datetime(0)} ATR: {atr_value:.2f} Close: {self.data.close[0]}")
        
        sl_dist = max(atr_value * self.params.sl_atr_mult, 100.0) # Min 100 points SL
        tp_dist = max(atr_value * self.params.tp_atr_mult, 200.0)
        
        # Trend Filter
        trend_up = self.data.close[0] > self.sma200[0]
        
        # Signals (Simple Crossover for Stress Volume)
        if not self.position:
            if self.rsi < 45:
                # BUY
                size = (self.broker.getvalue() * 0.10) / self.data.close[0]
                self.buy(size=size)
        
        else:
            # Close if RSI flips
            if self.position.size > 0 and self.rsi > 55:
                self.close()
            elif self.position.size < 0 and self.rsi < 45:
                self.close()

    def notify_order(self, order):
        if order.status in [order.Completed]:
            if order.isbuy():
                pass # print(f"BUY EXEC: {order.executed.price:.2f} Size: {order.executed.size:.4f}")
            elif order.issell():
                pass # print(f"SELL EXEC: {order.executed.price:.2f} Size: {order.executed.size:.4f}")
            self.order = None
        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            # print(f"Order Rejected/Canceled: {order.getstatusname()}")
            self.order = None

# --- MONTE CARLO ENGINE ---
def run_monte_carlo(trades, iterations=1000):
    print(f"\n--- MONTE CARLO SIMULATION ({iterations} runs) ---")
    
    # Extract PnL list
    pnls = [t.pnlcomm for t in trades]
    if not pnls:
        print("No trades to simulate.")
        return

    final_equities = []
    max_drawdowns = []
    
    for i in range(iterations):
        # Shuffle trades
        shuffled_pnls = random.sample(pnls, len(pnls))
        
        # Calculate Equity Curve
        equity = [INITIAL_CASH]
        peak = INITIAL_CASH
        dd = 0
        max_dd = 0
        
        for pnl in shuffled_pnls:
            curr = equity[-1] + pnl
            equity.append(curr)
            
            # Drawdown
            if curr > peak:
                peak = curr
            dd = (peak - curr) / peak * 100
            if dd > max_dd:
                max_dd = dd
        
        final_equities.append(equity[-1])
        max_drawdowns.append(max_dd)
        
    # Stats
    avg_dd = np.mean(max_drawdowns)
    worst_dd = np.max(max_drawdowns)
    best_dd = np.min(max_drawdowns)
    prob_ruin = sum(1 for e in final_equities if e <= 0) / iterations * 100
    
    print(f"Original Net Profit: {sum(pnls):.2f}")
    print(f"Monte Carlo Max Drawdown (95% Conf): {np.percentile(max_drawdowns, 95):.2f}%")
    print(f"Worst Case Drawdown: {worst_dd:.2f}%")
    print(f"Average Max Drawdown: {avg_dd:.2f}%")
    print(f"Probability of Ruin: {prob_ruin:.2f}%")
    print("-" * 30)

# --- MAIN ---
def run_test():
    cerebro = bt.Cerebro()
    
    # Load Data via Pandas first to ensure correctness
    df = pd.read_csv(DATA_FILE)
    df['datetime'] = pd.to_datetime(df['time'])
    df.set_index('datetime', inplace=True)
    df.drop(columns=['time'], inplace=True)
    print(f"Loaded {len(df)} rows of data")
    
    # Data
    data = bt.feeds.PandasData(
        dataname=df,
        timeframe=bt.TimeFrame.Minutes,
        compression=1,
        openinterest=-1
    )
    cerebro.adddata(data)
    
    # Strategy
    cerebro.addstrategy(MockAIStrategy)
    
    # Broker
    cerebro.broker.setcash(INITIAL_CASH)
    cerebro.broker.setcommission(commission=COMMISSION)
    
    # Analyzers
    cerebro.addanalyzer(btanalyzers.TradeAnalyzer, _name='trades')
    
    print(f"Starting Portfolio: {cerebro.broker.getvalue():.2f}")
    results = cerebro.run()
    final_val = cerebro.broker.getvalue()
    print(f"Final Portfolio: {final_val:.2f}")
    
    # Get Analysis
    strat = results[0]
    trade_analysis = strat.analyzers.trades.get_analysis()
    
    # Extract closed trades for Monte Carlo
    # Backtrader doesn't give a simple list of PnL easily from TradeAnalyzer dict
    # We rely on internal _trades list if accessible or rebuild it
    
    # Hack to get trade list
    trades_list = []
    if 'total' in trade_analysis and trade_analysis['total']['total'] > 0:
        # Access internal trade list (not ideal but works for this script)
        # Or better: Add a custom observer/analyzer? 
        # For simplicity, we assume we can get it from cerebro? No.
        # Let's collect them in the strategy or access via private attribute
        pass

    # Alternative: Use the strategy instance's analyzer results more carefully
    # But TradeAnalyzer summarizes.
    
    # Re-run for Monte Carlo? No, just access the trades from the strategy object
    # Backtrader strategies store trades in self._trades (by data feed)
    
    all_trades = []
    for data_feed in strat._trades.keys():
        for trade_dict in strat._trades[data_feed].values():
            for trade in trade_dict:
                if trade.status == trade.Closed:
                    all_trades.append(trade)
                    
    print(f"Total Closed Trades: {len(all_trades)}")
    run_monte_carlo(all_trades)
    
    # Plot
    # cerebro.plot(style='candlestick')

if __name__ == "__main__":
    run_test()
