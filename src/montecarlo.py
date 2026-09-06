"""Monte Carlo of prop-firm outcomes from a bootstrapped R-multiple distribution."""

import random
import statistics


def simulate(r_pop, trades_per_day, risk_pct, rules, sims=20000, max_days=250, seed=11):
    """Resample R-multiples into trading days and apply prop-firm rules.

    r_pop          empirical R-multiples (edge, sampled with replacement)
    trades_per_day empirical per-day trade counts (preserves daily clustering)
    risk_pct       fraction of the *initial* balance risked per trade
    rules          dict: daily_dd, max_dd, target (all fractions of initial balance)
                   and drawdown_type: 'static' or 'trailing'
    Returns pass / breach probabilities and the distribution of outcomes.
    """
    rng = random.Random(seed)
    daily_dd = rules["daily_dd"]
    max_dd = rules["max_dd"]
    target = rules["target"]
    trailing = rules.get("drawdown_type") == "trailing"

    passed = fail_daily = fail_max = timeout = 0
    days_to_pass = []
    finals = []

    for _ in range(sims):
        equity = 1.0          # normalised to initial balance
        peak = 1.0
        floor_ = 1.0 - max_dd
        outcome = None
        for day in range(1, max_days + 1):
            day_start = equity
            n = trades_per_day[rng.randrange(len(trades_per_day))]
            for _ in range(n):
                equity += r_pop[rng.randrange(len(r_pop))] * risk_pct
                if trailing:
                    peak = max(peak, equity)
                    floor_ = peak - max_dd
                if equity <= floor_:
                    outcome = "max"
                    break
                if equity <= day_start - daily_dd:
                    outcome = "daily"
                    break
            if outcome:
                break
            if equity >= 1.0 + target:
                outcome = "pass"
                days_to_pass.append(day)
                break
        finals.append(equity - 1.0)
        if outcome == "pass":
            passed += 1
        elif outcome == "daily":
            fail_daily += 1
        elif outcome == "max":
            fail_max += 1
        else:
            timeout += 1

    finals.sort()
    return {
        "risk_pct": risk_pct,
        "p_pass": passed / sims,
        "p_fail_daily": fail_daily / sims,
        "p_fail_max": fail_max / sims,
        "p_timeout": timeout / sims,
        "median_days_to_pass": statistics.median(days_to_pass) if days_to_pass else None,
        "median_final": finals[len(finals) // 2],
        "p05_final": finals[int(0.05 * len(finals))],
    }


def sweep(r_pop, trades_per_day, rules, risks, **kw):
    return [simulate(r_pop, trades_per_day, r, rules, **kw) for r in risks]


def simulate_guarded(r_pop, trades_per_day, risk_pct, rules, daily_stop_R=None,
                     max_trades_day=None, sims=20000, max_days=250, seed=11):
    """As `simulate`, plus two self-imposed guardrails.

    daily_stop_R    stop trading for the day once cumulative P&L <= -daily_stop_R
    max_trades_day  hard cap on trades taken per day
    """
    rng = random.Random(seed)
    daily_dd, max_dd, target = rules["daily_dd"], rules["max_dd"], rules["target"]
    trailing = rules.get("drawdown_type") == "trailing"
    passed = fail_daily = fail_max = timeout = 0
    days_to_pass, finals = [], []

    for _ in range(sims):
        equity, peak = 1.0, 1.0
        floor_ = 1.0 - max_dd
        outcome = None
        for day in range(1, max_days + 1):
            day_start = equity
            n = trades_per_day[rng.randrange(len(trades_per_day))]
            if max_trades_day:
                n = min(n, max_trades_day)
            for _ in range(n):
                equity += r_pop[rng.randrange(len(r_pop))] * risk_pct
                if trailing:
                    peak = max(peak, equity)
                    floor_ = peak - max_dd
                if equity <= floor_:
                    outcome = "max"
                    break
                if equity <= day_start - daily_dd:
                    outcome = "daily"
                    break
                if daily_stop_R and (equity - day_start) <= -daily_stop_R * risk_pct:
                    break  # self-imposed halt: day over, account intact
            if outcome:
                break
            if equity >= 1.0 + target:
                outcome = "pass"
                days_to_pass.append(day)
                break
        finals.append(equity - 1.0)
        if outcome == "pass":
            passed += 1
        elif outcome == "daily":
            fail_daily += 1
        elif outcome == "max":
            fail_max += 1
        else:
            timeout += 1
    finals.sort()
    return {
        "risk_pct": risk_pct, "daily_stop_R": daily_stop_R, "max_trades_day": max_trades_day,
        "p_pass": passed / sims, "p_fail_daily": fail_daily / sims,
        "p_fail_max": fail_max / sims, "p_timeout": timeout / sims,
        "median_days_to_pass": statistics.median(days_to_pass) if days_to_pass else None,
        "median_final": finals[len(finals) // 2], "p05_final": finals[int(0.05 * len(finals))],
    }
