"""Breakout (crypto) 1-Step plans, traded with the rule-fitting history.

Plan numbers are from the firm's pricing page (4 Dec 2026, $25K): a static
max drawdown, a 3% daily loss, one phase, no time limit, payouts on demand at
an 80% split. Trades are drawn the same way as in funded.py; `extra_cost` is
an additional per-trade cost in R for crypto's higher fees (7 bps round trip
is 0.07R on a 1% stop, 0.14R on a 0.5% stop).

The history is EUR/USD and GBP/USD. Nothing here shows the edge carries over
to crypto; the edge fractions are scenarios, not estimates.
"""

import os
import random
import statistics
import sys

sys.path.insert(0, os.path.dirname(__file__))
from allplans import WORST_LOSS_R  # noqa: E402
from funded import rule_population  # noqa: E402
from plans import P_TRADE_DAY, make_sampler  # noqa: E402

PLANS = {
    "Breakout Classic":  dict(price=215, target=0.10, dd=0.06, daily=0.03),
    "Breakout Pro":      dict(price=150, target=0.12, dd=0.05, daily=0.03),
    "Breakout Turbo":    dict(price=95,  target=0.09, dd=0.03, daily=0.03),
    "FundingPips 1-Step Flex": dict(price=255, target=0.12, dd=0.12, daily=0.03),
}
EDGES = (("Full measured edge", 1.0), ("Half (planning case)", 0.5), ("Quarter", 0.25), ("None", 0.0))
RISKS = (0.0025, 0.005, 0.0075, 0.01, 0.015)
GRID = (0.005, 0.0075, 0.01, 0.015)


def simulate(plan, pop, tpd, *, eval_risk, funded_risk, edge_fraction, extra_cost=0.05,
             buffer=0.0, min_payout=0.01, cycle=5, split=0.80, size=25_000,
             losses_per_day=2, horizon=250, sims=3000, seed=101):
    """One purchase: evaluation, then the funded account, over `horizon` weekdays."""
    rng = random.Random(seed)
    nets, pass_days, passed, paid, breached = [], [], 0, 0, 0
    for _ in range(sims):
        draw = make_sampler(rng, pop, edge_fraction)
        eq, day, risk = 0.0, 0, eval_risk

        def trade_day():
            """Returns True on a breach."""
            nonlocal eq
            if rng.random() > P_TRADE_DAY:
                return False
            start, losses = eq, 0
            for _ in range(tpd[rng.randrange(len(tpd))]):
                if eq - (start - plan["daily"]) < (WORST_LOSS_R + extra_cost) * risk:
                    break                      # a worst-case loss could breach today
                r = draw() - extra_cost
                eq += r * risk
                if eq <= -plan["dd"] or eq <= start - plan["daily"]:
                    return True
                if r < 0:
                    losses += 1
                    if losses >= losses_per_day:
                        break
            return False

        ok = None
        for target in plan.get("targets") or (plan["target"],):    # each phase starts flat
            eq, ok = 0.0, None
            while day < horizon and ok is None:
                day += 1
                if trade_day():
                    ok = False
                elif eq >= target:
                    ok = True
            if not ok:
                break
        cash = 0.0
        if ok:
            passed += 1
            pass_days.append(day)
            eq, risk, start_day = 0.0, funded_risk, day
            while day < horizon:
                day += 1
                if trade_day():
                    breached += 1
                    break
                if (day - start_day) % cycle == 0 and eq - buffer >= min_payout:
                    cash += (eq - buffer) * size * split
                    eq = buffer
        paid += cash > 0
        nets.append(cash - plan["price"])
    nets.sort()
    return {"eval_risk": eval_risk, "funded_risk": funded_risk, "buffer": buffer,
            "p_pass": passed / sims, "p_paid": paid / sims,
            "p_profit": sum(1 for x in nets if x > 0) / sims,
            "p_funded_breach": breached / passed if passed else 0.0,
            "mean": statistics.mean(nets), "median": nets[sims // 2],
            "days": statistics.median(pass_days) if pass_days else None}


def best(plan, pop, tpd, edge_fraction, **kw):
    """Best eval risk, funded risk and buffer by mean net; ties broken by chance of profit."""
    rows = []
    for er in GRID:
        for fr in GRID:
            if fr > er:
                continue
            for buf in (0.0, round(plan["dd"] / 2, 4)):
                rows.append(simulate(plan, pop, tpd, eval_risk=er, funded_risk=fr,
                                     edge_fraction=edge_fraction, buffer=buf, sims=2000, **kw))
    return max(rows, key=lambda x: (x["mean"], x["p_profit"])), rows


def _line(x):
    return (f"eval {x['eval_risk']:.2%} funded {x['funded_risk']:.2%} buffer {x['buffer']:.1%}  "
            f"pass {x['p_pass']:4.0%} ({x['days'] or 0:.0f} d)  paid {x['p_paid']:4.0%}  "
            f"profit {x['p_profit']:4.0%}  funded breach {x['p_funded_breach']:4.0%}  "
            f"mean {x['mean']:+7,.0f}  median {x['median']:+7,.0f}")


def main():
    pop, tpd = rule_population()
    print("Zero edge, no costs: P(pass) = dd/(dd+target), funded worth = 80% x dd x $25K")
    for name, p in PLANS.items():
        pp, worth = p["dd"] / (p["dd"] + p["target"]), 0.80 * p["dd"] * 25_000
        print(f"  {name:24s} ${p['price']:>3}  pass {pp:4.0%}  worth ${worth:>5,.0f}  "
              f"EV per $1 {(pp * worth - p['price']) / p['price']:5.2f}")

    print("\nBest setting per plan and edge (12 months, $25K, +0.05R crypto cost on Breakout)")
    for name, p in PLANS.items():
        cost = 0.0 if name.startswith("FundingPips") else 0.05
        for label, ef in EDGES:
            b, _ = best(p, pop, tpd, ef, extra_cost=cost)
            print(f"  {name:24s} {label:22s} {_line(b)}")

    print("\nBreakout Classic, half edge: evaluation risk (funded 0.5%, 3% buffer)")
    for er in RISKS:
        print("  " + _line(simulate(PLANS["Breakout Classic"], pop, tpd, eval_risk=er, funded_risk=min(er, 0.005),
                                    edge_fraction=0.5, buffer=0.03)))
    print("\nBreakout Classic, half edge: funded risk and buffer (evaluation 0.75%)")
    for fr in (0.0025, 0.005, 0.0075):
        for buf in (0.0, 0.03):
            print("  " + _line(simulate(PLANS["Breakout Classic"], pop, tpd, eval_risk=0.0075, funded_risk=fr,
                                        edge_fraction=0.5, buffer=buf)))
    print("\nBreakout Classic, half edge, eval 0.75% / funded 0.5% / 3% buffer: cost per trade")
    for c in (0.0, 0.05, 0.10, 0.20):
        print(f"  +{c:.2f}R  " + _line(simulate(PLANS["Breakout Classic"], pop, tpd, eval_risk=0.0075,
                                                 funded_risk=0.005, edge_fraction=0.5, buffer=0.03, extra_cost=c)))


if __name__ == "__main__":
    main()
