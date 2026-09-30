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
| 6 | RISK | **Two losses in a day (−2R): done for the day. On a 3%-daily-limit account, one loss ends the day** — a second 1.5% loss reaches the limit and breaches the account. |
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

The account came back from −7.1% to −3%. Both phases, planning-case edge, 66 trading days to 31 Dec. *(Corrected 30 Sep: a daily-limit hit is a breach, only ~60% of weekdays have a qualifying trade, and a weaker edge lowers the win rate rather than enlarging losses.)*

| Account's daily limit | Rules | Passes Phase 1 | Funded by 31 Dec | If there is no edge |
|:--|:--|--:|--:|--:|
| 5% | **1.5%, two losses ends the day** | **66%** | **52%** | 37% |
| 5% | 1%, two losses | 72% | 47% | 40% |
| 3% | 1.5%, two losses | 42% | 27% | 21% |
| 3% | **1.5%, one loss ends the day** | **65%** | **48%** | 40% |

1.5% gives up some eventual survival against 1% but reaches funding sooner, which is what the December goal needs. **On a 3% daily limit, the two-loss rule is a trap** — keep 1.5% but stop after one loss.

**The margin now:** the floor is $1,750 away. At $375 per trade, **the fifth straight loss breaches the account.**

## Next evaluation — which FundingPips plan

$25K, one purchase, planning-case edge, **your rules (1.5%, two losses ends the day)**, bought mid-October:

| Plan | Price | Targets | Daily / Max | Funded | By 31 Dec | Median days | 6-mo median net | No-edge funded |
|:--|--:|:--|:--|--:|--:|--:|--:|--:|
| **Standard, 5% daily** | **$216** | 8% / 5% | 5% / 10% | **65%** | **59%** | **24** | **+$1,308** | 33% |
| Flex | $188 | 10% / 8% | 4% / 12% | 65% | 50% | 34 | +$1,296 | 32% |
| Standard, 3% daily | $177 | 8% / 5% | 3% / 10% | 33% | 32% | 18 | −$177 | 15% |
| Pro | $149 | 6% / 6% | 3% / 6% | 31% | 30% | 14 | −$149 | 13% |

**Buy Standard with the 5% daily limit.** It is the only plan where your rules cannot breach the daily limit and still trade at full pace. Flex matches it over six months and is $28 cheaper, but its higher targets (10% then 8%) take a median ten trading days longer — nine points of the December goal. The two 3%-daily plans breach on an ordinary two-loss day at 1.5%; Standard-3% only works with the one-loss rule (64% funded, 52% by 31 Dec, 6-month median +$544), which saves $39 and gives most of it back in pace. Pro's 6% max loss is four losses from breach at 1.5% — the worst option under every rule tested.

Reproduce: `src/plans.py`.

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
