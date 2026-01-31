import json, csv, os, statistics
from datetime import datetime

LOG_DIR = r"D:\Learrning\MT5_Project\logs"

def load_json(name):
    p = os.path.join(LOG_DIR, name)
    if not os.path.exists(p): return []
    with open(p, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
            if isinstance(data, list): return data
            elif isinstance(data, dict): return [data]
            else: return []
        except Exception:
            return []

def safe_float(x, default=0.0):
    try:
        return float(x)
    except Exception:
        return default

def parse_trade_history():
    trades = load_json("trade_history.json")
    diag   = load_json("trade_diagnostic_report.json")
    diag_map = {}
    for d in diag:
        if isinstance(d, dict) and "trade_id" in d:
            diag_map[d["trade_id"]] = d

    rows = []
    for t in trades:
        if not isinstance(t, dict): continue
        pnl = safe_float(t.get("pnl", 0.0))
        rr  = t.get("rr", None)
        rr  = safe_float(rr, None) if rr is not None else None
        sym = t.get("symbol", "")
        ts  = t.get("time", t.get("timestamp", ""))
        slip= safe_float(t.get("slippage", 0.0))
        regime = t.get("regime", "")
        rows.append({
            "pnl": pnl,
            "rr": rr,
            "symbol": sym,
            "time": ts,
            "slippage": slip,
            "regime": regime,
            "session": session_from_time(ts)
        })
    return rows

def session_from_time(ts):
    if not ts: return "unknown"
    # ISO, epoch veya farklı formatları toleranslı oku
    try:
        if isinstance(ts, (int, float)):
            dt = datetime.fromtimestamp(ts)
        else:
            s = str(ts).replace("Z","").replace("/", "-")
            # ISO dene
            try:
                dt = datetime.fromisoformat(s)
            except Exception:
                # YYY-MM-DD HH:MM:SS gibi formatlar için
                for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%d-%m-%Y %H:%M:%S"):
                    try:
                        dt = datetime.strptime(s, fmt)
                        break
                    except Exception:
                        dt = None
                if dt is None:
                    return "unknown"
        h = dt.hour
    except Exception:
        return "unknown"
    if 7 <= h < 12: return "asia"
    if 12 <= h < 17: return "london"
    if 17 <= h < 22: return "ny"
    return "off"

def summarize(trades):
    if not trades:
        return {
            "net_pnl": 0.0, "profit_factor": 0.0, "max_drawdown": 0.0,
            "hit_rate_pct": 0.0, "avg_rr": 0.0, "avg_slippage": 0.0,
            "session_perf": {}, "regime_perf": {}, "trades": 0
        }

    total = sum(r["pnl"] for r in trades)
    wins  = [r for r in trades if r["pnl"] > 0]
    losses= [r for r in trades if r["pnl"] < 0]
    hit   = (len(wins)/len(trades))*100 if trades else 0.0

    rr_list = [r["rr"] for r in trades if r["rr"] is not None]
    avg_rr  = statistics.mean(rr_list) if rr_list else 0.0

    gross_win  = sum(r["pnl"] for r in wins)
    gross_loss = abs(sum(r["pnl"] for r in losses))
    pf = (gross_win/gross_loss) if gross_loss > 0 else 0.0

    eq=0.0; peak=0.0; maxdd=0.0
    for r in trades:
        eq += r["pnl"]
        peak = max(peak, eq)
        maxdd = max(maxdd, peak - eq)

    by_session={}
    for r in trades:
        s=r["session"]
        by_session.setdefault(s, []).append(r["pnl"])
    session_perf = {s: {"count":len(v), "sum":round(sum(v),2), "avg":round((sum(v)/len(v) if v else 0.0),2)} for s,v in by_session.items()}

    by_regime={}
    for r in trades:
        rg=r["regime"] or "unknown"
        by_regime.setdefault(rg, []).append(r["pnl"])
    regime_perf = {rg: {"count":len(v), "sum":round(sum(v),2), "avg":round((sum(v)/len(v) if v else 0.0),2)} for rg,v in by_regime.items()}

    slip_list = [r["slippage"] for r in trades if r.get("slippage") is not None]
    avg_slip  = statistics.mean(slip_list) if slip_list else 0.0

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