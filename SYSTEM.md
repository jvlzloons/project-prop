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

### Your current account runs on the old rules

The rule removals apply to **new purchases only**, so this September 2-Step account most likely still carries all three. Check the account's terms on the dashboard.

- **Profit Concentration will almost certainly trigger.** One trade idea above 60% of a phase target sets it off: 4.8% in Phase 1, **3.0% in Phase 2**. From −3%, 92–100% of accounts that reach funding trigger it at any risk from 1% to 1.5% — Phase 2 is too small a target to avoid it. It is not a breach: the funded account then needs **4 profitable days (≥0.5%) before every payout**, so expect payouts roughly every 3–4 weeks rather than two.
- **The Striking System applies once funded:** trade the funded account at **0.70%** (worst historical loss 0.92%, under the 1% strike line), and **wait 10 minutes after any loss** before opening another trade.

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

> **Re-checked under the late-September rule changes** (no Striking System, no Profit Concentration on new purchases), like for like — 1.25% evaluation, 1.00% funded, withdraw everything above 1%, planning edge:
>
> | Model | Funded | Days | Chance of profit (6 mo / 12 mo) | Median (6 mo / 12 mo) |
> |:--|--:|--:|--:|--:|
> | **1-Step Flex 3%, $255** | **78%** | **26** | **70% / 74%** | **+$2,727 / +$6,518** |
> | 2-Step Standard 5%, $216, bi-weekly 80% | 68% | 29 | 62% / 64% | +$2,001 / +$4,630 |
> | 2-Step Standard 5%, monthly 100% | 69% | 29 | 61% / 63% | +$2,613 / +$6,320 |
> | 2-Step Flex, $188 | 67% | 40 | 61% / 66% | +$1,786 / +$5,427 |
>
> 1-Step Flex still wins. (2-Step overnight and monthly-cycle rules assumed unchanged — check them before relying on those rows.)

### 1-Step Flex — rules for a new purchase

**FundingPips announcement, late September 2026:** *Risk Per Trade Idea*, the *Striking System* and *Profit Concentration* are removed on all evaluations and Master accounts except Zero — **for new purchases only**. Daily loss is now customisable, and a "Faster to Master" route exists (details not yet seen).

Still in force, from the help page downloaded 30 Sep:

| Rule | What it means here |
|:--|:--|
| Split **80% bi-weekly**, minimum reward 1%. Monthly 100% needs a 35% consistency score and 7 days of ≥0.5% per cycle. | Take bi-weekly and **withdraw everything above the 1% minimum each cycle** — it beats holding a buffer at every risk level tested. Monthly fails its own eligibility for this style. |
| Master **force-closes** all positions 20:45–21:00 UTC (21:45–22:00 from 1 Nov) unless the Swing add-on is bought | Trims the funded edge from +0.48R to ~+0.44R (3 of 76 historical trades ran past it). In all numbers here. Not worth the add-on. |
| **News, Master:** profits from trades opened or closed within 5 min of high-impact news (10 min around speeches) may be deducted, unless opened 5+ hours earlier. Deliberately trading news is prohibited in both phases. | Be flat around high-impact USD, EUR and GBP events on the funded account. |
| Daily loss of the higher of opening balance/equity, resets 00:00 UTC+3; 12% static max; 30-day inactivity breach; no time limit; 20-lot cap | Modelled. |
| **Reset** a breached account within 7 days: evaluation 20% off (**$204**) | A second attempt costs $204. |

**The setup — evaluation 1.25%, funded account 1.00%, withdraw above 1% every two weeks, 3% daily or higher:**

| Funded risk *(eval 1.25%)* | 6 mo: funded / paid / median / profit | 12 mo: paid / funded closed / median / profit |
|:--|:--|:--|
| 0.70% | 78% / 71% / +$1,943 / 71% | 76% / 14% / +$5,319 / 76% |
| **1.00%** | **77% / 69% / +$2,535 / 69%** | **74% / 30% / +$6,518 / 74%** |
| 1.25% | 77% / 68% / +$2,845 / 68% | 71% / 42% / +$5,366 / 71% |

1.00% has the best 12-month median; at 1.25% the funded account is closed within a year 42% of the time, which erodes it. Evaluation at 1.5% instead of 1.25% changes nothing material (76% vs 77% funded, 23 vs 26 days).

**Customisable daily loss** — payouts before the fee, six months, at this setup:

| Daily limit | 2% | 3% | 4% | 5% |
|:--|--:|--:|--:|--:|
| Median payouts | $2,139 | **$2,798** | $2,921 | $3,144 |

Take at least 3% (+$660 over 2%). 4–5% adds $120–350 — pay for it only if it costs less than that.

### $50K instead of $25K

Every rule is a percentage of the account, so the odds are identical and every dollar figure doubles. At **$353** for $50K (3% daily; reset $282) versus $255 for $25K, the $50K costs $7.06 per $1K of account against $10.20. Same setup — 1.25% evaluation, 1.00% funded, withdraw above 1% (= $500 on $50K), planning edge:

| Buy | Worst case | 6 mo: funded / median / profit | 12 mo: funded / median / profit |
|:--|--:|:--|:--|
| **$50K at $353** | **−$353** | **78% / +$5,496 / 70%** | **80% / +$12,871 / 74%** |
| $50K + $282 reset if needed | −$635 | 86% / +$5,787 / 75% | 92% / +$14,408 / 83% |
| $25K at $255 | −$255 | 78% / +$2,669 / 70% | 80% / +$6,357 / 74% |
| $25K + $204 reset if needed | −$459 | 86% / +$2,813 / 75% | 92% / +$7,118 / 82% |

**Buy the $50K.** It doubles the median for $98 more than a $25K, and beats a $25K-plus-reset on both median and worst case. Holding the $282 reset in reserve lifts the 12-month chance of profit from 74% to 83%, at a worst case of −$635. Across edge levels (12 months, single purchase): full edge 95% funded / 93% profit / +$36,255; half 80% / 74% / +$12,925; quarter 64% / 57% / +$2,446; none 46% / 39% / −$353.

**Lots on $50K** (stop-out loss including $5/lot commission equals the risk; round down):

| Stop | 8p | 10p | 12p | 15p | 20p | 25p |
|:--|--:|--:|--:|--:|--:|--:|
| Evaluation 1.25% = $625 | 7.35 | 5.95 | 5.00 | 4.03 | 3.04 | 2.45 |
| Funded 1.00% = $500 | 5.88 | 4.76 | 4.00 | 3.22 | 2.43 | 1.96 |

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
7. *Funded account:* current 2-Step (old rules) — risk 0.70%, and 10+ minutes since the last losing close. New 1-Step Flex — risk 1.00%, able to close before 20:45 UTC (21:45 from 1 Nov). Either — no high-impact USD/EUR/GBP event before it closes.
8. Log it — pair, time, stop, lots — **before** clicking.

Any "no" → no trade.

## After the $25K breach (5 Oct 2026)

The 2-Step $25K breached after recovering to −3%. What that means depends on how it happened.

**If it happened inside the rules** (EU/GU, 1.5%, two losses ends the day), it is evidence. From −3% a breach is a 14% outcome with the full measured edge, 34% at half of it, 63% with none, and 86% with a negative edge — so belief that the edge is at least half of measured falls from 47% to 27%, and a negative edge becomes the single likeliest case (28%).

**If rules were broken**, it says little about the edge and a lot about execution, as in September.

**$10K 1-Step Flex** (new rules, 1.25% evaluation / 1.00% funded, withdraw above $100, 3% daily) — the fee barely matters between $99 and $159:

| How the breach happened | Funded | Median, 6 / 12 months | Chance of profit, 12 months |
|:--|--:|--:|--:|
| Rules broken — edge untested | 78% | ~+$1,030 / ~+$2,500 | 73% |
| Rules followed — breach counted | 52% | **−fee / −fee** | 46% |

If the rules were followed, the next attempt is more likely than not to cost exactly its fee. If they weren't, the 78% only applies to trading that follows them. **Either way the free move comes first:** log 20 compliant trades on a demo. That settles which row you are in before any money is spent — and if the demo goes well, it raises the odds of the paid attempt.

**Lots on $10K** (stop-out loss including $5/lot commission equals the risk; round down):

| Stop | 8p | 10p | 12p | 15p | 20p | 25p |
|:--|--:|--:|--:|--:|--:|--:|
| Evaluation 1.25% = $125 | 1.47 | 1.19 | 1.00 | 0.80 | 0.60 | 0.49 |
| Funded 1.00% = $100 | 1.17 | 0.95 | 0.80 | 0.64 | 0.48 | 0.39 |

## Buying another evaluation

The −7.1% says very little about the edge — only 2 of 25 trades were the system. So the conditional table from 29 Sep ("70% chance to lose the fee") does not apply to a breach caused by breaches.

What it says a lot about is execution, so execution is the gate:

> **No new evaluation until 20 consecutive fully compliant trades are logged** — on this account, or on a free demo if it breaches. Those 20 trades are also the first honest test of the edge on this broker.

## Funded account: breach risk at 1% (16 Nov 2026)

From the 76 trades that fit the rules: $10K funded, static 10% max loss, two losses end the day, payouts every two weeks when profit is at least 1% (80% split). Chance of breaching within 12 months, by how much profit is left in the account at each payout:

| True edge | Withdraw all | Keep 3% in | Keep 5% in | Paid at least once (withdraw all) | Average payouts, 12 months (withdraw all) |
|:--|--:|--:|--:|--:|--:|
| Full measured (+0.48R) | 23% | 12% | 9% | 97% | $8,800 |
| **Half — planning case (+0.24R)** | **58%** | **43%** | **36%** | 87% | $4,300 |
| Quarter (+0.12R) | 75% | 60% | 55% | 78% | $2,600 |
| None (0R after costs) | 87% | 79% | 74% | 66% | $1,500 |
| Negative (−0.24R) | 98% | 97% | 94% | 36% | $360 |

Planning case over time, withdrawing all: 4% breach in the first month, 23% by three months, 40% by six.

Risk per trade, planning case — breach within 12 months (withdraw all / keep 3% in) and average payouts: **0.5%** 19% / 13%, $2,500 · **1%** 58% / 43%, $4,300 · **1.5%** 82% / 67%, $4,100.

- Withdrawing everything puts the account back at 10% from the floor every two weeks. Leaving 5% in makes it 15%, which cuts the planning-case breach odds from 58% to 36% for the same average payouts — if the firm lets you withdraw less than your full profit.
- At 1%, the daily limit (3% or 5%) makes no difference while two losses end the day.
- Payouts made before a breach are kept: in the planning case, 87% of accounts pay at least once.

## Breakout (crypto) — adapting the rules (4 Dec 2026)

$25K 1-Step plans: Classic $215 (10% target, 6% drawdown), Pro $150 (12%, 5%), Turbo $95 (9%, 3%); all 3% daily, static drawdown, no time limit, payouts on demand at 80%. **The edge was measured on EUR/USD and GBP/USD; nothing shows it carries over to crypto.** Rows below are "if it did", with +0.05R of extra cost per trade.

| Plan | No edge, no costs: pass / EV per $1 | Planning case: pass / paid / median net |
|:--|--:|--:|
| Breakout Classic (0.75% eval, 0.5% funded, 3% buffer) | 38% / 1.09 | 68% / 59% / +$1,400 |
| Breakout Pro (0.75%, 0.75%, 2.5% buffer) | 29% / 0.96 | 63% / 51% / +$200 |
| Breakout Turbo (0.5%, 0.5%, 1.5% buffer) | 25% / 0.58 | 56% / 45% / −$95 |
| FundingPips 1-Step Flex (1.5%, 6% buffer), for scale | 50% / 3.71 | 78% / 67% / +$7,100 |

- **Risk scales with the drawdown, not the account:** 0.75% on Classic is the same eight losses of room that 1.5% is on a 12% drawdown. Funded: 0.5% and leave 3% in (funded breach 21% instead of 39%).
- **Stops are a percentage of price, and fees set the minimum:** 7 bps round trip is 0.07R on a 1% stop and 0.35R on a 0.2% stop. Keep stops at 0.7% or wider. Size = risk ÷ (stop% + 0.07%).
- **Cost decides it:** Classic planning-case pass rate is 74% / 68% / 60% / 45% at +0 / 0.05 / 0.10 / 0.20R of extra cost.

Reproduce: `python3 src/breakout.py`.

## Reproduce

```bash
python3 -c "import sys; sys.path.insert(0,'src'); from system import *; \
  [print(t['symbol'], w) for t,w in audit_september_plan(load_fundingpips('data/fundingpips_25k_phase1.csv'))]"
```

Funded-account breach odds: `python3 src/funded.py`.

Assumes the export's timestamps are UTC+8, like the original The5ers export. If they are server time, the 08:00 UTC figures move.
