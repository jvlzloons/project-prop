// Runs the planner's simulation block under Node and checks it against the Python model's figures.
import { readFileSync } from "node:fs";
const html = readFileSync(new URL("../docs/index.html", import.meta.url), "utf8");
const data = JSON.parse(html.match(/const DATA = (\{.*?\});/s)[1]);
const sim = html.match(/\/\/ <sim>[^\n]*\n([\s\S]*?)\/\/ <\/sim>/)[1];
const { simulate, EDGES, extraCost } = new Function(sim + "; return { simulate, EDGES, extraCost };")();

// $100K at $412.62, then a $50K at $269; 2% daily 1-Step Flex, 1% / 0.5% risk, two-loss stop, +0.03R cost.
// (At 1% the 2% daily limit already ends the day after one full loss; the stop matters once funded.)
const cfg = { accounts: [{ price: 412.62, size: 100000 }, { price: 269, size: 50000 }], onFail: "backup", budget: 700,
  targets: [0.12], dd: 0.12, daily: 0.02, split: 0.8, cycle: 10, riskEval: 0.01, riskFunded: 0.005, lossStop: 2,
  buffer: 0, cost: 0.03, days: 250, sims: 6000, seed: 11 };
// Python (src model, same settings): no payout / ends ahead
const expected = { half: [0.20, 0.79], quarter: [0.36, 0.63], barely: [0.49, 0.50], none: [0.57, 0.42] };
let failed = 0;
for (const e of EDGES) {
  const r = simulate(cfg, e.f, data);
  const exp = expected[e.key];
  const ok = !exp || (Math.abs(r.pNoPayout - exp[0]) <= 0.04 && Math.abs(r.pAhead - exp[1]) <= 0.04);
  if (!ok) failed++;
  console.log(`${ok ? "PASS" : "FAIL"}  ${e.name.padEnd(22)} no payout ${(r.pNoPayout * 100).toFixed(0)}%  ahead ${(r.pAhead * 100).toFixed(0)}%` +
    `  median ${Math.round(r.median)}  first pass ${(r.pFirstPass * 100).toFixed(0)}%` + (exp ? `  (python ${Math.round(exp[0] * 100)}% / ${Math.round(exp[1] * 100)}%)` : ""));
}
console.log("extra cost at $5, 8 pips:", extraCost(5, 8).toFixed(3));
if (failed) { console.error(failed + " check(s) failed"); process.exit(1); }
console.log("all checks passed");
