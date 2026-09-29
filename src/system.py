"""The trading system: rules, sizing, audit, and rescue odds from a real state.

Every rule here is tagged with the kind of evidence behind it, because they
are not all the same kind:

  EDGE      the rule defines the conditions the measured edge was earned in
  RISK      the rule bounds damage; it is not claimed to add expectancy

The history does not show re-entries after losses, stacked positions or
extra trades per day losing money -- so those are handled by risk rules that
cap exposure (one position, a daily stop), not by pretending they are edge.
"""

import random
import statistics

BALANCE = 25_000
COMMISSION_PER_LOT = 5.0     # FundingPips FX, round trip, $/lot
PIP_VALUE = 10.0             # $/pip/lot on EURUSD and GBPUSD
ALLOWED = ("EURUSD", "GBPUSD")
MIN_STOP_PIPS = 8.0
BLOCKED_UTC_HOUR = 8
DAILY_STOP_R = 2

# Risk as a fraction of the INITIAL balance. Evaluations run at a flat 1.5%,
# the trader's choice once the account recovered to -3%. From there it costs
# ~6pp of eventual Phase 1 pass (64% vs 70% at 1%) and ~3pp of funded-by-
# 31-Dec (54% vs 57%); 1% until breakeven then 1.5% matched flat 1%.
# (From -7.1% the gap was wider and flat 1% was used; see git history.)
EVAL_RISK = 0.015
LADDER = [(-1.00, EVAL_RISK)]

# Kept for comparison: the deeper ladder proposed on 29 Sep. Better odds of
# eventually passing from -7.1% (67% vs 47%), declined in favour of a 1% floor.
CONSERVATIVE_LADDER = [(-1.00, 0.0025), (-0.06, 0.0050), (-0.03, 0.0100), (0.00, 0.0150)]

RULES = [
    ("EDGE", "EUR/USD and GBP/USD only"),
    ("EDGE", "No entries 08:00-08:59 UTC"),
    ("EDGE", f"Stop at least {MIN_STOP_PIPS:.0f} pips"),
    ("RISK", "Risk = 1.5% of the initial balance per trade in evaluations, fixed"),
    ("RISK", "One position at a time -- no adding, averaging, or second entries"),
    ("RISK", f"Daily stop at -{DAILY_STOP_R}R: done for the day"),
    ("RISK", "Any rule broken: done for the day, and the trade is logged as a breach"),
]


def ladder_risk(level, ladder=LADDER):
    r = ladder[0][1]
    for lvl, rk in ladder:
        if level >= lvl:
            r = rk
    return r


def lots_for(risk_usd, stop_pips):
    """Lot size so that stop-out loss INCLUDING commission equals risk_usd.

    Rounded down to 0.01 -- never up.
    """
    per_lot = stop_pips * PIP_VALUE + COMMISSION_PER_LOT
    return int(risk_usd / per_lot * 100) / 100.0


def rescue_two_phase(r_pop, tpd, start_pnl, *, ladder=LADDER, targets=(0.08, 0.05),
                     floor=-0.10, daily_dd=0.05, daily_stop_r=DAILY_STOP_R,
                     days=67, edge_fraction=0.5, sims=4000, seed=83):
    """P(pass Phase 1, and both phases, within `days`) from a live state."""
    rng = random.Random(seed)
    n = len(r_pop)
    off = (sum(r_pop) / n) * (1.0 - edge_fraction)
    p1 = funded = 0
    p1_days = []
    for _ in range(sims):
        pop = [r_pop[rng.randrange(n)] - off for _ in range(n)]
        dl, ok = days, True
        for ph, tgt in enumerate(targets):
            eq = start_pnl if ph == 0 else 0.0
            res = None
            used = 0
            while dl > 0 and res is None:
                dl -= 1
                used += 1
                ds, day_r = eq, 0.0
                for _ in range(tpd[rng.randrange(len(tpd))]):
                    risk = ladder_risk(eq, ladder)
                    r = pop[rng.randrange(n)]
                    eq += r * risk
                    day_r += r
                    if eq <= floor:
                        res = "bust"
                        break
                    if eq <= ds - daily_dd or day_r <= -daily_stop_r:
                        break
                if res is None and eq >= tgt:
                    res = "pass"
            if res != "pass":
                ok = False
                break
            if ph == 0:
                p1 += 1
                p1_days.append(used)
        if ok:
            funded += 1
    return {"p_phase1": p1 / sims, "p_funded": funded / sims,
            "median_phase1_days": statistics.median(p1_days) if p1_days else None}


# ---------------------------------------------------------------------- audit

_PIP = {"EURUSD": .0001, "GBPUSD": .0001, "AUDUSD": .0001, "NZDUSD": .0001,
        "XAUUSD": .01, "NDX100": 1.0, "SPX500": 1.0}
_VAL = {"EURUSD": 10, "GBPUSD": 10, "AUDUSD": 10, "NZDUSD": 10,
        "XAUUSD": 1, "NDX100": 20, "SPX500": 50}


def load_fundingpips(path, utc_offset_hours=8):
    """Parse a FundingPips export saved as CSV. Times are shifted to UTC."""
    import csv
    from datetime import datetime, timedelta
    out = []
    for r in csv.DictReader(open(path)):
        for k in ("entry", "exit", "tp", "sl", "lots", "commission", "profit"):
            r[k] = float(r[k])
        r["o"] = datetime.strptime(r["open_local"], "%Y-%m-%d %H:%M") - timedelta(hours=utc_offset_hours)
        r["c"] = datetime.strptime(r["close_local"], "%Y-%m-%d %H:%M") - timedelta(hours=utc_offset_hours)
        out.append(r)
    out.sort(key=lambda t: (t["o"], t["c"]))
    return out


def audit_september_plan(trades, balance=BALANCE):
    """Check each trade against the plan that was in force during September.

    Plan: EUR/USD + GBP/USD only; risk <= 1.5%; <= 3 trades a day; no entries
    08:00-08:59 UTC; one position at a time; stop for the day at -2R.
    Risk is only knowable where the stop still sat beyond entry at exit, so
    trades without a readable stop are not failed on sizing.
    """
    by_day = {}
    for t in trades:
        by_day.setdefault(t["o"].date(), []).append(t)
    rows = []
    for i, t in enumerate(trades):
        why = []
        if t["symbol"] not in ALLOWED:
            why.append("instrument")
        if t["o"].hour == BLOCKED_UTC_HOUR:
            why.append("08 UTC")
        if any(u["o"] <= t["o"] < u["c"] for u in trades[:i]):
            why.append("stacked")
        day = sorted(by_day[t["o"].date()], key=lambda u: u["o"])
        if day.index(t) >= 3:
            why.append("4th+ trade")
        sd = ((t["entry"] - t["sl"]) if t["side"] == "Buy" else (t["sl"] - t["entry"])) / _PIP[t["symbol"]]
        if sd > 0:
            risk = (sd * _VAL[t["symbol"]] * t["lots"] - t["commission"]) / balance
            if risk > 0.0155:
                why.append("risk %.1f%%" % (100 * risk))
        realised = sum(u["profit"] for u in day if u["c"] <= t["o"])
        if realised <= -2 * 0.015 * balance:
            why.append("past daily stop")
        rows.append((t, why))
    return rows
