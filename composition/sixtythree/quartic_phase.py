"""LXIII. Compress the eleven-cone certificate and measure the local price of a phase."""

from collections import Counter
from itertools import product
from math import gcd

from ..sixtytwo.quartic import PAIRS, cone_rank, triples
from ._write import emit

ALPHABET = (-1, 0, 1)
STEPS = ((0, 2), (0, 3), (0, 4), (0, 5), (1, 2), (1, 3), (1, 4))
FINAL = (2, 3)


def words(charge):
    return [v for v in product(ALPHABET, repeat=6) if sum(v) == charge]


def graph(charge):
    """Integer exponents along marked edges, with no numerical phase chosen."""
    allowed = {v for v in words(charge) if v[0] != -v[1]}
    labels = {}
    divisors = []
    roots = []
    while len(labels) < len(allowed):
        root = min(allowed - labels.keys())
        roots.append(root)
        component = len(divisors)
        labels[root] = (component, 0)
        shift = 0
        pending = [root]
        while pending:
            v = pending.pop()
            for i, j in STEPS:
                if v[i] + v[j]:
                    continue
                new = v[1 - i] - v[i]
                w = list(v)
                w[i], w[j] = new, -new
                target = tuple(w)
                assert target in allowed and v[i] != new
                val = labels[v][1] + (new - v[i]) * ((i, j) == (1, 4))
                if target not in labels:
                    labels[target] = (component, val)
                    pending.append(target)
                else:
                    name, current = labels[target]
                    assert name == component
                    shift = gcd(shift, current - val)
        divisors.append(shift)
    rows = []
    for v in sorted(allowed):
        if v[2:4] != (1, -1):
            continue
        row = [labels[(*v[:2], j, -j, *v[4:])] for j in (1, 0, -1)]
        rows.append(row)
    return {"columns": len(allowed), "roots": roots, "gcd": divisors, "last": rows}


# Sparse reduction modulo (1-zeta)^24.  The prime 2 is totally ramified.
PRECISION = 24
MOD = 2 ** (PRECISION // 4)
UNIT = (1, 0, 0, 0)
ZERO = (0, 0, 0, 0)


def mul(a, b):
    if a == UNIT:
        return b
    if b == UNIT:
        return a
    x, y, z, t = a
    v, w, p, q = b
    return (
        (x * v - y * q - z * p - t * w) % MOD,
        (x * w + y * v - z * q - t * p) % MOD,
        (x * p + y * w + z * v - t * q) % MOD,
        (x * q + y * p + z * w + t * v) % MOD,
    )


def step(a):
    # Multiply the current representatives before dividing. Reducing the
    # numerator modulo MOD first would waste three extra powers of pi.
    x, y, z, t = a
    v = (x - y - z - t, x + y - z - t, x + y + z - t, x + y + z + t)
    assert all(c % 2 == 0 for c in v)
    return tuple((c // 2) % MOD for c in v)


def build(charge, phases):
    P = [UNIT]
    for _ in range(7):
        P.append(mul(P[-1], (0, 1, 0, 0)))
    table = {v: i for i, v in enumerate(words(charge))}
    observations = (
        [((0, 1), k) for k in (0, 1, 2)]
        + [(s, 0) for s in (*STEPS, FINAL) if s != (1, 4)]
        + [((1, 4), k) for k in phases]
    )
    rows = []
    for (i, j), k in observations:
        for v in table:
            if v[i] != 1 or v[j] != -1:
                continue
            row = {}
            for t in range(3):
                w = list(v)
                w[i], w[j] = 1 - t, t - 1
                row[table[tuple(w)]] = P[(t * (2 * k + 1)) % 8]
            rows.append(row)
    return len(table), rows


def primary(charge, phases):
    width, rows = build(charge, phases)
    profile = []
    while width:
        assert len(profile) < PRECISION
        units = 0
        deferred = []
        basis = {}
        # Use a previous pivot whenever its column occurs. Retain the
        # deferred rows until all unit pivots have been found at this level.
        for r in rows:
            for j, p in basis.items():
                if j in r:
                    eliminate(r, p, j)
            k = next((k for k, x in r.items() if sum(x) & 1), None)
            if k is None:
                if r:
                    deferred.append((r, units))
            else:
                basis[k] = r
                units += 1
        profile.append(units)
        width -= units
        if not width:
            break
        pivots = list(basis.items())
        rows = []
        for r, prefix in deferred:
            for j, p in pivots[prefix:]:
                if j in r:
                    eliminate(r, p, j)
            w = {i: step(x) for i, x in r.items()}
            rows.append({j: x for j, x in w.items() if x != ZERO})
    return profile


def eliminate(r, p, j):
    x = r.pop(j)
    u = p[j]
    if u != UNIT:
        for k, y in r.items():
            r[k] = mul(u, y)
    for k, y in p.items():
        if j == k:
            continue
        a, b, c, d = r.get(k, ZERO)
        e, f, g, h = mul(x, y)
        z = (a - e) % MOD, (b - f) % MOD, (c - g) % MOD, (d - h) % MOD
        if z == ZERO:
            r.pop(k, None)
        else:
            r[k] = z


def integral_rank(menu):
    # Gaussian coefficients after scaling each column by zeta^(number of zeros / 2)
    # and removing the common unit from the row.
    pivots = {}
    power = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    for i, j, t in menu:
        for first, mid, last in triples(i, j):
            row = {
                first: power[0],
                mid: power[(t + 1) % 4],
                last: power[(2 * t + 1) % 4],
            }
            while row:
                k = min(row)
                if k not in pivots:
                    pivots[k] = row
                    break
                a, b = row.pop(k)
                pivot = pivots[k]
                c, d = pivot[k]
                for h, (x, y) in row.items():
                    row[h] = (x * c - y * d, x * d + y * c)
                for h, (x, y) in pivot.items():
                    if h == k:
                        continue
                    e, f = row.get(h, (0, 0))
                    z = e - a * x + b * y, f - a * y - b * x
                    if z == (0, 0):
                        row.pop(h, None)
                    else:
                        row[h] = z
                common = gcd(*(p for elem in row.values() for p in elem))
                if common > 1:
                    row = {h: (x // common, y // common) for h, (x, y) in row.items()}
    return len(pivots)


def deletions():
    ans = []
    for t in range(len(PAIRS)):
        subset = PAIRS[:t] + PAIRS[t + 1 :]
        rank = integral_rank(subset)
        assert rank == cone_rank(subset)
        ans.append(rank)
    return ans


def run():
    reduced = [graph(j) for j in range(3)]
    result = []
    for phases in ((1,), (2,), (3,), (0, 1, 2)):
        parts = [primary(j, phases) for j in range(-2, 3)]
        totals = Counter()
        for row, m in zip(parts, [1, 2, 3, 2, 1], strict=True):
            for i, x in enumerate(row):
                totals[i] += m * x
        profile = [totals[k] for k in range(max(totals) + 1)]
        assert sum(profile) == 1107
        result.append(
            {
                "phases": phases,
                "sectors": parts,
                "whole": profile,
                "length": sum(j * x for j, x in enumerate(profile)),
            }
        )
    return {"graph": reduced, "index": result, "old_deletions": deletions()}


if __name__ == "__main__":
    emit(run)
