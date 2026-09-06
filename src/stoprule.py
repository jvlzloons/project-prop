"""When to stop buying evaluations.

Two failures are not just $352 gone -- they are data. Under a real edge,
failing twice is unlikely; under no edge it is the expected outcome. So the
stop rule is not "I have spent enough", it is "the evidence has moved far
enough that another attempt is now negative expectancy".

This module does the Bayesian update over edge scenarios and prices the
*marginal* attempt, which falls with each failure for two separate reasons:
belief in the edge drops, and the calendar left to earn in shrinks.
"""

import random
import statistics

from allocation import _run_phase


def _shifted(r_pop, haircut):
    """Same trade distribution, mean moved to `haircut` x the measured edge.

    Shifting rather than scaling keeps volatility intact -- a weaker edge means
    the same trades with a worse average, not smaller trades.
    """
    m = sum(r_pop) / len(r_pop)
    return m * (1.0 - haircut)


def attempt_stats(r_pop, tpd, risk, rules, days_available, haircut,
                  sims=6000, seed=31):
    """P(pass) and expected day-cost of one evaluation attempt, one scenario."""
    rng = random.Random(seed)
    n = len(r_pop)
    shift = _shifted(r_pop, haircut)
    passed, days = 0, []
    for _ in range(sims):
        pop = [r_pop[rng.randrange(n)] - shift for _ in range(n)]
        used_total, ok = 0, True
        for tgt in rules["eval_steps"]:
            cap = min(days_available - used_total, rules["max_eval_days"])
            if cap <= 0:
                ok = False
                break
            out, used, _ = _run_phase(rng, pop, tpd, risk, tgt,
                                      rules["eval_daily_dd"], rules["eval_max_dd"], cap)
            used_total += used
            if out != "pass":
                ok = False
                break
        days.append(used_total)
        if ok:
            passed += 1
    return {"p_pass": passed / sims, "mean_days": statistics.mean(days)}


def funded_cash(r_pop, tpd, risk, rules, days_left, haircut, account_size,
                sims=4000, seed=37):
    """Expected withdrawn cash from a funded account over `days_left` days."""
    rng = random.Random(seed)
    n = len(r_pop)
    shift = _shifted(r_pop, haircut)
    out = []
    for _ in range(sims):
        pop = [r_pop[rng.randrange(n)] - shift for _ in range(n)]
        eq = 0.0          # equity relative to starting balance
        banked = 0.0      # profit since the last withdrawal
        cash = 0.0
        alive, dl = True, int(days_left)
        while dl > 0 and alive:
            cyc = min(10, dl)
            for _d in range(cyc):
                day_start = eq
                for _ in range(tpd[rng.randrange(len(tpd))]):
                    delta = pop[rng.randrange(n)] * risk
                    eq += delta
                    banked += delta
                    if eq <= -rules["funded_max_dd"]:
                        alive = False
                        break
                    if eq <= day_start - rules["funded_daily_dd"]:
                        break
                if not alive:
                    break
            dl -= cyc
            if not alive:
                break
            if banked >= rules["payout_threshold"]:
                take = banked - min(rules["retain"], banked)
                if take > 0:
                    cash += take * account_size * rules["split"]
                    eq -= take
                banked = 0.0
        out.append(cash)
    return statistics.mean(out)


def posterior(prior, p_fail, n_failures):
    """Bayes update over edge scenarios after n consecutive failed attempts."""
    w = {s: pr * (p_fail[s] ** n_failures) for s, pr in prior.items()}
    z = sum(w.values())
    return {s: v / z for s, v in w.items()} if z else dict(prior)


def marginal_attempt(r_pop, tpd, risk, rules, prior, scenarios, account_size,
                     price, total_days, n_prior_failures, days_used_per_fail):
    """Expected value of buying attempt number (n_prior_failures + 1).

    Accounts for both effects of a failure: belief in the edge falls, and the
    calendar left to earn in shrinks. Returns the EV net of the fee.
    """
    days_left = total_days - n_prior_failures * days_used_per_fail
    if days_left <= rules["max_eval_days"] * 0.4:
        return {"days_left": max(days_left, 0), "ev": -price, "p_pass": 0.0,
                "posterior": posterior(prior, {s: scenarios[s]["p_fail"] for s in scenarios},
                                       n_prior_failures), "infeasible": True}
    post = posterior(prior, {s: scenarios[s]["p_fail"] for s in scenarios}, n_prior_failures)
    ev, p_pass = 0.0, 0.0
    for s, w in post.items():
        hc = scenarios[s]["haircut"]
        a = attempt_stats(r_pop, tpd, risk, rules, days_left, hc, sims=3000)
        earn_days = max(days_left - a["mean_days"], 0)
        cash = funded_cash(r_pop, tpd, risk, rules, earn_days, hc, account_size, sims=1500)
        ev += w * a["p_pass"] * cash
        p_pass += w * a["p_pass"]
    return {"days_left": days_left, "ev": ev - price, "gross": ev,
            "p_pass": p_pass, "posterior": post, "infeasible": False}


def campaign_under_uncertainty(r_pop, tpd, risk, rules, prior, scenarios,
                               account_size, price, max_attempts, total_days,
                               sims=8000, seed=53):
    """Full campaign where the *edge itself is unknown*.

    Each simulation draws a scenario from the prior and lives in it. This is
    the honest answer to "what happens to me", as opposed to "what happens if
    the edge is exactly X" -- and it is the only frame in which a spending cap
    can be judged, because the tail that props up expected value is precisely
    the part a fixed budget cannot rely on.
    """
    rng = random.Random(seed)
    n = len(r_pop)
    names = list(prior)
    cum, weights = [], []
    acc = 0.0
    for s in names:
        acc += prior[s]
        cum.append(acc)
    results, ever_funded, drew = [], 0, {s: 0 for s in names}

    for _ in range(sims):
        u = rng.random()
        s = names[min(range(len(cum)), key=lambda i: (cum[i] < u, i))]
        for i, c in enumerate(cum):
            if u <= c:
                s = names[i]
                break
        drew[s] += 1
        shift = _shifted(r_pop, scenarios[s])
        pop = [r_pop[rng.randrange(n)] - shift for _ in range(n)]

        days_left, spent, cash, funded = total_days, 0.0, 0.0, False
        for _a in range(max_attempts):
            if days_left < 14:
                break
            spent += price
            cap = min(days_left, rules["max_eval_days"])
            ok = True
            for tgt in rules["eval_steps"]:
                out, used, _ = _run_phase(rng, pop, tpd, risk, tgt,
                                          rules["eval_daily_dd"], rules["eval_max_dd"], cap)
                days_left -= used
                if out != "pass":
                    ok = False
                    break
            if not ok:
                continue
            funded = True
            eq, banked, alive = 0.0, 0.0, True
            while days_left > 0 and alive:
                cyc = min(10, days_left)
                for _d in range(cyc):
                    ds = eq
                    for _ in range(tpd[rng.randrange(len(tpd))]):
                        delta = pop[rng.randrange(n)] * risk
                        eq += delta
                        banked += delta
                        if eq <= -rules["funded_max_dd"]:
                            alive = False
                            break
                        if eq <= ds - rules["funded_daily_dd"]:
                            break
                    if not alive:
                        break
                days_left -= cyc
                if not alive:
                    break
                if banked >= rules["payout_threshold"]:
                    take = banked - min(rules["retain"], banked)
                    if take > 0:
                        cash += take * account_size * rules["split"]
                        eq -= take
                    banked = 0.0
            break
        if funded:
            ever_funded += 1
        results.append(cash - spent)

    results.sort()
    q = lambda p: results[min(int(p * len(results)), len(results) - 1)]
    return {
        "max_attempts": max_attempts, "max_spend": price * max_attempts,
        "mean": statistics.mean(results), "median": q(.50),
        "p10": q(.10), "p25": q(.25), "p75": q(.75), "p90": q(.90),
        "p_profit": len([x for x in results if x > 0]) / len(results),
        "p_total_loss": len([x for x in results if x <= -price]) / len(results),
        "p_ever_funded": ever_funded / len(results),
    }
