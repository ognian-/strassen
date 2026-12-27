"""One private message before signed-site selection. Aligned, shifted and uncertain grids."""

from fractions import Fraction as Q
from functools import cache
from itertools import combinations_with_replacement, product

from ..fiftyfour.phaseflags import ACTIONS
from ..fiftyfour.phaseinputs import partitions, price
from ..fortyseven.common import past


def grid(n, a, b):
    # With both offsets at least -1 an empty feasible cell first occurs at a=b=-1.
    assert n > 0 and min(a, b) >= -1
    w = a + b + 2
    if not w:
        return None
    q = (n + w - 1) // w
    tied = n - (q - 1) * w <= max(a, b) + 1
    return q, q + int(not tied)


def directional(X, Y, M):
    a, b = X
    c, d = Y
    values = [Q(b - a, 2 * M), Q(max(b - c, 0), 2 * M - 1), Q(max(d - a, 0), 2 * M - 1)]
    if M > 1:
        values.append(Q(d - c, 2 * M - 2))
    return min(values)


@cache
def rows(n):
    return tuple(sorted(set(partitions(n)), key=len))


def test(n, a, b):
    # Exhaust simultaneous reports, including noncontiguous classes.
    T = rows(n)
    low = n + 1
    best = (n + 1, n + 1)
    for X in T:
        if all(v - j <= a or j - u <= b for u, v in X for j in range(n)):
            low = min(low, len(X))
        for Y in T:
            if all(v - s <= a or t - u <= b for u, v in X for s, t in Y):
                best = min(best, tuple(sorted((len(X), len(Y)))))
    z = grid(n, a, b)
    if z is None:
        assert low == n + 1 and best[0] == n + 1
    else:
        assert low == z[0] and best == z
        # Both asymmetrical directions with the larger alphabet are feasible.
        assert any(
            len(X) == z[1]
            and len(Y) == z[0]
            and all(v - s <= a or t - u <= b for u, v in X for s, t in Y)
            for X, Y in product(T, T)
        )


def informed(n, l, u, r, scale):
    # The second observer sees the actual shift before selecting the transmitted sign.
    w = max(1 + 2 * r // scale, (r + l) // scale + (r - u) // scale + 2)
    ans = (n + w - 1) // w

    def compatible(i, k):
        if (k - i) * scale <= 2 * r:
            return True
        return not any(
            j * scale + u > i * scale + r and j * scale + l < k * scale - r
            for j in range(n)
        )

    if n <= 5:
        assert (
            min(len(X) for X in rows(n) if all(compatible(i, k) for i, k in X)) == ans
        )
    return ans


def regimes(n, l, u, scale):
    result = []
    cuts = {0}
    for i in range(-1, n + 1):
        cuts.update((scale * i - l, scale * i + u))
        if i >= 0:
            cuts.add(Q(scale * i, 2))
    for r in sorted({Q(x) for x in cuts if x >= 0}):
        a, b = (r + l) // scale, (r - u) // scale
        q = grid(n, a, b)
        revealed = informed(n, l, u, r, scale)
        if q is None:
            state = [None, None, None, revealed]
        else:
            m, p = q
            state = [m, p, 1 if m == p == 1 else 2 * m, revealed]
        if not result or result[-1][1:] != state:
            result.append([str(r / scale), *state])
        if q == (1, 1):
            break
    return result


def run(times, inputs):
    flags = past(54, "phaseflags")["proofs"]
    opt = past(54, "phasesets")["optima"]
    for i, pair in enumerate(ACTIONS):
        for j, r in enumerate(pair):
            assert flags[2 * i + j][0] == r and flags[2 * i + j][1] in opt[i][j]
        assert not set(map(tuple, opt[i][0])) & set(map(tuple, opt[i][1]))
    checks = []
    for n in range(1, 7):
        for a, b in product(range(-1, n), repeat=2):
            test(n, a, b)
        checks.append([n, (n + 1) ** 2])
    s = 0
    for X, Y in product(combinations_with_replacement(range(-1, 5), 2), repeat=2):
        for m in range(1, 8):
            assert directional(X, Y, m) == price(X, Y, m, m + 1)[0]
            s += 1
    for n in range(1, 6):
        for l, u in combinations_with_replacement(range(-4, 5), 2):
            regimes(n, l, u, 4)
    examples = [
        [l, u, regimes(11, l, u, 4)]
        for l, u in [(0, 0), (2, 2), (-1, 1), (1, 3), (-4, 4)]
    ]
    return {"grids": checks, "intervals": s, "plans": flags, "n11": examples}
