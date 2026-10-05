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
