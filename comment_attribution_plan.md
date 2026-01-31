# Strategy Attribution in Trade Comments Plan

## Goal
To include a concise list of voting strategies (e.g., "WH+AI") in the MT5 trade order comment, allowing the user to see which strategies contributed to a trade execution directly in the terminal.

## Proposed Changes

### 1. `modules/execution.py`
- **Modify `execute_order` signature:** Add `comment=None` parameter.
- **Update Logic:** If `comment` is provided, use it. If not, fallback to the default `f"{strategy}: Antigravity"`.

### 2. `modules/strategy_coordinator.py`
- **Logic Location:** Inside the `CONSENSUS_THRESHOLD` block where `execute_order` is called.
- **Implementation:**
    - The `active_strategies` list already contains strings like `WHALE(1)`.
    - Create a helper to compress this list:
        - `WHALE` -> `WH`
        - `AI` -> `AI`
        - `BINANCE` -> `BN`
        - `QUANTUM` -> `QT`
        - `CHAOS` -> `CH`
        - `SOCIAL` -> `SC`
        - `POST_NEWS` -> `PN`
    - Join them with `+` (e.g., `WH+BN`).
    - Pass `comment=f"AG [{attribution}]"` to `execute_order`.

## Verification Plan
1.  **Manual Verification:**
    - Run the bot.
    - Wait for a consensus trade (or force one by lowering thresholds temporarily).
    - Check the log output for `📤 Emir gönderiliyor ... comment='AG [WH+AI]'`.
    - (User will confirm visual on MT5).
