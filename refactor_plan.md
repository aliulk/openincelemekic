# Strategy Lockdown Plan (Remove Independent Execution)

## Goal
To prevent strategies (Binance, Social, Whale, etc.) from opening trades independently, thereby enforcing the "Consensus Architecture" where `strategy_coordinator.py` is the sole decision maker.

## Identified Issues
- `modules/binance_signal.py`: Calls `self.execution.execute_order` directly.
- `modules/social_signal.py`: Likely similar.
- `modules/whale_signal.py`: Confirmed similar behavior.

## Proposed Changes

### 1. Refactor `binance_signal.py`
- **Current:** Calculates SL/TP/Lot -> Executes Order -> Returns Result.
- **New:** Calculates SL/TP/Lot -> Returns `{'signal': 1, 'confidence': 0.8, 'lot_size': 0.5, ...}` -> NO EXECUTION.
- **Action:** Delete lines 255-310 (Execution Block) and replace with a simple return statement.

### 2. Refactor `social_signal.py`
- Remove any `execute_order` calls.
- Ensure it returns a signal dictionary.

### 3. Refactor `whale_signal.py`
- Remove `execute_order`.
- Ensure it returns a signal dictionary.

### 4. Verify `strategy_coordinator.py`
- Ensure it receives the dictionary and *uses* the data (Logic is already implemented in `strategy_coordinator.py` from previous step, but we must ensure it doesn't rely on the sub-module to execute).

## Verification Plan
1.  **Code Review:** Verify no `execute_order` exists in `*_signal.py` files.
2.  **Simulation:** Run `main.py` and ensure "BINANCE SİNYAL ÜRETİLDİ" logs appear but "BINANCE İŞLEM AÇILDI" logs ONLY appear if triggered by "KONSEY EMRİ".
