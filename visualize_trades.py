import sys
import os
import matplotlib.pyplot as plt
import pandas as pd
from modules.analytics import TradeAnalytics

def main():
    print("--- 📊 Starting Professional Trade Analysis ---")
    analytics = TradeAnalytics()
    
    print("Fetching history...")
    df = analytics.get_trade_history(days=30)
    
    if df.empty:
        print("❌ No trades found for the Magic Number 123456 in the last 30 days.")
        print("This is normal if the bot hasn't executed/closed any trades yet.")
        return

    stats = analytics.get_performance_stats(df)
    print("\n📈 Performance Report:")
    print(f"   Total PnL:    ${stats.get('total_pnl', 0):.2f}")
    print(f"   Total Trades: {stats.get('total_trades', 0)}")
    print(f"   Win Rate:     {stats.get('win_rate', 0):.1%}")
    
    # Visualization
    try:
        plt.style.use('dark_background')
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 10))
        
        # 1. Equity Curve
        # We want to show balance growth. df contains all deals.
        # Cumulative PnL logic:
        df['cumulative_pnl'].plot(ax=ax1, color='#00ff00', linewidth=2)
        ax1.set_title('Equity Curve (Cumulative PnL)', fontsize=14, color='white')
        ax1.set_ylabel('Profit ($)', color='white')
        ax1.grid(True, alpha=0.2)
        
        # Fill area
        ax1.fill_between(df.index, df['cumulative_pnl'], color='#00ff00', alpha=0.1)

        # 2. Daily PnL
        # Resample to Daily
        daily = df.set_index('time').resample('D')['net_profit'].sum()
        colors = ['#00ff00' if v >= 0 else '#ff0000' for v in daily]
        daily.plot(kind='bar', ax=ax2, color=colors)
        ax2.set_title('Daily PnL', fontsize=14, color='white')
        
        # Format dates on x-axis
        plt.xticks(rotation=45)
        
        plt.tight_layout()
        
        output_path = os.path.join("logs", "performance_chart.png")
        plt.savefig(output_path)
        print(f"\n✅ Professional Chart saved to: {output_path}")
        
    except ImportError:
        print("⚠️ Matplotlib not installed. Cannot generate chart image.")
    except Exception as e:
        print(f"⚠️ Error generating chart: {e}")

if __name__ == "__main__":
    main()
