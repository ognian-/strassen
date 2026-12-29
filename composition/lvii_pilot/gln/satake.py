"""Oriented degree-one lattice neighbors, shell commutators and first scalar returns."""

import hashlib
import json
from collections import Counter
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, product
from math import gcd, prod


def number(d, q):
    return (q**d - 1) // (q - 1)


def factorial(d, q):
    return prod(number(i, q) for i in range(1, d + 1))


def weight(a, q):
    """Stabilizer index for a sorted normalized coweight."""
    u = factorial(len(a), q)
    v = prod(factorial(k, q) for k in Counter(a).values())
    assert u % v == 0
    return (u // v) * q ** sum(max(y - x - 1, 0) for x, y in combinations(a, 2))


def states(d, r):
    return sorted(
        ((0,) + s for s in combinations_with_replacement(range(r + 1), d - 1)),
        key=lambda a: (a[-1], sum(a), a),
    )


@lru_cache(maxsize=16384)
def step(a, q, s):
    targets = Counter()
    for i in range(len(a)):
        z = list(a)
        z[i] += s
        z.sort()
        targets[tuple(t - z[0] for t in z)] += q ** (i if s == 1 else len(a) - i - 1)
    return tuple(targets.items())


def advance(v, q, s, r):
    out = Counter()
    for a, c in v.items():
        for b, n in step(a, q, s):
            if b[-1] <= r:
                out[b] += c * n
    return out


def words(d, q, r, word):
    origin = (0,) * d
    v = {origin: 1}
    for s in word:
        v = advance(v, q, s, r)
    return v


def defect(a, q, r):
    if a[-1] != r:
        return 0
    d = len(a)
    return (q ** (d - a.count(r)) - q ** (d - a.count(0))) // (q - 1)


def from_state(a, q, s, r):
    return advance(advance({a: 1}, q, s, r), q, -s, r)


def shell(d, q, r):
    support = []
    modulus = number(d, q) * q ** ((d - 1) * (r - 1) + 1)
    for a in states(d, r):
        w = weight(a, q)
        v = from_state(a, q, 1, r)
        t = from_state(a, q, -1, r)
        v.subtract(t)
        expected = defect(a, q, r)
        assert v == Counter({a: expected})
        if expected:
            assert w * expected % modulus == 0
            support.append((a, expected))
        for s in (1, -1):
            # The full product, and each individual outside-and-back term.
            full = from_state(a, q, s, r + 1)
            assert full == from_state(a, q, -s, r + 1)
            inside = from_state(a, q, s, r)
            leak = Counter({b: n for b, n in full.items() if b[-1] <= r})
            leak.subtract(inside)
            n = a.count(r if s == 1 else 0)
            assert leak == Counter(
                {a: q ** (d - n) * number(n, q) if a[-1] == r else 0}
            )
            for b, c in step(a, q, s):
                assert w * c == weight(b, q) * dict(step(b, q, -s))[a]
    assert len(support) == 2 * sum(
        1 for a in states(d, r) if a[-1] == r and a.count(0) > a.count(r)
    )
    if d == 3:
        assert support == [((0, 0, r), q), ((0, r, r), -q)]
    return len(support), gcd(*(weight(a, q) * e for a, e in support)) // modulus


def early(d, q, r):
    """Enumerate all words up to the predicted first order, retaining the centre."""
    first = 2 * (r + 1)
    origin = (0,) * d
    factors = set()
    examined = 0

    def visit(full, cut, word):
        nonlocal examined
        examined += 1
        leak = full.get(origin, 0) - cut.get(origin, 0)
        if len(word) < first:
            assert leak == 0
            for s in (1, -1):
                visit(advance(full, q, s, r + 1), advance(cut, q, s, r), word + (s,))
            return
        if sum(word):
            assert not leak
            return
        u = number(d, q)
        p = q ** (d - 1)
        if len(set(word[: r + 1])) == 1:
            assert leak == u * p**r
        else:
            assert leak == u * q * number(d - 1, q) * p ** (r - 1)
        factors.add((leak, full.get(origin, 0), cut.get(origin, 0)))

    visit({origin: 1}, {origin: 1}, ())
    assert len(factors) == 2 and len({full for _, full, _ in factors}) == 1
    lo, hi = sorted(factors)
    delta = hi[0] - lo[0]
    assert delta == number(d, q) * q ** ((d - 1) * (r - 1) + 1) * number(d - 2, q)
    return {
        "words": examined,
        "radius": r,
        "first": first,
        "delta": delta,
        "leak_full_cut": [lo, hi],
    }


def elementary_divisors(m, p):
    """Pivot on a smallest valuation over Z_(p) using exact integer row steps."""

    def val(t):
        k = 0
        while t % p == 0:
            t //= p
            k += 1
        return k

    powers = []
    while m:
        v, i, j = min(
            (val(t), i, j) for i, r in enumerate(m) for j, t in enumerate(r) if t
        )
        powers.append(v)
        m[0], m[i] = m[i], m[0]
        u = m[0][j] // (p**v)
        m = [
            [
                u * a - r[j] // (p**v) * b
                for k, (a, b) in enumerate(zip(r, m[0]))
                if k != j
            ]
            for r in m[1:]
        ]
    return tuple(v - powers[0] for v in powers)


def direct(a, p, s):
    """Enumerate projective row covectors (plus) and column lines (minus)."""
    d = len(a)
    targets = Counter()
    for j in range(d):
        for suffix in product(range(p), repeat=d - j - 1):
            vec = (0,) * j + (1,) + suffix
            m = [
                [int(i == k) * (1 if s == 1 else p) for k in range(d)] for i in range(d)
            ]
            if s == 1:
                m[j] = [-v for v in vec]
                m[j][j] = p
            else:
                for i in range(d):
                    m[i][j] = vec[i]
            mat = [[p**e * x for x in row] for row, e in zip(m, a)]
            targets[elementary_divisors(mat, p)] += 1
    return targets


def replay():
    s = states(3, 2)
    plus, minus = (
        [[dict(step(x, 2, h)).get(y, 0) for y in s] for x in s] for h in (1, -1)
    )
    w = [weight(x, 2) for x in s]
    support = [[i, i, defect(x, 2, 2)] for i, x in enumerate(s) if defect(x, 2, 2)]
    return {
        "type_order": list(map(list, s)),
        "orbit_sizes": w,
        "T_plus": plus,
        "T_minus": minus,
        "commutator_support": support,
    }


def old_panel(root):
    path = root / "theory169-parahoric-Satake-panel.json"
    old = json.loads(path.read_bytes())["affine_compression"]
    extra = root / old["source"]
    assert hashlib.sha256(extra.read_bytes()).hexdigest() == old["source_sha256"]
    assert replay() == {k: old[k] for k in replay()}
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run():
    tested = []
    for d, p, s in product(range(2, 5), (2, 3), (-1, 1)):
        z = 0
        for a in states(d, 2):
            c = direct(a, p, s)
            assert c == Counter(dict(step(a, p, s)))
            z += sum(c.values())
        tested.append([d, p, s, z])
    shells = [
        [d, q, r, *shell(d, q, r)]
        for d, q, r in product(range(3, 8), (2, 3, 4, 5), range(1, 5))
    ]
    fronts = [
        {"d": d, "q": q, **early(d, q, r)}
        for d, q, r in product((3, 4, 5), (2, 3), range(1, 4))
    ]
    return {
        "lattice_neighbors": tested,
        "historical": replay(),
        "early": fronts,
        "shell_columns": [
            "d",
            "q",
            "radius",
            "rank",
            "weighted_gcd_over_universal_divisor",
        ],
        "shells": shells,
    }
