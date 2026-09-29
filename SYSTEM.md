# The System

*FundingPips $25K · Phase 1 · written 29 Sep 2026 at −7.1% · sizing revised at −3%: flat 1.5% in evaluations*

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
| 4 | RISK | **Risk = 1.5% of the initial balance — $375 — on every evaluation trade.** Fixed. Never raised after a win, never cut after a loss. |
| 5 | RISK | **One position at a time.** No adding, averaging, or second entries — otherwise $375 is not your real risk. |
| 6 | RISK | **Two losses in a day (−2R): done for the day.** |
| 7 | RISK | **Break any rule: done for the day**, and the trade is logged as a breach. |

## Sizing

**$375 per trade (1.5% of the $25,000 initial balance), in both evaluation phases.**

| Stop | 8p | 10p | 12p | 15p | 20p | 25p |
|:--|--:|--:|--:|--:|--:|--:|
| **Lots** | 4.41 | 3.57 | 3.00 | 2.41 | 1.82 | 1.47 |

Lots are sized so the stop-out loss **including $5/lot commission** is $375, and rounded **down**. For any other stop:

```
lots = 375 / (stop_pips × 10 + 5)        → round down to 0.01
```

### From −3%

The account came back from −7.1% to −3%. Both phases, planning-case edge, two losses ends the day, ~60 trading days left:

| Sizing | Passes Phase 1 eventually | Funded by 31 Dec | If there is no edge |
|:--|--:|--:|--:|
| Flat 1% | 70% | 57% | 39% |
| **Flat 1.5%** | **64%** | **54%** | 38% |
| 1% until breakeven, then 1.5% | 69% | 57% | 38% |

1.5% costs about six points of eventual survival and three points of the December goal against 1% — a much smaller gap than from −7.1%, where flat 1% was used. The hybrid row matches flat 1% while trading 1.5% as soon as the account is green.

**The margin now:** the floor is $1,750 away. At $375 per trade, **the fifth straight loss breaches the account** — and since two losses end the day, that takes at least three losing days in a row.

## Before every trade

This is a sequence — each step has to pass before the next.

1. Is it EUR/USD or GBP/USD?
2. Is it outside 08:00–08:59 UTC?
3. Is nothing else open?
4. Is today's realised loss better than −2R?
5. Is the stop at least 8 pips?
6. Lots for $375 at this stop, from the table, rounded down.
7. Log it — pair, time, stop, lots — **before** clicking.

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
