"""Recheck the last two X(5,10) profiles using forms through the allowed centres."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
from math import gcd

import sympy as sp

from .lastmarks import representatives

MARKS = [0, 1, 2, 4]
FREE = tuple(x for x in range(16) if x not in MARKS)
H = sp.Matrix(16, 16, lambda x, y: 1 - 2 * ((int(x) & int(y)).bit_count() % 2))
T = sp.Symbol("t")


def scalar(q):
    return q[0] + q[1] * T


def normalize(row):
    d = gcd(*row)
    if not d:
        return ()
    if next(u for u in row if u) < 0:
        d = -d
    return tuple(x // d for x in row)


def cross(u, v):
    a, b, c = u
    x, y, z = v
    return (b * z - c * y, c * x - a * z, a * y - b * x)


def dot(a, b):
    return sum(i * j for i, j in zip(a, b, strict=True))


@cache
def directions(support):
    # Reorder the columns before solving. Keep that order when reading H.
    reverse = support[::-1]
    A = H[MARKS, reverse]
    if A.rank() != 4:
        assert A.rank() == 3 and any(
            len(set(A.row(i).multiply_elementwise(A.row(j)))) == 1
            for i, j in combinations(range(4), 2)
        )
        return None
    basis = 2 * sp.Matrix.hstack(*A.nullspace())
    assert all(v.is_integer for v in basis)
    S = tuple(tuple(map(int, r)) for r in basis.tolist())
    if any(not any(r) for r in S):
        return None
    return S, tuple(tuple(map(int, r)) for r in (H[:, reverse] * basis).tolist())


def matchings(edges, active=FREE):
    if not active:
        yield ()
        return
    i = active[0]
    for j in active[1:]:
        if (i, j) in edges:
            for suffix in matchings(edges, tuple(x for x in active[1:] if x != j)):
                yield ((i, j),) + suffix


def through(p):
    forms = [normalize(cross(p, v)) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    a, b = tuple(dict.fromkeys(v for v in forms if v))[:2]
    assert normalize(cross(a, b)) == p
    return a, b


def graphs(sites, frequencies):
    # First fix an allowed centre space, then build the corresponding graph.
    D = {i: normalize(frequencies[i]) for i in FREE}
    base = set()
    points = defaultdict(set)
    lines = defaultdict(set)
    for i, j in combinations(FREE, 2):
        a, b = D[i], D[j]
        if a == b:
            base.add((i, j))
        elif not a or not b:
            points[a or b].add((i, j))
        else:
            lines[normalize(cross(a, b))].add((i, j))
    for edges in matchings(base):
        yield edges, ()
    for line, extra in lines.items():
        for edges in matchings(base | extra):
            if set(edges) & extra:
                yield edges, (line,)
    pool = set(points) | {normalize(cross(a, b)) for a, b in combinations(lines, 2)}
    for p in sorted(pool - set(map(normalize, sites))):
        sizes = Counter(normalize(cross(p, v)) for v in sites)
        if sum(min(2, n) for n in sizes.values()) < 5:
            continue
        required = points.get(p, set())
        allowed = required | base
        incident = []
        for line, extra in lines.items():
            if not dot(p, line):
                allowed.update(e for e in extra if all(D[i] != p for i in e))
                incident.append(extra)
        if len(incident) < 2 and not required:
            continue
        for edges in matchings(allowed):
            # Charge a matching only to the point or subspace it actually forces.
            chosen = set(edges)
            if chosen & required or sum(bool(chosen & z) for z in incident) >= 2:
                yield edges, through(p)


@cache
def catalogue(support):
    data = directions(support)
    if data is None:
        return ()
    rows = tuple(sorted(graphs(*data)))
    assert len({e for e, w in rows}) == len(rows)
    return rows


def feasible(x, y, u, v):
    # The first row needs the value one. All differences need zero.
    if bool(any(u)) != bool(any(v)):
        return False
    if not any(u):
        return bool(x or y)
    return any(sp.expand(x * b - y * a) for a, b in zip(u, v, strict=True)) and not any(
        sp.expand(u[i] * v[j] - u[j] * v[i]) for i, j in combinations(range(len(u)), 2)
    )


@cache
def candidates(left, right):
    A, B = map(scalar, left), map(scalar, right)
    x, y = next(A), next(B)
    u = [q - x for q in A]
    v = [q - y for q in B]
    if feasible(x, y, u, v):
        return None
    poly = next(
        (
            z
            for i, j in combinations(range(len(u)), 2)
            if (z := sp.expand(u[i] * v[j] - u[j] * v[i]))
        ),
        None,
    )
    if poly is None:
        # The two difference lists are generically dependent. Only their
        # simultaneous vanishing can rescue a generically infeasible pair.
        poly = next((z for z in u + v if z), None)
    if poly is None:
        return frozenset()
    return frozenset(
        r
        for r in sp.Poly(poly, T).ground_roots()
        if feasible(
            x.subs(T, r),
            y.subs(T, r),
            [q.subs(T, r) for q in u],
            [q.subs(T, r) for q in v],
        )
    )


def trial(rows, edges, forms, freq, forbid):
    def column(i):
        readings = tuple(F[i] for F in rows)
        a, b = readings[0]
        return readings + tuple((a + dot(freq[i], w), b) for w in forms)

    keep = None
    for i, j in edges:
        allowed = candidates(column(i), column(j))
        if allowed is not None:
            keep = allowed - forbid if keep is None else keep & allowed
            if not keep:
                return []
    return None if keep is None else list(map(str, sorted(keep)))


def reserve(index, target, rows, support, edges):
    slots = sorted(
        set(range(16)) - set(support) - set().union(*(set(x) for x, _ in rows))
    )
    assert len(slots) == 4
    V = H[MARKS, slots]
    readings = sp.Matrix(list(map(scalar, target)))
    record = {
        "index": index,
        "support": support,
        "scalars": [x for x, v in rows],
        "marked": target,
        "reserve": slots,
    }
    if V.rank() < 4:
        u = next(
            w
            for w in V.T.nullspace()
            if (z := sp.expand(w.dot(readings))) and not z.has(T)
        )
        return dict(record, reject="inconsistent", witness=list(map(str, u)))
    weights = V.inv() * readings
    record["weights"] = list(map(str, weights))
    if 0 in weights:
        return dict(record, reject="zero")
    extra = H[:, slots] * weights
    for i, j in edges:
        D = sp.Matrix(
            [[*(scalar(row[y]) for _, row in rows), extra[y]] for y in (0, i, j)]
        )
        d = sp.expand(D.det())
        if d and not d.has(T):
            return dict(
                record,
                reject="pair",
                edge=[i, j],
                matrix=[list(map(str, r)) for r in D.tolist()],
                det=int(d),
            )
    raise AssertionError((index, slots, weights))


def run(times, inputs):
    counts = Counter()
    before = Counter()
    after = Counter()
    stops = {}
    layouts = 0
    for index, (name, small, target, rows, support) in enumerate(
        representatives(counts)
    ):
        layouts += 1
        edgesets = catalogue(support)
        if not edgesets:
            continue
        _, freq = directions(support)
        moving = [j for j, (_, F) in enumerate(rows) if any(b for a, b in F)]
        split = name in ("ratio", "unit")
        if split:
            assert len(moving) <= 2
        drops = moving if split and len(moving) == 2 else [None]
        forbid = {0, -1, 1}
        if split and not (name == "unit" and small):
            forbid = {0} if name == "unit" else set()
        for edges, forms in edgesets:
            before[len(forms)] += 1
            tests = []
            for omit in drops:
                G = [F for j, (_, F) in enumerate(rows) if j != omit]
                z = trial(G, edges, forms, freq, forbid)
                if z == []:
                    break
                tests.append(z)
            else:
                after[len(forms)] += 1
                assert small
                proof = reserve(index, target, rows, support, edges)
                rec, matches = stops.setdefault(index, [proof, []])
                assert rec == proof
                matches.append([edges, forms, tests])
    assert len(stops) == 7 and sum(after.values()) == 38
    return {
        "layouts": [sum(counts.values()), layouts],
        "graphs": [[before[i], after[i]] for i in range(3)],
        "terminal": list(stops.values()),
    }
