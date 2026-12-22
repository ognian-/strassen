from .common import get, past
from itertools import combinations_with_replacement, product


def run(times, inputs):
    rotations = past(34, "knots")["rotations"]
    menu = get("knots")["readers"]
    trials = []
    for (a, *_), (b, *_) in combinations_with_replacement(menu, 2):
        pairs = []
        for fixed in [True, False]:
            L, R = [
                {
                    (dict(first[i])[a], dict(last[i])[b])
                    for first in rotations
                    for last in ([first] if fixed else rotations)
                }
                for i in [0, 1]
            ]
            left, r = min(product(L, R))
            assert not (
                {x for x, y in L} & {x for x, y in R}
                or {y for x, y in L} & {y for x, y in R}
            )
            pairs.append([len(L), len(R), left, r, [left[0], r[1]]])
        trials.append([len(a) + len(b), a, b, pairs])
    return sorted(trials)
