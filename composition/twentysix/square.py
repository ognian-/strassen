"""Seven by nine. The four-pair test needs only symbolic signs, no coefficient bound."""

from collections import Counter
from itertools import combinations, permutations
from ..twentyfive.square import verify, controls
from .common import get


def columns(left, right):
    # The first row pair is at the two origins. Encode ±t by ±2.
    for a in range(1, 8):
        signs = [(-1) ** ((a & i).bit_count()) for i in left]
        cross = [(a & (i ^ j)).bit_count() % 2 for i, j in zip(left, right)]
        for b in (0, 1):
            yield tuple(s * (1 + (c ^ b)) for s, c in zip(signs, cross))


def viable(v, w):
    pairs = set(zip(v, w))
    return len(pairs) == len(set(v)) == len(set(w)) and not any(
        (-x, -y) in pairs for x, y in pairs
    )


def balanced(v):
    return not sum(x for x in v if abs(x) == 1) and not sum(x for x in v if abs(x) == 2)


def run(times, inputs):
    prev = get("square")
    verify(prev)
    assert controls() == prev["controls"]
    stats = Counter()
    residual = []
    for a in combinations(range(1, 8), 3):
        for b in permutations(range(1, 8), 3):
            c = list(columns((0, *a), (0, *b)))
            partners = [
                sum(1 << j for j, w in enumerate(c) if i != j and viable(v, w))
                for i, v in enumerate(c)
            ]
            stats[partners.count(0)] += 1
            if all(partners):
                zeros = [i for i, v in enumerate(c) if balanced(v)]
                assert len(zeros) > 7
                residual.append([a, b, partners, zeros])
    assert sum(stats.values()) == 7350 and len(residual) == 14
    # Residual equal-sign cases after at least two singleton rows.
    sizes = {}
    for k, n in [(9, 16), (7, 11)]:
        out = []
        for s in range(2, k + 1):
            d = max(0, 3 * k - n - 2 * s)
            if s + 2 * d <= 8:
                assert s >= 5 or (k == 7 and s == 4)
                out.append([s, d])
        sizes[k] = out
    return dict(
        control=prev["totals"],
        identities=len(prev["identities"]),
        equal=sizes,
        isolated=stats,
        remaining=residual,
    )
