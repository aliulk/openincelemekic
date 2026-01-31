import json
import pandas as pd
import os

LOG_FILE = 'logs/trade_history.json'

def analyze_performance():
    if not os.path.exists(LOG_FILE):
        print(f"File not found: {LOG_FILE}")
        return

    try:
        with open(LOG_FILE, 'r') as f:
            data = json.load(f)
    except Exception as e:
        print(f"Error reading JSON: {e}")
        return

    if not data:
        print("No trade history found.")
        return

    df = pd.DataFrame(data)
    
    # Ensure profit is float
    df['profit'] = pd.to_numeric(df['profit'], errors='coerce').fillna(0.0)
    
    # Group by strategy
    if 'strategy' not in df.columns:
        print("No 'strategy' column found in data.")
        return

    print(f"Total Trades Analyzed: {len(df)}")
    print("-" * 80)
    print(f"{'STRATEGY':<15} | {'TRADES':<8} | {'WIN RATE':<10} | {'TOTAL PnL':<12} | {'AVG PnL':<10} | {'BEST':<8} | {'WORST':<8}")
    print("-" * 80)

    strategies = df['strategy'].unique()
    
    stats_list = []

    for strategy in strategies:
        strat_df = df[df['strategy'] == strategy]
        
        total_trades = len(strat_df)
        wins = strat_df[strat_df['profit'] > 0]
        win_count = len(wins)
        win_rate = (win_count / total_trades * 100) if total_trades > 0 else 0.0
        
        total_pnl = strat_df['profit'].sum()
        avg_pnl = strat_df['profit'].mean()
        best_trade = strat_df['profit'].max()
        worst_trade = strat_df['profit'].min()
        
        print(f"{strategy:<15} | {total_trades:<8} | {win_rate:<9.1f}% | {total_pnl:<12.2f} | {avg_pnl:<10.2f} | {best_trade:<8.1f} | {worst_trade:<8.1f}")
        
        stats_list.append({
            'Strategy': strategy,
            'Trades': total_trades,
            'Win Rate': win_rate,
            'Total PnL': total_pnl,
            'Avg PnL': avg_pnl
        })

    print("-" * 80)
    
    # Recommendation
    print("\nRECOMMENDATION BASED ON DATA:")
    best_strat = max(stats_list, key=lambda x: x['Total PnL'])
    worst_strat = min(stats_list, key=lambda x: x['Total PnL'])
    
    print(f"BEST PERFORMER: {best_strat['Strategy']} (${best_strat['Total PnL']:.2f})")
    print(f"WORST PERFORMER: {worst_strat['Strategy']} (${worst_strat['Total PnL']:.2f})")

if __name__ == "__main__":
    analyze_performance()
