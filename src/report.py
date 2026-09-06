"""Generate results.json -- every number quoted in README.md comes from here.

    python3 src/report.py            # writes results.json
    python3 src/report.py --print    # human-readable summary
"""

import json
import os
import sys
from collections import defaultdict

import stats
from analyze import ACCOUNTS, DATA, by_bucket, describe, detect_regime_break, dedupe_mirrored, local_risk_unit
from loader import load
from montecarlo import simulate_guarded

MINORS = {"AUDUSD", "USDCAD", "NZDUSD"}
DEAD_HOUR = 8
RULESETS = {
    "A_3_6_8": {"label": "daily 3% / max 6% / target 8%", "daily_dd": .03, "max_dd": .06, "target": .08, "drawdown_type": "static"},
    "B_5_10_8": {"label": "daily 5% / max 10% / target 8%", "daily_dd": .05, "max_dd": .10, "target": .08, "drawdown_type": "static"},
    "C_4_6_6": {"label": "daily 4% / max 6% / target 6%", "daily_dd": .04, "max_dd": .06, "target": .06, "drawdown_type": "static"},
}
RISKS = [0.0025, 0.005, 0.0075, 0.010, 0.015, 0.020]


def build():
    accts = {}
    for acct, label in ACCOUNTS:
        ts = load(os.path.join(DATA, "the5ers_%s_trades.csv" % acct), acct)
        local_risk_unit(ts)
        accts[label] = ts
    a, b = accts["A"], accts["B"]
    signals, mirrored = dedupe_mirrored(a, b)
    signals.sort(key=lambda t: t["closed"])
    local_risk_unit(signals)
    filt = [t for t in signals if t["symbol"] not in MINORS and t["opened"].hour != DEAD_HOUR]
    local_risk_unit(filt)

    def rstats(ts):
        rs = [t["R_local"] for t in ts if t["R_local"] is not None]
        t_, df, p = stats.ttest_mean_gt_zero(rs)
        lo, hi = stats.bootstrap_ci(rs)
        eff, sd = stats.mean(rs), stats.stdev(rs)
        return {"n": len(rs), "mean_R": eff, "stdev_R": sd, "t": t_, "p": p,
                "ci95": [lo, hi], "sqn": stats.sqn(rs),
                "n_for_p05": ((1.645 * sd / eff) ** 2) if eff > 0 else None,
                "n_for_80pct_power": (((1.645 + 0.842) * sd / eff) ** 2) if eff > 0 else None}

    tpd = defaultdict(int)
    for t in signals:
        tpd[t["closed"].date()] += 1
    counts = sorted(tpd.values())

    out = {
        "meta": {
            "accounts": {l: {"id": i, "n": len(accts[l]),
                             "from": str(accts[l][0]["closed"].date()),
                             "to": str(accts[l][-1]["closed"].date())} for i, l in ACCOUNTS},
            "mirrored_pairs": len(mirrored), "unique_signals": len(signals),
            "trades_per_day": {"mean": sum(counts) / len(counts), "median": counts[len(counts) // 2],
                               "max": max(counts), "days": len(counts)},
        },
        "edge": {
            "account_A": describe("Account A", a), "account_B": describe("Account B", b),
            "signals": describe("Unique signals", signals), "filtered": describe("Filtered", filt),
        },
        "edge_R": {"signals": rstats(signals), "filtered": rstats(filt),
                   "account_A": rstats(a), "account_B": rstats(b)},
        "segments": {
            "by_symbol": by_bucket(signals, lambda t: t["symbol"], 3),
            "by_side": by_bucket(signals, lambda t: t["side"]),
            "by_hour": by_bucket(signals, lambda t: t["opened"].hour, 4),
            "by_duration": by_bucket(signals, _dur, 3),
        },
        "walk_forward": _walk_forward(signals),
        "regimes": {},
        "montecarlo": {}, "guardrails": {}, "throughput": {},
    }

    for label, ts in (("A", a), ("B", b)):
        brk = detect_regime_break(ts)
        if brk:
            idx, ratio = brk
            out["regimes"][label] = {
                "break_date": str(ts[idx]["closed"].date()), "risk_multiple": ratio,
                "cum_pnl_at_break": sum(t["pnl"] for t in ts[:idx]),
                "before": describe("before", ts[:idx]), "after": describe("after", ts[idx:]),
            }
        daily = defaultdict(float)
        for t in ts:
            daily[t["closed"].date()] += t["pnl"]
        v = sorted(daily.values())
        out["regimes"].setdefault(label, {})["daily"] = {
            "days": len(v), "worst": v[0], "best": v[-1], "worst_5": v[:5],
            "green_pct": len([x for x in v if x > 0]) / len(v),
            "max_dd": stats.max_drawdown([t["pnl"] for t in ts])[0],
        }

    pops = {"unfiltered": [t["R_local"] for t in signals if t["R_local"] is not None],
            "filtered": [t["R_local"] for t in filt if t["R_local"] is not None]}
    for pk, pop in pops.items():
        out["montecarlo"][pk] = {}
        for rk, rules in RULESETS.items():
            out["montecarlo"][pk][rk] = [
                simulate_guarded(pop, counts, r, rules, sims=15000) for r in RISKS]
        out["throughput"][pk] = []
        for r in RISKS:
            x = simulate_guarded(pop, counts, r, RULESETS["A_3_6_8"],
                                 daily_stop_R=2, max_trades_day=3, sims=15000)
            d = x["median_days_to_pass"] or 200
            x["days_per_pass"] = d / x["p_pass"] if x["p_pass"] else None
            out["throughput"][pk].append(x)

    for risk in (0.005, 0.010):
        key = "%.2f%%" % (100 * risk)
        out["guardrails"][key] = []
        for ds, mt, lab in ((None, None, "none (as traded)"), (2, None, "daily stop -2R"),
                            (None, 2, "max 2 trades/day"), (2, 3, "daily stop -2R + max 3/day"),
                            (2, 2, "daily stop -2R + max 2/day")):
            g = simulate_guarded(pops["unfiltered"], counts, risk, RULESETS["A_3_6_8"],
                                 daily_stop_R=ds, max_trades_day=mt, sims=15000)
            g["config"] = lab
            out["guardrails"][key].append(g)
    return out


def _dur(t):
    m = (t["closed"] - t["opened"]).total_seconds() / 60
    for edge, name in ((15, "0-15 min"), (60, "15-60 min"), (240, "1-4 h"), (1440, "4-24 h")):
        if m <= edge:
            return name
    return ">24 h"


def _walk_forward(signals):
    half = len(signals) // 2
    res = {}
    for tag, ts in (("in_sample", signals[:half]), ("out_of_sample", signals[half:])):
        res[tag] = {
            "all": describe("all", ts),
            "drop_minors": describe("drop_minors", [t for t in ts if t["symbol"] not in MINORS]),
            "drop_hour8": describe("drop_hour8", [t for t in ts if t["opened"].hour != DEAD_HOUR]),
            "drop_both": describe("drop_both", [t for t in ts
                                                if t["symbol"] not in MINORS and t["opened"].hour != DEAD_HOUR]),
        }
    return res


if __name__ == "__main__":
    r = build()
    path = os.path.join(os.path.dirname(__file__), "..", "results.json")
    with open(path, "w") as fh:
        json.dump(r, fh, indent=2, default=str)
    print("wrote %s" % os.path.normpath(path))
    if "--print" in sys.argv:
        print(json.dumps(r["edge_R"], indent=2, default=str))
