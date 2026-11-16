"""Breach risk on a funded account, from the trade history.

Trades are drawn from the history that fits the current rules (EUR/USD and
GBP/USD, no entries 08:00-08:59 UTC). Each simulated run is one bootstrap
world whose edge is set to a fraction of the measured one (make_sampler), so
the odds include not knowing the edge exactly.

Rules modelled: a static max loss (10% of the starting balance), a daily loss
limit, the rulebook's "two losses end the day", and skipping any trade whose
worst-case loss (1.35R) could breach the daily limit. Every 10 trading days,
profit above a kept buffer is withdrawn if it is at least 1% of the account;
withdrawn money is kept even if the account later breaches.
"""

import os
import random
import statistics
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(__file__))
from allplans import WORST_LOSS_R  # noqa: E402
from plans import P_TRADE_DAY, make_sampler  # noqa: E402

MONTHS = (1, 3, 6, 12)
DAYS_PER_MONTH = 21
EDGE_CASES = (("Full measured edge", 1.0), ("Half (planning case)", 0.5), ("Quarter", 0.25),
              ("None (0R after costs)", 0.0), ("Negative (half, reversed)", -0.5))


def rule_population():
    """R-multiples and trades per trading day for the rule-fitting history."""
    from analyze import local_risk_unit, main as analyze_main
    _, _, signals = analyze_main()
    filt = [t for t in signals if t["symbol"] not in {"AUDUSD", "USDCAD", "NZDUSD"}
            and t["opened"].hour != 8]
    local_risk_unit(filt)
    pop = [t["R_local"] for t in filt if t["R_local"] is not None]
    per_day = defaultdict(int)
    for t in filt:
        per_day[t["closed"].date()] += 1
    return pop, sorted(per_day.values())


def simulate_funded(pop, tpd, *, risk, edge_fraction, daily=0.03, max_loss=0.10, buffer=0.0,
                    min_payout=0.01, cycle=10, split=0.80, size=10_000, losses_per_day=2,
                    horizon=250, sims=4000, seed=101):
    """One funded account from day one. `buffer` is profit left in the account at each payout."""
    rng = random.Random(seed)
    breach_days, paid, cash, unpaid_breach = [], 0, [], 0
    for _ in range(sims):
        draw = make_sampler(rng, pop, edge_fraction)
        eq, got, dead = 0.0, 0.0, None
        for day in range(1, horizon + 1):
            if rng.random() <= P_TRADE_DAY:
                start, losses = eq, 0
                for _ in range(tpd[rng.randrange(len(tpd))]):
                    if eq - (start - daily) < WORST_LOSS_R * risk:
                        break
                    r = draw()
                    eq += r * risk
                    if eq <= -max_loss or eq <= start - daily:
                        dead = day
                        break
                    if r < 0:
                        losses += 1
                        if losses >= losses_per_day:
                            break
            if dead:
                break
            if day % cycle == 0 and eq - buffer >= min_payout:
                got += (eq - buffer) * size * split
                eq = buffer
        if dead:
            breach_days.append(dead)
            unpaid_breach += got == 0
        paid += got > 0
        cash.append(got)
    return {"risk": risk, "edge_fraction": edge_fraction, "buffer": buffer,
            "p_breach_by": {m: sum(1 for d in breach_days if d <= m * DAYS_PER_MONTH) / sims
                            for m in MONTHS},
            "p_paid": paid / sims, "p_breach_unpaid": unpaid_breach / sims,
            "mean_paid": statistics.mean(cash),
            "median_paid": sorted(cash)[sims // 2],
            "median_breach_day": statistics.median(breach_days) if breach_days else None}


def _row(label, x):
    by = "  ".join(f"{m:2d} mo {x['p_breach_by'][m]:4.0%}" for m in MONTHS)
    return (f"  {label:26s} breach by {by}   paid {x['p_paid']:4.0%}  breach unpaid {x['p_breach_unpaid']:4.0%}"
            f"   payouts mean ${x['mean_paid']:>6,.0f} median ${x['median_paid']:>6,.0f}")


def main():
    pop, tpd = rule_population()
    print(f"Rule-fitting history: {len(pop)} trades, mean {statistics.mean(pop):+.2f}R, "
          f"{P_TRADE_DAY * statistics.mean(tpd):.2f} trades a weekday. $10K funded, 80% split.")
    for buffer, how in ((0.0, "withdraw all profit every 2 weeks"),
                        (0.03, "keep a 3% buffer, withdraw the rest"),
                        (0.05, "keep a 5% buffer, withdraw the rest")):
        print(f"\n1% risk, {how}")
        for label, ef in EDGE_CASES:
            print(_row(label, simulate_funded(pop, tpd, risk=0.01, edge_fraction=ef, buffer=buffer)))

    print("\nRisk per trade, half the measured edge")
    for buffer in (0.0, 0.03):
        for risk in (0.005, 0.01, 0.015):
            print(_row(f"{risk:.1%}, buffer {buffer:.0%}",
                       simulate_funded(pop, tpd, risk=risk, edge_fraction=0.5, buffer=buffer)))

    print("\nDaily limit check, 1% risk, half edge, no buffer")
    for daily in (0.03, 0.05):
        print(_row(f"{daily:.0%} daily", simulate_funded(pop, tpd, risk=0.01, edge_fraction=0.5, daily=daily)))


if __name__ == "__main__":
    main()
