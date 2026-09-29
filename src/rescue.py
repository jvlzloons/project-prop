"""Decisions for an account that is already in trouble.

Two questions the campaign plan did not cover, because it assumed the
evaluation budget was pre-funded:

1. An evaluation is deep in drawdown. What risk-per-trade gives it the best
   chance of reaching the target before the floor?
2. It dies. Given everything the failures so far imply about the edge, and
   the calendar now left, is one more paid attempt worth buying?

On (1) the answer follows from a standard result: when the game is
favourable, small bets raise the probability of reaching a target before a
floor (they only cost time); when it is fair, bet size barely matters;
bold play only wins when the game is unfavourable -- and then you should
not be buying evaluations at all.
"""

import random
import statistics


def _shift(r_pop, edge_fraction):
    """Offset that moves the mean R to `edge_fraction` x the measured edge."""
    m = sum(r_pop) / len(r_pop)
    return m * (1.0 - edge_fraction)


def rescue_odds(r_pop, tpd, risk, start_pnl, *, target=0.08, floor=-0.10,
                daily_dd=0.05, edge_fraction=0.5, horizon=250, by_day=68,
                ladder=None, sims=3000, seed=61):
    """P(an evaluation already at `start_pnl` reaches `target` before `floor`).

    Levels are fractions of the initial balance, drawdown static. Each run
    draws a bootstrap world (estimation uncertainty) shifted to the scenario's
    mean, so the spread of trade outcomes is preserved.

    ladder  optional [(equity_level, risk), ...] sorted by level: trade the
            risk of the highest level at or below current equity. Lets size
            shrink while the account is deep and recover as it heals.
    """
    rng = random.Random(seed)
    n = len(r_pop)
    off = _shift(r_pop, edge_fraction)
    passed, passed_by, days = 0, 0, []
    for _ in range(sims):
        pop = [r_pop[rng.randrange(n)] - off for _ in range(n)]
        eq, done = start_pnl, None
        for day in range(1, horizon + 1):
            day_start = eq
            for _ in range(tpd[rng.randrange(len(tpd))]):
                r = risk
                if ladder:
                    for lvl, lr in ladder:
                        if eq >= lvl:
                            r = lr
                eq += pop[rng.randrange(n)] * r
                if eq <= floor:
                    done = "bust"
                    break
                if eq <= day_start - daily_dd:
                    break
            if done:
                break
            if eq >= target:
                done = "pass"
                passed += 1
                days.append(day)
                if day <= by_day:
                    passed_by += 1
                break
    return {
        "risk": risk, "start_pnl": start_pnl,
        "p_pass": passed / sims,
        "p_pass_by": passed_by / sims,
        "median_days": statistics.median(days) if days else None,
        "losses_to_floor": (start_pnl - floor) / risk,
    }


def p_fail_eval(r_pop, tpd, risk, edge_fraction, *, steps=(0.08, 0.05),
                daily_dd=0.05, floor=-0.10, horizon=120, sims=6000, seed=67):
    """P(an evaluation dies before passing every step), one edge scenario.

    This is the likelihood used in the Bayes update: how probable an observed
    failure is in each world.
    """
    rng = random.Random(seed)
    n = len(r_pop)
    off = _shift(r_pop, edge_fraction)
    fails = 0
    for _ in range(sims):
        pop = [r_pop[rng.randrange(n)] - off for _ in range(n)]
        days_used, ok = 0, True
        for tgt in steps:
            eq, res = 0.0, None
            while days_used < horizon and res is None:
                days_used += 1
                ds = eq
                for _ in range(tpd[rng.randrange(len(tpd))]):
                    eq += pop[rng.randrange(n)] * risk
                    if eq <= floor:
                        res = "bust"
                        break
                    if eq <= ds - daily_dd:
                        break
                if res is None and eq >= tgt:
                    res = "pass"
            if res != "pass":
                ok = False
                break
        if not ok:
            fails += 1
    return fails / sims


def posterior(prior, p_fail, k):
    w = {s: prior[s] * p_fail[s] ** k for s in prior}
    z = sum(w.values())
    return {s: v / z for s, v in w.items()}


def one_more_attempt_cash(r_pop, tpd, risk, belief, scenarios, *, account_size,
                          days_left, steps=(0.08, 0.05), daily_dd=0.05,
                          floor=-0.10, payout_threshold=0.03, split=0.80,
                          retain=0.02, sims=8000, seed=71):
    """Cash withdrawn by 31 Dec from ONE more attempt, fee not deducted.

    The world is drawn from `belief` (the posterior after the failures so far),
    and there is no abandon rule: with no budget for a replacement, a slow
    evaluation is simply ground out. Returns the raw sorted distribution so
    any fee can be applied afterwards.
    """
    rng = random.Random(seed)
    n = len(r_pop)
    names = list(belief)
    cum, acc = [], 0.0
    for s in names:
        acc += belief[s]
        cum.append(acc)
    out = []
    for _ in range(sims):
        u = rng.random() * cum[-1]
        s = next(names[i] for i, c in enumerate(cum) if u <= c)
        off = _shift(r_pop, scenarios[s])
        pop = [r_pop[rng.randrange(n)] - off for _ in range(n)]

        dl, cash, ok = days_left, 0.0, True
        for tgt in steps:
            eq, res = 0.0, None
            while dl > 0 and res is None:
                dl -= 1
                ds = eq
                for _ in range(tpd[rng.randrange(len(tpd))]):
                    eq += pop[rng.randrange(n)] * risk
                    if eq <= floor:
                        res = "bust"
                        break
                    if eq <= ds - daily_dd:
                        break
                if res is None and eq >= tgt:
                    res = "pass"
            if res != "pass":
                ok = False
                break
        if ok:
            eq, banked, alive = 0.0, 0.0, True
            while dl > 0 and alive:
                cyc = min(10, dl)
                for _d in range(cyc):
                    ds = eq
                    for _ in range(tpd[rng.randrange(len(tpd))]):
                        d = pop[rng.randrange(n)] * risk
                        eq += d
                        banked += d
                        if eq <= floor:
                            alive = False
                            break
                        if eq <= ds - daily_dd:
                            break
                    if not alive:
                        break
                dl -= cyc
                if alive and banked >= payout_threshold:
                    take = banked - min(retain, banked)
                    cash += take * account_size * split
                    eq -= take
                    banked = 0.0
        out.append(cash)
    out.sort()
    return out


def price_it(cash, fee):
    """Summary of one attempt's net result at a given evaluation fee."""
    net = [c - fee for c in cash]
    q = lambda p: net[min(int(p * len(net)), len(net) - 1)]
    return {
        "fee": fee, "mean": statistics.mean(net), "median": q(.5),
        "p_profit": sum(1 for x in net if x > 0) / len(net),
        "p_lose_fee": sum(1 for c in cash if c == 0) / len(cash),
    }


# --------------------------------------------------------------------- driver

SCENARIOS = {"optimistic": 1.0, "planning": 0.5, "pessimistic": 0.25,
             "zero": 0.0, "negative": -0.5}
# 15% on a negative edge: the measured edge may be a regime artefact of
# Apr-Jul 2025, and live execution can underperform the export.
PRIOR = {"optimistic": .17, "planning": .30, "pessimistic": .25,
         "zero": .13, "negative": .15}
LADDER = [(-1.0, 0.005), (-0.03, 0.010), (0.0, 0.015)]


if __name__ == "__main__":
    import os
    import sys
    from collections import defaultdict
    sys.path.insert(0, os.path.dirname(__file__))
    from analyze import local_risk_unit, main as analyze_main

    _, _, signals = analyze_main()
    filt = [t for t in signals if t["symbol"] not in {"AUDUSD", "USDCAD", "NZDUSD"}
            and t["opened"].hour != 8]
    local_risk_unit(filt)
    pop = [t["R_local"] for t in filt if t["R_local"] is not None]
    per_day = defaultdict(int)
    for t in filt:
        per_day[t["closed"].date()] += 1
    tpd = sorted(per_day.values())

    print("RESCUING A PHASE-1 EVALUATION (planning edge)")
    print("  %-7s %-26s %-26s %-26s" % ("now at", "flat 1.5%", "flat 0.5%", "ladder"))
    for p0 in (-0.04, -0.06, -0.08):
        cells = []
        for risk, lad in ((0.015, None), (0.005, None), (0.015, LADDER)):
            x = rescue_odds(pop, tpd, risk, p0, ladder=lad)
            cells.append("%4.0f%% pass, %4.0f%% by 31 Dec" % (100 * x["p_pass"], 100 * x["p_pass_by"]))
        print("  %+.0f%%    %s" % (100 * p0, "   ".join(cells)))

    pf = {s: p_fail_eval(pop, tpd, 0.015, e) for s, e in SCENARIOS.items()}
    print("\nONE MORE $25K 2-STEP ATTEMPT @ $176, 63 trading days left")
    print("  %-10s %12s %9s %9s %10s" % ("failures", "P(lose fee)", "median", "mean", "P(profit)"))
    for k in (0, 1, 2, 3):
        cash = one_more_attempt_cash(pop, tpd, 0.015, posterior(PRIOR, pf, k),
                                     SCENARIOS, account_size=25000, days_left=63)
        x = price_it(cash, 176)
        print("  %-10d %11.0f%% %9.0f %9.0f %9.0f%%"
              % (k, 100 * x["p_lose_fee"], x["median"], x["mean"], 100 * x["p_profit"]))
