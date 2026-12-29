"""First-probe conflicts for a missed return at arbitrary arity."""

from collections import Counter
from itertools import permutations
from math import lcm, prod

from ..fortyseven.common import get

REQUIRES = ("missed",)


def prefixes(k, limit, minimum=1):
    if not k:
        yield ()
        return
    a = minimum
    while a**k <= limit:
        for rest in prefixes(k - 1, limit // a, a):
            yield a, *rest
        a += 1


def equations(k):
    # a are the sorted measured input lengths with a largest one z removed.
    for a in prefixes(k - 1, 4 * k):
        M, L = prod(a), sum(a)
        if M > 4 and not 4 * L % (M - 4):
            z = 4 * L // (M - 4)
            if z >= a[-1]:
                yield False, (*a, z), 2 * (L + z)
        if M >= 2 * k:
            continue
        for x in {None, *a}:
            for d, e in [(1, 2), (2, 1)]:
                # r = d*M*z/e = L+z-x/2. When x is z,
                # (2*d*M-e)z=2*e*L.
                top = e * (2 * L - (x or 0))
                bot = 2 * d * M - (e if x is None else 2 * e)
                if bot <= 0 or top % bot:
                    continue
                z = top // bot
                if z >= a[-1] and d * M * z % (2 * e) == 0:
                    yield True, (*a, z), d * M * z // e
                    if d == 2:
                        yield False, (*a, z), 2 * M * z


def criteria(a, r, one):
    P, L = prod(a), sum(a)
    if not one:
        return (P == 4 * L and r == 2 * L) or (r == 2 * P and 2 * (L - r) in a)
    if r % 2 or P != 2 * r and 2 * P != r:
        return False
    I = sum(v for v in a if not v % 2)
    J = sum(v for v in a if v == 2 * (L - r))
    return bool(J and r < I and 2 * J < r + I)


def check(a, r, one):
    U = (*a, r)
    outcomes = {}
    if not one:
        outcomes[-1] = (sum(a) == r, prod(a) == r)
    for i, v in enumerate(U):
        if v % 2:
            continue
        X = list(U)
        X[i] //= 2
        outcomes[i] = (sum(X[:-1]) == X[-1], prod(X[:-1]) == X[-1])
    if not outcomes:
        return None
    marks = []
    for j in (0, 1):
        possible = [
            f for f in (False, True) if -1 not in outcomes or outcomes[-1][j] != f
        ]
        tests = [{k for k in outcomes if outcomes[k][j] == v} for v in possible]
        fees = [sum(U[k] // 2 for k in T) for T in tests]
        price = min(fees)
        if not price:
            return None
        first = set().union(
            *(T for h, T in zip(fees, tests, strict=True) if h == price)
        )
        marks.append([price, sorted(first)])
    if set(marks[0][1]) & set(marks[1][1]):
        return None
    return marks


def census(k):
    exact = []
    optional = []
    for one, a, r in sorted(set(equations(k))):
        out = check(a, r, one)
        assert bool(out) == criteria(a, r, one)
        if out:
            (exact if one else optional).append([a, r, lcm(*a, r), out])
    return exact, optional


def run(times, inputs):
    result = []
    samples = None
    for k in range(2, 25):
        x, y = census(k)
        assert len(x) == 1 and x[0][:2] == [(*([1] * (k - 2)), 2, 2 * k), 2 * k]
        if k == 2:
            samples = [x, y]
        assert any(z[0] == (*([1] * (k - 2)), 5, 4 * (k + 3)) for z in y)
        if k >= 5:
            assert not any(p[0][0] > 1 for p in x + y)
        result.append(
            {
                "arity": k,
                "exactly": len(x),
                "optional": len(y),
                "no_units": [sum(z[0][0] > 1 for z in v) for v in (x, y)],
                "sizes": [
                    sorted(Counter(len(set(z[0])) for z in v).items()) for v in (x, y)
                ],
                "records": [x, y] if k <= 6 else [x[:1], y[:1]],
            }
        )
    for board in get("missed", inputs):
        for name, S in zip(("missed", "at_most"), samples, strict=True):
            actual = {tuple(w[0]) for w in board[name]["late"]}
            expected = {
                (*q, r)
                for a, r, N, m in S
                if not board["size"] % N
                for q in permutations(a)
            }
            assert actual == expected
    return result
