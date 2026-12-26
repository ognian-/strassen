"""What a disclosed positive endpoint buys, with the weight retained."""

from ._prioritysets import build
from ._rootprices import compare, statistics, table
from .rootprices import PAIRS


def run(times, inputs):
    results = []
    with build("rootprices") as exe:
        for n in range(1, 17):
            data = table(exe, n, public=True)
            diffs = compare(data, PAIRS)
            for _a, _b, hist, *_ in diffs:
                assert all(min(u, v) >= 0 for u, v, _ in hist)
            results.append([n, statistics(data, True), diffs])
    return {"byLength": results}
