"""Load and normalise The5ers trade exports."""

import csv
import os
from datetime import datetime

from instruments import gross_pnl, planned_risk


def _f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def load(path, account=None):
    """Parse one export into a list of trade dicts, sorted by close time."""
    account = account or os.path.basename(path).split("_")[1]
    trades = []
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            if not row.get("trade_id"):
                continue
            sym, side = row["symbol"], row["side"]
            entry, exit_ = _f(row["entry"]), _f(row["exit"])
            lots, sl = _f(row["quantity"]), _f(row["stop_loss"])
            pnl = _f(row["profit_and_loss"])
            risk = planned_risk(sym, side, entry, sl, lots)
            trades.append({
                "account": account,
                "trade_id": row["trade_id"],
                "symbol": sym,
                "side": side,
                "entry": entry,
                "exit": exit_,
                "stop_loss": sl,
                "take_profit": _f(row["take_profit"]),
                "lots": lots,
                "fee": _f(row["fee"]),
                "swap": _f(row["swap"]),
                "pnl": pnl,
                "result": row["result"],
                "opened": datetime.fromisoformat(row["open_date_utc"].replace("Z", "+00:00")),
                "closed": datetime.fromisoformat(row["close_date_utc"].replace("Z", "+00:00")),
                "modelled_gross": gross_pnl(sym, side, entry, exit_, lots),
                "planned_risk": risk,
                "R": (pnl / risk) if risk else None,
            })
    trades.sort(key=lambda t: t["closed"])
    return trades
