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

## Next evaluation — which FundingPips model

Every $25K model, each at **its own best risk** (swept 0.5–2.5%), trading this system's history at half the measured edge, over six months. The daily rule is derived from each model: skip any trade whose worst-case loss (1.35R — the largest historical loss was 1.32R) could breach the daily limit.

| Model | Price | Best risk | Funded | Any payout | Median net | Chance of profit |
|:--|--:|--:|--:|--:|--:|--:|
| **1-Step Flex, 3% daily** | **$255** | **1.25%** | **78%** | **67%** | **+$2,445** | **67%** |
| 2-Step Standard, 5% daily | $216 | 1.25% | 70% | 59% | +$2,411 | 59% |
| 2-Step Standard, 3% daily | $177 | 1.25% | 69% | 58% | +$2,130 | 58% |
| 2-Step Flex | $188 | 1.5% | 66% | 55% | +$1,563 | 55% |
| 2-Step Pro | $149 | 1.25% | 52% | 40% | −$149 | 40% |
| Zero | $188 | 1% *(cap)* | — | 18% | −$188 | 18% |

**Buy 1-Step Flex with the 3% daily limit, and trade it at 1.25%.** It wins on chance of funding and chance of profit at *every* edge level:

| Edge | 1-Step Flex: funded / profit | 2-Step Standard: funded / profit |
|:--|--:|--:|
| Full measured | 95% / 91% | 90% / 85% |
| Half *(planning)* | 78% / 67% | 69% / 58% |
| Quarter | 64% / 50% | 51% / 39% |
| None | 46% / 33% | 34% / 23% |

Why: one 12% hurdle with 12% of symmetric room beats two hurdles whose failure risks multiply, and the 12% static floor carries into the funded account. No consistency rule; 85% bi-weekly. It also has the best odds of a payout by 31 Dec if bought mid-October (43% vs 38%). 2-Step Standard only leads if the full measured edge is real, through its 100% monthly split.

> ⚠️ The comparison table above predates the official 1-Step Flex page (downloaded 30 Sep). Its 1-Step row assumed an 85% split and no Striking System. The corrected 1-Step figures are below; the 2-Step rows should be re-checked against the 2-Step Master rules before relying on the ranking.

### 1-Step Flex — official rules (help page, downloaded 30 Sep 2026)

| Rule | What it means here |
|:--|:--|
| **Striking System (Master):** a trade idea whose closed + floating loss reaches **1% of the account** is a strike. 2nd strike halves the split (80% → 40%), 3rd sets it to 20%, **4th closes the account**. A trade idea = one trade, or several on the same instrument and direction, or **2+ trades opened within 10 minutes of closing a loser**. Strikes never reset. | **Funded risk must stay below 1% per idea — trade 0.70%.** Your worst historical loss (1.32R) is then 0.92%. At 0.75% it is 0.99%, no margin; at 1% every full loss is a strike. **Pause 10 minutes after any funded loss.** |
| Split **80% bi-weekly**; minimum reward 1%. Monthly 100% needs a 35% consistency score and 7 days of ≥0.5% profit per cycle. | Take bi-weekly, and **withdraw everything above the 1% minimum** each cycle — at 0.70% the 12% floor is ~17 losses away, so a buffer only costs money. Monthly fails its own eligibility for this style (median −$255). |
| Master **force-closes** all positions 20:45–21:00 UTC (21:45–22:00 from 1 Nov) unless the Swing add-on is bought | 3 of 76 historical trades were open past 20:45 UTC; closing them flat trims the funded edge from +0.48R to ~+0.44R. Already in the numbers. |
| **News, Master:** profits from trades **opened or closed** within 5 min of high-impact news (10 min around speeches) on an affected currency may be deducted, unless opened 5+ hours earlier. **Deliberately trading news is prohibited in both phases.** | Be flat around high-impact USD, EUR and GBP events on the funded account. In the evaluation you may hold through news, not trade it. |
| Daily loss 2% or 3% of the higher of opening balance/equity, resets 00:00 UTC+3; 12% static max loss; 30-day inactivity breach; no time limit; 20-lot cap per trade | Already modelled. |
| **Reset** a breached account within 7 days: evaluation 20% off (**$204**), Master 8% off but restarts at Phase 1 | A second evaluation attempt costs $204, not $255. |
| No profit concentration policy | Removed from this rulebook — it came from cached search results. |

**The setup:** evaluation at **1.25%**, funded account at **0.70%**, bi-weekly, withdraw above 1%. Six months, planning edge:

| Setup | Funded | Days to funded | Any payout | Funded account closed | Median net | Chance of profit |
|:--|--:|--:|--:|--:|--:|--:|
| **1.25% eval / 0.70% funded** | **78%** | **26** | **71%** | **5%** | **+$1,991** | **71%** |
| 1% eval / 0.70% funded | 77% | 33 | 69% | 4% | +$1,712 | 68% |
| 1% eval / 1% funded | 77% | 34 | 42% | **75%** | −$255 | 35% |

Over 12 months the two 0.70%-funded setups are equal (median ~+$5,250; 75–77% profit). By 31 Dec, if bought mid-October: 45% paid at 1.25% evaluation risk, 40% at 1%. Across edge levels (1.25% / 0.70%): full edge 94% funded / 92% profit; half 79% / 71%; quarter 61% / 51%; none 46% / 36%.

**Take the 3% daily version, not 2%** — at 1.25% the 2% limit allows one loss a day and costs ~$780 of median value, more than any price difference could recover.

**The day stop on a 3% daily limit at 1.25%:** stop once the day is down more than 1.3%. After one normal loss (−1.25%) a second trade is still safe; after two, you are done.

**Zero is incompatible with this system**, and no risk level fixes it. Its 15% consistency score means the best day can't exceed 15% of total profit: your best day was 4.75R, so the first payout needs ~32R of profit (+32% at its 1% cap) — and the ratio is the same at any size. Its 7-profitable-days-per-30 rule passed in only 40% of your historical months; if missing it closes the account, as some summaries state, 2% of runs ever get paid.

Rule sources: FundingPips plan cards (headline numbers) and published rule summaries (Zero's trailing lock, consistency score, cushion and profitable days; payout splits). Rules change often — check the current terms before buying. Reproduce: `src/allplans.py`.

## Before every trade

This is a sequence — each step has to pass before the next.

1. Is it EUR/USD or GBP/USD?
2. Is it outside 08:00–08:59 UTC?
3. Is nothing else open?
4. Is today's realised loss better than −2R?
5. Is the stop at least 8 pips?
6. Lots for $375 at this stop, from the table, rounded down.
7. *1-Step Flex funded account:* is risk 0.70%, has it been 10+ minutes since the last losing close, can it close before 20:45 UTC (21:45 from 1 Nov), and is there no high-impact USD/EUR/GBP event before then?
8. Log it — pair, time, stop, lots — **before** clicking.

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
