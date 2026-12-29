"""Integral orbit sums of pairs of D4 root-lattice weights on the pinned diagram orbit."""

from collections import Counter
from itertools import combinations_with_replacement, permutations, product
from math import factorial, prod

from .triality import orbit

SLOTS = tuple(permutations(range(4)))
SIGNS = tuple(s for s in product((1, -1), repeat=4) if prod(s) == 1)
X = (2, 0, 2, 2)
Y = (0, 2, 2, -2)


def frames():
    def marked(w, sgn):
        return orbit((*w[:3], sgn * w[-1]))

    a, b = (((marked(X, s)), (marked(Y, s))) for s in (1, -1))
    return [(v[0][i], v[1][i]) for i in range(3) for v in (a, b)]


def relation(v):
    assert len(v) == 6
    d = [v[j] - v[j + 1] for j in (0, 2, 4)]
    return (
        all((x - v[0]) % 4 == 0 for x in v)
        and all(t % 16 == 0 for t in d)
        and sum(d) % 64 == 0
    )


def key(x):
    """Reduction modulo 4 times the root lattice."""
    assert not sum(x) % 2
    return (sum(a // 4 for a in x) % 2, *[a % 4 for a in x])


def weights():
    for a in product(range(4), repeat=4):
        if not sum(a) % 2:
            yield a
            yield (a[0] + 4, *a[1:])


def action(x):
    return [tuple(x[p[i]] * s[i] for i in range(4)) for p in SLOTS for s in SIGNS]


def pair_values(pair, indices):
    ans = [0] * 6
    for v in pair:
        for i, k in enumerate(indices):
            a, b = k[v[0]], k[v[1] + 256]
            ans[i] += (1, 0, -1, 0)[(a + b) % 4]
    return tuple(ans)


def dot(a, b):
    v = sum(x * y for x, y in zip(a, b, strict=True))
    assert not v % 2
    return v // 2


def direct(x, y):
    # Distinct characteristic-zero weights, followed by evaluation.
    assert sum(x) % 2 == sum(y) % 2 == 0
    p = set(zip(action(x), action(y), strict=True))
    return tuple(
        sum((1, 0, -1, 0)[(dot(a, s) + dot(b, t)) % 4] for a, b in p)
        for s, t in frames()
    )


def orbit_map():
    basis = list(weights())
    ids = {key(x): i for i, x in enumerate(basis)}
    assert len(ids) == 256
    ops = [[ids[key(u)] for u in action(x)] for x in basis]
    log = [[dot(x, t) for t in pair for x in basis] for pair in frames()]
    owner = {}
    vals = []
    for i, j in product(range(256), repeat=2):
        if (i, j) in owner:
            continue
        pairs = set(zip(ops[i], ops[j], strict=True))
        v = pair_values(pairs, log)
        vals.append((len(pairs), v))
        for t in pairs:
            owner[t] = (len(pairs), v)
    assert len(owner) == 65536 and len(vals) == 781
    assert (1, (-1, -1, 1, 1, -1, -1)) in vals
    return ids, owner, vals


def normal_forms():
    V = [
        (a, b) for a, b in product(range(8), repeat=2) if (a, b) <= ((-a) % 8, (-b) % 8)
    ]
    assert len(V) == 34
    for w in combinations_with_replacement(V, 4):
        a, b = zip(*w)
        if sum(a) % 2 or sum(b) % 2:
            continue
        h = Counter(w)
        zero = h[(0, 0)]
        stab = prod(factorial(i) for i in h.values()) << (max(zero - 1, 0))
        yield a, b, 192 // stab
        if not zero:
            yield (-a[0], *a[1:]), (-b[0], *b[1:]), 192 // stab


def run():
    ids, owner, vals = orbit_map()
    seen = {}
    signed = Counter()
    checks = 0
    for a, b, n in normal_forms():
        m, v = owner[ids[key(a)], ids[key(b)]]
        assert n % m == 0
        row = tuple(t * (n // m) for t in v)
        assert relation(row)
        if row not in seen:
            assert direct(a, b) == row
            seen[row] = (a, b, n, m)
        checks += 1
        d = tuple((row[j] - row[j + 1]) // 16 for j in (0, 2, 4))
        signed[d] += 1
        vs = sorted(map(abs, d))
        assert vs[0] == 0 and vs[1] == vs[2] and vs[2] in (0, 1, 2, 4)
        if vs[2] == 1:
            assert sum(d) == 0
    assert checks == 31494 and len(seen) == 105
    return {
        "weyl_group": len(SLOTS) * len(SIGNS),
        "quotient_orbits": len(vals),
        "unsafe_quotient_orbits": sum(not relation(v) for _, v in vals),
        "representatives": checks,
        "distinct": len(seen),
        "differences_over_16": [[d, n] for d, n in sorted(signed.items())],
        "rows": [[r, *seen[r]] for r in sorted(seen)],
    }
