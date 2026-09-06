"""Validates the pricing model against the broker's own P&L column.

The whole EV analysis rests on the risk denominator, so this is the check
that matters: reprice every trade from entry/exit/lots and confirm it
reproduces what The5ers actually booked.

    python3 tests/test_model.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from instruments import SPECS, gross_pnl, pip_value  # noqa: E402
from loader import load  # noqa: E402
from stats import betainc, kelly_fraction, max_drawdown, t_sf  # noqa: E402

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
TOL = 0.01  # one cent


def test_pnl_reconciles():
    bad = 0
    for f in os.listdir(DATA):
        if not f.endswith(".csv"):
            continue
        for t in load(os.path.join(DATA, f)):
            modelled = t["modelled_gross"] + t["fee"] + t["swap"]
            if abs(modelled - t["pnl"]) > TOL:
                print("  FAIL %s %s modelled=%.2f broker=%.2f" % (t["trade_id"], t["symbol"], modelled, t["pnl"]))
                bad += 1
    assert bad == 0, "%d trades failed to reconcile" % bad
    print("PASS  every trade reprices to within $%.2f of the broker's figure" % TOL)


def test_pip_values():
    # USD-quoted major: $10/pip per standard lot
    assert abs(pip_value("EURUSD", 1.0, 1.10) - 10.0) < 1e-9
    # USD-base: pip is in the quote currency, so divide by the rate
    assert abs(pip_value("USDCAD", 1.0, 1.38) - 10.0 / 1.38) < 1e-9
    # silver: 5,000 oz contract, $0.01 tick
    assert abs(pip_value("XAGUSD", 1.0, 30.0) - 50.0) < 1e-9
    print("PASS  pip values correct for USD-quote, USD-base and metals")


def test_direction():
    # a short that falls is a winner; a long that falls is a loser
    assert gross_pnl("EURUSD", "Sell", 1.1000, 1.0900, 1.0) > 0
    assert gross_pnl("EURUSD", "Buy", 1.1000, 1.0900, 1.0) < 0
    print("PASS  P&L sign follows trade direction")


def test_stats_primitives():
    assert abs(betainc(2, 3, 0.5) - 0.6875) < 1e-9
    assert abs(t_sf(0.0, 10) - 0.5) < 1e-9
    assert 0.02 < t_sf(2.228, 10) < 0.03          # 10 df, two-sided 5% crit value
    dd, _, _ = max_drawdown([1.0, -3.0, 1.0])
    assert abs(dd - 3.0) < 1e-9
    assert abs(kelly_fraction(0.5, 1.0) - 0.0) < 1e-9   # coin flip, even money: bet nothing
    print("PASS  statistical primitives match known values")


def test_specs_cover_dataset():
    seen = set()
    for f in os.listdir(DATA):
        if f.endswith(".csv"):
            seen |= {t["symbol"] for t in load(os.path.join(DATA, f))}
    missing = seen - set(SPECS)
    assert not missing, "no contract spec for %s" % missing
    print("PASS  contract specs cover all %d instruments in the data" % len(seen))


if __name__ == "__main__":
    for fn in (test_pip_values, test_direction, test_stats_primitives,
               test_specs_cover_dataset, test_pnl_reconciles):
        fn()
    print("\nall checks passed")
