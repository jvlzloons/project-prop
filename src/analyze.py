"""EV / edge analysis for The5ers trade exports.

Produces the numbers behind README.md. Run:  python3 src/analyze.py
"""

import json
import os
import statistics
import sys
from collections import defaultdict

import stats
from loader import load

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
ACCOUNTS = [("25185547", "A"), ("25260145", "B")]
MIRROR_TOLERANCE_S = 60


# ---------------------------------------------------------------- risk units

def local_risk_unit(trades, window=8):
    """Assign each trade an R denominator from nearby realised losses.

    The export only carries the *final* stop-loss (roughly a third have been
    trailed past entry), so initial risk cannot be reconstructed from price.
    Realised losses are tightly clustered instead -- the signature of
    fixed-fractional sizing -- so the local median loss is the honest R unit,
    and it adapts automatically when the trader changes risk.
    """
    losses = [(i, -t["pnl"]) for i, t in enumerate(trades) if t["pnl"] < -5]
    for i, t in enumerate(trades):
        near = sorted(losses, key=lambda x: abs(x[0] - i))[:window]
        unit = statistics.median([v for _, v in near]) if near else None
        t["risk_unit"] = unit
        t["R_local"] = (t["pnl"] / unit) if unit else None
    return trades


def detect_regime_break(trades):
    """Find the index that best splits the loss series into two risk levels."""
    losses = [(i, -t["pnl"]) for i, t in enumerate(trades) if t["pnl"] < -5]
    if len(losses) < 12:
        return None
    best, best_idx = 1.0, None
    for k in range(5, len(losses) - 5):
        lo = statistics.median([v for _, v in losses[:k]])
        hi = statistics.median([v for _, v in losses[k:]])
        if lo > 0 and hi / lo > best:
            best, best_idx = hi / lo, losses[k][0]
    return (best_idx, best) if best_idx is not None and best > 1.4 else None


# ---------------------------------------------------------------- dedup

def dedupe_mirrored(a, b):
    """Collapse copy-traded pairs so the signal set is counted once.

    Keeps every A trade, plus every B trade with no A counterpart within
    MIRROR_TOLERANCE_S on the same symbol and side.
    """
    used, unique_b, mirrored = set(), [], []
    for t in b:
        hit = None
        for i, t2 in enumerate(a):
            if i in used:
                continue
            if (t2["symbol"] == t["symbol"] and t2["side"] == t["side"]
                    and abs((t2["opened"] - t["opened"]).total_seconds()) <= MIRROR_TOLERANCE_S):
                hit = i
                break
        if hit is None:
            unique_b.append(t)
        else:
            used.add(hit)
            mirrored.append((a[hit], t))
    return a + unique_b, mirrored


# ---------------------------------------------------------------- core stats

def describe(name, trades, key="pnl"):
    xs = [t[key] for t in trades if t.get(key) is not None]
    wins = [x for x in xs if x > 0]
    losses = [x for x in xs if x <= 0]
    gp, gl = sum(wins), -sum(losses)
    t_stat, df, p = stats.ttest_mean_gt_zero(xs)
    lo, hi = stats.bootstrap_ci(xs)
    dd, _, _ = stats.max_drawdown(xs)
    bw, bl = stats.streaks(xs)
    aw = gp / len(wins) if wins else 0.0
    al = gl / len(losses) if losses else 0.0
    return {
        "name": name, "n": len(xs), "wins": len(wins), "losses": len(losses),
        "win_rate": len(wins) / len(xs) if xs else 0.0,
        "net": sum(xs), "gross_profit": gp, "gross_loss": gl,
        "avg_win": aw, "avg_loss": al,
        "payoff": (aw / al) if al else 0.0,
        "profit_factor": (gp / gl) if gl else float("inf"),
        "expectancy": stats.mean(xs), "stdev": stats.stdev(xs),
        "t": t_stat, "df": df, "p_one_sided": p,
        "ci95_low": lo, "ci95_high": hi,
        "max_dd": dd, "streak_w": bw, "streak_l": bl,
        "sqn": stats.sqn(xs),
        "kelly": stats.kelly_fraction(len(wins) / len(xs), (aw / al) if al else 0.0),
    }


def by_bucket(trades, keyfn, min_n=1):
    out = {}
    groups = defaultdict(list)
    for t in trades:
        groups[keyfn(t)].append(t)
    for k, ts in groups.items():
        if len(ts) < min_n:
            continue
        xs = [t["pnl"] for t in ts]
        w = [x for x in xs if x > 0]
        gp, gl = sum(w), -sum(x for x in xs if x <= 0)
        out[k] = {
            "n": len(ts), "net": sum(xs), "expectancy": stats.mean(xs),
            "win_rate": len(w) / len(ts),
            "profit_factor": (gp / gl) if gl else float("inf"),
        }
    return dict(sorted(out.items(), key=lambda kv: -kv[1]["net"]))


# ---------------------------------------------------------------- driver

def main():
    accounts = {}
    for acct, label in ACCOUNTS:
        ts = load(os.path.join(DATA, "the5ers_%s_trades.csv" % acct), acct)
        local_risk_unit(ts)
        accounts[label] = ts

    a, b = accounts["A"], accounts["B"]
    signals, mirrored = dedupe_mirrored(a, b)
    signals.sort(key=lambda t: t["closed"])
    local_risk_unit(signals)

    out = {}
    out["overview"] = {
        "A": {"n": len(a), "from": str(a[0]["closed"].date()), "to": str(a[-1]["closed"].date())},
        "B": {"n": len(b), "from": str(b[0]["closed"].date()), "to": str(b[-1]["closed"].date())},
        "mirrored_pairs": len(mirrored),
        "unique_signals": len(signals),
    }

    out["accounts"] = {
        "A": describe("Account A 25185547", a),
        "B": describe("Account B 25260145", b),
        "combined_raw": describe("Both accounts (raw)", a + b),
        "signals": describe("Unique signals (deduped)", signals),
    }

    # R-multiple view
    out["R"] = {}
    for label, ts in (("A", a), ("B", b), ("signals", signals)):
        rs = [t["R_local"] for t in ts if t["R_local"] is not None]
        t_stat, df, p = stats.ttest_mean_gt_zero(rs)
        lo, hi = stats.bootstrap_ci(rs)
        out["R"][label] = {
            "n": len(rs), "mean_R": stats.mean(rs), "stdev_R": stats.stdev(rs),
            "t": t_stat, "p_one_sided": p, "ci95": [lo, hi],
            "sqn": stats.sqn(rs),
        }

    # risk regimes
    out["regimes"] = {}
    for label, ts in (("A", a), ("B", b)):
        brk = detect_regime_break(ts)
        if not brk:
            continue
        idx, ratio = brk
        before, after = ts[:idx], ts[idx:]
        out["regimes"][label] = {
            "break_date": str(ts[idx]["closed"].date()),
            "risk_multiple": ratio,
            "cum_pnl_at_break": sum(t["pnl"] for t in before),
            "before": describe("before", before),
            "after": describe("after", after),
        }

    # segmentation
    out["by_symbol"] = by_bucket(signals, lambda t: t["symbol"], min_n=3)
    out["by_side"] = by_bucket(signals, lambda t: t["side"])
    out["by_hour"] = by_bucket(signals, lambda t: "%02d:00 UTC" % t["opened"].hour, min_n=4)
    out["by_weekday"] = by_bucket(signals, lambda t: t["opened"].strftime("%A"), min_n=4)

    def dur_bucket(t):
        m = (t["closed"] - t["opened"]).total_seconds() / 60
        for edge, name in ((15, "0-15 min"), (60, "15-60 min"), (240, "1-4 h"), (1440, "4-24 h")):
            if m <= edge:
                return name
        return ">24 h"
    out["by_duration"] = by_bucket(signals, dur_bucket, min_n=3)

    # daily aggregation
    out["daily"] = {}
    for label, ts in (("A", a), ("B", b)):
        daily = defaultdict(float)
        for t in ts:
            daily[t["closed"].date()] += t["pnl"]
        vals = sorted(daily.values())
        counts = defaultdict(int)
        for t in ts:
            counts[t["closed"].date()] += 1
        out["daily"][label] = {
            "days": len(daily), "worst_day": vals[0], "best_day": vals[-1],
            "worst_5": vals[:5], "green_days": len([v for v in vals if v > 0]),
            "trades_per_day": sorted(counts.values()),
            "max_dd": stats.max_drawdown([t["pnl"] for t in ts])[0],
        }

    return out, accounts, signals


if __name__ == "__main__":
    res, _, _ = main()
    json.dump(res, sys.stdout, indent=2, default=str)
