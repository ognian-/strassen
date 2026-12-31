"""An installed interior product over quadratic integers and two reductions."""

import argparse
import json
from itertools import combinations, product
from math import gcd
from pathlib import Path

ZERO, ONE, X = (0, 0), (1, 0), (0, 1)
EYE = (ONE, ZERO, ZERO, ONE)
S = ((-1, 0), X, ZERO, ONE)
T = (ONE, ZERO, X, (-1, 0))
RATES = (11, 31)
RANK = (5, 6)
PRIMES = (59, 61)


def plus(a, b):
    return (a[0] + b[0], a[1] + b[1])


def times(a, k):
    return (a[0] * k, a[1] * k)


def sub(a, b):
    return plus(a, times(b, -1))


def reduce(a, r, p):
    return (a[0] + a[1] * r) % p


def relation(m):
    # x^2 = a + b*x
    assert m in RANK
    return (1, 1) if m == 5 else (3, 0)


def roots(m, p):
    a, b = relation(m)
    return [x for x in range(p) if (x * x - a - b * x) % p == 0]


def mul(m, u, v):
    a, b = relation(m)
    t = u[1] * v[1]
    return (u[0] * v[0] + a * t, u[1] * v[0] + v[1] * u[0] + b * t)


def positive(m, u):
    # 2u = A + B sqrt(discriminant).
    a, b = relation(m)
    A, B = 2 * u[0] + b * u[1], u[1]
    h = (4 * a + b * b) * B * B
    if A > 0:
        return B >= 0 or A * A > h
    return B > 0 and A * A < h


def product_matrix(m, A, B):
    return tuple(
        plus(mul(m, A[i], B[j]), mul(m, A[i + 1], B[j + 2]))
        for i, j in product((0, 2), (0, 1))
    )


def inv(m, A):
    a, b, c, d = A
    determinant = sub(mul(m, a, d), mul(m, b, c))
    assert determinant in (ONE, (-1, 0))
    return tuple(times(e, determinant[0]) for e in (d, times(b, -1), times(c, -1), a))


def gallery(m):
    # Named chambers P^j and P^j S with P=ST.
    p = product_matrix(m, S, T)
    h = EYE
    out = []
    for _ in range(m):
        out.extend([h, product_matrix(m, h, S)])
        h = product_matrix(m, h, p)
    assert h == EYE and len(set(out)) == 2 * m
    return out


def demand(m, h, t):
    y = (times(X, 10000), (-20000 + t, 0), (20000 + t, 0), times(X, -10000))
    return product_matrix(m, product_matrix(m, h, y), inv(m, h))


def opposite(m):
    H = gallery(m)
    # Right-multiply by the longest alternating word.
    h = EYE
    for j in range(m):
        h = product_matrix(m, h, (S, T)[j % 2])
    return [H.index(product_matrix(m, a, h)) for a in H]


def thresholds(m):
    """Signed matching obstruction, and a sufficient pair of coordinate pilots."""
    H = gallery(m)
    E = (ZERO, ONE, ONE, ZERO)
    D = (X, (-2, 0), (2, 0), times(X, -1))
    c = (-1, 1) if m == 5 else ONE
    traces = []
    minimum = None
    tight = []
    for i, h in enumerate(H):
        B = product_matrix(m, H[2 * (i % m)], E)
        traces.append(B)
        for t in (0, -11, 11, -31, 31):
            assert demand(m, h, t) == tuple(
                plus(times(d, 10000 * (-1) ** i), times(b, t))
                for d, b in zip(D, B, strict=True)
            )
    for i, u in enumerate(traces):
        for j, v in enumerate(traces):
            if (i - j) % 2:
                continue
            z = [plus(a, b) for a, b in zip(u, v, strict=True)]
            cand = [x if positive(m, x) else times(x, -1) for x in z[1:3]]
            if positive(m, sub(cand[1], cand[0])):
                cand.reverse()
            best = cand[0]
            assert not positive(m, sub(c, best))
            if best == c:
                tight.append((i, j))
            if minimum is None or positive(m, sub(minimum, best)):
                minimum = best
            if m == 6:
                assert z[2] != ZERO
            if i == 1 and j == 2 * m - 1:
                assert z == [ZERO, c, c, ZERO]
    assert minimum == c

    def below(n):
        # ((2+x)*s-x)^2 <= 4*(1-s*s), s=n/10^9 on the large-root branch.
        l = 10**9
        A = (2 * n, n - l)
        return positive(m, sub((4 * (l * l - n * n), 0), mul(m, A, A)))

    lo, hi = 5 * 10**8, 10**9
    if m == 5:
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if below(mid):
                lo = mid
            else:
                hi = mid
        assert below(lo) and not below(hi)
    return {
        "terms": traces,
        "critical": tight,
        "gap": c,
        "optimum": [lo, hi, 10**9] if m == 5 else None,
    }


def control(m):
    H = gallery(m)
    paired = opposite(m)
    assert all(paired[i] != i and paired[paired[i]] == i for i in range(len(H)))
    groups = []
    for t in (0, 11, 31):
        ans = [demand(m, h, z * t) for h in H for z in (1, -1)]
        assert all(
            demand(m, tuple(times(a, -1) for a in h), t) == demand(m, h, t) for h in H
        )
        for i, j in enumerate(paired):
            assert (ans[2 * i] == ans[2 * j]) == (m == 6)
        P = ans[4]
        R = ans[-4]
        assert sub(P[0], R[0]) == times(ONE if m == 5 else X, -2 * t)
        assert plus(H[2][0], H[2][3]) == plus(H[-2][0], H[-2][3])
        pencil = []
        for p in (11, 31, *PRIMES):
            for r in roots(m, p):
                mod = [tuple(reduce(v, r, p) for v in A) for A in ans]
                pencil.append([p, r, len(set(mod)), mod[4][0], mod[-4][0]])
        # At 31 the quadratic order for six has no scalar root.
        for p in (11, 31):
            both = [tuple((a % p, b % p) for a, b in A) for A in ans]
            assert len(set(both)) == (2 if t % p == 0 else len(set(ans)))
        groups.append([t, len(set(ans)), P, R, pencil])
    return {
        "chambers": H,
        "opposites": paired,
        "results": groups,
        "thresholds": thresholds(m),
    }


def vectors(h):
    return [
        (x, y)
        for x in range(h + 1)
        for y in range(-h, h + 1)
        if gcd(x, y) == 1 and (x > 0 or y > 0)
    ]


def probe(A, x, y):
    # The A input row and B input column before normalization.
    coeff = [s * t for s in x for t in y]
    return tuple(sum(u[k] * c for u, c in zip(A, coeff, strict=True)) for k in range(2))


def norm(x):
    return x[0] * x[0] + x[1] * x[1]


def best(sets, full):
    # First meeting panel in lexical order, enumerate all smaller prices.
    union = 0
    for x in sets:
        union |= x
    if union != full:
        return None
    for k in range(1, 5):
        for inds in combinations(range(len(sets)), k):
            certified = 0
            for i in inds:
                certified |= sets[i]
            if certified == full:
                return list(inds)
    raise AssertionError("more than four probes needed")


def spectral(m, D):
    a, b, c, d = D
    det = sub(mul(m, a, d), mul(m, b, c))
    tr = ZERO
    for e in D:
        tr = plus(tr, mul(m, e, e))
    p = sub(times(tr, 400), plus((160000, 0), mul(m, det, det)))
    return positive(m, sub(tr, (800, 0))) or positive(m, p)


def sensor(m, t, probe_list):
    H = gallery(m)
    letters = [(i, z) for i in range(len(H)) for z in (-1, 1)]
    A = [demand(m, H[i], t * z) for i, z in letters]
    # Remove repeated obligations, retaining whichever comparisons require each.
    requests = {}
    first = {}
    for i, j in combinations(range(len(A)), 2):
        if A[i] == A[j]:
            continue
        diff = tuple(sub(u, v) for u, v in zip(A[i], A[j], strict=True))
        diff = min(diff, tuple(times(u, -1) for u in diff))
        v = requests.get(diff, 0) | 1
        if letters[i][1] != letters[j][1]:
            v |= 2
        if letters[i][0] == letters[j][0]:
            v |= 4
        requests[diff] = v
        first.setdefault(diff, (i, j))
    masks = {
        goal: sum(1 << j for j, v in enumerate(requests.values()) if v & goal)
        for goal in (1, 2, 4)
    }
    free = {name: [] for name in ("integral", "real", "59", "61", "both", "joint")}
    # Both = same list decodes in either field. Joint = two residues can be combined.
    r, s = [min(roots(m, p)) for p in PRIMES]
    for x, y in probe_list:
        a = b = c = d = 0
        dist = 400 * norm(x) * norm(y)
        for i, D in enumerate(requests):
            w = probe(D, x, y)
            if w == ZERO:
                continue
            one = 1 << i
            a |= one
            if positive(m, sub(mul(m, w, w), (dist, 0))):
                b |= one
            if reduce(w, r, 59):
                c |= one
            if reduce(w, s, 61):
                d |= one
        N = len(requests)
        for name, val in zip(free, (a, b, c, d, c | (d << N), c | d), strict=True):
            free[name].append(val)
    panels = {}
    for goal, full in masks.items():
        panels[goal] = {}
        for name, row in free.items():
            f = full | (full << N) if name == "both" else full
            answers = []
            for height in (1, 2):
                count = len(vectors(height)) ** 2
                U = [x & f for x in row[:count]]
                solution = best(U, f)
                answers.append([solution, U.count(f)])
            panels[goal][name] = answers
    blocked = []
    for k, D in enumerate(requests):
        rw = [
            min((i for i, v in enumerate(free[name]) if (v >> k) & 1), default=None)
            for name in ("real", "59", "61")
        ]
        if None in rw:
            blocked.append([first[D], requests[D], D, spectral(m, D), rw])
    return panels, free, masks, blocked


def field_menu(p, m, t):
    root = min(roots(m, p))
    data = [
        {tuple(reduce(v, root, p) for v in demand(m, h, t * e)) for h in gallery(m)}
        for e in (1, -1)
    ]
    full, sign = set(), set()
    projective = [(0, 1)] + [(1, z) for z in range(p)]
    for (i, (a, b)), (j, (c, d)) in product(enumerate(projective), repeat=2):
        readings = [
            {(a * (c * x + d * y) + b * (c * z + d * w)) % p for x, y, z, w in possible}
            for possible in data
        ]
        if readings[0].isdisjoint(readings[1]):
            sign.add((i, j))
            if all(len(x) == len(y) for x, y in zip(readings, data, strict=True)):
                full.add((i, j))
    return full, sign


def class_id(v, p):
    a, b = v
    return 0 if a % p == 0 else 1 + b * pow(a, -1, p) % p


def lift(tables):
    values = []
    counts = [len(S) for S in tables]
    if not all(counts):
        return [counts, [], None]
    for h in range(1, 31):
        bank = [(v, class_id(v, 59), class_id(v, 61)) for v in vectors(h)]
        good = [
            (r, s)
            for r, i, k in bank
            for s, j, l in bank
            if (i, j) in tables[0] and (k, l) in tables[1]
        ]
        values.append(len(good))
        if good:
            return [counts, values, good[0]]
    raise AssertionError("joint height exceeds thirty")


def lifts():
    actual = [
        (m, t, [field_menu(p, m, t) for p in PRIMES]) for m, t in product(RANK, RATES)
    ]
    out = [
        [m, t, *[lift([w[k] for w in menu]) for k in (0, 1)]] for m, t, menu in actual
    ]
    common = [
        lift([set.intersection(*(z[h][k] for m, t, z in actual)) for h in (0, 1)])
        for k in (0, 1)
    ]
    return {"by_case": out, "common": common}


def run():
    # Keep unit entries first to make prefixes the bounded-height banks.
    candidates = []
    for h in (1, 2):
        V = vectors(h)
        candidates.extend(p for p in product(V, repeat=2) if p not in candidates)
    ledger = []
    merged = {}
    for m, t in product(RANK, RATES):
        panels, free, masks, blocked = sensor(m, t, candidates)
        ledger.append([m, t, panels, blocked])
        for goal, F in masks.items():
            N = masks[1].bit_length()
            for name, col in free.items():
                target = F | (F << N) if name == "both" else F
                key = (goal, name)
                old, S = merged.get(key, ([0] * len(candidates), 0))
                shift = target.bit_length()
                merged[key] = (
                    [
                        (o << shift) | (a & target)
                        for o, a in zip(old, col, strict=True)
                    ],
                    (S << shift) | target,
                )
    uniform = []
    for (goal, name), (bank, full) in merged.items():
        uniform.append(
            [
                goal,
                name,
                [[best(bank[:i], full), bank[:i].count(full)] for i in (16, 64)],
            ]
        )
    return {
        "controls": [control(m) for m in RANK],
        "bank": candidates,
        "ledgers": ledger,
        "uniform": uniform,
        "heights": lifts(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    file = parser.parse_args().out
    file.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
