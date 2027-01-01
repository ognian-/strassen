"""Anonymous one-loss menus, with or without a phase separator."""

from collections import deque
from itertools import combinations, permutations, product

from ..sixtyfour.horizons_delay import paley
from ._write import emit


def hidden(a, b):
    v = sum(x != y for x, y in zip(a, b, strict=True))
    h = 0
    for A, B in ((a, b), (b, a)):
        g = 0
        for i, (x, y) in enumerate(zip(A, B, strict=True)):
            z = int(x != y)
            h = max(h, g + z)
            if i + 1 < len(A):
                g = max(0, g + (2 * z - 1) * (A[i + 1] != x))
    return v - h


def test(s):
    # All three balanced cuts are needed as soon as m>=2.
    single = [(), (1,), (1, 2), (1, 2, 4, 8), (0,)][s]

    def slack(i, j):
        if not s:
            return int(i // 2 != j // 2)
        if s == 1:
            return int(i == 0 or j == 0)
        if s == 2:
            return 2 * int(max(i, j) < 2)
        return 0

    pairs = list(permutations(range(4), 2))
    lim = [slack(i, j) + 1 for i, j in pairs]
    Q = deque([(0, tuple([0] * 12), 0, single)])
    visited = set()
    while Q:
        p, z, seen, left = Q.popleft()
        assert seen != 7 or left
        for v in (3, 5, 9, *left):
            for a in [v, 15 - v]:
                Z = []
                for g, (i, j), l in zip(z, pairs, lim, strict=True):
                    h = max(
                        0,
                        g
                        + (1 if (p >> i ^ p >> j) & 1 else -1)
                        * ((a >> i ^ p >> i) & 1),
                    )
                    if h + ((a >> i ^ a >> j) & 1) > l:
                        break
                    Z.append(h)
                else:
                    state = (
                        a,
                        tuple(Z),
                        seen | (1 << (3, 5, 9).index(v) if v in (3, 5, 9) else 0),
                        tuple(x for x in left if x != v),
                    )
                    if state not in visited:
                        visited.add(state)
                        Q.append(state)
    return len(visited)


def prefix(m, e):
    r = (m + 1 + e) // 2
    s = m + 1 + e - r
    central = r - 1 - e
    c = m - 1
    q = min(r, s, central, c - central) // 3
    assert q >= 0

    def w(x, h):
        return "".join(str((x & k).bit_count() % 2) * h for k in (1, 2, 3))

    def varies(x, t, n):
        return (
            w(x, q)
            + w(x, q).translate(str.maketrans("01", "10"))
            + "1" * (t - 3 * q)
            + "0" * (n - t - 3 * q)
        )

    X = [varies(x, r, 2 * r) + "0" * (c + 2 * s) for x in range(4)]
    Y = ["1" * (2 * r + c) + varies(x, s, 2 * s) for x in range(4)]
    Z = ["0" * (2 * r) + varies(x, central, c) + "1" * (2 * s) for x in range(4)]
    return X + Y + Z, [w(x, m + 3 - 2 * q) for x in range(4)] * 3


def construction(d, x):
    D = d + 1
    m, e = divmod(D, 2)
    j = min(max(0, (x - 11) // 2), (m - 2) // 3)
    P, S = prefix(m - 3 * j, e)
    H = paley(11)
    E = x - 2 * j - (11 if j else 0)
    P = [
        p + "".join(str(v) * (j + 1) for v in row if j) + "0" * E
        for p, row in zip(P, H, strict=True)
    ]
    c = min(
        hidden(P[i], P[k]) for i, k in combinations(range(12), 2) if i // 4 != k // 4
    )
    t = min(
        hidden(P[i] + S[i], P[k] + S[k])
        for i, k in combinations(range(12), 2)
        if i // 4 == k // 4
    )
    assert c >= d and t >= d and len(P[0]) == 3 * m + 1 + 2 * e + x
    assert len(S[0]) <= max(0, D + e - 3 * (x + 1)) + 55
    return [d, x, j, len(P[0]), len(S[0]), c, t]


def run():
    trials = [
        construction(2 * m - 1 + e, x)
        for m, e in product((2, 3, 7, 9, 24, 40, 120), (0, 1))
        for x in (0, 1, 13, 16, 2 * m // 3 + 11)
    ]
    one = ["0000", "1111", "0011", "1100"]
    assert min(hidden(i, j) for i, j in combinations(one, 2)) == 1
    plain = []
    arms = [("00", "01"), ("01", "00")]
    for x, y in product(arms, repeat=2):
        a, b = x
        c, d = y
        sep = min(
            hidden(a, c) + sum(i != j for i, j in zip(b, d, strict=True)),
            hidden(b, d) + sum(i != j for i, j in zip(a, c, strict=True)),
        )
        plain.append([a, b, c, d, sep, hidden(a + b, c + d)])
    return {
        "loss": trials,
        "closed": [test(s) for s in range(5)],
        "one": one,
        "marker": plain,
    }


if __name__ == "__main__":
    emit(run)
