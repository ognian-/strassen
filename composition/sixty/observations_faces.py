"""One-time licence, delayed outside tariffs and attainable start counts."""

import itertools
from fractions import Fraction as Q

from ..fiftysix.reserved import dominates, prune, trips


def changes(x, y):
    return sum(a != b for a, b in zip(x, y, strict=True))


def starts(x, y):
    return sum(a != b == 4 for a, b in zip(x, y, strict=True))


def masks(q):
    return sum(1 << j for j in set(q))


def maximal(B):
    D = []
    for p in sorted(set(B)):
        if any(dominates(r, p) for r in D):
            continue
        D = [r for r in D if not dominates(p, r)]
        D.append(p)
    return D


def schedules(req, kind, k):
    targets = (2, 3, req)
    S = (1, 2) if req == 3 else (0, 1)
    G = trips(S, kind, 2, 1)
    roots = [(q, masks(q)) for q in G]
    stages = roots + [(q, 28) for q in G]

    def pay(q, U):
        return (
            1 + 2 * bool(U & 4) + 3 * bool(U & 8),
            0,
            changes(q, targets),
            0,
            int(bool(U & 16)),
            0,
            0,
        )

    def advance(row, c, w):
        a, b, d, e, h, g, l = row
        return (a, b + c, d, e + w, h, g, l)

    def update(prev):
        result = {}
        for q, U in stages:
            data = []
            current = pay(q, U)
            for r, t, z in G[q]:
                stop = advance(pay(r, U | masks(r)), starts(q, r), changes(q, r))
                c = starts(q, t) + starts(t, z)
                w = changes(q, t) + changes(t, z)
                for nxt in prev[z, U | masks(t) | masks(z)]:
                    data.append(prune(current, stop, *(advance(y, c, w) for y in nxt)))
            result[q, U] = maximal(data)
        return result

    def root(stage):
        return maximal(
            [
                prune(*(advance(y, int(4 in q), 0) for y in p))
                for q, U in roots
                for p in stage[q, U]
            ]
        )

    prev = {key: [(pay(*key),)] for key in stages}
    hist = []
    for _ in range(k):
        prev = update(prev)
        hist.append(prev)
    if kind == "first":
        return [root(x) for x in hist], None

    def raise_one(rows):
        return sorted(tuple(sorted(advance(r, r[5], r[6]) for r in p)) for p in rows)

    for i in range(len(hist) - 2):
        symbolic = {}
        for key in stages:
            a, b = hist[i][key], hist[i + 2][key]
            if len(a) != len(b) or any(
                len(x) != len(y) for x, y in zip(a, b, strict=True)
            ):
                break
            p = [
                tuple(
                    (*r[:5], s[1] - r[1], s[3] - r[3])
                    for r, s in zip(x, y, strict=True)
                )
                for x, y in zip(a, b, strict=True)
            ]
            if (
                any(min(r) < 0 for x in p for r in x)
                or [tuple((*r[:5], 0, 0) for r in x) for x in raise_one(p)] != b
            ):
                break
            symbolic[key] = p
        else:
            end = update(update(symbolic))
            if all(end[key] == raise_one(symbolic[key]) for key in stages):
                return [root(x) for x in hist[:i]], [
                    root(symbolic),
                    root(update(symbolic)),
                ]
    raise AssertionError("no closure")


def linear(F, components=4, first=False, free=True):
    """Relax all variable slope * p products, enforcing a common order of differences."""
    from z3 import And, If, Or, Real, Reals, SolverFor

    f, D, H, w, v = Reals("f D H w v")
    n = 2 * components - 1
    P = [Real("p" + str(i)) for i in range(n)]
    U = [Real("u" + str(i)) for i in range(n)]
    S = [Real("s" + str(i)) for i in range(n)]
    T = [Real("t" + str(i)) for i in range(n)]
    A = Real("a") if free else 5 + f
    s = SolverFor("QF_LRA")
    s.add(f >= 0, H >= 0, w >= 0, D >= 0, v >= 0, P[0] > 0, U[0] >= 0)
    s.add(
        *[a < b for a, b in itertools.pairwise(P)],
        *[a <= b for a, b in itertools.pairwise(U)],
    )
    s.add(*[a >= b for a, b in zip(S, T, strict=True)], *[a >= 0 for a in T])

    def fee(b, g, i):
        return b * P[i] + g * U[i]

    slopes = sorted({(r[1], r[5]) for t in F for r in t})
    for b, g in slopes:
        for B in [S, T]:
            d = [0] + [y - fee(b, g, j) for j, y in enumerate(B)]
            up = And(*[a <= b for a, b in itertools.pairwise(d)])
            down = And(*[a >= b for a, b in itertools.pairwise(d)])
            s.add(up if first and B is S else Or(up, down))
    for i in range(n):
        Y = A + If(S[i] <= T[i] + D, S[i], T[i] + D)
        yes = [
            And(
                *[
                    a + fee(b, g, i) + c * f + d * w + e * H + l * v < Y
                    for a, b, c, d, e, g, l in rows
                ]
            )
            for rows in F
        ]
        s.add(Or(yes) == (i % 2 == 0))
    return str(s.check())


def intervals(F, f, w, prices, H=0, t=0):
    possible = []
    for rows in F:
        lo, hi = Q(0), None
        for a, b, c, d, e, g, l in rows:
            for slope, extra in prices:
                r = 5 + f + extra - (a + c * f + (d + l * t) * w + e * H)
                m = b + g * t - slope
                if m < 0:
                    lo = max(lo, Q(r, m))
                if m > 0:
                    hi = min(hi, Q(r, m)) if hi is not None else Q(r, m)
                if m == 0 and r <= 0:
                    hi = 0
        if hi is None or lo < hi:
            possible.append((lo, hi))
    out = []
    for x, y in sorted(possible, key=lambda q: q[0]):
        if not out or (out[-1][1] is not None and x >= out[-1][1]):
            out.append([x, y])
        elif out[-1][1] is not None:
            out[-1][1] = max(out[-1][1], y) if y is not None else None
    return [[str(a), str(b) if b is not None else "inf"] for a, b in out]


def caps(kind):
    result = []
    for a in range(1, 4):
        for b in range(4):
            G = trips((1, 2), kind, a, b)
            rows = [
                (q, r, t, z, starts(q, t) + starts(t, z), starts(q, r))
                for q, V in G.items()
                for r, t, z in V
            ]
            tests = [
                (x[4] + max(y[4:]), x, y) for x in rows for y in rows if x[3] == y[0]
            ]
            assert all(x[4] != 2 or max(y[4:]) < 2 for _, x, y in tests)
            item = max(tests) if tests else None
            result.append([a, b, len(rows), item])
    return result


def run():
    record = {}
    for req in (2, 3):
        prefix, period = schedules(req, "busy", 7)
        assert len(prefix) == 3
        bins = prefix + period
        if req == 3:
            solved = [[linear(F, free=False), linear(F, components=5)] for F in bins]
            assert solved == [["unsat", "unsat"]] * 5
            record["exclusions"] = solved
        else:
            assert all(len(F) <= 3 for F in bins)
        record["busy" + str(req)] = bins
    front = record["busy3"]
    old = []
    for f, w, D in [(Q(1), Q(1, 78), Q(3)), (Q(9, 10), Q(1, 1000), Q(2527, 1000))]:
        old.append(intervals(front[3], f, w, [(11, 0), (1, D)], t=3))
    record["ten"] = old
    record["new"] = intervals(
        front[1], Q(24, 5), Q(1, 10), [(3, Q(34, 5)), (1, Q(46, 5))]
    )
    record["removed"] = intervals(front[1], Q(24, 5), Q(1, 10), [(3, 0), (1, Q(12, 5))])
    contracts = [(32, 0), (Q(9, 2), Q(47, 10)), (1, Q(203, 30))]
    record["third"] = [
        intervals(
            front[2], Q(10, 3), Q(1, 30), [c for j, c in enumerate(contracts) if j != i]
        )
        for i in range(-1, 3)
    ]
    record["first"] = []
    for req, k, f, w, D in [
        (3, 5, Q(97, 32), Q(1, 32), Q(91, 16)),
        (2, 9, Q(24), Q(3), Q(119, 2)),
    ]:
        choices = schedules(req, "first", k)[0][-1]
        record["first"].append(
            [choices, *[intervals(choices, f, w, [(k + 1, 0), (j, D)]) for j in (1, 2)]]
        )
    record["caps"] = {kind: caps(kind) for kind in ["first", "busy"]}
    return record
