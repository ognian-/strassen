"""Integer weighted sums of necessary conditions for three service panels."""

from itertools import permutations, product
from math import gcd

SECTORS = (0, 1, 4, 5, 3, 2)
TOTAL = 216
OFFSET = TOTAL * 3
T = OFFSET * 2
HUBS = sum(1 << (36 * k) for k in range(6))
ZONE = (1 << 25) - 1


def bits(m):
    while m:
        yield (m & -m).bit_length() - 1
        m &= m - 1


def words():
    keep = []
    for z in product(range(4), repeat=6):
        if any(max(z[:j], default=0) + 1 < v for j, v in enumerate(z)):
            continue
        if all(
            z <= tuple(q[z[(i + s * k) % 6]] for k in range(6))
            for p in permutations((1, 2, 3))
            for q in [(0, *p)]
            for i in range(6)
            for s in (-1, 1)
        ):
            keep.append(z)
    return sorted(keep, key=lambda x: (x.count(0), x))


def var(i, j):
    return 3 * i + j


def geometry(graph):
    assert len(graph) == TOTAL
    for i, d in enumerate(graph):
        assert d >> i & 1 and d.bit_length() <= TOTAL
        for t in bits(d):
            assert graph[t] >> i & 1
        if i % 36 < 25:
            assert d & HUBS == HUBS
            assert d >> (36 * (i // 36)) & ZONE == ZONE


def system(z, graph, cap, yes=(), no=(), tight=True, extra=(), thin=()):
    """Rows are sum of signed variables <= rhs. T is the maximum load."""
    fixed = [0, 0, 0]
    cores = []
    for k, j in enumerate(z):
        if j:
            off = 36 * SECTORS[k]
            from_origin = HUBS
            if j - 1 in thin:
                for t in range(16, 25):
                    from_origin &= graph[off + t]
            fixed[j - 1] |= (ZONE << off) | from_origin
            cores.append((off, j - 1))
    for i, j in yes:
        fixed[j] |= graph[i]
    if any(f.bit_count() > cap for f in fixed):
        return "overloaded"
    zeros = set()
    for i, d in enumerate(graph):
        for j in range(3):
            if (
                i % 36 < 25
                and z[SECTORS.index(i // 36)] != j + 1
                or (d | fixed[j]).bit_count() > cap
                or any(k != j and f >> i & 1 for k, f in enumerate(fixed))
                or (i, j) in no
                or (j in thin and i % 36 < 16)
            ):
                zeros.add(OFFSET + var(i, j))
    ones = {var(i, j) for j, f in enumerate(fixed) for i in bits(f)}
    ones.update(OFFSET + var(i, j) for i, j in yes)
    if zeros & ones:
        return "private impossible"
    rows = []

    def add(plus, minus, rhs):
        positive = []
        negative = []
        for a in plus:
            if a in ones:
                rhs -= 1
            elif a not in zeros:
                positive.append(a)
        for a in minus:
            if a in ones:
                rhs += 1
            elif a not in zeros:
                negative.append(a)
        if positive or negative or rhs < 0:
            rows.append((tuple(positive), tuple(negative), rhs))

    for off, j in cores:
        candidates = [OFFSET + var(off + l, j) for l in range(25)]
        if all(t in zeros for t in candidates):
            return "no private site"
        add([], candidates, -1)
    for i, d in enumerate(graph):
        x = [var(i, j) for j in range(3)]
        y = [OFFSET + v for v in x]
        add([], x, -1)
        add([], x + y, -2)
        for j, u in enumerate(y):
            add([x[j], y[j - 1], y[j - 2]], [], 1)
            add([], [u, x[j - 1], x[j - 2]], -1)
            if u in zeros:
                continue
            for t in bits(d):
                if var(t, j) not in ones:
                    add([u], [var(t, j)], 0)
            if tight:
                mask = d | fixed[j]
                for t in range(i):
                    v = OFFSET + var(t, j)
                    if v not in zeros and (graph[t] | mask).bit_count() > cap:
                        add([u, v], [], 1)
    for plus, minus, rhs in extra:
        add(plus, minus, rhs)
    for j in range(3):
        add([var(i, j) for i in range(TOTAL)], [T], 0)
    return rows


def bound(rows, prices):
    # With nonnegative integer weights, even the most favorable assignment
    # of each remaining coordinate in [0,1] must pay this much.
    w = [0] * (T + 1)
    b = 0
    for i, p in prices:
        assert type(i) is int and 0 <= i < len(rows) and type(p) is int and p > 0
        plus, minus, c = rows[i]
        for j in plus:
            w[j] += p
        for j in minus:
            w[j] -= p
        b += p * c
    assert w[T] < 0
    return sum(min(0, k) for k in w[:T]) - b, -w[T]


def price(rows, cap):
    import numpy as np
    from scipy.optimize import linprog
    from scipy.sparse import coo_matrix

    ri = []
    ci = []
    v = []
    b = []
    for a, d, z in rows:
        ri.extend([len(b)] * (len(a) + len(d)))
        ci.extend(a)
        ci.extend(d)
        v.extend([1] * len(a))
        v.extend([-1] * len(d))
        b.append(z)
    y = np.zeros(T + 1)
    y[-1] = 1
    A = coo_matrix((v, (ri, ci)), shape=(len(b), T + 1)).tocsr()
    r = linprog(
        y, A_ub=A, b_ub=b, bounds=[(0, 1)] * T + [(0, TOTAL)], method="highs-ds"
    )
    if not r.success:
        return r, None
    for s in (1, 2, 3, 4, 5, 6, 7, 10, 20, 50, 100, 1000, 10000, 1000000):
        m = np.rint(-r.ineqlin.marginals * s)
        a = [[int(i), int(m[i])] for i in np.flatnonzero(m)]
        if not sum(p for i, p in a if i >= len(rows) - 3):
            continue
        f, g = bound(rows, a)
        if f > cap * g:
            d = gcd(*(p for _, p in a))
            return r, [[i, p // d] for i, p in a]
    return r, None


def stabilizer(z, images):
    for image in images:
        for p in permutations(range(3)):
            if all(
                (-1 if j == 0 else p[j - 1])
                == z[SECTORS.index(image[36 * k] // 36)] - 1
                for k, j in zip(SECTORS, z, strict=True)
            ):
                yield image, p


def orbit(pair, group):
    i, j = pair
    return {(r[i], p[j]) for r, p in group}


def proof(z, graph, cap, group, limit=35):
    no = set()
    report = []
    minima = []
    while True:
        rows = system(z, graph, cap, no=no)
        if isinstance(rows, str):
            return report + [[-1, rows]], minima
        opt, weights = price(rows, cap)
        minima.append(opt.fun)
        if weights:
            return report + [[-1, weights]], minima
        if not opt.success:
            return None, minima
        visited = set()
        cands = []
        for i in range(TOTAL):
            for j in range(3):
                if (i, j) in visited or opt.x[OFFSET + var(i, j)] < 1e-6:
                    continue
                q = orbit((i, j), group)
                visited.update(q)
                cands.append((-graph[i].bit_count(), -len(q), i, j))
        for _, _, i, j in sorted(cands)[:limit]:
            sub = system(z, graph, cap, yes=[(i, j)], no=no)
            if isinstance(sub, str):
                cert = sub
            else:
                _, cert = price(sub, cap)
            if cert:
                report.append([var(i, j), cert])
                no.update(orbit((i, j), group))
                break
        else:
            return None, minima


def verify(z, graph, cap, group, certificate):
    no = set()
    for k, (v, w) in enumerate(certificate):
        assert (v == -1) == (k == len(certificate) - 1)
        yes = [] if v == -1 else [divmod(v, 3)]
        rows = system(z, graph, cap, yes=yes, no=no)
        if isinstance(rows, str):
            assert rows == w
        else:
            f, g = bound(rows, w)
            assert f > cap * g
        if yes:
            no.update(orbit(yes[0], group))
    assert certificate
