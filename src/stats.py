"""Dependency-free statistics: t-tests, bootstrap CIs, drawdown, Kelly, SQN."""

import math
import random


def _betacf(a, b, x, itmax=200, eps=3e-16):
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < 1e-30:
        d = 1e-30
    d = 1.0 / d
    h = d
    for m in range(1, itmax + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < 1e-30:
            d = 1e-30
        c = 1.0 + aa / c
        if abs(c) < 1e-30:
            c = 1e-30
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < 1e-30:
            d = 1e-30
        c = 1.0 + aa / c
        if abs(c) < 1e-30:
            c = 1e-30
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def betainc(a, b, x):
    """Regularised incomplete beta I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbeta = (math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
             + a * math.log(x) + b * math.log1p(-x))
    if x < (a + 1.0) / (a + b + 2.0):
        return math.exp(lbeta) * _betacf(a, b, x) / a
    return 1.0 - math.exp(lbeta) * _betacf(b, a, 1.0 - x) / b


def t_sf(t, df):
    """One-sided survival function P(T > t) for Student's t."""
    x = df / (df + t * t)
    p = 0.5 * betainc(df / 2.0, 0.5, x)
    return p if t > 0 else 1.0 - p


def mean(xs):
    return sum(xs) / len(xs)


def stdev(xs):
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def ttest_mean_gt_zero(xs):
    """One-sided t-test of H0: mean <= 0. Returns (t, df, p)."""
    n = len(xs)
    s = stdev(xs)
    if n < 2 or s == 0:
        return (0.0, max(n - 1, 1), 1.0)
    t = mean(xs) / (s / math.sqrt(n))
    return (t, n - 1, t_sf(t, n - 1))


def bootstrap_ci(xs, statistic=mean, reps=20000, alpha=0.05, seed=7):
    """Percentile bootstrap confidence interval."""
    rng = random.Random(seed)
    n = len(xs)
    vals = []
    for _ in range(reps):
        vals.append(statistic([xs[rng.randrange(n)] for _ in range(n)]))
    vals.sort()
    lo = vals[int(alpha / 2 * reps)]
    hi = vals[min(int((1 - alpha / 2) * reps), reps - 1)]
    return lo, hi


def max_drawdown(pnls, start=0.0):
    """Peak-to-trough drawdown of the closed-trade equity curve.

    Returns (abs_drawdown, peak_at_which_it_started, trough_index).
    """
    equity, peak, dd, trough = start, start, 0.0, 0
    peak_at = start
    for i, p in enumerate(pnls):
        equity += p
        if equity > peak:
            peak = equity
        if peak - equity > dd:
            dd = peak - equity
            peak_at = peak
            trough = i
    return dd, peak_at, trough


def streaks(results):
    """Longest run of wins and of losses."""
    best_w = best_l = cur_w = cur_l = 0
    for r in results:
        if r > 0:
            cur_w += 1
            cur_l = 0
        elif r < 0:
            cur_l += 1
            cur_w = 0
        best_w = max(best_w, cur_w)
        best_l = max(best_l, cur_l)
    return best_w, best_l


def sqn(rs):
    """Van Tharp System Quality Number, capped at the conventional 100 samples."""
    n = min(len(rs), 100)
    s = stdev(rs)
    return (math.sqrt(n) * mean(rs) / s) if s else 0.0


def kelly_fraction(win_rate, payoff):
    """Kelly f* for a binary bet paying `payoff`:1 at probability `win_rate`."""
    if payoff <= 0:
        return 0.0
    return win_rate - (1 - win_rate) / payoff
