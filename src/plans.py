"""Compare FundingPips $25K plans under the trader's own rules.

Differences from the earlier campaign models, all of which matter here:

* The daily loss limit is a BREACH, as it is at the firm -- not a pause.
  At 5% with a two-loss daily stop it never binds, which is why the older
  modules got away with it; at 3% it decides the comparison.
* Only ~60% of weekdays had a qualifying trade in the filtered history, so
  a day can pass with no trade. Earlier models traded every weekday and were
  too fast.
* Minimum trading days are honoured: reaching a target early costs calendar
  days (placeholder trades), not risk.
* A weaker edge lowers the WIN RATE; it does not enlarge losses. Earlier
  modules subtracted a constant from every R, which pushed losses past the
  stop (the largest real loss was 1.32R) and manufactured daily-limit
  breaches that cannot happen. Here win and loss sizes keep their empirical
  distributions and only the mix changes.
"""

import random
import statistics

# price, (phase 1, phase 2 targets), daily loss, static max loss, min days
PLANS = {
    "Standard (5% daily)": dict(price=216, targets=(0.08, 0.05), daily=0.05, max_loss=0.10, min_days=3),
    "Standard (3% daily)": dict(price=177, targets=(0.08, 0.05), daily=0.03, max_loss=0.10, min_days=3),
    "Flex":                dict(price=188, targets=(0.10, 0.08), daily=0.04, max_loss=0.12, min_days=1),
    "Pro":                 dict(price=149, targets=(0.06, 0.06), daily=0.03, max_loss=0.06, min_days=0),
}
P_TRADE_DAY = 0.60


def make_sampler(rng, r_pop, edge_fraction, boot=None):
    """Draw R-multiples for one simulated world.

    Bootstraps the trades (estimation uncertainty), then sets the win rate so
    the mean equals the bootstrap mean shifted by (1 - edge_fraction) x the
    measured edge. Win sizes and loss sizes are untouched.
    """
    n = len(r_pop)
    m = sum(r_pop) / n
    if boot is None:
        boot = [r_pop[rng.randrange(n)] for _ in range(n)]
    wins = [r for r in boot if r > 0] or [max(r_pop)]
    losses = [r for r in boot if r <= 0] or [min(r_pop)]
    w, l = sum(wins) / len(wins), sum(losses) / len(losses)
    target = sum(boot) / n - m * (1.0 - edge_fraction)
    p = min(0.95, max(0.02, (target - l) / (w - l)))

    def draw():
        if rng.random() < p:
            return wins[rng.randrange(len(wins))]
        return losses[rng.randrange(len(losses))]
    draw.boot = boot          # lets a later phase keep this world, e.g. with a trimmed edge
    return draw


def _day(rng, draw, tpd, eq, risk, plan, losses_per_day):
    """Trade one day. Returns (equity, breached, traded)."""
    if rng.random() > P_TRADE_DAY:
        return eq, False, False
    start, losses = eq, 0
    for _ in range(tpd[rng.randrange(len(tpd))]):
        r = draw()
        eq += r * risk
        if eq <= -plan["max_loss"] or eq <= start - plan["daily"]:
            return eq, True, True
        if r < 0:
            losses += 1
            if losses >= losses_per_day:
                break
    return eq, False, True


def simulate_plan(plan, r_pop, tpd, *, risk, losses_per_day=2, edge_fraction=0.5,
                  belief=None, scenarios=None, horizon=125, checkpoint=55,
                  split=0.80, payout_threshold=0.03, retain=0.02, cycle=10,
                  account_size=25_000, start_pnl=0.0, skip_phases=0,
                  sims=5000, seed=97):
    """One purchase of `plan`, traded under the given rules for `horizon` days.

    Reports outcomes at `checkpoint` days (e.g. 31 Dec) and at the horizon.
    `belief` (with `scenarios`) draws the edge per run instead of fixing it.
    `start_pnl`/`skip_phases` let the live account be simulated mid-phase.
    """
    rng = random.Random(seed)
    names = list(belief) if belief else None
    funded_at, net_h, net_c = [], [], []
    for _ in range(sims):
        ef = edge_fraction
        if belief:
            u, acc = rng.random(), 0.0
            for s in names:
                acc += belief[s]
                if u <= acc:
                    ef = scenarios[s]
                    break
        draw = make_sampler(rng, r_pop, ef)

        day, ok = 0, True
        for ph, tgt in enumerate(plan["targets"]):
            if ph < skip_phases:
                continue
            eq = start_pnl if ph == skip_phases else 0.0
            traded, res = 0, None
            while day < horizon and res is None:
                day += 1
                eq, bust, t = _day(rng, draw, tpd, eq, risk, plan, losses_per_day)
                traded += t
                if bust:
                    res = "bust"
                elif eq >= tgt:
                    day += max(0, plan["min_days"] - traded)
                    res = "pass"
            if res != "pass":
                ok = False
                break

        cash_h = cash_c = 0.0
        if ok and day <= horizon:
            funded_at.append(day)
            eq, banked, alive, since = 0.0, 0.0, True, 0
            while day < horizon and alive:
                day += 1
                since += 1
                before = eq
                eq, bust, _ = _day(rng, draw, tpd, eq, risk, plan, losses_per_day)
                banked += eq - before
                if bust:
                    alive = False
                elif since >= cycle:
                    since = 0
                    if banked >= payout_threshold:
                        take = banked - min(retain, banked)
                        paid = take * account_size * split
                        cash_h += paid
                        if day <= checkpoint:
                            cash_c += paid
                        eq -= take
                        banked = 0.0
        net_h.append(cash_h - plan["price"])
        net_c.append(cash_c - plan["price"])

    def summary(xs):
        xs = sorted(xs)
        return {"mean": statistics.mean(xs), "median": xs[len(xs) // 2],
                "p_profit": sum(1 for x in xs if x > 0) / len(xs)}
    return {
        "p_funded": len(funded_at) / sims,
        "p_funded_by_checkpoint": sum(1 for d in funded_at if d <= checkpoint) / sims,
        "median_days_to_funded": statistics.median(funded_at) if funded_at else None,
        "at_checkpoint": summary(net_c), "at_horizon": summary(net_h),
    }
