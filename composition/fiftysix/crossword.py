"""Simultaneous degree flags, with a triangular change in one input."""

from collections import Counter
from functools import cache
from itertools import combinations_with_replacement

from ..fiftyfour.common import past

AXES = "adelruy"
ORDERS = ("udylera", "yudlera")


def number(v, k):
    r = len(v)
    for x in k:
        r = 64 * r + v.count(x)
    return r


def code(v):
    return len(v), v.count("u"), v.count("y")


@cache
def support(S, T, n):
    return frozenset(
        (a + x, b + y, c + z) for a, b, c in S for x, y, z in T if a + x <= n
    )


def trim(U, V, n):
    labels = [
        [number(w, key) for w in flag] for flag, key in zip((U, V), ORDERS, strict=True)
    ]
    choices = [
        (sum(labels[0][i] for i in w), sum(labels[1][i] for i in w), w)
        for l in (2, 3)
        for w in combinations_with_replacement(range(n), l)
    ]
    while True:
        orig = len(choices)
        for i, k in enumerate(labels):
            c = Counter(row[i] for row in choices)
            m = max([k[n]] + [s for s, j in c.items() if j > 1])
            choices = [row for row in choices if row[i] <= m]
        if len(choices) == orig:
            break
    return [w for _, _, w in choices]


def inspect(U, V, normalize=True):
    assert [len(x) for x in U] == [len(x) for x in V]
    assert len(set(map(len, U))) == len(U)
    assert U[0] == V[0] and U[0] in ("uy", "uuy")
    U = list(AXES) + U
    V = list(AXES) + V
    T = [frozenset([code(x)]) for x in AXES]
    for j in range(len(AXES), len(U)):
        Y = set()
        v, t = U[j], V[j]
        for w in trim(U, V, j):
            u = frozenset([(0, 0, 0)])
            for k in w:
                u = support(u, T[k], len(v))
            Y.update(u)
        W = frozenset(
            (d, x, y)
            for d, x, y in Y
            if d < len(v) or x <= v.count("u") and y <= t.count("y")
        )
        if code(v) not in W or code(t) not in W:
            return [
                j - len(AXES),
                sorted(y for d, x, y in W if d == len(v) and x == v.count("u")),
            ]
        if normalize and j == len(AXES):
            W = frozenset((d, x, y) for d, x, y in W if x < v.count("u") or y == 1)
        T.append(W)
    return None


def top(U):
    # All products by filtered degree and actual leader
    out = []
    alphabet = list(AXES) + U
    for degree in (2, 3):
        for row in combinations_with_replacement(alphabet, degree):
            w = "".join(sorted("".join(row)))
            out.append((w, sorted(map(len, row))))
    return out


def residual():
    P, Q, R = "uy", "uuuy", "uuuuuuyy"
    later = top([P, Q, R])
    high = Counter(w for w, _ in later if len(w) > 15)
    dup = [w for w, q in high.items() if q > 1]
    assert len(dup) == 1
    assert sorted(row for w, row in later if w == dup[0]) == [[4, 4, 8], [8, 8]]
    rows = [row for w, row in later if len(w) == 15]
    assert not rows
    early = top([P, Q])
    data = [sorted({tuple(row) for w, row in early if len(w) == j}) for j in (7, 8)]
    assert data == [[(1, 2, 4)], [(2, 2, 4), (4, 4)]]
    return {"high": dup, "early": data, "possible": "".join(sorted(R + Q + P + "u"))}


def run(times, inputs):
    flags = past(55, "coflags")["cubic"]["degree15"]
    common = residual()
    failures = []
    controls = []
    for i, (U, V) in enumerate(flags):
        reason = inspect(U, V)
        if reason is not None:
            failures.append([i, "support", reason])
            if inspect(U, V, False) is None:
                controls.append(i)
        elif U[:3] == ["uy", "uuuy", "uuuuuuyy"] and U[3].count("u") == 12:
            failures.append([i, "residual", common["possible"]])
    support.cache_clear()
    return {
        "flags": len(flags),
        "eliminated": failures,
        "normalization_needed": controls,
        "residual": common,
        "switch": [i for i, (U, V) in enumerate(flags) if U != V],
    }
