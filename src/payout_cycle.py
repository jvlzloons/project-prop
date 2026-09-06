"""Optimal stopping inside a prop-firm payout cycle.

Question this answers: once the payout threshold is reached with days still
left in the cycle, is it better to stand flat, keep trading, or keep trading
smaller?

The trade-off is not symmetric. Continuing captures more positive-EV trades,
but risks (a) dropping back under the threshold, which *defers* the payout to
the next cycle rather than destroying the profit, and (b) breaching max
drawdown, which destroys the account and every future payout with it. (b) is
what dominates, so the simulation is run over many consecutive cycles rather
than one.
"""

import random
import statistics

TRADING_DAYS_PER_CYCLE = 10          # ~14 calendar days
CYCLES_PER_YEAR = 26                 # 365 / 14


def run_policy(r_pop, trades_per_day, risk_pct, *, threshold=0.03,
               stop_at=None, post_risk_mult=0.0, max_dd=0.06, daily_dd=0.03,
               trailing=False, split=0.80, min_payout_pct=None,
               retain=0.0, cycles=CYCLES_PER_YEAR, sims=8000, seed=17,
               days_per_cycle=TRADING_DAYS_PER_CYCLE):
    """Simulate `cycles` consecutive payout cycles under one stopping policy.

    stop_at         profit level (fraction of balance) at which the policy
                    changes gear for the rest of the cycle; None = never
    post_risk_mult  risk multiplier after stop_at is reached
                    (0.0 = stand flat, 0.5 = half size, 1.0 = no change)
    min_payout_pct  profit fraction below which a payout is not worth taking
                    (the firm's cash minimum expressed as % of balance)
    retain          fraction of balance left in the account as drawdown buffer
                    instead of being withdrawn (0.0 = withdraw everything)
    Returns aggregate payout, account survival, and payout-count stats.
    """
    rng = random.Random(seed)
    tot_payout, tot_payouts_n, deaths, final_eq = [], [], 0, []

    for _ in range(sims):
        equity = 1.0                 # balance, normalised to starting balance
        floor_ = 1.0 - max_dd        # hard loss level
        peak = 1.0
        banked = 0.0                 # profit accrued since last payout
        paid, n_paid = 0.0, 0
        alive = True

        for _cycle in range(cycles):
            if not alive:
                break
            for _day in range(days_per_cycle):
                day_start = equity
                n = trades_per_day[rng.randrange(len(trades_per_day))]
                for _ in range(n):
                    mult = 1.0
                    if stop_at is not None and banked >= stop_at:
                        mult = post_risk_mult
                    if mult == 0.0:
                        break                     # flat for the rest of the day
                    r = r_pop[rng.randrange(len(r_pop))]
                    delta = r * risk_pct * mult
                    equity += delta
                    banked += delta
                    if trailing:
                        peak = max(peak, equity)
                        floor_ = peak - max_dd
                    if equity <= floor_:
                        alive = False
                        break
                    if equity <= day_start - daily_dd:
                        break                     # daily limit: day over
                if not alive:
                    break
            if not alive:
                break
            # end of cycle: take the payout if it clears both thresholds
            gate = threshold
            if min_payout_pct is not None:
                gate = max(gate, min_payout_pct)
            if banked >= gate:
                keep = min(retain, banked)        # leave a slice as buffer
                take = banked - keep
                if take > 0:
                    paid += take * split
                    n_paid += 1
                    equity -= take                # withdrawal leaves the account
                banked = 0.0
                peak = max(peak, equity)
                if trailing:
                    floor_ = peak - max_dd

        if not alive:
            deaths += 1
        tot_payout.append(paid)
        tot_payouts_n.append(n_paid)
        final_eq.append(equity)

    tot_payout.sort()
    return {
        "risk_pct": risk_pct, "stop_at": stop_at, "post_risk_mult": post_risk_mult,
        "mean_payout": statistics.mean(tot_payout),
        "median_payout": tot_payout[len(tot_payout) // 2],
        "p10_payout": tot_payout[int(0.10 * len(tot_payout))],
        "p90_payout": tot_payout[int(0.90 * len(tot_payout))],
        "p_account_death": deaths / sims,
        "p_zero_payout": len([x for x in tot_payout if x <= 0]) / sims,
        "mean_payouts": statistics.mean(tot_payouts_n),
        "mean_final_equity": statistics.mean(final_eq),
    }
