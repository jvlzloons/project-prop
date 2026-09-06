"""Contract specs and pip/point valuation for the instruments traded in the dataset.

Everything here is verified against the broker's own profit_and_loss column
(see tests/test_instruments.py) rather than assumed, because the whole EV
analysis is only as good as the risk denominator.
"""

# contract_size = units per 1.0 lot, tick = price increment of one "pip"
SPECS = {
    "EURUSD": {"contract": 100_000, "pip": 0.0001, "quote": "USD"},
    "GBPUSD": {"contract": 100_000, "pip": 0.0001, "quote": "USD"},
    "AUDUSD": {"contract": 100_000, "pip": 0.0001, "quote": "USD"},
    "NZDUSD": {"contract": 100_000, "pip": 0.0001, "quote": "USD"},
    "USDCAD": {"contract": 100_000, "pip": 0.0001, "quote": "CAD"},
    "USDJPY": {"contract": 100_000, "pip": 0.01, "quote": "JPY"},
    "XAGUSD": {"contract": 5_000, "pip": 0.01, "quote": "USD"},
}


def pip_value(symbol, lots, price):
    """USD value of one pip for `lots` of `symbol`, priced at `price`.

    For USD-quoted pairs this is constant; for USD-base pairs (USDCAD, USDJPY)
    the pip is denominated in the quote currency and must be divided by the rate.
    """
    spec = SPECS[symbol]
    raw = spec["pip"] * spec["contract"] * lots
    if spec["quote"] == "USD":
        return raw
    return raw / price


def gross_pnl(symbol, side, entry, exit_, lots):
    """Broker-equivalent gross P&L in USD, before fees and swap."""
    spec = SPECS[symbol]
    move = (exit_ - entry) if side.lower() == "buy" else (entry - exit_)
    pips = move / spec["pip"]
    return pips * pip_value(symbol, lots, exit_)


def planned_risk(symbol, side, entry, stop_loss, lots):
    """USD at risk if the trade had been stopped exactly at its stop-loss.

    This is the R denominator. Returns None when the row carries no usable
    stop (a 0.0 placeholder, or a stop on the wrong side of entry).
    """
    if not stop_loss or stop_loss <= 0:
        return None
    spec = SPECS[symbol]
    if side.lower() == "buy":
        distance = entry - stop_loss
    else:
        distance = stop_loss - entry
    if distance <= 0:
        return None  # stop at/through entry: breakeven or trailed, no initial risk
    pips = distance / spec["pip"]
    return pips * pip_value(symbol, lots, entry)
