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
             funded_edge_scale=1.0, funded_risk=None, sims=3000, seed=101):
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
        eval_risk = risk
        if ok and day < horizon:
            if funded_risk is not None:            # trade_day() reads `risk` late-bound
                risk = funded_risk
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
        risk = eval_risk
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


# --------------------------------------------------------------- 1-Step Flex
# Rules from the FundingPips 1-Step Flex help page as downloaded 30 Sep 2026.
# Supersedes the search-derived version above: no profit-concentration policy,
# 80% bi-weekly (not 85%), and a Striking System on the Master Account.

FLEX1 = dict(price=255, target=0.12, daily=0.03, dd=0.12,
             strike_loss=0.01,                 # one trade idea losing >=1% = strike
             cycles={"bi-weekly": (0.80, 10), "monthly": (1.00, 20)},
             monthly_consistency=0.35, monthly_days=(7, 0.005), min_reward=0.01,
             reset_price=204)                  # 20% off, within 7 days of a breach

# FundingPips announcement (late Sep 2026): Risk Per Trade Idea, the Striking
# System and Profit Concentration removed on all evaluations and Master
# accounts except Zero -- for NEW purchases only. Daily loss customisable.
FLEX1_NEW = dict(FLEX1, strike_loss=None)


def simulate_flex1(r_pop, tpd, *, eval_risk, master_risk, cycle="bi-weekly",
                   payout_threshold=0.03, retain=0.02, edge_fraction=0.5,
                   funded_edge_scale=0.440 / 0.482, horizon=125, account=25_000,
                   rules=None, sims=4000, seed=131):
    """One 1-Step Flex purchase, with separate risk in evaluation and Master.

    Master rules modelled: the Striking System (2nd strike halves the split,
    3rd sets it to 20%, 4th breaches), the 20:45 UTC auto-close (funded edge
    trimmed by funded_edge_scale), and the reward cycle's eligibility rules.
    """
    m = rules or FLEX1
    rng = random.Random(seed)
    base_split, cyc = m["cycles"][cycle]
    nets, funded, paid_any, breached_m, strikes_all, fdays = [], 0, 0, 0, [], []

    for _ in range(sims):
        draw = make_sampler(rng, r_pop, edge_fraction)
        day, eq = 0, 0.0

        def trade_day(risk, on_trade=None):
            nonlocal eq
            if rng.random() > P_TRADE_DAY:
                return 0.0, False
            start = eq
            for _ in range(tpd[rng.randrange(len(tpd))]):
                if eq - (start - m["daily"]) < WORST_LOSS_R * risk:
                    break
                r = draw()
                eq += r * risk
                if eq <= -m["dd"] or eq <= start - m["daily"]:
                    return eq - start, True
                if on_trade and on_trade(r * risk):
                    return eq - start, True
            return eq - start, False

        # evaluation
        passed = False
        while day < horizon:
            day += 1
            _, bust = trade_day(eval_risk)
            if bust:
                break
            if eq >= m["target"]:
                passed = True
                break

        cash, strikes = 0.0, [0]
        if passed and day < horizon:
            funded += 1
            fdays.append(day)
            draw = make_sampler(rng, r_pop, edge_fraction * funded_edge_scale, boot=draw.boot)
            eq, banked, since, best, pdays = 0.0, 0.0, 0, 0.0, 0

            def strike(pnl):
                if m["strike_loss"] is None:
                    return False
                if -pnl >= m["strike_loss"] - 1e-12:
                    strikes[0] += 1
                return strikes[0] >= 4

            while day < horizon:
                day += 1
                since += 1
                pnl, bust = trade_day(master_risk, strike)
                banked += pnl
                best = max(best, pnl)
                pdays += pnl >= m["monthly_days"][1]
                if bust:
                    breached_m += 1
                    break
                if since < cyc:
                    continue
                since = 0
                if banked < max(payout_threshold, m["min_reward"]):
                    continue
                if cycle == "monthly":
                    if best > m["monthly_consistency"] * banked or pdays < m["monthly_days"][0]:
                        continue
                take = banked - min(retain, banked)
                if take < m["min_reward"]:
                    continue
                split = base_split
                if strikes[0] == 2:
                    split = base_split / 2
                elif strikes[0] >= 3:
                    split = 0.20
                cash += take * account * split
                eq -= take
                banked, best, pdays = 0.0, 0.0, 0
        paid_any += cash > 0
        strikes_all.append(strikes[0])
        nets.append(cash - m["price"])

    nets.sort()
    return {"p_funded": funded / sims, "p_paid": paid_any / sims,
            "p_master_breach": breached_m / sims,
            "median_days_funded": statistics.median(fdays) if fdays else None,
            "mean_strikes": statistics.mean(strikes_all),
            "median": nets[len(nets) // 2], "mean": statistics.mean(nets),
            "p_profit": sum(1 for x in nets if x > 0) / sims}


def simulate_flex1_campaign(r_pop, tpd, *, account, prices, eval_risk=0.0125, master_risk=0.01,
                            edge_fraction=0.5, funded_edge_scale=0.440 / 0.482,
                            horizon=125, sims=6000, seed=137, return_raw=False):
    """1-Step Flex under the new rules, with evaluation re-buys or resets.

    `prices` lists what each attempt costs, e.g. [255, 204] = a purchase plus
    one reset at 20% off. An attempt is only used if the previous evaluation
    breached, and every attempt lives in the same world (the edge does not
    change because you paid again). Withdraws everything above 1% bi-weekly.
    """
    m = FLEX1_NEW
    rng = random.Random(seed)
    nets, funded_any = [], 0
    for _ in range(sims):
        draw0 = make_sampler(rng, r_pop, edge_fraction)
        day, spent, cash, funded = 0, 0.0, 0.0, False
        for price in prices:
            if day >= horizon:
                break
            spent += price
            eq, passed = 0.0, False
            while day < horizon:
                day += 1
                if rng.random() > P_TRADE_DAY:
                    continue
                start, bust = eq, False
                for _ in range(tpd[rng.randrange(len(tpd))]):
                    if eq - (start - m["daily"]) < WORST_LOSS_R * eval_risk:
                        break
                    eq += draw0() * eval_risk
                    if eq <= -m["dd"] or eq <= start - m["daily"]:
                        bust = True
                        break
                if bust:
                    break
                if eq >= m["target"]:
                    passed = True
                    break
            if not passed:
                continue
            funded = True
            draw = make_sampler(rng, r_pop, edge_fraction * funded_edge_scale, boot=draw0.boot)
            eq, banked, since = 0.0, 0.0, 0
            while day < horizon:
                day += 1
                since += 1
                if rng.random() <= P_TRADE_DAY:
                    start, dead = eq, False
                    for _ in range(tpd[rng.randrange(len(tpd))]):
                        if eq - (start - m["daily"]) < WORST_LOSS_R * master_risk:
                            break
                        d = draw() * master_risk
                        eq += d
                        banked += d
                        if eq <= -m["dd"] or eq <= start - m["daily"]:
                            dead = True
                            break
                    if dead:
                        break
                if since >= 10:
                    since = 0
                    if banked >= m["min_reward"]:
                        cash += banked * account * 0.80
                        eq -= banked
                        banked = 0.0
            break
        funded_any += funded
        nets.append(cash - spent)
    nets.sort()
    if return_raw:
        return nets, funded_any
    return {"p_funded": funded_any / sims, "median": nets[len(nets) // 2],
            "mean": statistics.mean(nets), "p_profit": sum(1 for x in nets if x > 0) / sims,
            "p10": nets[int(0.10 * sims)]}
