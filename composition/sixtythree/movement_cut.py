"""One unmarked position on a long line, including a larger outside class."""

from collections import Counter
from math import comb

from ..sixtyone import movement_anchor as old
from ..sixtyone.movement_sites import boards, decode
from ._write import emit


def recover(rows):
    n = len(rows)
    counts = Counter((d, n - s) for d, s in rows)
    tags = {r for (d, r), count in counts.items() if count % r}
    if tags:
        assert len(tags) == 1
        return tags.pop(), "remainder"
    big = sorted({r for d, r in counts if r > 1})
    assert 1 <= len(big) <= 2
    if len(big) == 1:
        return big[0], "alone"
    a, b = big
    assert max(d for d, r in counts if r == b) == min(d for d, r in counts if r == b)
    if max(d for d, r in counts if r == b) > comb(n - b, 2):
        return b, "upper"
    return a, "lower"


def pair(a, b, q):
    # All a left lights use [1,a−1]. The q right copies alone
    # can fill the q−1 rightmost positions.
    assert a >= 3 and b - q >= 2 and q >= 1
    n = a + b
    jobs = [(1, a - 1)] * a + [(a - 1, n - 2 - q)] * (b - q) + [(a - 1, n - 3)] * q
    data = old.check(jobs)
    assert len(data[2]) == 2 and data[1][-1] == 0
    return data


def verify(data):
    _, model, panels = data
    proof = []
    for cut, _, mass, rows, _ in panels:
        h, mode = recover(rows)
        assert h == mass and decode(old.anchored(rows, h)[0]) == model
        proof.append([cut, h, mode, Counter((d, len(rows) - s) for d, s in rows)])
    return proof


def run():
    tally = Counter()
    census = Counter()
    for jobs in boards(3):
        data = old.check(jobs)
        if data:
            cases = verify(data)
            census[len(cases)] += 1
            tally.update(u[2] for u in cases)
    controls = []
    for a, b, q in [(3, 3, 1), (3, 7, 5), (5, 5, 3), (3, 5, 3)]:
        data = pair(a, b, q)
        controls.append(
            [
                [a, b, q],
                data[1],
                [[c, h, m, sorted(d.items())] for c, h, m, d in verify(data)],
            ]
        )
    for h in (1, 2, 7):
        jobs = [(1, 1)] * 2 + [(h + 1, h + 1)] * 2 + [(1, h + 1)] * h
        assert {w[2] for w in verify(old.check(jobs))} == {"remainder"}
    return {
        "boards": sorted(census.items()),
        "rules": sorted(tally.items()),
        "disjoint": controls,
        "shared": [1, 2, 7],
    }


if __name__ == "__main__":
    emit(run)
