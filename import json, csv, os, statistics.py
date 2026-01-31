import json, csv, os, statistics
from datetime import datetime

LOG_DIR = r"D:\Learrning\MT5_Project\logs"

def load_json(name):
    p = os.path.join(LOG_DIR, name)
    if not os.path.exists(p): return []
    with open(p, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
            return data if isinstance(data, list) else [data]
        except:
            return []

def parse_trade_history():
    trades = load_json("trade_history.json")
    diag   = load_json("trade_diagnostic_report.json")
    # index diagnostics by trade id if available
    diag_map = {d.get("trade_id"): d for d in diag if isinstance(d, dict)}
    rows = []
    for t in trades:
        pnl = t.get("pnl", 0.0)
        rr  = t.get("rr", None)
        sym = t.get("symbol", "")
        ts  = t.get("time", t.get("timestamp"))
        slip= t.get("slippage", 0.0)
        regime = t.get("regime", "")
        rows.append({
            "pnl": float(pnl),
            "rr": float(rr) if rr is not None else None,
            "symbol": sym,
            "time": ts,
            "slippage": float(slip),
            "regime": regime,
            "session": session_from_time(ts)
        })
    return rows

def session_from_time(ts):
    try:
        dt = datetime.fromisoformat(ts.replace("Z",""))
        h = dt.hour
    except:
        return "unknown"
    if 7 <= h < 12: return "asia"
    if 12 <= h < 17: return "london"
    if 17 <= h < 22: return "ny"
    return "off"

def summarize(trades):
    total = sum(r["pnl"] for r in trades)
    wins  = [r for r in trades if r["pnl"] > 0]
    losses= [r for r in trades if r["pnl"] < 0]
    hit   = (len(wins)/len(trades))*100 if trades else 0
    avg_rr= statistics.mean([r["rr"] for r in trades if r["rr"] is not None]) if trades else 0
    # profit factor
    gross_win = sum(r["pnl"] for r in wins)
    gross_loss= abs(sum(r["pnl"] for r in losses))
    pf = (gross_win/gross_loss) if gross_loss>0 else 0
    # max drawdown (equity curve)
    eq=0; peak=0; maxdd=0
    for r in trades:
        eq += r["pnl"]
        peak = max(peak, eq)
        maxdd = max(maxdd, peak - eq)
    # session stats
    by_session={}
    for r in trades:
        s=r["session"]
        by_session.setdefault(s, []).append(r["pnl"])
    session_perf = {s: {"count":len(v), "sum":sum(v), "avg":(sum(v)/len(v) if v else 0)} for s,v in by_session.items()}
    # regime stats
    by_regime={}
    for r in trades:
        rg=r["regime"] or "unknown"
        by_regime.setdefault(rg, []).append(r["pnl"])
    regime_perf = {rg: {"count":len(v), "sum":sum(v), "avg":(sum(v)/len(v) if v else 0)} for rg,v in by_regime.items()}
    # slippage
    avg_slip = statistics.mean([r["slippage"] for r in trades]) if trades else 0
    return {
        "net_pnl": round(total,2),
        "profit_factor": round(pf,2),
        "max_drawdown": round(maxdd,2),
        "hit_rate_pct": round(hit,2),
        "avg_rr": round(avg_rr,2),
        "avg_slippage": round(avg_slip,4),
        "session_perf": session_perf,
        "regime_perf": regime_perf,
        "trades": len(trades)
    }

def main():
    trades = parse_trade_history()
    s = summarize(trades)
    print("Net PnL:", s["net_pnl"])
    print("Profit Factor:", s["profit_factor"])
    print("Max Drawdown:", s["max_drawdown"])
    print("Hit Rate %:", s["hit_rate_pct"])
    print("Avg R/R:", s["avg_rr"])
    print("Avg Slippage:", s["avg_slippage"])
    print("Trades:", s["trades"])
    print("Session Perf:", s["session_perf"])
    print("Regime Perf:", s["regime_perf"])

if __name__ == "__main__":
    main()