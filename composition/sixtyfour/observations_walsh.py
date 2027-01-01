"""Leading ternary signs cannot meet the other disjoint supports under a deficit."""

from functools import lru_cache
from itertools import combinations as choose
from itertools import product

from ._write import emit


def score(r, t):
    i, j, g, h = r
    a, b, s, u = t

    def w(i, j):
        return 1 - 2 * ((i & j).bit_count() % 2)

    return ((s * w(a, i) + u * w(b, i)) * g + (s * w(a, j) + u * w(b, j)) * h) % 3


def candidates(lower):
    allpairs = [
        (i, j, a, b)
        for i, j in choose(range(16), 2)
        for a, b in product([1, -1], repeat=2)
    ]
    C = [t for t in allpairs if all(set(t[:2]).isdisjoint(x[:2]) for x in lower)]
    R = []
    for r in allpairs:
        i, j = r[:2]
        if any(
            ((a ^ b) & (i ^ j)).bit_count() % 2 or score(r, t)
            for t in lower
            for a, b, *_ in [t]
        ):
            continue
        R.append(
            (
                r,
                (1 << i) + (1 << j),
                sum((score(r, t) == 1) << k for k, t in enumerate(C)),
            )
        )
    return R, C


def test(lower):
    need = 7 - len(lower)
    R, C = candidates(lower)
    neighbors = [
        sum((a in (i, j) or b in (i, j)) << j0 for j0, (a, b, _, _) in enumerate(C))
        for i, j, *_ in C
    ]

    @lru_cache(None)
    def yes(m, k):
        if not k:
            return True
        while m.bit_count() >= k:
            h = m.bit_length() - 1
            if yes(m & ~neighbors[h], k - 1):
                return True
            m ^= 1 << h
        return False

    calls = [0] * (need + 1)
    masks = set()

    def dfs(d, mask, W):
        calls[d] += 1
        if d == need:
            masks.add(mask)
            return
        for k, (_, v, w) in enumerate(W):
            if (mask & w).bit_count() < need:
                continue
            dfs(d + 1, mask & w, [a for a in W[k + 1 :] if not v & a[1]])

    # Translate one odd row by the subgroup annihilating the lower directions.
    independent = lower[-1][0] == 4
    anchors = []
    for r, v, w in R:
        i, j, s, _u = r
        if i not in ([1, 3] if independent else [1]) or s != 1:
            continue
        if j >= 4 and len(lower) == 1:
            continue
        anchors.append(r)
        dfs(1, w, [a for a in R if not v & a[1]])
    assert anchors and not any(yes(m, need) for m in sorted(masks))
    return {
        "lower": lower,
        "need": need,
        "anchors": anchors,
        "rows": len(R),
        "columns": len(C),
        "visits": calls,
        "masks": len(masks),
        "wins": 0,
    }


def run():
    return [
        test([(0, 1, 1, -1), *A])
        for A in [[], [(2, 3, 1, 1)], [(2, 3, 1, -1)], [(4, 6, 1, -1)]]
    ]


if __name__ == "__main__":
    emit(run)
