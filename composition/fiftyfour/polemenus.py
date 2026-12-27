"""Any number of named registers under the same dyadic price."""

from ..fortyseven.common import get
from ._cutproof import search
from ._principal import SENSORS, lists
from .polecuts import labels


def run(times, inputs):
    result = []
    for r in get("polecuts", inputs)["trials"]:
        n = r["n"]
        X = lists(n)
        words = [labels(X, j, k)[0] for j, k in SENSORS]
        opt, policies = search(words, r["cheapest"])
        result.append({"n": n, "best": opt, "panels": policies})
    return {"results": result}
