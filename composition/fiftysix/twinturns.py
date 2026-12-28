"""Two-centre mixed moments on all trails and after freezing other pairings."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import combinations, groupby, pairwise, product
from math import lcm

from ..fiftyfour._files import source
from ..liv_pilot.frames import START, VALUES, change


@cache
def forecast(a, b, mode):
    return change(mode, (a, 0) if a else START, b)[1]


def runs(w):
    names = []
    lengths = []
    for a, z in groupby(w):
        names.append(a)
        lengths.append(len(list(z)) - 1)
    return tuple(names), tuple(lengths)


def board(names):
    return tuple(sorted(Counter(pairwise((0, *names, 0))).items()))


@cache
def scaled(arcs):
    # Return the sentinel-minor inverse with a common integer denominator.
    edges = dict(arcs)
    deg = Counter()
    for (a, b), m in arcs:
        deg[a] += m
    v = sorted(set(deg) - {0})
    n = len(v)
    R = [
        [Q(deg[a] if a == b else -edges.get((a, b), 0)) for b in v]
        + [Q(a == b) for b in v]
        for a in v
    ]
    for i in range(n):
        R[i] = [x / R[i][i] for x in R[i]]
        for j in range(n):
            if i != j and R[j][i]:
                R[j] = [x - y * R[j][i] for x, y in zip(R[j], R[i], strict=True)]
    D = lcm(*(x.denominator for row in R for x in row[n:]))
    C = [[0] * 10 for _ in range(10)]
    for i, a in enumerate(v):
        for j, b in enumerate(v):
            C[a][b] = int(R[i][n + j] * D)
    return D, C


def free(arcs, b, c, mode):
    D, C = scaled(arcs)
    V = Counter()
    for (x, u), s in arcs:
        if x != b:
            continue
        for (a, y), t in arcs:
            if y != c:
                continue
            v = C[b][a] - C[b][c] - C[u][a] + C[u][c]
            V[u, forecast(a, c, mode)] += D * s * (u == c and a == b) - s * t * v
    assert sum(V.values()) == 0
    return D, V


def paths(names, b, c):
    cuts = [j for j, x in enumerate(names) if x in (b, c)]
    W = (*names, 0)
    return tuple(
        sorted(
            (names[i], names[k], W[i + 1], W[k - 1])
            for i, k in zip(cuts, cuts[1:] + cuts[:1], strict=True)
        )
    )


def frozen(cuts, b, c, mode):
    V = Counter()
    left = Counter()
    right = Counter()
    for x, y, u, a in cuts:
        if (x, y) == (b, c):
            q = forecast(a, c, mode)
            V[u, q] += 1
            left[u] += 1
            right[q] += 1
    t = V.total()
    assert t
    return t, {
        (u, q): t * V[u, q] - w * r for u, w in left.items() for q, r in right.items()
    }


def factors(names, loops, b, c, mode, fix):
    a, d = names.count(b), names.count(c)
    n, m = loops[b], loops[c]
    if min(n, m) == 0 or min(a, d) < 2:
        return 1, {}, {}
    f = frozen if fix else free
    data = paths(names, b, c) if fix else board(names)
    t, A = f(data, b, c, mode)
    u, B = f(data, c, b, mode)
    assert t == u
    scale = Q(n * m, t * t * (a - 1) * (d - 1) * (n + a - 1) * (m + d - 1))
    return (
        scale,
        {k: v for k, v in A.items() if k[0] and v},
        {k: v for k, v in B.items() if k[0] and v},
    )


def cells(names, extra, b, mode):
    V = Counter()
    W = (*names, 0)
    for i, x in enumerate(names):
        if x == b and extra[i]:
            q = forecast(W[i - 1], b, mode)
            V[q, b] += extra[i] - 1
            if W[i + 1]:
                V[q, W[i + 1]] += 1
    return V


def observed(records, b, c, mode):
    n = len(records)
    X, Y, Z = Counter(), Counter(), Counter()
    for names, extra in records:
        x = cells(names, extra, b, mode)
        y = cells(names, extra, c, mode)
        X.update(x)
        Y.update(y)
        for i, s in x.items():
            for j, t in y.items():
                Z[i, j] += s * t
    return {
        (i, j): Q(n * Z[i, j] - s * t, n * n)
        for i, s in X.items()
        for j, t in Y.items()
        if n * Z[i, j] != s * t
    }


def short(limit=8, alphabet=(1, 2, 3)):
    out = []
    first = {}
    for m in range(1, limit + 1):
        H = defaultdict(list)
        for word in product(alphabet, repeat=m):
            names, extra = runs(word)
            if sum(extra) < 2:
                continue
            for b, c in combinations(sorted(set(names)), 2):
                if min(names.count(b), names.count(c)) < 2:
                    continue
                loops = Counter()
                for h, y in zip(names, extra, strict=True):
                    loops[h] += y
                if min(loops[b], loops[c]) < 1:
                    continue
                for fixed in (False, True):
                    H[
                        b,
                        c,
                        fixed,
                        board(names),
                        tuple(sorted(loops.items())),
                        paths(names, b, c) if fixed else (),
                    ].append((names, extra))
        tally = Counter()
        for (b, c, fixed, _, z, _), records in H.items():
            for mode in (1, 2):
                scale, A, B = factors(records[0][0], dict(z), b, c, mode, fixed)
                wanted = {
                    ((q, u), (r, v)): -scale * a * d
                    for (u, r), a in A.items()
                    for (v, q), d in B.items()
                }
                empirical = observed(records, b, c, mode)
                assert wanted == empirical
                key = f"{int(fixed)}.{mode}"
                tally[key] += int(bool(wanted))
                if wanted and key not in first:
                    pair = min(wanted)
                    names, extra = records[0]
                    w = [
                        x
                        for x, v in zip(names, extra, strict=True)
                        for _ in range(v + 1)
                    ]
                    first[key] = [w, b, c, len(records), pair, str(empirical[pair])]
        out.append([m, len(H), sum(map(len, H.values())), dict(tally)])
    return out, first


def summary(names, extra, mode, fixed):
    loops = Counter()
    for b, n in zip(names, extra, strict=True):
        loops[b] += n
    table = []
    for b, c in combinations(sorted(loops), 2):
        scale, A, B = factors(names, loops, b, c, mode, fixed)
        if not A or not B:
            continue
        u, r = max(sorted(A), key=lambda j: abs(A[j]))
        v, q = max(sorted(B), key=lambda j: abs(B[j]))
        norm = scale * sum(map(abs, A.values())) * sum(map(abs, B.values()))
        signed = -scale * A[u, r] * B[v, q]
        table.append([b, c, len(A) * len(B), str(norm), [q, u, r, v], str(signed)])
    return table


def run(times, inputs):
    z = {}
    for t in (2, 3):
        for g in (10, 11):
            for name in ("original", "shuffle", "euler"):
                w = tuple(VALUES.index(b) + 1 for b in source(t, g, name))
                names, extra = runs(w)
                for mode in (1, 2):
                    v = [summary(names, extra, mode, f) for f in (False, True)]
                    if name == "euler":
                        assert v[0] == z[f"{t}.{g}.original.{mode}"][0]
                    z[f"{t}.{g}.{name}.{mode}"] = v
    return {"short": short(), "four": short(7, (1, 2, 3, 4)), "boards": z}
