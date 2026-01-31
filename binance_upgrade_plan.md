# Upgrade Binance Strategy (Shadow Mode) Implementation Plan

## Goal
To upgrade the underperforming "Binance" strategy with advanced Order Flow concepts (CVD, VWAP, Absorption) and run it in a safe "Shadow Mode" to verify performance without risking capital.

## Proposed Changes

### 1. Create `modules/binance_signal_advanced.py`
- **Class:** `BinanceSignalAdvanced`
- **Inputs:** `OrderFlowManager`, `MT5Connector`
- **New Metrics:**
    - **CVD (Cumulative Volume Delta):** Measures aggressive buying vs. selling.
    - **VWAP (Volume Weighted Avg Price):** Intra-day trend benchmark.
    - **Absorption Detection:** High volume + Delta divergence.
- **Shadow Mode Logic:**
    - A specific flag `shadow_mode=True`.
    - Instead of returning signals to the Coordinator, it calculates entry/SL/TP and logs them to `logs/shadow_trades_binance.csv`.
    - Simulation of "Trade Result" (checking future price movement to grade the signal).

### 2. Modify `main.py`
- **Initialize:** `binance_advanced = BinanceSignalAdvanced(...)`
- **Execution Loop:** Add `binance_advanced.run_shadow_analysis(symbol)` inside the main loop for monitored symbols.
- **Isolation:** Ensure this instance is **NOT** passed to `strategy_coordinator`.

## Verification Plan
1.  **Code Validity:** Check for syntax errors.
2.  **Integration Test:** Run `python main.py` and verify `logs/shadow_trades_binance.csv` is created.
3.  **Data Verification:** Check logs to ensure CVD and VWAP values are being calculated (not 0.0).
4.  **Performance:** After 1-2 hours of running, read the CSV to see "Virtual PnL".
