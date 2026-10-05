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


def simulate(ch, *, risk, edge=0.0, cost=0.10, rr=2.0, horizon=250, sims=6000, seed=211):
    """One purchase of challenge `ch`; payouts every 10 trading days above 1%."""
    rng = random.Random(seed)
    risk = min(risk, ch.get("risk_cap", risk))
    wr = (1.0 + edge) / (1.0 + rr)              # pre-cost expectancy = edge (in R)
    trailing = ch.get("trailing", False)
    nets, passed_n = [], 0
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
        cash = 0.0
        if ok and day < horizon:
            passed_n += 1
            eq, hwm, banked, since, best, recent = 0.0, 0.0, 0.0, 0, 0.0, []
            while day < horizon:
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
                cash += take * ch["size"] * ch["split"]
                eq -= take
                banked, best = 0.0, 0.0
        nets.append(cash - ch["price"])
    nets.sort()
    return {"risk": risk, "p_pass": passed_n / sims, "median": nets[len(nets) // 2],
            "mean": statistics.mean(nets), "p_profit": sum(1 for x in nets if x > 0) / sims}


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


if __name__ == "__main__":
    main()
