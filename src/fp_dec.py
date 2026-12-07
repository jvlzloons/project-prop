"""FundingPips $25K line-up as of 7 Dec 2026, traded with the rule-fitting history.

Numbers are from the firm's compare table. Splits are taken at 80% ("up to
100%" is an upgrade path). The Lite plans pay daily; the rest every two
weeks. Zero is left out: its 5% trailing loss, profitable-day rule and
consistency score were covered in noedge.py, where it was the worst ticket.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from breakout import EDGES, simulate  # noqa: E402
from funded import rule_population  # noqa: E402

PLANS = {
    "1-Step Flex":     dict(price=255, targets=(0.12,),       dd=0.12, daily=0.03, cycle=10),
    "2-Step Standard": dict(price=160, targets=(0.08, 0.05),  dd=0.10, daily=0.03, cycle=10),
    "2-Step Flex":     dict(price=175, targets=(0.10, 0.08),  dd=0.12, daily=0.04, cycle=10),
    "2-Step Pro":      dict(price=145, targets=(0.06, 0.06),  dd=0.06, daily=0.03, cycle=10),
    "1-Step Lite":     dict(price=116, targets=(0.06,),       dd=0.02, daily=0.01, cycle=1),
    "2-Step Lite":     dict(price=76,  targets=(0.06, 0.03),  dd=0.02, daily=0.01, cycle=1),
}
RISKS = (0.0025, 0.005, 0.0075, 0.01, 0.015, 0.02)


def settings(plan, pop, tpd, edge_fraction):
    rows = []
    for er in RISKS:
        if er > plan["dd"] / 4:                 # fewer than four losses of room is not a plan
            continue
        for fr in {er, max(0.0025, er / 2)}:
            for buf in (0.0, round(plan["dd"] / 2, 4)):
                rows.append(simulate(plan, pop, tpd, eval_risk=er, funded_risk=fr, edge_fraction=edge_fraction,
                                     buffer=buf, cycle=plan["cycle"], extra_cost=0.0, sims=2000))
    return rows


def main():
    pop, tpd = rule_population()
    print("Zero edge, no costs")
    for name, p in PLANS.items():
        pp = 1.0
        for t in p["targets"]:
            pp *= p["dd"] / (p["dd"] + t)
        worth = 0.80 * p["dd"] * 25_000
        print(f"  {name:16s} ${p['price']:>3}  pass {pp:4.0%}  worth ${worth:>5,.0f}  EV {pp * worth - p['price']:+6,.0f}"
              f"  per $1 {(pp * worth - p['price']) / p['price']:+5.2f}")

    for pick, key in (("highest chance of profit", lambda x: (x["p_profit"], x["mean"])),
                      ("highest mean", lambda x: (x["mean"], x["p_profit"]))):
        print(f"\nFrom the trade history, 12 months, setting with the {pick}")
        for name, p in PLANS.items():
            for label, ef in EDGES:
                b = max(settings(p, pop, tpd, ef), key=key)
                print(f"  {name:16s} {label:22s} eval {b['eval_risk']:.2%} funded {b['funded_risk']:.2%} buf {b['buffer']:.1%}"
                      f"  pass {b['p_pass']:4.0%} ({b['days'] or 0:3.0f} d)  paid {b['p_paid']:4.0%}  profit {b['p_profit']:4.0%}"
                      f"  mean {b['mean']:+7,.0f}  median {b['median']:+7,.0f}")


if __name__ == "__main__":
    main()
