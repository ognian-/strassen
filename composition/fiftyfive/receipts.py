"""Price named and current answers at the second reset of Game 14."""

from collections import Counter
from time import perf_counter

from ..fiftyfour._warmplans import source
from ._receiptcheck import full, replay, restricted


def run(times, inputs):
    t0 = perf_counter()
    game, seq = source()
    stats, plans = full(game)
    times["full"] = perf_counter() - t0
    data = {}
    for k in ("fixed", "drop", "groups", "full"):
        t0 = perf_counter()
        Z = plans if k == "full" else restricted(game, seq, k)
        R = Counter()
        for row in Z:
            result, deals = replay(game, row[-1])
            assert result == row[:-1]
            R.update(deals)
        data[k] = {"plans": Z, "slots": sorted(R.items())}
        times[k + "_check"] = perf_counter() - t0
    return {"stats": stats, "rules": data}
