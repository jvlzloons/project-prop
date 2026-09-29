# The System

*FundingPips $25K · Phase 1 · written 29 Sep 2026 at −7.1%*

## Why this exists

September against the plan that was already in place:

| | Trades | Net |
|:--|--:|--:|
| Followed every rule | **2** | **+$1,339.64** |
| Broke at least one | 23 | −$3,103.58 |

Two trades prove nothing about the edge. They do prove where the loss came from.

| Breach | Trades | Net P&L of those trades |
|:--|--:|--:|
| Risk above 1.5% | 6 | −$2,664 |
| Instrument outside EUR/USD, GBP/USD | 16 | −$857 |
| Entry 08:00–08:59 UTC | 5 | −$545 |
| Stacked onto an open position | 7 | −$391 |
| Fourth-plus trade of the day | 5 | −$162 |

*(Trades can break several rules, so the column overlaps.)*

Also: **commission was $698 — 40% of the entire loss.** GBP/USD stops averaged ~4.5 pips against a historical median of **9.6** on the trades that built the edge, so every trade paid twice the cost ratio. **Zero EUR/USD trades** — the pair that produced 94% of historical profit.

## The rules

Two kinds, labelled honestly. **EDGE** rules define the conditions the measured edge was earned in. **RISK** rules cap damage and are *not* claimed to add expectancy — the history does not show re-entries after losses, stacked positions or extra daily trades losing money, so they are contained by exposure limits rather than banned as if they were.

| # | Kind | Rule |
|--:|:--|:--|
| 1 | EDGE | **EUR/USD and GBP/USD only.** Nothing else, including gold and indices. |
| 2 | EDGE | **No entries 08:00–08:59 UTC** (16:00–16:59 at UTC+8). |
| 3 | EDGE | **Stop at least 8 pips.** Tighter setups are not the style the edge was measured on, and cost more than 6% of the risk in commission alone. |
| 4 | RISK | **Risk = the rung for the account's current level.** Read it off the table; never choose it. |
| 5 | RISK | **One position at a time.** No adding, averaging, or second entries — otherwise the rung is not your real risk. |
| 6 | RISK | **Two losses in a day (−2R): done for the day.** |
| 7 | RISK | **Break any rule: done for the day**, and the trade is logged as a breach. |

## The ladder

Risk is a fixed dollar amount set by the account's level against the **initial** balance. It only changes when the account crosses a rung — never because of a win, a loss, or a feeling.

| Account level | Risk/trade | 8p | 10p | 12p | 15p | 20p | 25p |
|:--|--:|--:|--:|--:|--:|--:|--:|
| **below −6%** ← *now* | **$62** | 0.73 | 0.59 | 0.50 | 0.40 | 0.30 | 0.24 |
| −6% to −3% | $125 | 1.47 | 1.19 | 1.00 | 0.80 | 0.60 | 0.49 |
| −3% to breakeven | $250 | 2.94 | 2.38 | 2.00 | 1.61 | 1.21 | 0.98 |
| in profit | $375 | 4.41 | 3.57 | 3.00 | 2.41 | 1.82 | 1.47 |

Lots are sized so the stop-out loss **including $5/lot commission** equals the rung's risk, and rounded **down**. Formula for any other stop:

```
lots = risk_$ / (stop_pips × 10 + 5)        → round down to 0.01
```

### Why this ladder, from −7.1%

Phase 1, planning-case edge, daily stop in force:

| Sizing | Passes Phase 1 eventually | Funded by 31 Dec | If there is no edge at all |
|:--|--:|--:|--:|
| Flat 2% *(September, roughly)* | 38% | 31% | 19% |
| Flat 1.5% *(the plan)* | 39% | 33% | 21% |
| **This ladder** | **68%** | 38% | **29%** |

The September ladder gets funded by 31 Dec slightly more often (41%), but passes eventually far less often (57%). At 2.9% from the floor, survival comes first.

A payout before 31 Dec is now a long shot. **Getting funded is the realistic goal.**

## Before every trade

This is a sequence — each step has to pass before the next.

1. Is it EUR/USD or GBP/USD?
2. Is it outside 08:00–08:59 UTC?
3. Is nothing else open?
4. Is today's realised loss better than −2R?
5. Is the stop at least 8 pips?
6. What rung is the account on? → risk in dollars.
7. Lots from the table, rounded down.
8. Log it — pair, time, stop, lots, rung — **before** clicking.

Any "no" → no trade.

## Buying another evaluation

The −7.1% says very little about the edge — only 2 of 25 trades were the system. So the conditional table from 29 Sep ("70% chance to lose the fee") does not apply to a breach caused by breaches.

What it says a lot about is execution, so execution is the gate:

> **No new evaluation until 20 consecutive fully compliant trades are logged** — on this account, or on a free demo if it breaches. Those 20 trades are also the first honest test of the edge on this broker.

## Reproduce

```bash
python3 -c "import sys; sys.path.insert(0,'src'); from system import *; \
  [print(t['symbol'], w) for t,w in audit_september_plan(load_fundingpips('data/fundingpips_25k_phase1.csv'))]"
```

Assumes the export's timestamps are UTC+8, like the original The5ers export. If they are server time, the 08:00 UTC figures move.
