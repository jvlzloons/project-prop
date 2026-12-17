<div align="center">

# 📊 Prop Firm EV & Maximization Plan

**Expectancy analysis of 130 live trades across two The5ers accounts — and what to do about it.**

[![Trades](https://img.shields.io/badge/trades-130_raw_·_118_unique-1f6feb?style=for-the-badge)](#-the-data)
[![Expectancy](https://img.shields.io/badge/expectancy-%2B0.23R-2ea043?style=for-the-badge)](#-the-verdict)
[![Profit Factor](https://img.shields.io/badge/profit_factor-1.50-2ea043?style=for-the-badge)](#-the-verdict)
[![Significance](https://img.shields.io/badge/p_value-0.060-d29922?style=for-the-badge)](#-is-the-edge-real)
[![Verdict](https://img.shields.io/badge/verdict-PROBABLE_EDGE-d29922?style=for-the-badge)](#-the-verdict)

`Apr 1 – Jul 16 2025` · `The5ers #25185547 + #25260145` · every figure reproducible via `python3 src/report.py`

**📄 [Read the visual campaign brief →](https://claude.ai/code/artifact/df5b5c00-30f6-440c-81af-22330ff3dc7d)**  ·  **🧭 [The System — rules, ladder, lot sizes →](SYSTEM.md)**  ·  **🎲 [Which challenge with no proven edge →](NO_EDGE.md)**

</div>

## Planner

`docs/index.html` is a one-page planner: pick an account, fee, budget and risk per trade, and it simulates a year from the rule-fitting trade history in the browser. Open the file directly, or serve it with GitHub Pages (Settings → Pages → Deploy from a branch → this branch, `/docs`). A Pages site is public even when the repository is private, and private repositories need a paid GitHub plan for Pages.

Rebuild after changing `ui/planner.html` or the trade data: `python3 src/build_ui.py`, then `node tests/test_ui.mjs`.

---

## 🎯 The Verdict

> **Yes — there is an edge. No — it is not yet proven. And the edge was never the problem.**

The strategy makes money: **+$1,209** across 118 unique signals, profit factor **1.50**, expectancy **+0.23R per trade**. But the 95% confidence interval on that expectancy is **[−0.05R, +0.52R]** — it *touches zero*. On this sample you cannot rule out that the edge is luck.

Two things change that conclusion:

| | Finding | Effect |
|:--|:--|:--|
| ✅ | The edge **concentrates in EUR/USD and GBP/USD** | Filtered PF **2.25**, expectancy **+0.48R**, p=**0.008**, CI **excludes zero** |
| 🚨 | Risk-per-trade was **doubled mid-sample** | Same edge, but P(pass) collapses **92% → 59%** |

**The blow-up risk in this account is not the strategy. It is the position sizing.**

```
Edge quality  ████████████░░░░░░░░  probable, not proven
Trade selection ██████████████████░░  strong — majors carry everything
Risk sizing   ████░░░░░░░░░░░░░░░░  the actual problem
```

---

## 📁 The Data

| Account | Trades | Window | Net P&L | Win rate | Profit factor | Max drawdown |
|:--|--:|:--|--:|--:|--:|--:|
| **A** `#25185547` | 63 | Apr 1 → Jun 5 | **+$551.41** | 38.1% | 1.48 | $265.84 |
| **B** `#25260145` | 67 | Apr 24 → Jul 16 | **+$588.62** | 37.3% | 1.37 | $438.60 |
| **Unique signals** | **118** | Apr 1 → Jul 16 | **+$1,208.74** | 39.0% | **1.50** | $282.34 |

### ⚠️ The two accounts are not two samples

12 trade pairs open on the same symbol, same side, within 60 seconds, at **identical lot sizes**. Paired P&L correlation is **r = 0.999**.

<div align="center">

```
Account A  ─┬─ 04-25 GBPUSD Sell  −$26.40 ─┐
Account B  ─┴─ 04-25 GBPUSD Sell  −$26.40 ─┘   identical

Account A  ─┬─ 05-30 AUDUSD Sell +$103.49 ─┐
Account B  ─┴─ 05-30 AUDUSD Sell +$103.49 ─┘   identical
```

</div>

These are **mirrored signals, not diversification**. Running both accounts multiplies the payout and multiplies the loss — it does nothing to the probability of losing everything at once. Throughout this analysis the duplicates are collapsed to **118 unique signals** so the edge is not double-counted.

> 💡 **Reconciliation check:** every one of the 130 trades was repriced from entry/exit/lots using contract specs, and reproduces the broker's booked P&L to **within one cent**. Run `python3 tests/test_model.py`. The R denominator is trustworthy.

---

## 🔬 Is The Edge Real?

Expectancy in R-multiples, with the risk unit taken from the local median realised loss (the export only carries the *final* stop — roughly a third have been trailed past entry, so initial risk cannot be read off the price columns).

| Sample | n | Mean R | 95% CI | p (one-sided) | SQN | Verdict |
|:--|--:|--:|:--:|--:|--:|:--|
| Account A alone | 63 | +0.20R | [−0.17, +0.59] | 0.162 | 1.00 | ❌ not significant |
| Account B alone | 67 | +0.17R | [−0.19, +0.55] | 0.182 | 0.91 | ❌ not significant |
| **All unique signals** | **118** | **+0.23R** | **[−0.05, +0.52]** | **0.060** | 1.44 | ⚠️ **borderline** |
| **Filtered** (majors, no 08:00 UTC) | **76** | **+0.48R** | **[+0.11, +0.87]** | **0.008** | 2.45 | ✅ **significant** |

**What this means in plain terms.** At the raw level the strategy needs roughly **131 trades** to reach p<0.05 at its observed effect size, and **~299 trades** for 80% statistical power. You have 118. You are about 40% of the way to knowing whether this works.

<details>
<summary><b>⚖️ The honest caveat on that p = 0.008</b> (click to expand)</summary>

<br>

The filter was **chosen by looking at this data**. That is selection bias, and the nominal p-value overstates the evidence. Across 5 symbols and 11 hour-buckets there were ~16 implicit tests; a conservative Bonferroni adjustment pushes p ≈ 0.008 × 16 ≈ **0.13**, which is *not* significant.

The reason to believe the filter anyway is not the p-value — it is **out-of-sample consistency**, below. The filter was fitted on the first half and it held on the second half, and the losing symbols lose in *both* halves independently. That is much harder to fake than a single p-value.

**Correct posture: treat the edge as probable, not established. Size for the possibility that it is smaller than it looks.**

</details>

---

## 🧪 Walk-Forward Test

Split at the midpoint (59 signals each). Filters fitted on the first half, tested blind on the second.

| Configuration | In-sample PF | Out-of-sample PF | Held up? |
|:--|--:|--:|:--:|
| Everything | 1.32 | 1.62 | — |
| Drop AUD/CAD/NZD | 1.60 | **2.08** | ✅ |
| Drop 08:00 UTC entries | 1.56 | **1.91** | ✅ |
| **Drop both** | **1.82** | **2.56** | ✅ |

Per-symbol, in each half independently:

| Symbol | First half | Second half | Consistent? |
|:--|--:|--:|:--:|
| **EURUSD** | PF 2.58 (n=22) | PF 2.22 (n=23) | ✅ profitable in both |
| **GBPUSD** | PF 0.95 (n=18) | PF 1.89 (n=19) | ➖ mixed, net positive |
| AUDUSD | PF 0.00 (n=3) | PF 0.66 (n=6) | ❌ negative in both |
| USDCAD | PF 0.81 (n=6) | PF 0.56 (n=4) | ❌ negative in both |
| NZDUSD | PF 0.90 (n=7) | PF 1.03 (n=7) | ❌ flat in both |

> The second half was a better period overall (PF 1.32 → 1.62), so some of the improvement is regime, not skill. But **the minors lose in both halves separately** — that is a consistent drag, not a fitted artefact.

---

## 🔍 Where The Money Actually Comes From

### By instrument

| Symbol | n | Net P&L | Win rate | PF | |
|:--|--:|--:|--:|--:|:--|
| **EURUSD** | 45 | **+$1,137.70** | 49% | **2.35** | 🟩🟩🟩🟩🟩🟩🟩🟩🟩 |
| **GBPUSD** | 37 | **+$348.44** | 38% | 1.50 | 🟩🟩🟩 |
| NZDUSD | 14 | −$3.84 | 36% | 0.99 | ⬜ |
| USDCAD | 10 | −$70.49 | 20% | 0.67 | 🟥 |
| AUDUSD | 9 | −$126.57 | 33% | 0.46 | 🟥 |

**EUR/USD alone produces 94% of the net profit.** The three minors combined cost **−$200.90** across 33 trades.

### By direction

| Side | n | Net P&L | Win rate | PF |
|:--|--:|--:|--:|--:|
| **Buy** | 68 | +$1,046.08 | 43% | **1.77** |
| Sell | 50 | +$162.66 | 34% | 1.15 |

Longs carry the edge. Shorts are barely above break-even — consistent with a trend-following system operating in a period of broad USD weakness. **Do not read this as "stop shorting"**; read it as *the short side is unproven and should be sized smaller until it has a track record.*

### By hold time — read this one carefully

| Duration | n | Net P&L | Win rate | PF |
|:--|--:|--:|--:|--:|
| 0–15 min | 27 | **−$335.89** | 26% | 0.60 |
| 15–60 min | 52 | −$57.93 | 29% | 0.95 |
| 1–4 h | 31 | **+$1,244.05** | 61% | 4.20 |
| 4–24 h | 7 | +$407.87 | 71% | 15.83 |

> ### 🚫 This is **not** a tradeable filter
>
> Hold time is an **outcome**, not a decision. A trade that hits a tight stop closes quickly *by definition* — so "short trades lose" is partly circular. You cannot filter on it, because you do not know the duration when you enter.
>
> **What it actually diagnoses:** stops are too tight relative to intraday noise. A large fraction of positions are being knocked out early and then the level works anyway. The actionable version is **stop placement and entry timing**, not a holding-period rule.
>
> This is the single most common way a promising backtest turns into a losing live account. It is flagged here so it does not get built into the plan.

---

## 🚨 The Real Problem: Position Sizing

Both accounts **roughly doubled risk-per-trade mid-sample**. The step is unmistakable in the realised-loss series:

```
Account A     ~$26 losses ────────────► ~$52 losses      (×2.03, Apr 25)
Account B     ~$27 losses ────────────► ~$52 losses      (×1.96, May 28)
```

| Account | Break | Risk step | Cumulative P&L at the step | Max DD before | Max DD after |
|:--|:--|--:|--:|--:|--:|
| A | Apr 25 | ×2.03 | +$139.30 | $145.70 | **$265.84** |
| B | May 28 | ×1.96 | **+$16.19** | $145.51 | **$384.84** |

**Account B doubled its risk while the account was essentially flat**, then ran to a −$201 drawdown. That is the opposite of fixed-fractional sizing, which shrinks after losses. Expectancy per trade did improve afterwards (+$0.77 → +$12.44) — but drawdown grew **2.6×**, and drawdown is what ends a prop account.

### What that drawdown means against prop limits

| | Worst day | Max drawdown | On a $5K account | On a $10K account |
|:--|--:|--:|:--|:--|
| Account A | −$110.68 | $265.84 | 2.2% day / **5.3% DD** ⚠️ | 1.1% / 2.7% ✅ |
| Account B | −$168.33 | $438.60 | **3.4% day** ❌ / **8.8% DD** ❌ | 1.7% / 4.4% ✅ |

> 📌 **Account size is inferred, not given.** Loss sizes of ~$26 → ~$52 map cleanly to **0.5% → 1.0% of a $5,000 account**. If that is right, **Account B would have breached both a 3% daily limit and a 6% max-drawdown limit** — the strategy was profitable and the account would still have been lost. On a $10K account both survive comfortably. **Confirm your account size and program limits before applying the plan below.**

---

## 🎲 Monte Carlo: What Sizing Actually Buys You

20,000 simulated challenge attempts. R-multiples resampled from the live distribution; trades grouped into days using the real per-day counts (mean 2.15, max 5).

### Rule set A — daily 3% / max 6% / target 8%

| Risk/trade | ✅ P(pass) | 💥 Daily bust | 💥 Max-DD bust | Median days |
|--:|--:|--:|--:|--:|
| 0.25% | **99.1%** | 0.0% | 0.7% | 59 |
| **0.50%** | **92.5%** | 0.0% | 7.5% | 27 |
| 0.75% | 78.2% | 7.3% | 14.4% | 15 |
| **1.00%** ← *as traded* | **58.8%** | 27.6% | 13.7% | 8 |
| 1.50% | 39.7% | 52.2% | 8.1% | 4 |
| 2.00% | 38.5% | 52.1% | 9.4% | 3 |

### Same edge, filtered to majors

| Risk/trade | ✅ P(pass) | 💥 Daily bust | 💥 Max-DD bust | Median days |
|--:|--:|--:|--:|--:|
| 0.25% | **100.0%** | 0.0% | 0.0% | 30 |
| **0.50%** | **99.5%** | 0.0% | 0.5% | 15 |
| **0.75%** | **94.5%** | 3.1% | 2.5% | 10 |
| 1.00% | 80.9% | 15.1% | 4.1% | 7 |
| 1.50% | 59.9% | 35.8% | 4.3% | 3 |

<div align="center">

**Nothing about the strategy changed between these rows. Only the size did.**

```
0.50% risk   ██████████████████░░  92.5% pass
0.75% risk   ███████████████░░░░░  78.2% pass
1.00% risk   ███████████░░░░░░░░░  58.8% pass   ← what was actually traded
1.50% risk   ███████░░░░░░░░░░░░░  39.7% pass
```

</div>

### The binding constraint flips

At low risk, the **max-drawdown** limit is what gets you. Above ~0.75%, the **daily** limit takes over — because 5 trades × 1.0% can exceed a 3% daily cap in a single session. This is why the guardrails below matter only at the wrong size.

---

## 🛡️ Guardrails: A Patch, Not A Fix

Self-imposed rules, tested at both sizings on rule set A:

| Config | At **1.00%** risk | At **0.50%** risk |
|:--|--:|--:|
| No guardrails | 58.8% | 92.5% |
| Daily stop at −2R | **73.1%** `+14.3` | 92.5% `+0.0` |
| Max 2 trades/day | **76.6%** `+17.8` | 92.9% `+0.4` |
| Daily stop −2R + max 2/day | **76.6%** `+17.8` | 92.9% `+0.4` |

> **The finding that matters:** guardrails add ~18 points at 1.0% risk and **nothing at 0.5%**. They are a substitute for correct sizing, not a complement to it. At the right size you cannot hit the daily limit in the first place.
>
> Note also that the daily stop *converts* daily busts into max-DD busts (27.6% → 5.1% daily, but 13.7% → 21.8% max-DD). It buys survival within the day at the cost of a slower bleed. **Fix the size first.**

---

## 📋 The Maximization Plan

```mermaid
flowchart TD
    A["118 signals<br/>+0.23R · PF 1.50 · p=0.060<br/>edge probable, not proven"] --> B{"Step 1<br/>Cut the drag"}
    B -->|"drop AUD/CAD/NZD<br/>drop 08:00 UTC"| C["76 signals<br/>+0.48R · PF 2.25<br/>CI excludes zero"]
    C --> D{"Step 2<br/>Size for survival"}
    D -->|"0.50% per trade<br/>not 1.00%"| E["P pass 99.5%<br/>median 15 days"]
    E --> F{"Step 3<br/>Cap the day"}
    F -->|"max 3 trades/day<br/>daily stop −2R"| G["Daily-limit bust ≈ 0%"]
    G --> H{"Step 4<br/>Stop mirroring"}
    H -->|"stagger or de-correlate<br/>the second account"| I["Real diversification<br/>not doubled exposure"]
    I --> J["Step 5<br/>Re-test at 300 trades<br/>then scale risk"]

    style A fill:#3d2b1f,stroke:#d29922,color:#f0f6fc
    style C fill:#1b3a2a,stroke:#2ea043,color:#f0f6fc
    style E fill:#1b3a2a,stroke:#2ea043,color:#f0f6fc
    style G fill:#1b3a2a,stroke:#2ea043,color:#f0f6fc
    style I fill:#1b3a2a,stroke:#2ea043,color:#f0f6fc
    style J fill:#12283d,stroke:#1f6feb,color:#f0f6fc
```

### Step 1 — Trade the majors only 🥇

Restrict to **EUR/USD and GBP/USD**. Drop AUD/USD, USD/CAD, NZD/USD.

- Removes 33 trades that cost **−$200.90**
- Lifts PF **1.50 → 2.25**, expectancy **+0.23R → +0.48R**
- Held out-of-sample; the minors lose in both halves independently
- **Caveat:** n=9/10/14 per minor is small. This is a *reduce-and-monitor* call, not a permanent ban. Re-test each at 30+ trades.

### Step 2 — Fix the size 🎯 **(highest impact action)**

| | Recommended |
|:--|:--|
| **Risk per trade** | **0.50% of initial balance** — fixed, not scaled to recent P&L |
| At 0.5% filtered | **99.5% pass probability**, median 15 days |
| At 0.5% unfiltered | 92.5% pass probability, median 27 days |
| Never exceed | **0.75%** until 300+ trades confirm the edge |

Kelly on the observed edge is **13%** (25% filtered). **Ignore it.** Kelly assumes the edge is known exactly; here the CI touches zero, and the sample contains an **8-trade losing streak**. Even quarter-Kelly would be reckless against a 6% drawdown limit. The prop firm's drawdown rule binds long before Kelly does — size to the rule, not the formula.

### Step 3 — Cap the day 🚦

- **Maximum 3 trades per day** (live max was 5)
- **Hard stop at −2R on the day** — close the platform
- At 0.5% risk these cost nothing in pass probability and eliminate daily-limit busts entirely

### Step 4 — Stop mirroring the accounts 🔀

Currently both accounts trade identical signals at identical size (r = 0.999). That is **one bet with two invoices**. Options, best first:

1. **Run one account properly** and bank the second challenge fee
2. **Stagger by instrument** — EUR/USD on one, GBP/USD on the other
3. **Stagger by size** — 0.5% on one, 0.25% on the other, so one survives a bad run

### Step 5 — Earn the right to scale 📈

Do **not** increase risk after a winning week — that is exactly what preceded Account B's drawdown. Scale only on evidence:

| Milestone | Action |
|:--|:--|
| 118 trades *(today)* | 0.50% risk, majors only |
| 200 trades, CI still above zero | hold 0.50%, review filters |
| **300 trades**, p<0.05 sustained | consider 0.75% |
| 500 trades, PF > 1.8 sustained | consider 1.00% |

---

# 🚀 Campaign Plan — $400 → 31 Dec 2026

<div align="center">

[![Budget](https://img.shields.io/badge/budget-%24400-1f6feb?style=for-the-badge)](#-campaign-plan--400--31-dec-2026)
[![Horizon](https://img.shields.io/badge/horizon-84_trading_days-1f6feb?style=for-the-badge)](#%EF%B8%8F-the-clock)
[![Stand flat](https://img.shields.io/badge/stand_flat_at_3%25-NO-da3633?style=for-the-badge)](#-should-you-stand-flat-at-3)
[![Buy](https://img.shields.io/badge/buy-2_%C3%97_%2425K_%40_%24176-2ea043?style=for-the-badge)](#-what-to-buy-with-400)
[![Cap](https://img.shields.io/badge/next_attempt-70%25_lose_the_fee-da3633?style=for-the-badge)](#-the-spending-cap--revised-29-sep)

`static drawdown` · `EU + GU only` · `3% payout target` · `$150 min after 80% split` · `14-day cycles`

</div>

## ⏱️ The Clock

| | |
|:--|--:|
| Today → 31 Dec 2026 | **116 calendar days** |
| Trading days | **84** |
| Payout cycles available | **8.3** |
| Days spent passing an evaluation | days *not* earning payouts |

You are not funded yet, so the budget has to buy an evaluation **and** leave enough calendar behind it to actually collect. An evaluation that takes 25 trading days costs you 2.5 payout cycles — roughly a third of the campaign.

## 🚧 The constraint you may not have priced in

Your $150 minimum is **after** the 80% split, so the account must generate **$187.50 gross**. As a percentage that depends entirely on account size:

| Account | 3% gross | Your 80% | Profit % needed for $150 | |
|:--|--:|--:|--:|:--|
| **$5,000** | $150 | **$120** | **3.75%** | ❌ 3% does not pay out |
| $10,000 | $300 | $240 | 1.88% | ✅ |
| $20,000 | $600 | $480 | 0.94% | ✅ |
| $40,000 | $1,200 | $960 | 0.47% | ✅ |

> **On a $5K account your 3% target is unreachable as a payout.** You would be standing flat at 3% having earned nothing withdrawable, then waiting a full cycle. The breakeven account size where 3% exactly clears $150 is **$6,250**. Anything smaller and your real target is 3.75%, not 3%.

## 🛑 Should You Stand Flat At 3%?

**No.** It was dominated in every configuration tested — not just on expected value, but usually on downside too.

$10K account, planning-case edge, full campaign to 31 Dec:

| Policy after +3% banked | Mean net | p10 (bad case) | P(profit) | Account death |
|:--|--:|--:|--:|--:|
| **Stand flat** *(your proposal)* | $721 | $126 | 93.1% | 1.5% |
| Quarter size | $1,180 | $203 | 93.7% | 1.5% |
| Half size | $1,612 | $246 | 93.7% | 1.6% |
| **Keep full size** | **$2,420** | **$300** | 93.3% | 1.7% |

*(1.5% risk. At 1.0% the ordering is identical; standing flat returns $384 against $1,187 for trading on.)*

### Why standing flat feels safe but isn't

You told me your drawdown is **static from the initial balance**. That single fact settles the question:

```
        equity
  +3%   ████████████████  ← you are here, payout banked
                          
   0%   ────────────────  starting balance
                          
  -6%   ════════════════  drawdown floor  ← FIXED. does not rise with profit
```

Banked profit becomes **buffer**, not exposure. At +3% you are 9% above the floor instead of 6%. Standing flat protects a payout that was never seriously at risk — the per-cycle account death rate at your sizing is **1.5–1.7%** — while forfeiting 8–10 days of positive-expectancy trading.

Dropping back under 3% does not destroy the money either. Profit stays in the account and carries into the next cycle, so a bad run **defers** a payout rather than deleting one. The cliff you are protecting against is much shallower than it looks.

<details>
<summary><b>Does the answer flip on a tighter drawdown?</b> — tested at 10%, 6% and 4% max DD</summary>

<br>

| Funded max DD | Best policy | Stand flat | Keep full size |
|:--|:--|--:|--:|
| 10% / 5% daily | keep full size | $721 | **$2,420** |
| 6% / 3% daily | keep full size | $693 | **$2,375** |
| 4% / 2% daily | keep full size | $656 | **$2,285** |

**No.** Trading on wins under every drawdown rule tested. Standing flat only becomes correct if your drawdown is **trailing** — where profit buys no cushion because the floor rises with you. You confirmed it is static, so trade on.

</details>

## 💰 What To Buy With $400

**$25K @ $176 is confirmed pricing.** $400 buys it **exactly twice** with $48 spare — which is precisely the condition the allocation argument turns on.

### The second attempt pays for itself on the downside alone

| Budget | Attempts | Mean net | p10 (bad case) | P(funded) |
|:--|--:|--:|--:|--:|
| $176 | 1 | $5,737 | **−$176** | 80% |
| **$400** | **2** | **$6,108** | **+$435** | **93%** |

The second copy costs **$176** and moves the bad case by **$611**. You are buying insurance priced below what it pays out.

### Every allocation $400 can buy

| Buy | Attempts | Mean net | p10 | P(funded) | P(profit) |
|:--|--:|--:|--:|--:|--:|
| 5 × $10K *(est.)* | 5 | $2,431 | $310 | 97% | 94% |
| 2 × $20K *(est.)* | 2 | $4,886 | $348 | 93% | 91% |
| **2 × $25K @ $176** | **2** | **$6,108** | **$435** | **93%** | **91%** |
| 1 × $40K *(est.)* | 1 | $9,179 | **−$282** | 80% | 79% |
| 1 × $50K *(est.)* | 1 | $11,474 | **−$352** | 80% | 79% |

*(1.5% risk, planning case. Only the $25K price is confirmed; others scaled at ~$7.04/$1K.)*

> 🎯 **Yes — start with the $25K, and treat the second $176 as committed, not spare.** The $40K and $50K have higher means and *negative* 10th percentiles: one attempt, and roughly a one-in-five chance of ending the year having spent the fee for nothing. $25K is the largest account you can afford to fail at once.

**At $25K the $150 minimum stops mattering** — it needs 0.75% profit and your 3% target pays $600 net. The $5K trap below is off the table at this size.

## 🎲 Reality Check On These Numbers

The projections swing by **10×** depending on an assumption you cannot yet verify — whether the +0.48R filtered edge is real or an artefact of having chosen the filter on this data.

| Edge assumption | Mean net ($10K, 1.0%) |
|:--|--:|
| Point estimate treated as truth *(naive)* | $3,626 |
| + estimation uncertainty | $3,771 |
| 75% of measured edge | $2,446 |
| **50% of measured edge** ← plan on this | **$1,306** |
| 25% of measured edge | $306 |
| Zero edge *(control)* | **−$79** |

Every campaign simulation draws a **bootstrap resample of your 76 trades once per run** and lives with it for the whole campaign. That is what carries estimation error into the spread — without it, a 76-trade point estimate gets treated as ground truth and the model prints fantasy.

**Plan on the half-edge row. Treat anything above it as upside.**

## ✅ Recommended Configuration

| Decision | Setting | Why |
|:--|:--|:--|
| **Instruments** | EUR/USD + GBP/USD only | 3.3× annual payout at a quarter of the blow-up risk vs all pairs |
| **Account** | **2 × $25K @ $176** | Largest you can afford to fail at once; retry beats size on a 76-trade edge |
| **Risk/trade** | **1.5% flat in evaluations** — see [SYSTEM.md](SYSTEM.md) | Chosen at −3%. Costs ~6pp of eventual Phase 1 pass and ~3pp of funded-by-31-Dec against 1%. (1% was used while the account sat at −7.1%, where the gap was wider.) |
| **After +3%** | **Keep trading full size** | Dominates standing flat on mean, median and p10 |
| **Withdrawals** | Leave ~2% in the account | Nearly doubles annual payout and halves death rate vs withdrawing everything |
| **Daily cap** | 3 trades, stop at −2R | Costs nothing in expectancy, removes daily-limit busts |
| **Never** | Raise risk after a winning week | Exactly what preceded the −$201 drawdown in account B |

<details>
<summary><b>⚠️ Why 1.5% here contradicts the 0.5% in the analysis above</b></summary>

<br>

They answer different questions. **0.5% maximises probability of passing** with unlimited time. **1.5% maximises expected cash against a fixed deadline**, because at 1.0% you frequently *time out* — you never reach the 8% target before December, and a evaluation that never finishes pays exactly nothing.

This is a deadline artefact, not a change of view on sizing. It is only defensible because:
- you are on **static** drawdown, so profit builds real buffer
- you are trading the **filtered** set, where 1.5% survives
- the campaign **ends** on 31 Dec — there is no long run to be ruined in

**If you extend past December, drop back to 0.75–1.0%.** At 1.5% the annual account-death rate is 25–32%; that is survivable for one 4-month sprint and not survivable as a career.

</details>

## 🛑 The Spending Cap — revised 29 Sep

> ⚠️ **The earlier "3 attempts / $528" cap is withdrawn.** It compared the fourth attempt's median gain against its $176 fee when that fee had already been subtracted, and it averaged over the whole campaign instead of asking what is true at the moment you have actually failed. It also allowed no chance of a negative edge, and assumed a 1-step evaluation with 84 days left.

Recomputed for the real decision point — one more **$25K 2-step** attempt at **$176**, **63 trading days** left, belief updated for the failures so far, 15% prior weight on a negative edge:

| Failures so far | P(just lose the fee) | Median | Mean | P(profit) |
|--:|--:|--:|--:|--:|
| 0 | 59% | −$176 | $3,421 | 41% |
| 1 | **70%** | −$176 | $2,064 | **30%** |
| 2 | 75% | −$176 | $1,459 | 25% |
| 3 | 81% | −$176 | $976 | 19% |

**Every further attempt is more likely than not to cost exactly its fee.** The average stays positive only because the structure caps your loss at the fee while leaving the upside open — a minority of runs pay well. That is a lottery ticket with positive expectancy, not a bet that usually pays.

The calendar is *not* the driver: moving the same attempt to January (125 days of runway) raises the mean but leaves P(profit) unchanged at ~30%. What moves it is what a failure implies about the edge.

### Rescue before replacing

A live account is already paid for. When the edge is positive, smaller size raises the chance of reaching the target before the floor — it only costs time; with no edge, size barely matters. Phase-1 evaluation, planning edge:

| Now at | Flat 1.5% | Flat 0.5% | **Ladder** |
|:--|--:|--:|--:|
| −4% | 59% pass · 59% by 31 Dec | 77% · 58% | **73% · 67%** |
| −6% | 47% · 47% | 69% · 50% | **66% · 60%** |
| −8% | 34% · 34% | 51% · 37% | **49% · 43%** |

**Ladder:** 0.5% below −3%, 1.0% from −3% to breakeven, 1.5% once in profit. Best odds of passing *by the deadline* in every row, and it does not cost anything if the edge is absent.

### The rule now

1. **Do not buy a replacement while the current account is alive.** Ladder it.
2. Its outcome is free evidence. If it dies *while following the ladder*, stop buying for 2026.
3. If you buy anyway, that is a legitimate positive-EV choice — but set the dollar limit before the account dies, and only spend money you would not miss.

Reproduce: `python3 src/rescue.py`

## 📆 Execution Sequence

```mermaid
flowchart LR
    A["Sep 6<br/>$320 budget"] --> B["Buy largest account<br/>affordable TWICE"]
    B --> C{"Evaluation<br/>8% target<br/>1.5% risk<br/>EU + GU only"}
    C -->|"pass<br/>median ~8-15 td"| D["Funded"]
    C -->|"fail or 25 td elapsed"| E["Re-buy once"]
    E --> C
    D --> F["Trade full cycles<br/>NO standing flat"]
    F --> G["Every 14 days:<br/>withdraw above 2% buffer"]
    G --> F
    G --> H["Dec 31<br/>planning case ~$4.9K<br/>on 2x $20K"]

    style A fill:#12283d,stroke:#1f6feb,color:#f0f6fc
    style D fill:#1b3a2a,stroke:#2ea043,color:#f0f6fc
    style H fill:#1b3a2a,stroke:#2ea043,color:#f0f6fc
    style E fill:#3d2b1f,stroke:#d29922,color:#f0f6fc
```

**Abandon rule:** if an evaluation has not passed within **25 trading days**, re-buy rather than grinding on. Against a fixed deadline a slow pass costs the same as a failed one — it eats the cycles the payouts need.

## ⚠️ What Would Change This Answer

| If… | Then |
|:--|:--|
| Drawdown turns out to be **trailing** | Standing flat becomes correct — profit buys no cushion |
| Your $25K is a **two-step** evaluation | Same plan, worse odds ($5,088, 88% funded). Apply the 25-day abandon rule to *each* step |
| Real prices differ from the placeholders | Re-run `python3 src/plan.py` with actual figures |
| The edge is nearer the **quarter** case | The campaign is roughly break-even; do not add capital |
| You extend past **31 Dec** | Drop to 0.75–1.0% risk — 1.5% is a sprint setting only |

---

## ⚠️ Limitations

- **118 unique signals is a small sample.** ~299 are needed for 80% power at the observed effect size. Every conclusion here is provisional.
- **3.5 months, one regime.** April–July 2025 was broadly USD-weak, and the book is 58% long. The short side is untested in a favourable environment.
- **Filters are partly in-sample.** They survived a walk-forward split, but that split has only 59 trades per side.
- **Account size is inferred** from loss clustering, not stated. The percentage figures depend on it.
- **Prop firm rules are modelled generically.** The three rule sets bracket common configurations; verify your program's actual daily limit, drawdown basis (static vs trailing), and target before acting.
- **No slippage or spread widening beyond what is already in the fills.** Live execution during news can be worse.
- **Evaluation prices are placeholders.** `src/plan.py` ships with estimated figures; substitute The5ers' real pricing before acting. The ranking logic survives, the dollar amounts do not.
- **Evaluation and funded rule sets are assumed**, not confirmed: 8% single-step target, 5% daily / 10% max drawdown, static basis. Sensitivity to the funded drawdown is tested at 10%, 6% and 4% and the stopping conclusion holds throughout, but verify your program's actual numbers.
- **The campaign model assumes ~1.65 trades/day on EU+GU**, taken from the filtered history. Trading more frequently than that raises daily-limit exposure beyond what is modelled.
- **1.5% risk is a deadline-specific recommendation.** It is not a sustainable long-run setting: annual account-death rate at that sizing is 25-32%.
- **Edge scenarios shift the mean, not the scale.** A weaker edge is modelled as the same trade-size distribution with a worse average. An earlier version multiplied R by the haircut, which shrank volatility alongside the edge and made weak-edge worlds look materially safer than they are; the p10 figures moved substantially when this was corrected.
- **The prior over edge scenarios (20/35/30/15) is a judgement call**, not a measurement. The three-attempt cap holds under priors from 20/35/30/15 through 5/15/35/45.

---

## 🔧 Reproducing This

```bash
python3 tests/test_model.py        # verify P&L model against broker figures
python3 src/report.py             # regenerate results.json  (edge analysis)
python3 src/plan.py --print       # regenerate plan_results.json  (campaign plan)
python3 src/analyze.py            # raw analysis dump
```

Edit `PRICES`, `BUDGET`, `RULES` and `DEADLINE` at the top of `src/plan.py` to re-run the campaign against your real numbers.

| File | Purpose |
|:--|:--|
| `src/instruments.py` | Contract specs, pip values, planned-risk calculation |
| `src/loader.py` | CSV parsing and normalisation |
| `src/stats.py` | t-tests, bootstrap CIs, drawdown, Kelly, SQN — no dependencies |
| `src/montecarlo.py` | Prop-firm rule simulation with guardrails |
| `src/payout_cycle.py` | Payout-cycle stopping policies and buffer retention |
| `src/allocation.py` | End-to-end budget → deadline campaign, with edge uncertainty |
| `src/plan.py` | Builds `plan_results.json` — the $320 campaign |
| `src/stoprule.py` | Bayesian update and campaign-level stop analysis (superseded for the live decision by `rescue.py`) |
| `src/rescue.py` | Rescue sizing for a drawn-down account, and the conditional value of one more attempt |
| `src/system.py` | The rule set, ladder sizing, lot calculator, two-phase rescue odds, and plan-compliance audit |
| `src/plans.py` | FundingPips plan comparison with daily-limit breaches, no-trade days, and a win-rate edge model |
| `src/allplans.py` | Every FundingPips model (incl. 1-Step and Zero) at its own best risk, with trailing drawdown, consistency and profitable-day rules |
| `data/fundingpips_25k_phase1.csv` | FundingPips $25K Phase 1 trades, 10–29 Sep 2026 |
| `SYSTEM.md` | **The trading rulebook** |
| `NO_EDGE.md` | Which challenge and what risk when no edge is proven — no trade data used |
| `src/noedge.py` | Generic no-edge trader: challenge comparison, costs, risk under edge uncertainty, updating on a breach |
| `src/funded.py` | Breach odds and payouts on a funded account from the rule-fitting history, by risk, edge and payout buffer |
| `src/breakout.py` | Breakout crypto 1-Step plans under the same trade history: plan comparison, risk, buffer and cost sensitivity |
| `src/fp_dec.py` | FundingPips $25K line-up of 7 Dec 2026 (incl. Lite plans) under the same trade history |
| `ui/planner.html`, `src/build_ui.py` | The planner page and its build step; output is `docs/index.html` |
| `tests/test_ui.mjs` | Runs the page's simulation under Node and checks it against the Python model |
| `campaign-brief.html` | Standalone visual brief — charts + full write-up ([published](https://claude.ai/code/artifact/df5b5c00-30f6-440c-81af-22330ff3dc7d)) |
| `src/analyze.py` | Edge, segmentation, regime detection, dedup |
| `src/report.py` | Builds `results.json` |
| `tests/test_model.py` | Reconciliation and primitive checks |

Pure Python 3 standard library. No dependencies.

---

<div align="center">

### Bottom line

**The edge is probably real and it lives in EUR/USD and GBP/USD.**
**Do not stand flat at 3% — your drawdown is static, so banked profit is buffer, not exposure.**
**Buy an account you can afford to fail at twice, and plan on half the measured edge.**

<sub>Analysis is descriptive, not financial advice. Past results do not guarantee future performance.</sub>

</div>
