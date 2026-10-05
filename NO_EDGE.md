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

Reproduce every table: `python3 -m src.noedge` (about 30 seconds).
