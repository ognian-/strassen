"""Replay each actual bill at legal and illegal starts on the five-job alphabet."""

from itertools import permutations

from ._write import emit
from .choicespublic import fail, past


def actual(Q):
    P = list(permutations(range(5)))
    W = Q["w"]
    G = (1 << 24) - 1
    A = [
        [
            sum(
                1 << j
                for j, y in enumerate(P)
                if all(
                    a == b or (l <= a <= r and l <= b <= r and abs(a - b) <= d)
                    for a, b in zip(x, y)
                )
            )
            for x in P
        ]
        for l, r, d in W
    ]
    F = P, G, W, A, None
    return F


def run():
    Q = past(65, "choicespublic")
    F = actual(Q)
    bans = Q["big"][3]
    misses = sorted({y for x, y in bans})
    actual_bans = bans + [(i, j) for j in misses for i in range(24) if i != j]
    stronger = bans + [(i, j) for j in range(24) for i in range(24) if i != j]

    def tests(b):
        return [fail(F, b, w)[0] for w, n in Q["big"][0]]

    out = [tests(actual_bans), tests(stronger)]
    new = [1, 19, 16, 19, 0, 1, 3, 2, 0, 19, 3, 2, 0, 3, 6, 5]
    after = [fail(F, v, new) for v in [bans, actual_bans, stronger]]
    assert min(t for t, _ in after) > 0
    print([x[0] for x in after], flush=True)
    return {"before": out, "word": new, "after": after}


if __name__ == "__main__":
    emit(run)
