"""Campaign plan: $320 of evaluation budget -> maximum payout by 31 Dec 2026.

    python3 src/plan.py            # writes plan_results.json
    python3 src/plan.py --print    # human-readable

$25K @ $176 is a confirmed The5ers price. The other rows are scaled from it
at ~$7.04 per $1K of account and are still estimates -- verify before acting.
"""

import json
import os
import sys
from collections import defaultdict
from datetime import date, timedelta

from allocation import run_campaign
from analyze import local_risk_unit, main as analyze_main

MINORS = {"AUDUSD", "USDCAD", "NZDUSD"}
DEAD_HOUR = 8
START, DEADLINE = date(2026, 9, 6), date(2026, 12, 31)

# (account size, price). $25K/$176 confirmed; the rest scaled from that anchor.
PRICES = [(10000, 79), (20000, 141), (25000, 176), (40000, 282), (50000, 352)]
BUDGET = 400.0
MIN_PAYOUT_CASH = 150.0
SPLIT = 0.80
PAYOUT_THRESHOLD = 0.03

# Edge scenarios. The measured +0.48R was found by filtering this same data,
# so it is an upper bound, not a forecast. The planning case halves it.
SCENARIOS = [(1.00, "optimistic  (full measured +0.48R)"),
             (0.50, "planning    (half, +0.24R)"),
             (0.25, "pessimistic (quarter, +0.12R)"),
             (0.00, "no edge     (control)")]

RULES = dict(eval_steps=[0.08], eval_daily_dd=0.05, eval_max_dd=0.10,
             funded_daily_dd=0.05, funded_max_dd=0.10,
             payout_threshold=PAYOUT_THRESHOLD, split=SPLIT,
             min_payout_cash=MIN_PAYOUT_CASH, retain=0.02, max_eval_days=25)


def trading_days(a, b):
    return sum(1 for i in range((b - a).days + 1)
               if (a + timedelta(i)).weekday() < 5)


def min_payout_pct(account_size):
    """Profit % needed before the cash minimum is even reachable."""
    return (MIN_PAYOUT_CASH / SPLIT) / account_size


def build():
    _, _, signals = analyze_main()
    filt = [t for t in signals if t["symbol"] not in MINORS and t["opened"].hour != DEAD_HOUR]
    local_risk_unit(filt)
    pop = [t["R_local"] for t in filt if t["R_local"] is not None]
    tpd = defaultdict(int)
    for t in filt:
        tpd[t["closed"].date()] += 1
    counts = sorted(tpd.values())
    td = trading_days(START, DEADLINE)

    out = {
        "horizon": {"start": str(START), "deadline": str(DEADLINE),
                    "calendar_days": (DEADLINE - START).days, "trading_days": td,
                    "payout_cycles": (DEADLINE - START).days / 14},
        "budget": BUDGET,
        "edge": {"mean_R": sum(pop) / len(pop), "n": len(pop),
                 "trades_per_day": sum(counts) / len(counts)},
        "min_payout_gate": {str(s): min_payout_pct(s) for s, _ in PRICES},
        "allocation": {}, "stopping": {}, "dd_sensitivity": {},
    }

    for hc, label in SCENARIOS:
        out["allocation"][label] = {}
        for risk in (0.010, 0.015):
            rows = []
            for size, price in PRICES:
                r = run_campaign(pop, counts, account_size=size, price=price,
                                 budget=BUDGET, risk=risk, total_days=td,
                                 edge_haircut=hc, **RULES, sims=4000)
                rows.append(r)
            out["allocation"][label]["%.1f%%" % (100 * risk)] = rows

    for risk in (0.010, 0.015):
        out["stopping"]["%.1f%%" % (100 * risk)] = []
        for m, lab in ((0.0, "stand flat"), (0.25, "quarter size"),
                       (0.5, "half size"), (1.0, "keep full size")):
            r = run_campaign(pop, counts, account_size=10000, price=79,
                             budget=BUDGET, risk=risk, total_days=td,
                             edge_haircut=0.5, post_target_mult=m, **RULES, sims=5000)
            r["policy"] = lab
            out["stopping"]["%.1f%%" % (100 * risk)].append(r)

    for mdd, ddd in ((0.10, 0.05), (0.06, 0.03), (0.04, 0.02)):
        key = "maxdd_%.0f%%" % (100 * mdd)
        out["dd_sensitivity"][key] = []
        rules = dict(RULES, funded_max_dd=mdd, funded_daily_dd=ddd)
        for m, lab in ((0.0, "stand flat"), (0.5, "half size"), (1.0, "keep full size")):
            r = run_campaign(pop, counts, account_size=10000, price=79,
                             budget=BUDGET, risk=0.015, total_days=td,
                             edge_haircut=0.5, post_target_mult=m, **rules, sims=5000)
            r["policy"] = lab
            out["dd_sensitivity"][key].append(r)
    return out


if __name__ == "__main__":
    r = build()
    p = os.path.join(os.path.dirname(__file__), "..", "plan_results.json")
    with open(p, "w") as fh:
        json.dump(r, fh, indent=2, default=str)
    print("wrote %s" % os.path.normpath(p))
    if "--print" in sys.argv:
        print("\nhorizon: %d trading days, %.1f payout cycles"
              % (r["horizon"]["trading_days"], r["horizon"]["payout_cycles"]))
        print("\nprofit %% needed to clear the $150 cash minimum:")
        for s, g in r["min_payout_gate"].items():
            flag = "  <-- ABOVE your 3% target" if g > PAYOUT_THRESHOLD else ""
            print("  $%-8s  %.2f%%%s" % ("{:,}".format(int(s)), 100 * g, flag))
        print("\nstopping policy (=$10K, half-edge):")
        for rk, rows in r["stopping"].items():
            print("  risk %s" % rk)
            for x in rows:
                print("    %-16s mean $%-8.0f p10 $%-8.0f P(>0) %.0f%%"
                      % (x["policy"], x["mean_net"], x["p10_net"], 100 * x["p_profit"]))
