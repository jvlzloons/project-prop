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
| 2-Step Standard 3% $25K | $177 | 37% | $2,000 | +$563 | 3.18 |
| 2-Step Standard 5% $25K | $216 | 37% | $2,000 | +$524 | 2.43 |
| 2-Step Pro $25K | $149 | 25% | $1,200 | +$151 | 1.01 |

## With real costs

"No edge" before costs is a *negative* edge after them. Simulated with 0.10R per trade (about 1 pip of spread + commission on a 10-pip stop), 1:2 reward-to-risk, ~0.9 trades a weekday, daily limits enforced, payouts every two weeks above 1%, 12 months, each at its best risk:

| Challenge | Fee | P(pass) | Median | Mean | Chance of profit |
|:--|--:|--:|--:|--:|--:|
| **1-Step Flex $50K** | $353 | **35%** | −$353 | **+$756** | **17%** |
| 1-Step Flex $25K | $255 | 35% | −$255 | +$300 | 16% |
| 2-Step Standard 3% $25K | $177 | 20% | −$177 | +$113 | 10% |
| 2-Step Flex $25K | $188 | 17% | −$188 | +$91 | 9% |
| 2-Step Standard 5% $25K | $216 | 20% | −$216 | +$74 | 10% |
| 2-Step Pro $25K | $149 | 15% | −$149 | −$10 | 5% |
| Zero $25K | $188 | — | −$188 | −$102 | **1%** |

**Every challenge's median is losing the fee.** The average stays positive for most because your loss is capped at the fee while payouts are not — a lottery ticket with positive expectancy, and roughly a one-in-six chance of paying at best. **Zero is the worst ticket** despite having no evaluation: a 5% trailing drawdown, a 15% consistency score and 7 profitable days per 30 mean almost nobody gets paid.

## Risk per trade when you don't know your edge

1-Step Flex $50K, 12 months — P(pass) / chance of profit / mean net:

| True edge (after costs) | 0.5% | 1.0% | **1.5%** | 2.5% |
|:--|--:|--:|--:|--:|
| Negative (−0.25R) | 0% / 0% / −$352 | 3% / 1% / −$322 | 10% / 3% / −$260 | 17% / 6% / −$85 |
| None (−0.10R) | 5% / 3% / −$303 | 21% / 12% / +$84 | 28% / 17% / +$408 | 35% / 17% / +$756 |
| Break-even (0R) | 24% / 17% / +$76 | 47% / 35% / +$1,572 | 48% / 34% / +$1,933 | 49% / 29% / +$2,212 |
| Small edge (+0.15R) | 76% / 67% / +$2,687 | 84% / 75% / +$8,041 | 76% / 64% / +$8,204 | 66% / 50% / +$7,306 |

- **Small risk is the worst choice under uncertainty.** Without an edge, hundreds of small trades just pay costs.
- **Big risk only wins if you are sure there is no edge** — and costs a lot if there is one.
- **1.5% has the smallest worst-case regret** across all four rows: never more than ~$350 of mean behind the best choice for that row.

## The order of moves

1. **Prove something on a demo first.** It is free, and with no edge every paid ticket is a lottery. 50–100 trades won't prove an edge, but they show which row of the risk table you resemble.
2. **If you buy, buy 1-Step Flex** — the $50K if $353 is affordable, otherwise the $25K. Take at least the 3% daily limit.
3. **Risk 1.5% per trade**, one position at a time.
4. **Keep costs under ~0.1R**: stops of 10+ pips on EUR/USD and GBP/USD. For a trader with no edge, costs decide more than the challenge does.
5. **Avoid Zero and 2-Step Pro.**

Reproduce: `src/noedge.py`.
