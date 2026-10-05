"""Which challenge to take with no proven edge.

No trade history is used. The trader is modelled generically: fixed 1:2
reward:risk, a win rate set so the edge BEFORE costs is a chosen value
(zero by default), and a per-trade cost in R for spread plus commission
(0.10R: ~1 pip of round-trip cost on a 10-pip stop). About 0.9 trades per
weekday. A trade is skipped if a slipped loss (1.1R) could breach the
daily limit.

Two results frame everything (zero edge, no costs, no time limit):
  P(pass a phase)  = room / (room + target)              (gambler's ruin)
  funded payouts   = split x max loss x account size     (optional stopping:
                     withdrawals average what the firm lets you lose)
Costs turn "no edge" into a small negative edge, which is what the
simulation adds, along with daily limits, payout cycles and a horizon.
"""

import random
import statistics

CHALLENGES = {
    "1-Step Flex $50K":    dict(size=50_000, price=353, targets=(0.12,), daily=0.03, dd=0.12, split=0.80),
    "1-Step Flex $25K":    dict(size=25_000, price=255, targets=(0.12,), daily=0.03, dd=0.12, split=0.80),
    "2-Step Flex $25K":    dict(size=25_000, price=188, targets=(0.10, 0.08), daily=0.04, dd=0.12, split=0.80),
    "2-Step Std 3% $25K":  dict(size=25_000, price=177, targets=(0.08, 0.05), daily=0.03, dd=0.10, split=0.80),
    "2-Step Std 5% $25K":  dict(size=25_000, price=216, targets=(0.08, 0.05), daily=0.05, dd=0.10, split=0.80),
    "2-Step Pro $25K":     dict(size=25_000, price=149, targets=(0.06, 0.06), daily=0.03, dd=0.06, split=0.80),
    "Zero $25K":           dict(size=25_000, price=188, targets=(), daily=0.03, dd=0.05, split=0.95,
                                trailing=True, lock_at=0.05, risk_cap=0.01, cushion=0.03,
                                consistency=0.15, profit_days=(7, 21, 0.0025)),
}
TRADES_PER_DAY = [(0, .40), (1, .35), (2, .20), (3, .05)]
SLIPPED_LOSS = 1.1


def _n_trades(rng):
    u, acc = rng.random(), 0.0
    for n, p in TRADES_PER_DAY:
        acc += p
        if u <= acc:
            return n
    return 0


def simulate(ch, *, risk, edge=0.0, cost=0.10, rr=2.0, horizon=250, sims=6000, seed=211,
             funded=True, deadline=None):
    """One purchase of challenge `ch`; payouts every 10 trading days above 1%.

    funded=False stops at the end of the evaluation. With a `deadline` (a
    trading day), also reports passing, being paid and covering the fee by it.
    """
    rng = random.Random(seed)
    risk = min(risk, ch.get("risk_cap", risk))
    wr = (1.0 + edge) / (1.0 + rr)              # pre-cost expectancy = edge (in R)
    trailing = ch.get("trailing", False)
    deadline = horizon if deadline is None else deadline
    nets, passed_n, pass_days = [], 0, []
    pass_by = paid_by = profit_by = 0
    for _ in range(sims):
        day, eq, hwm = 0, 0.0, 0.0

        def floor():
            if not trailing:
                return -ch["dd"]
            return 0.0 if hwm >= ch["lock_at"] else hwm - ch["dd"]

        def trade_day():
            nonlocal eq, hwm
            start = eq
            for _ in range(_n_trades(rng)):
                if eq - (start - ch["daily"]) < SLIPPED_LOSS * risk:
                    break
                r = (rr if rng.random() < wr else -1.0) - cost
                eq += r * risk
                if eq <= floor() or eq <= start - ch["daily"]:
                    return eq - start, True
                hwm = max(hwm, eq)
            return eq - start, False

        ok = True
        for tgt in ch["targets"]:
            eq, hwm = 0.0, 0.0
            res = None
            while day < horizon and res is None:
                day += 1
                _, bust = trade_day()
                if bust:
                    res = "bust"
                elif eq >= tgt:
                    res = "pass"
            if res != "pass":
                ok = False
                break
        cash = cash_by = 0.0
        if ok and day < horizon:
            passed_n += 1
            pass_days.append(day)
            pass_by += day <= deadline
            eq, hwm, banked, since, best, recent = 0.0, 0.0, 0.0, 0, 0.0, []
            while funded and day < horizon:
                day += 1
                since += 1
                pnl, bust = trade_day()
                banked += pnl
                best = max(best, pnl)
                if ch.get("profit_days"):
                    recent.append(pnl >= ch["profit_days"][2])
                if bust:
                    break
                if since < 10:
                    continue
                since = 0
                if trailing:
                    take = eq - ch["cushion"]
                    if take < 0.01 or best > ch["consistency"] * eq:
                        continue
                    pdn, window, _ = ch["profit_days"]
                    if sum(recent[-window:]) < pdn:
                        continue
                else:
                    if banked < 0.01:
                        continue
                    take = banked
                paid = take * ch["size"] * ch["split"]
                cash += paid
                if day <= deadline:
                    cash_by += paid
                eq -= take
                banked, best = 0.0, 0.0
        nets.append(cash - ch["price"])
        paid_by += cash_by > 0
        profit_by += cash_by > ch["price"]
    nets.sort()
    return {"risk": risk, "p_pass": passed_n / sims, "median": nets[len(nets) // 2],
            "mean": statistics.mean(nets), "p_profit": sum(1 for x in nets if x > 0) / sims,
            "p_paid": sum(1 for x in nets if x > -ch["price"]) / sims,
            "p_pass_by": pass_by / sims, "p_paid_by": paid_by / sims, "p_profit_by": profit_by / sims,
            "median_pass_day": statistics.median(pass_days) if pass_days else None}


def best_risk(ch, risks, **kw):
    rows = [simulate(ch, risk=r, **kw) for r in risks
            if r <= ch.get("risk_cap", 1.0) and SLIPPED_LOSS * r < ch["daily"]]
    return max(rows, key=lambda x: (x["mean"], x["p_profit"])), rows


RISKS = (0.005, 0.0075, 0.01, 0.0125, 0.015, 0.02, 0.025)
EDGES = (("Negative (-0.25R)", -0.15), ("None (-0.10R)", 0.0),
         ("Break-even (0R)", 0.10), ("Small edge (+0.15R)", 0.25))
GRID = (0.005, 0.01, 0.015, 0.025)


def analytical(ch):
    """Zero edge, no costs: (P(pass), funded worth, EV, EV per $1 of fee)."""
    p = 1.0
    for tgt in ch["targets"]:
        p *= ch["dd"] / (ch["dd"] + tgt)
    worth = ch["split"] * ch["dd"] * ch["size"]
    ev = p * worth - ch["price"]
    return p, worth, ev, ev / ch["price"]


def main():
    print("Zero edge, no costs (closed form)")
    for name, ch in CHALLENGES.items():
        if ch.get("trailing"):
            continue
        p, worth, ev, per = analytical(ch)
        print(f"  {name:20s} fee ${ch['price']:>3}  pass {p:4.0%}  worth ${worth:>5,.0f}  EV {ev:+7,.0f}  per $1 {per:5.2f}")

    print("\nNo edge, 0.10R costs, 12 months, best risk")
    for name, ch in CHALLENGES.items():
        b, _ = best_risk(ch, RISKS)
        print(f"  {name:20s} risk {b['risk']:.2%}  pass {b['p_pass']:4.0%}  median {b['median']:+5.0f}"
              f"  mean {b['mean']:+6.0f}  profit {b['p_profit']:4.0%}")

    print("\nRisk x true edge, 1-Step Flex $50K (pass / profit / mean)")
    means = {}
    for label, edge in EDGES:
        cells = []
        for r in GRID:
            x = simulate(CHALLENGES["1-Step Flex $50K"], risk=r, edge=edge)
            means[label, r] = x["mean"]
            cells.append(f"{x['p_pass']:3.0%} / {x['p_profit']:3.0%} / {x['mean']:+6,.0f}")
        print(f"  {label:20s} " + "   ".join(cells))
    for r in GRID:
        regret = max(max(means[l, q] for q in GRID) - means[l, r] for l, _ in EDGES)
        print(f"  worst-case regret at {r:.1%}: ${regret:,.0f}")

    print("\n1-Step Flex $10K at 1.5% risk, by fee (pass / median / mean / profit)")
    for price in (99, 129, 159):
        ch = dict(CHALLENGES["1-Step Flex $25K"], size=10_000, price=price)
        for label, edge in EDGES[1:3]:
            x = simulate(ch, risk=0.015, edge=edge)
            print(f"  ${price}  {label:18s} {x['p_pass']:3.0%} / {x['median']:+4.0f} / {x['mean']:+4.0f} / {x['p_profit']:3.0%}")

    after_breach()


# The breached account: 2-Step Standard $25K, Phase 1 (8% target, 10% max loss, 5% daily).
FIRST_ACCOUNT = dict(size=25_000, price=0, targets=(0.08,), daily=0.05, dd=0.10, split=0.80)
PRIOR = {label: 1 / len(EDGES) for label, _ in EDGES}     # no data: every case equally likely
DEC31 = 62                                                 # trading days, 6 Oct - 31 Dec 2026


def p_breach(ch, risk=0.015):
    """P(an evaluation of `ch` ends in a breach | case), no time limit."""
    return {lab: 1 - simulate(ch, risk=risk, edge=e, horizon=2000, funded=False)["p_pass"]
            for lab, e in EDGES}


def bayes(belief, like):
    z = sum(belief[k] * like[k] for k in belief)
    return {k: belief[k] * like[k] / z for k in belief}


def update_on_breach(belief, ch, risk=0.015):
    """P(breach | case) for an evaluation of `ch`, and the posterior after a breach."""
    like = p_breach(ch, risk)
    return like, bayes(belief, like)


def blended(ch, belief, risk=0.015, deadline=DEC31):
    """Per-case results and their belief-weighted average."""
    rows = {lab: simulate(ch, risk=risk, edge=e, deadline=deadline) for lab, e in EDGES}
    keys = ("p_pass", "p_pass_by", "p_paid_by", "p_paid", "p_profit", "mean")
    return rows, {k: sum(belief[lab] * rows[lab][k] for lab in rows) for k in keys}


def _line(x):
    return (f"pass {x['p_pass']:4.0%}  by 31 Dec {x['p_pass_by']:4.0%}  paid by 31 Dec {x['p_paid_by']:4.0%}"
            f"  profit 12 mo {x['p_profit']:4.0%}  mean {x['mean']:+6,.0f}")


def after_breach():
    like, post = update_on_breach(PRIOR, FIRST_ACCOUNT)
    print("\nAfter one breach (2-Step Standard $25K, Phase 1, 1.5% risk): P(breach | case), belief before -> after")
    for lab in PRIOR:
        print(f"  {lab:20s} {like[lab]:4.0%}   {PRIOR[lab]:4.0%} -> {post[lab]:4.0%}")

    flex = CHALLENGES["1-Step Flex $25K"]
    rows, before = blended(flex, PRIOR)
    _, after = blended(flex, post)
    print("\nNext 1-Step Flex $25K at 1.5% from 6 Oct, by case (median trading days to pass)")
    for lab, x in rows.items():
        print(f"  {lab:20s} {_line(x)}  days {x['median_pass_day']:.0f}")
    print(f"  {'before the breach':20s} {_line(before)}")
    print(f"  {'after the breach':20s} {_line(after)}")

    print("\nOther $25K tickets, after the breach, 1.5%")
    for name, ch in (("2-Step Std 3% $25K", CHALLENGES["2-Step Std 3% $25K"]),
                     ("2-Step Flex $25K", CHALLENGES["2-Step Flex $25K"]),
                     ("2-Step Std 5% $25K", CHALLENGES["2-Step Std 5% $25K"]),
                     ("  reset at 20% off", dict(CHALLENGES["2-Step Std 5% $25K"], price=173)),
                     ("2-Step Pro $25K", CHALLENGES["2-Step Pro $25K"])):
        print(f"  {name:20s} {_line(blended(ch, post)[1])}")

    print("\nRisk on the next 1-Step Flex $25K, after the breach")
    for r in (0.01, 0.015, 0.025):
        print(f"  {r:.1%}  {_line(blended(flex, post, risk=r)[1])}")

    like2, post2 = update_on_breach(post, flex)
    _, third = blended(flex, post2)
    print("\nIf the 1-Step Flex breaches too: P(breach | case), belief -> ")
    for lab in post:
        print(f"  {lab:20s} {like2[lab]:4.0%}   {post[lab]:4.0%} -> {post2[lab]:4.0%}")
    print(f"  a third ticket then: {_line(third)}")
    bought_10k(post)


def bought_10k(post):
    """The account bought 5 Oct: 2-Step Standard $10K, 8% then 5%, 10% max loss. Fee left out."""
    print("\n2-Step Standard $10K bought 5 Oct, after the first breach (payouts only, no fee)")
    for daily in (0.03, 0.05):
        ch = dict(size=10_000, price=0, targets=(0.08, 0.05), daily=daily, dd=0.10, split=0.80)
        p1 = dict(ch, targets=ch["targets"][:1])
        for risk in (0.01, 0.015, 0.025):
            ph1 = sum(post[lab] * simulate(p1, risk=risk, edge=e, funded=False)["p_pass"] for lab, e in EDGES)
            rows, x = blended(ch, post, risk=risk)
            days = "/".join(f"{r['median_pass_day']:.0f}" for r in rows.values())
            print(f"  {daily:.0%} daily, {risk:.1%}: Phase 1 {ph1:4.0%}  both {x['p_pass']:4.0%}  by 31 Dec {x['p_pass_by']:4.0%}"
                  f"  paid by 31 Dec {x['p_paid_by']:4.0%}  paid in 12 mo {x['p_paid']:4.0%}"
                  f"  average payouts ${x['mean']:,.0f}  days to fund {days}")
        like = p_breach(p1)
        bust, ok = bayes(post, like), bayes(post, {k: 1 - v for k, v in like.items()})
        print(f"  {daily:.0%} daily, belief now / after a Phase 1 breach / after a Phase 1 pass:")
        for lab in post:
            print(f"    {lab:20s} {post[lab]:4.0%}  {bust[lab]:4.0%}  {ok[lab]:4.0%}")


if __name__ == "__main__":
    main()
