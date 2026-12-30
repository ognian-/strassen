"""Positive corrections of integer twist lists on free cyclic orbits.

Tables are indexed by orbit, row and position. Only the aggregate rank
of each row is fixed in ranked mode. All feasibility checks are exact.
"""

from collections import Counter
from itertools import pairwise, product


def make(m, r, h=1, fill=0):
    return [[[fill] * m for _ in range(r + 1)] for _ in range(h)]


def data(x, ranks=True, period=False):
    """Directly rotate each histogram, avoiding Fourier reduction."""
    m, n = len(x[0][0]), len(x[0])
    out = []
    for a in x:
        for k in range(m if period else n):
            out.extend(
                sum(row[(i - j * k) % m] for j, row in enumerate(a)) for i in range(m)
            )
    if ranks:
        out.extend(sum(sum(a[j]) for a in x) for j in range(n))
    return tuple(out)


def groups(n, d):
    return [tuple(range(a, n, d)) for a in range(min(n, d))]


def unpack(x):
    h, n, m = len(x), len(x[0]), len(x[0][0])
    if not (h and n and m) or any(
        len(a) != n
        or any(len(row) != m or any(type(t) is not int for t in row) for row in a)
        for a in x
    ):
        raise ValueError("expected nonempty rectangular signed integral lists")
    return h, n, m


def correct(x, ranks=True):
    """Nonnegative integer lift from a signed baseline, or None on infeasibility."""
    h, n, m = unpack(x)
    divs = [a for a in range(1, n) if m % a == 0] or [1]
    if any(b % a for a, b in pairwise(divs)):
        raise ValueError("divisors do not form a chain")
    partitions = [
        (groups(n, d), [(o, b) for o in range(h) for b in groups(m, d)])
        for d in divs + [max(n, m)]
    ]
    floor = {
        ((a,), (o, (i,))): -x[o][a][i]
        for a, o, i in product(range(n), range(h), range(m))
    }
    levels = []
    for l in reversed(range(len(divs))):
        rows, cols = partitions[l]
        fine_r, fine_c = partitions[l + 1]
        ar = {a: [c for c in fine_r if c[0] in a] for a in rows}
        bc = {
            (o, b): [(q, c) for q, c in fine_c if q == o and c[0] in b] for o, b in cols
        }
        bound = {(a, b): max(floor[a, c] for c in bc[b]) for a in fine_r for b in cols}
        floor = {(a, b): sum(bound[c, b] for c in ar[a]) for a in rows for b in cols}
        levels.append((ar, bc, bound, floor))
    sums = {k: 0 for k in floor}
    for ar, bc, bound, floor in reversed(levels):
        if any(sums[k] < z for k, z in floor.items()):
            return None
        new = {}
        for a, kids in ar.items():
            capacity = {u: -sum(bound[u, b] for b in bc) for u in kids}
            if ranks and min(capacity.values()) < 0:
                return None
            for b, sub in bc.items():
                rest = sums[a, b] - floor[a, b]
                for u in kids:
                    z = min(capacity[u], rest) if ranks else rest
                    capacity[u] -= z
                    rest -= z
                    for c in sub:
                        new[u, c] = z + bound[u, b]
                assert rest == 0
            assert not ranks or not any(capacity.values())
        sums = new
    y = make(m, n - 1, h)
    for ((a,), (o, (i,))), v in sums.items():
        y[o][a][i] = x[o][a][i] + v
        assert y[o][a][i] >= 0
    assert data(x, ranks) == data(y, ranks)
    return y


def obstacle(m, r):
    """Return the signed baseline and an integral solution at scale p."""
    small = [
        a for a in range(2, r + 1) if m % a == 0 and all(a % b for b in range(2, a))
    ]
    if len(small) < 2:
        raise ValueError("no second small prime")
    p, q = small[:2]
    base, y = make(m, r), make(m, r)
    for t in range(m):
        i, j = t % p, t % q
        c = int(i == 0)
        u = 1 - p * c
        w = int(j == 0) - int(j == 1)
        for a, b, d in [
            (p, 1, u),
            (q - p, 1, -u),
            (0, 1 if j else -c, w - u),
            (q, 1 if j else c, u - w),
        ]:
            base[0][a][t] = b
            y[0][a][t] = p * b + d
            assert y[0][a][t] >= 0
    ranks = list(map(sum, base[0]))
    assert data(y, period=True) == tuple(p * x for x in data(base, period=True))
    assert min(data(base, period=True)) >= 0
    # Rank-free positive repair uses a constant shift across all columns.
    z = [[a.copy() for a in base[0]]]
    for t in range(m):
        z[0][0][t] += 1
        z[0][p][t] -= 1
    assert min(map(min, z[0])) >= 0 and data(base, False) == data(z, False)
    assert sum(ranks) == (4 * m - 2 * (m // q))
    return base, y, p, q


def fillings(n, s):
    if n == 1:
        yield (s,)
    else:
        for i in range(s + 1):
            for tail in fillings(n - 1, s - i):
                yield (i, *tail)


def count_unscaled(x):
    """Independent exhaustive count by distribution of each Y0 column."""
    h, n, m = unpack(x)
    assert h == 1
    rem = list(data(x, True, True))
    steps = 0

    def visit(order):
        nonlocal steps
        steps += 1
        if not order:
            assert max(rem) == 0
            return 1
        i, *left = order
        count = 0
        for f in fillings(n, rem[i]):
            if any(z > rem[m * m + j] for j, z in enumerate(f)):
                continue
            hits = Counter()
            for j, z in enumerate(f):
                if z:
                    hits[m * m + j] += z
                    for k in range(m):
                        hits[m * k + (i + j * k) % m] += z
            if any(rem[u] < v for u, v in hits.items()):
                continue
            for u, v in hits.items():
                rem[u] -= v
            count += visit(left)
            for u, v in hits.items():
                rem[u] += v
        return count

    return visit(sorted(range(m), key=lambda i: rem[i])), steps


def compare(m, r, h, limit):
    """Compare arbitrary small signed lifts with enumeration of positive lists."""
    n = h * m * (r + 1)

    def table(v):
        y = make(m, r, h)
        it = iter(v)
        for a in y:
            for row in a:
                row[:] = [next(it) for i in row]
        return y

    possible = set()
    for s in range(limit + 1):
        for v in fillings(n, s):
            possible.add(data(table(v)))
    free = {w[:n] for w in possible}
    total = bad = irreparable = gain = 0
    for v in product((-1, 0, 1), repeat=n):
        if not (0 <= sum(v) <= limit):
            continue
        x = table(v)
        w = data(x)
        if min(w[:n]) < 0:
            continue
        total += 1
        a, b = w in possible, w[:n] in free
        assert (correct(x) is not None) == a
        assert (correct(x, False) is not None) == b
        bad += int(not a)
        irreparable += int(not b)
        gain += int(b and not a and min(w) >= 0)
    return {
        "period": m,
        "slots": r,
        "orbits": h,
        "mass_limit": limit,
        "inputs": total,
        "infeasible_ranked": bad,
        "infeasible_free": irreparable,
        "repairs_by_omitting_nonnegative_ranks": gain,
    }


def run():
    primary = []
    for m, r in [
        (6, 3),
        (12, 4),
        (18, 3),
        (30, 5),
        (15, 5),
        (21, 8),
        (35, 7),
        (70, 10),
    ]:
        x, y, p, q = obstacle(m, r)
        row = {
            "period": m,
            "slots": r,
            "primes": [p, q],
            "ranks": list(map(sum, x[0])),
            "multiplier": p,
        }
        if m == 6:
            count, nodes = count_unscaled(x)
            assert count == 0
            row.update(
                signed=x[0],
                scaled=y[0],
                readings=data(x, False, True),
                exhaustive_witnesses=count,
                nodes=nodes,
            )
        primary.append(row)
    cases = [
        (1, 3, 2, 3),
        (2, 1, 2, 4),
        (2, 2, 1, 5),
        (2, 3, 1, 4),
        (3, 2, 1, 4),
        (4, 1, 1, 5),
    ]
    return {"controls": [compare(*c) for c in cases], "obstructions": primary}
