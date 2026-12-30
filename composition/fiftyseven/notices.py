"""An initial message, followed by full disclosure after k purchases."""

from ._notices import certify
from .contextdate import SETS, costs, price


def run(times, inputs):
    table = {s: costs(s) for s in SETS}
    for s, row in table.items():
        assert all(price(s, p) == row[p] for p in SETS)
    return {"minimum_prefix_menus": certify(table)}
