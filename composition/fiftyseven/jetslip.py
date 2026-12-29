"""Literal Taylor composition and reversion on every clock origin."""

from collections import Counter
from functools import cache
from itertools import product
from math import factorial

from ..fiftysix import sixthjet as sj
from ..fortyseven.common import past
from .thirdphase import pair

# Independent polynomial reductions of the old analytic formula. All denominators
# in the local series are units here. The proofs are over the actual real chart.
M = 1000003
ID = (0, 1, 0, 0, 0, 0, 0)


def times(A, B):
    return tuple(sum(A[j] * B[k - j] for j in range(k + 1)) % M for k in range(7))


def plus(A, B):
    return tuple((x + y) % M for x, y in zip(A, B, strict=True))


@cache
def local(e, d, p):
    a = pow(2, e, M)

    def div(z, j):
        return z * pow(j, -1, M) % M

    c = tuple(
        div(int(i % 2 == 0) * (-1) ** (i // 2) * p**i, factorial(i)) for i in range(7)
    )
    s = tuple(div((i % 2) * (-1) ** (i // 2) * p**i, factorial(i)) for i in range(7))
    Q = tuple(
        div(int(i % 2 == 0) * (-8) ** (i // 2), factorial(i // 2)) for i in range(7)
    )
    for _ in range(8):
        Q = times(Q, c)
    B = (div(-1, 4), a - 1 - div(p, 2), a * d - div(p, 2) - 2 - p**2, 0, 0, 0, 0)
    U = plus(
        (div(1, 4), 1, 0, 0, 0, 0, 0), times((div(1, 2), div(1, 2), 0, 0, 0, 0, 0), s)
    )
    f = plus(U, times(Q, B))
    assert f[:3] == (0, a, a * d % M)
    return f


def compose(f, g):
    # Horner on g with no constant terms.
    out = [0] * 7
    for i in range(6, 0, -1):
        for j in range(6 - i, 0, -1):
            out[j] = sum(g[t] * out[j - t] for t in range(1, j + 1)) % M
        out[0] = f[i]
    return (
        0,
        *[sum(g[t] * out[j - t] for t in range(1, j + 1)) % M for j in range(1, 7)],
    )


@cache
def revert(f):
    r = list(ID)
    v = pow(f[1], -1, M)
    r[1] = v
    for j in range(2, 7):
        r[j] = -v * compose(f, r)[j] % M
    return tuple(r)


def direct(w):
    result = []
    for p in (3, 17):
        maps = [local(e, d, p) for e, d in w]
        y = z = ID
        for g in maps:
            y = compose(g, y)
            z = compose(z, revert(g))
        assert compose(y, z) == compose(z, y) == ID and revert(y) == z
        result.append((y, z))
    return list(zip(*result, strict=True))


def first(A, B):
    return next(
        (
            d
            for d in range(1, 7)
            if any(x[d] != y[d] for x, y in zip(A, B, strict=True))
        ),
        0,
    )


def check(p, direction):
    u, v = pair(p)
    result = []
    for clock in (None, *sj.CLOCKS):

        def scan(w, clock=clock):
            if clock is None:
                for t in sj.turns(w[::direction]):
                    yield sj.neutral(t), direct([(0, sj.DIGIT[j]) for j in t])
            else:
                for b in range(len(clock)):
                    for t in sj.turns(sj.wave(w, clock, b)[::direction]):
                        yield sj.profile(t), direct([(e, 0) for e in t])

        L, R = (list(scan(w)) for w in (u, v))
        count = Counter()
        examples = {}
        lower = {}
        for (i, (a, X)), (j, (b, Y)) in product(enumerate(L), enumerate(R)):
            if clock is None:
                d = 4 if a != b else 6
            elif a[0] != b[0]:
                d = 1
            elif a[:3] != b[:3]:
                d = 3
            else:
                assert a[3] == b[3] and a[4:] != b[4:]
                d = 6
            if clock and d > 1:
                k = 1 if d == 3 else 4
                gap = (a[k] - b[k], a[k + 1] - b[k + 1])
                if gap not in lower:
                    lower[gap] = sj.gap(*gap)
            assert first(X[0], Y[0]) == first(X[1], Y[1]) == d
            count[d] += 1
            examples.setdefault(d, [i, j, X, Y])
        result.append(
            [len(L), dict(count), examples, str(min(lower.values(), default=0))]
        )
    return result


def run(times, inputs):
    sj.proofpi()
    old = past(56, "sixthjet")
    for kind, T in zip(("short", "ordinary"), old["older"], strict=True):
        assert [sj.coupling(i, kind) for i in (0, 1)] == [
            tuple(x) if isinstance(sj.coupling(i, kind), tuple) else x
            for i, x in enumerate(T[:2])
        ]
    for R, (h, D) in zip(range(3), old["wave"], strict=True):
        assert R == h
        for clock, control in zip(sj.CLOCKS, D, strict=True):
            assert sj.edges(*sj.pair(h), clock) == control
    return {p * d: check(p, d) for p in (12, 18) for d in (1, -1)}
