"""Every FundingPips $25K model, each traded at its own best risk.

Rules per model come from the firm's plan cards (headline numbers) and
published rule summaries (Zero's trailing mechanics, consistency score,
safety cushion and profitable-day rule; payout splits and cycles). The
trader's policy is derived from the model, not imposed on it:

* risk per trade is swept, and the best level kept per model;
* a trade is skipped if a worst-case loss (1.35R -- the largest historical
  loss was 1.32R) could breach the daily limit, so the daily limit itself
  sets how many losses a day can hold.
"""

import random
import statistics

from plans import P_TRADE_DAY, make_sampler

WORST_LOSS_R = 1.35

MODELS = {
    "2-Step Standard 5%": dict(price=216, targets=(0.08, 0.05), daily=0.05, dd=0.10, min_days=3,
                               payout=((0.80, 10), (1.00, 20))),
    "2-Step Standard 3%": dict(price=177, targets=(0.08, 0.05), daily=0.03, dd=0.10, min_days=3,
                               payout=((0.80, 10), (1.00, 20))),
    "2-Step Flex":        dict(price=188, targets=(0.10, 0.08), daily=0.04, dd=0.12, min_days=1,
                               payout=((0.80, 10), (1.00, 20))),
    "2-Step Pro":         dict(price=149, targets=(0.06, 0.06), daily=0.03, dd=0.06, min_days=0,
                               payout=((0.80, 10), (1.00, 20))),
    "1-Step Flex 3%":     dict(price=255, targets=(0.12,), daily=0.03, dd=0.12, min_days=0,
                               payout=((0.85, 10),)),
    "Zero":               dict(price=188, targets=(), daily=0.03, dd=0.05, trailing=True, lock_at=0.05,
                               risk_cap=0.01, cushion=0.03, consistency=0.15,
                               profit_days=(7, 21, 0.0025), payout=((0.95, 10),)),
}


def simulate(model, r_pop, tpd, *, risk, split, cycle, edge_fraction=0.5, horizon=125,
             payout_threshold=0.03, retain=0.02, account=25_000, profit_days_mode="gate",
             funded_edge_scale=1.0, sims=3000, seed=101):
    """funded_edge_scale shrinks the edge on the funded account only -- e.g.
    for rules that bite there but not in the evaluation (1-Step Flex force-
    closes positions at 20:45 UTC; trades held past it made 9% of profit)."""
    rng = random.Random(seed)
    risk = min(risk, model.get("risk_cap", risk))
    trailing = model.get("trailing", False)
    cushion = model.get("cushion", 0.0)
    cons = model.get("consistency")
    pdays = model.get("profit_days")
    nets, funded_n, paid_n, alive_n, funded_days, first_pay = [], 0, 0, 0, [], []

    for _ in range(sims):
        draw = make_sampler(rng, r_pop, edge_fraction)
        day, eq, hwm, dead = 0, 0.0, 0.0, False

        def floor():
            if not trailing:
                return -model["dd"]
            return 0.0 if hwm >= model["lock_at"] else hwm - model["dd"]

        def trade_day():
            """One weekday. Returns (day P&L, breached)."""
            nonlocal eq, hwm
            if rng.random() > P_TRADE_DAY:
                return 0.0, False
            start = eq
            for _ in range(tpd[rng.randrange(len(tpd))]):
                if eq - (start - model["daily"]) < WORST_LOSS_R * risk:
                    break                          # a worst-case loss could breach today
                eq += draw() * risk
                if eq <= floor() or eq <= start - model["daily"]:
                    return eq - start, True
                hwm = max(hwm, eq)
            return eq - start, False

        # ---- evaluation
        ok = True
        for tgt in model["targets"]:
            eq, hwm, traded, res = 0.0, 0.0, 0, None
            while day < horizon and res is None:
                day += 1
                pnl, bust = trade_day()
                traded += pnl != 0.0
                if bust:
                    res = "bust"
                elif eq >= tgt:
                    day += max(0, model["min_days"] - traded)
                    res = "pass"
            if res != "pass":
                ok = False
                break

        # ---- funded
        cash, paid = 0.0, 0
        if ok and day < horizon:
            funded_n += 1
            funded_days.append(day)
            if funded_edge_scale != 1.0:          # same world, trimmed edge
                draw = make_sampler(rng, r_pop, edge_fraction * funded_edge_scale, boot=draw.boot)
            eq, hwm, banked, since, best, recent = 0.0, 0.0, 0.0, 0, 0.0, []
            while day < horizon:
                day += 1
                since += 1
                pnl, bust = trade_day()
                banked += pnl
                best = max(best, pnl)
                recent.append(pnl >= (pdays[2] if pdays else 0))
                if bust:
                    dead = True
                    break
                if pdays and profit_days_mode == "breach" and len(recent) % pdays[1] == 0:
                    if sum(recent[-pdays[1]:]) < pdays[0]:
                        dead = True
                        break
                if since < cycle:
                    continue
                since = 0
                if trailing:                        # Zero: cushion, consistency, profitable days
                    take = eq - cushion
                    if take < 0.01:
                        continue
                    if cons and best > cons * eq:
                        continue
                    if pdays and sum(recent[-pdays[1]:]) < pdays[0]:
                        continue
                else:
                    if banked < payout_threshold:
                        continue
                    take = banked - min(retain, banked)
                cash += take * account * split
                if paid == 0:
                    first_pay.append(day)
                paid += 1
                eq -= take
                banked, best = 0.0, 0.0
            if not dead:
                alive_n += 1
        paid_n += paid > 0
        nets.append(cash - model["price"])

    nets.sort()
    return {"risk": risk, "split": split, "cycle": cycle,
            "p_funded": funded_n / sims, "p_paid": paid_n / sims,
            "median_days_funded": statistics.median(funded_days) if funded_days else None,
            "median_days_first_payout": statistics.median(first_pay) if first_pay else None,
            "mean": statistics.mean(nets), "median": nets[len(nets) // 2],
            "p_profit": sum(1 for x in nets if x > 0) / sims}


def best_setting(model, r_pop, tpd, risks, **kw):
    """Sweep risk and payout option; keep the best median (mean breaks ties)."""
    rows = []
    for split, cycle in model["payout"]:
        for r in risks:
            if r > model.get("risk_cap", 1.0) + 1e-9:
                continue
            rows.append(simulate(model, r_pop, tpd, risk=r, split=split, cycle=cycle, **kw))
    return max(rows, key=lambda x: (x["median"], x["mean"])), rows
