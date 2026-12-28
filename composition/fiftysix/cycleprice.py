"""Reconstruct the improved unseeded register on all continuation edges."""

from ..fiftyfive import fourthlight as lv
from ..fortyseven.common import get, past

REQUIRES = ("relay",)


def run(times, inputs):
    panel = get("relay", inputs)
    moves = panel["cycles"]["prefix"][0]
    g = lv.extend()
    E = lv.Extension(g)
    D = lv.fresh(g) | moves[-1]
    result = lv.certify(g, E.solve(D, 19, True), 19)
    assert result["total"] == moves[4] == 14105
    old = past(55, "fourthlight")["new"]
    changes = [s for s in E.new if old["codes"][s] != result["codes"][s]]
    assert result["steps"] == old["steps"]
    return {"proof": result, "late": changes, "gain": old["total"] - result["total"]}
