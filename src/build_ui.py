"""Build the planner page.

ui/planner.html is the page without a document shell; this injects the trade
population the simulation draws from and writes docs/index.html, which GitHub
Pages can serve from the /docs folder. With a path argument it also writes the
shell-less version (the form a claude.ai artifact takes).
"""

import json
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(__file__))
from funded import rule_population  # noqa: E402
from plans import P_TRADE_DAY  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
SHELL = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
</head>
<body style="margin:0">
%s
</body>
</html>
"""


def build():
    pop, tpd = rule_population()
    data = {"pop": [round(r, 3) for r in pop], "tpd": tpd, "pTradeDay": P_TRADE_DAY,
            "perWeekday": round(P_TRADE_DAY * statistics.mean(tpd), 2)}
    page = open(os.path.join(ROOT, "ui", "planner.html")).read()
    assert "/*DATA*/null" in page
    return page.replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))


if __name__ == "__main__":
    page = build()
    out = os.path.join(ROOT, "docs")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "index.html"), "w") as fh:
        fh.write(SHELL % page)
    open(os.path.join(out, ".nojekyll"), "w").close()
    print("wrote docs/index.html")
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w") as fh:
            fh.write(page)
        print("wrote", sys.argv[1])
