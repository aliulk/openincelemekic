# Smart Consensus & Regime Architecture (SCRA) Design
## "The Council of Experts" Approach

### 1. The Core Problem
The current system operates as a "Loose Confederation" of independent strategies.
- **Issue:** If `Binance` says BUY and `Chaos` says SELL, the system opens a Hedge (Buy and Sell). In a choppy market, *both* hit Stop Loss.
- **Issue:** Strategies fire in wrong regimes (Trend Following in Range).
- **Issue:** Independent commissions drain the account.

### 2. The Solution: "The Central Brain" (Consensus Engine)
We will refactor `strategy_coordinator.py` to act as a **Decision Engine**, not just a runner.

#### Architecture Overview
```mermaid
graph TD
    Data[Market Data] --> Regime[Regime Detector (Hurst)]
    Data --> SMC[SMC Structure (Support/Res)]
    
    subgraph "The Council (Voting Members)"
        AI[AI Strategy]
        Bin[Binance Strategy]
        Soc[Social Strategy]
        Quant[Quantum Strategy]
        Chaos[Chaos Strategy]
    end
    
    Regime --> Weights[Dynamic Weighting]
    SMC --> Filter[Confluence Filter]
    
    AI --> Vote[Vote Aggregator]
    Bin --> Vote
    Soc --> Vote
    Quant --> Vote
    Chaos --> Vote
    
    Vote --> Decision{Consensus Score?}
    Weights --> Decision
    
    Decision -- Score > 75% --> Execution[Execute High Confidence Trade]
    Decision -- Score < 50% --> Wait[No Trade]
    Decision -- Mixed --> Wait
```

### 3. Detailed Components

#### A. Regime Detector (The Governor)
Strictly classifies the market before asking strategies.
- **Trend Regime (Hurst > 0.60):**
  - **Active Experts:** `Binance`, `AI`, `Social`
  - **Silenced Experts:** `Chaos`, `Quantum` (Mean Reversion logic is dangerous here)
- **Range Regime (Hurst < 0.40):**
  - **Active Experts:** `Quantum`, `Chaos` (Mean Reversion)
  - **Silenced Experts:** `Binance`, `AI` (Breakout logic fails here)
- **Uncertain (0.40 - 0.60):**
  - **Action:** REDUCED RISK (0.5x Lot Size) or NO TRADE. Requies **Super-Majority** (4/5 votes).

#### B. The Consensus Score (Voting)
Instead of executing, each strategy returns a `SignalVote` object:
```python
class SignalVote:
    direction: int # 1, -1, 0
    confidence: float # 0.0 to 1.0
    strategy_name: str
```
**Total Score Calculation:**
`NetScore = Sum(Vote.direction * Vote.confidence * GovernorWeight)`

**Thresholds:**
- **Strong BUY:** NetScore > 0.75 (Aggressive Entry)
- **Weak BUY:** 0.50 < NetScore < 0.75 (Wait for SMC confirmation)
- **Neutral:** -0.50 < NetScore < 0.50 (NO TRADE)

#### C. Smart Exit (Time & Volatility Decay)
Use the `Quantum` logic for *every* trade.
- **Time Decay:** If trade is open for 12 bars (3 hours on M15) and profit is < 0.5 ATR -> **KILL IT**. (Don't hope).
- **Volatility Stop:** If Volatility (ATR) doubles against us -> **KILL IT** (News spike protection).

### 4. Implementation Plan
1.  **Modify `modules/strategy_coordinator.py`**:
    - Remove `_execute_X_trade` calls.
    - Create `collect_votes(symbol)` method.
    - Implement `calculate_consensus(votes, regime)` method.
2.  **Update Config**:
    - Add `STRATEGY_WEIGHTS = {'AI': 1.0, 'BINANCE': 0.8, 'SOCIAL': 0.6 ...}`
3.  **Refactor Main Loop**:
    - Run analysis -> Collect Votes -> Execute ONE consolidated trade.

### 5. Expected Result
- **Fewer Trades:** Trade count will drop by 70%.
- **Higher Win Rate:** Only taking trades where multiple distinct logics agree.
- **Lower Fees:** No more paying spread 5 times for the same move.
