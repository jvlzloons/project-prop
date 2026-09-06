"""End-to-end capital allocation against a deadline.

Models the whole journey a fixed evaluation budget has to fund:
buy an evaluation -> pass it (or fail and re-buy if budget allows) ->
trade the funded account for whatever calendar remains, taking payouts
every cycle.

The output is expected cash in hand by the deadline, which is the only
figure that matters when the horizon is fixed and the budget is small.
"""

import random
import statistics

TRADING_DAYS_PER_CYCLE = 10          # ~14 calendar days


def _run_phase(rng, r_pop, tpd, risk, target, daily_dd, max_dd, budget_days,
               start_equity=0.0):
    """Trade until a target is hit, a limit is breached, or days run out.

    Returns (outcome, days_used, final_profit) with outcome in
    {'pass', 'bust', 'timeout'}. Drawdown is static from the initial balance.
    """
    eq = start_equity
    for day in range(1, budget_days + 1):
        day_start = eq
        n = tpd[rng.randrange(len(tpd))]
        for _ in range(n):
            eq += r_pop[rng.randrange(len(r_pop))] * risk
            if eq <= -max_dd:
                return "bust", day, eq
            if eq <= day_start - daily_dd:
                break
        if eq >= target:
            return "pass", day, eq
    return "timeout", budget_days, eq


def run_campaign(r_pop, tpd, *, account_size, price, budget, risk,
                 eval_steps, eval_daily_dd, eval_max_dd,
                 funded_daily_dd, funded_max_dd, payout_threshold,
                 split, min_payout_cash, total_days, retain=0.02,
                 post_target_mult=1.0, sims=6000, seed=23, edge_uncertainty=True,
                 edge_haircut=1.0, max_eval_days=25,
                 days_per_cycle=TRADING_DAYS_PER_CYCLE):
    """Simulate the full budget -> deadline campaign.

    Accounts are bought sequentially: a fresh evaluation is only purchased
    after the previous attempt fails, which is the only way a fixed budget
    buys genuine diversification (parallel accounts on identical signals are
    perfectly correlated and diversify nothing).

    post_target_mult  risk multiplier once the payout threshold is reached
                      within a cycle (0.0 = stand flat for the rest of it)
    edge_uncertainty  resample the R population once per campaign, so the
                      *estimation error* on the edge is carried into the
                      outcome spread. Without this the sim treats a 76-trade
                      point estimate as if it were the true mean, which is
                      how small samples produce fantasy projections.
    edge_haircut      how much of the measured edge to assume is real. Applied
                      as a *shift* of the mean, not a scale: the trade-size
                      distribution keeps its spread and only the average moves
                      (0.5 = half the measured edge, 0.0 = mean-zero with the
                      same variance). Scaling instead would shrink volatility
                      alongside the edge and make weak-edge worlds look far
                      safer than they are.
    max_eval_days     abandon an evaluation that has not passed within this
                      many trading days and start a fresh one. Against a
                      deadline a slow evaluation is as costly as a failed
                      one, because it eats the days the payouts need.
    """
    rng = random.Random(seed)
    mean_R = sum(r_pop) / len(r_pop)
    shift = mean_R * (1.0 - edge_haircut)   # subtract to move the mean, keep the spread
    n_afford = int(budget // price)
    if n_afford < 1:
        return None

    cash_results, funded_count, died = [], 0, 0
    n_pop = len(r_pop)
    for _ in range(sims):
        # Draw this campaign's world: a bootstrap of the observed trades,
        # optionally shrunk. Every trade in the campaign comes from it, so a
        # campaign that drew a weak world stays weak throughout -- which is
        # exactly the risk of trading on 76 observations.
        if edge_uncertainty:
            pop = [r_pop[rng.randrange(n_pop)] - shift for _ in range(n_pop)]
        else:
            pop = [x - shift for x in r_pop]
        days_left = total_days
        spent = 0.0
        cash = 0.0
        ever_funded = False
        attempts = n_afford

        while attempts > 0 and days_left > 0:
            attempts -= 1
            spent += price
            # --- evaluation phase(s) ---
            passed = True
            for tgt in eval_steps:
                if days_left <= 0:
                    passed = False
                    break
                cap = min(days_left, max_eval_days)
                out, used, _ = _run_phase(rng, pop, tpd, risk, tgt,
                                          eval_daily_dd, eval_max_dd, cap)
                days_left -= used
                if out != "pass":
                    passed = False
                    break
            if not passed:
                continue                      # burn a fee, try again if budget left

            # --- funded phase: trade cycles until the deadline ---
            ever_funded = True
            eq, banked = 0.0, 0.0
            alive = True
            while days_left > 0 and alive:
                cycle_days = min(days_per_cycle, days_left)
                for _d in range(cycle_days):
                    day_start = eq
                    n = tpd[rng.randrange(len(tpd))]
                    for _ in range(n):
                        mult = post_target_mult if banked >= payout_threshold else 1.0
                        if mult == 0.0:
                            break
                        delta = pop[rng.randrange(len(pop))] * risk * mult
                        eq += delta
                        banked += delta
                        if eq <= -funded_max_dd:
                            alive = False
                            break
                        if eq <= day_start - funded_daily_dd:
                            break
                    if not alive:
                        break
                days_left -= cycle_days
                if not alive:
                    break
                # end of cycle: withdraw if it clears both gates
                gross = banked * account_size
                if banked >= payout_threshold and gross * split >= min_payout_cash:
                    keep = min(retain, banked)
                    take = banked - keep
                    if take > 0:
                        cash += take * account_size * split
                        eq -= take
                    banked = 0.0
            if not alive:
                died += 1
            break                              # one funded account is the plan

        if ever_funded:
            funded_count += 1
        cash_results.append(cash - spent)

    cash_results.sort()
    return {
        "account_size": account_size, "price": price, "risk": risk,
        "accounts_affordable": n_afford,
        "p_ever_funded": funded_count / sims,
        "p_funded_then_died": died / sims,
        "mean_net": statistics.mean(cash_results),
        "median_net": cash_results[len(cash_results) // 2],
        "p10_net": cash_results[int(0.10 * len(cash_results))],
        "p90_net": cash_results[int(0.90 * len(cash_results))],
        "p_profit": len([x for x in cash_results if x > 0]) / sims,
        "edge_haircut": edge_haircut,
    }
