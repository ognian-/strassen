"""Exact products on a hidden translate of the 30-clock with a named subset."""

from functools import cache
from itertools import combinations

from ..lvii_pilot.niven import divmod_monic, mirror, units
from ..lvii_pilot.niven_repair import centered

U = units(30)
G = (1, -4, -4, 1, 1)
E = (1, 0, 0, 0)


@cache
def mul(x, y):
    v = [0] * 7
    for i, a in enumerate(x):
        for j, b in enumerate(y):
            v[i + j] += a * b
    return divmod_monic(v, G)[1]


@cache
def base():
    # Real symmetric coefficients: X^j+X^-j is D_j(c), c=2cos(2pi/30).
    D = [(2, 0, 0, 0), (0, 1, 0, 0)]
    while len(D) <= 15:
        d = divmod_monic((0,) + D[-1], G)[1]
        D.append(tuple(x - y for x, y in zip(d, D[-2], strict=True)))

    def single(n, j):
        a = [0] * 4
        for k, r in centered(n):
            if k > 0:
                for i, x in enumerate(D[mirror(30, j * k)]):
                    a[i] += r * x
            elif not k:
                a[0] += r
        return mul(tuple(a), tuple(a))

    return {n: [single(n, j) for j in range(16)] for n in (21, 22)}


def table():
    codes = {}

    @cache
    def product(n, R):
        if not R:
            return E
        return mul(product(n, R[:-1]), base()[n][R[-1]])

    def value(n, R):
        x = product(n, tuple(sorted(R)))
        return codes.setdefault(x, len(codes))

    def records(n, A):
        rows = {}
        for s in range(30):
            for g in U:
                v = tuple(
                    value(n, (mirror(30, s + j * g * t) for t in A))
                    for j in range(1, 31)
                )
                rows.setdefault((mirror(30, s), v), (s, g))
        return rows

    return records


def representatives():
    for k in range(1, 9):
        for A in combinations(U, k):
            others = sorted({tuple(sorted(x * t % 30 for x in A)) for t in U})
            if A == others[0]:
                yield A, others


def duties(X, Y, calibration):
    covers = {}
    # For a mark one can pay a chord of the unknown origin. Only s up
    # to sign then agrees. For a common fixed start restrict to s=0.
    for (_, a), (s, g) in X.items():
        if calibration == 0 and s:
            continue
        for (_, b), (t, h) in Y.items():
            if calibration == 0 and t:
                continue
            if calibration == 1 and mirror(30, s) != mirror(30, t):
                continue
            M = sum(1 << j for j, (u, v) in enumerate(zip(a, b, strict=True)) if u != v)
            covers.setdefault(M, (s, g, t, h))
    return covers


def minimal(S):
    core = []
    for item in sorted(S, key=lambda x: (x.bit_count(), x)):
        if not any((item & a) == a for a in core):
            core.append(item)
    return core


def solve(core, T, loss):
    D = (1 << T) - 1
    obligations = minimal({x & D for x in core})
    assert obligations
    if obligations[0].bit_count() <= loss:
        return None
    # At any stage branch on one unmet obligation. Every feasible set must
    # supply at least one of its remaining dates.
    best = D
    visited = set()

    def descend(H):
        nonlocal best
        if H in visited or H.bit_count() >= best.bit_count():
            return
        visited.add(H)
        for M in obligations:
            if (M & H).bit_count() <= loss:
                choices = M & ~H
                while choices:
                    bit = choices & -choices
                    choices -= bit
                    descend(H | bit)
                return
        best = H

    descend(0)
    assert all((best & x).bit_count() > loss for x in core)
    return [j + 1 for j in range(T) if best >> j & 1]


def frontier(cover, loss):
    core = minimal(cover)
    assert core
    spot = lambda z: (z & (z - 1)) if loss else z
    first = max(core, key=lambda x: (spot(x) & -spot(x)) or (1 << 31))
    if not spot(first):
        return {"witness": cover[first], "hits": first, "front": []}
    M = spot(first)
    start = (M & -M).bit_length()
    best = 31
    edges = []
    end = solve(core, 30, loss)
    for t in range(start, 31):
        u = solve(core, t, loss)
        if len(u) < best:
            edges.append([t, u])
            best = len(u)
        if best == len(end):
            break
    return {"witness": cover[first], "hits": first, "front": edges}


def run(times, inputs):
    records = table()
    output = []
    for A, orbit in representatives():
        X, Y = (records(n, A) for n in (21, 22))
        rows = []
        for c in range(3):
            sets = duties(X, Y, c)
            rows.append([frontier(sets, loss) for loss in (0, 1)])
        output.append([A, len(orbit), [len(X), len(Y)], rows])
    assert sum(i[1] for i in output) == 255
    return output
