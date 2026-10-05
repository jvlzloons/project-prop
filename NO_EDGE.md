# Choosing a Challenge With No Proven Edge

*No trade history used. FundingPips prices and rules as of early October 2026 (new-purchase rules: no Striking System, no Profit Concentration, no Risk Per Trade Idea; Zero excluded).*

## The two results that decide it

With **zero edge**, ignoring costs:

1. **P(passing a phase) = room ÷ (room + target).** Gambler's ruin: a phase with 12% of room and a 12% target is a coin flip; two phases multiply.
2. **A funded account is worth split × max loss × account size** in expected payouts. With no drift your P&L averages zero, and the account always ends at its floor — so what you withdraw, on average, equals what the firm lets you lose.

So the challenge to want has **one phase, room at least equal to the target, a large static max loss, and no consistency or profitable-day rules** (they turn winnings into nothing).

| Challenge | Fee | P(pass) | Funded worth | EV | EV per $1 |
|:--|--:|--:|--:|--:|--:|
| **1-Step Flex $50K** | $353 | 50% | $4,800 | +$2,047 | **5.80** |
| 1-Step Flex $25K | $255 | 50% | $2,400 | +$945 | 3.71 |
| 2-Step Flex $25K | $188 | 33% | $2,400 | +$597 | 3.18 |
| 2-Step Standard 3% $25K | $177 | 37% | $2,000 | +$564 | 3.18 |
| 2-Step Standard 5% $25K | $216 | 37% | $2,000 | +$525 | 2.43 |
| 2-Step Pro $25K | $149 | 25% | $1,200 | +$151 | 1.01 |

## With real costs

"No edge" before costs is a *negative* edge after them. Simulated with 0.10R per trade (about 1 pip of spread + commission on a 10-pip stop), 1:2 reward-to-risk, ~0.9 trades a weekday, daily limits enforced, payouts every two weeks above 1%, 12 months, each at its best risk:

| Challenge | Fee | P(pass) | Median | Mean | Chance of profit |
|:--|--:|--:|--:|--:|--:|
| **1-Step Flex $50K** | $353 | **34%** | −$353 | **+$754** | **17%** |
| 1-Step Flex $25K | $255 | 34% | −$255 | +$298 | 16% |
| 2-Step Standard 3% $25K | $177 | 20% | −$177 | +$115 | 10% |
| 2-Step Flex $25K | $188 | 17% | −$188 | +$86 | 9% |
| 2-Step Standard 5% $25K | $216 | 20% | −$216 | +$76 | 10% |
| 2-Step Pro $25K | $149 | 14% | −$149 | −$11 | 5% |
| Zero $25K | $188 | — | −$188 | −$118 | **2%** |

**Every challenge's median is losing the fee.** The average stays positive for most because your loss is capped at the fee while payouts are not — a lottery ticket with positive expectancy, and roughly a one-in-six chance of paying at best. **Zero is the worst ticket** despite having no evaluation: a 5% trailing drawdown, a 15% consistency score and 7 profitable days per 30 mean almost nobody gets paid.

## Risk per trade when you don't know your edge

1-Step Flex $50K, 12 months — P(pass) / chance of profit / mean net:

| True edge (after costs) | 0.5% | 1.0% | **1.5%** | 2.5% |
|:--|--:|--:|--:|--:|
| Negative (−0.25R) | 0% / 0% / −$352 | 4% / 1% / −$323 | 9% / 3% / −$261 | 17% / 6% / −$77 |
| None (−0.10R) | 5% / 3% / −$302 | 21% / 12% / +$87 | 28% / 16% / +$391 | 34% / 17% / +$754 |
| Break-even (0R) | 25% / 17% / +$74 | 47% / 35% / +$1,525 | 48% / 34% / +$1,952 | 48% / 28% / +$2,145 |
| Small edge (+0.15R) | 77% / 68% / +$2,710 | 83% / 75% / +$7,971 | 76% / 64% / +$8,142 | 67% / 49% / +$7,219 |

- **Small risk is the worst choice under uncertainty.** Without an edge, hundreds of small trades just pay costs.
- **Big risk only wins if you are sure there is no edge** — and costs a lot if there is one.
- **1.5% has the smallest worst-case regret** across all four rows: never more than ~$360 of mean behind the best choice for that row (1.0%: $667, 2.5%: $923, 0.5%: $5,432).

## On a $10K budget

Everything above is in percent, so the $10K 1-Step Flex has the same odds as the $50K; only the fee-to-size ratio changes. Its fee isn't confirmed, so three prices — 1.5% risk, 12 months, median = losing the fee in every row:

| Fee | EV per $1 (no costs) | No edge (−0.10R): pass / mean / chance of profit | Break-even (0R): pass / mean / chance of profit |
|:--|--:|--:|--:|
| $99 | 3.85 | 28% / +$50 / 16% | 48% / +$362 / 34% |
| $129 | 2.72 | 28% / +$20 / 16% | 48% / +$332 / 33% |
| $159 | 2.02 | 28% / −$10 / 15% | 48% / +$302 / 32% |

It is still the right ticket at this budget — 2-Step Pro at $149 pays one buyer in twenty — but with no edge a funded $10K is worth about $960 in payouts, so the ticket only pays well if an edge exists.

## The order of moves

1. **Prove something on a demo first.** It is free, and with no edge every paid ticket is a lottery. 50–100 trades won't prove an edge, but they show which row of the risk table you resemble.
2. **If you buy, buy 1-Step Flex** — the largest you can afford: the $50K at $353 is the best ticket per dollar, then the $25K, then the $10K. Take at least the 3% daily limit.
3. **Risk 1.5% per trade**, one position at a time.
4. **Keep costs under ~0.1R**: stops of 10+ pips on EUR/USD and GBP/USD. For a trader with no edge, costs decide more than the challenge does.
5. **Avoid Zero and 2-Step Pro.**

## After a breach: the next $25K

*5 Oct 2026. The only data is one breached 2-Step Standard $25K (Phase 1: 8% target, 10% max loss, 5% daily), assumed traded at 1.5% inside the rules. Next ticket bought 6 Oct; 62 trading days to 31 Dec.*

**What one breach says.** With no data, each row of the risk table is equally likely. A breach is likelier the weaker the edge, so it shifts belief down the table — but only somewhat: even a small edge breaches a Phase 1 one time in four.

| True edge (after costs) | P(breach in Phase 1) | Belief before | Belief after |
|:--|--:|--:|--:|
| Negative (−0.25R) | 83% | 25% | 38% |
| None (−0.10R) | 63% | 25% | 29% |
| Break-even (0R) | 46% | 25% | 21% |
| Small edge (+0.15R) | 25% | 25% | 11% |

**Chances on a 1-Step Flex $25K ($255) at 1.5%:**

| | Pass | Pass by 31 Dec | Paid by 31 Dec | Profit in 12 months | Mean |
|:--|--:|--:|--:|--:|--:|
| Before the breach | 40% | 31% | 17% | 29% | +$1,200 |
| **After the breach** | **31%** | **23%** | **12%** | **20%** | **+$603** |

The median is still losing the fee. When a pass comes, it takes a median of about 35 trading days (seven weeks): around late November, leaving one or two payout windows before 31 December.

**Other $25K tickets**, after the breach, 1.5%:

| Ticket | Fee | Pass | Paid by 31 Dec | Profit in 12 months | Mean |
|:--|--:|--:|--:|--:|--:|
| **1-Step Flex** | $255 | **31%** | **12%** | **20%** | **+$603** |
| 2-Step Standard 3% | $177 | 21% | 8% | 14% | +$368 |
| 2-Step Flex | $188 | 18% | 6% | 13% | +$455 |
| 2-Step Standard 5% | $216 | 21% | 10% | 13% | +$372 |
| 2-Step Standard 5%, reset at 20% off | $173 | 21% | 10% | 13% | +$415 |
| 2-Step Pro | $149 | 15% | 7% | 8% | +$85 |

**Risk.** The breach tilts belief toward no edge, where bigger risk helps — but only with speed:

| Risk | Pass | Paid by 31 Dec | Profit in 12 months | Mean |
|:--|--:|--:|--:|--:|
| 1.0% | 27% | 7% | 20% | +$492 |
| **1.5%** | **31%** | **12%** | **20%** | **+$603** |
| 2.5% | 34% | 18% | 18% | +$659 |

2.5% gets more people paid before 31 December (18% vs 12%) but fewer into profit within the year (18% vs 20%), and the fifth straight loss ends the account (the eighth at 1.5%). 1.5% stays the robust choice.

**If this one breaches too**, belief moves to 50% / 30% / 16% / 4%: a small edge becomes a one-in-25 possibility, and a third ticket's chance of profit falls to 14%. That is the point to stop buying and prove something on a demo.

These odds assume the breach happened at 1.5% inside the rules. A breach from oversized or off-plan trades says little about the edge.

### Bought 5 Oct: 2-Step Standard $10K

Phase 1 8%, Phase 2 5%, 10% max loss, new-purchase rules. Payouts only: the fee barely matters, because the smallest payout (1% × 80% = $80) covers it — for fees of $60–$100 the chance of profit is within a point of the chance of being paid. After the first breach, at 1.5%:

| Daily limit | Phase 1 | Both phases | Funded by 31 Dec | Paid by 31 Dec | Paid within 12 months | Average payouts |
|:--|--:|--:|--:|--:|--:|--:|
| 3% | 38% | 21% | 17% | 8% | 14% | $218 |
| 5% | 38% | 21% | 18% | 10% | 13% | $235 |

When both phases pass, it takes a median of about 35 trading days on the 3% version and 30 on the 5% — late or mid November.

Risk hardly moves the pass rate here (20–21% from 1% to 2.5%): 1% pays slightly more often within the year (15%), 2.5% sooner (11% by 31 Dec). 1.5% sits between.

**Phase 1 is the test.** Belief that you are at least break-even is 33% now. A Phase 1 pass raises it to 53%; a Phase 1 breach drops it to 21%, with a small edge at 5% — the stop point.

Lots at 1.5% ($150; stop-out loss including $5/lot commission, rounded down): 8p 1.76 · 10p 1.42 · 12p 1.20 · 15p 0.96 · 20p 0.73 · 25p 0.58. On the 3% version one loss ends the day; on the 5%, two.

Reproduce every table: `python3 -m src.noedge` (about a minute).
