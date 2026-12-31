"""A successful restriction and a failed completion at the first two-direction size."""

from itertools import product

from ..fiftyeight.exterior import (
    Basis,
    multiply,
    outer,
    requested,
    rotate,
    sub,
    vectors,
)

S = vectors()
base = [outer(x, y) for x, y in S]
old = [outer(a, b, 16) for a, b in product(base, repeat=2)]
target = [outer(a, b, 16) for a, b in product(requested(False), requested(True))]
large = [
    {i * 16 + k: t for k, t in x.items()}
    for i in range(16)
    for x in base + requested(True)
]
tau_set = [(1, 0, 0, 1), (1, 0, 0, -1), (0, 1, 1, 0), (1, 1, 0, 2), (2, 0, 1, 1)]


def phase(u, v, x, y):
    # The local turn rotates the two angular coordinates oppositely.
    a, b = rotate(u, v)
    sub(a, u, 1)
    sub(b, v, 1)
    return (
        {i: x * u.get(i, 0) + y * a.get(i, 0) for i in range(4)},
        {i: x * v.get(i, 0) + y * b.get(i, 0) for i in range(4)},
    )


def interior(t):
    a, c, d, e = t
    candidates = [
        ((0, x, y), (-x * y, y * y, -y * y, -x * y))
        for x, y in [(0, 1), (1, 1), (c - d, a + e)]
    ]
    candidates += [
        ((1, 1, 1), (0, 0, -2, 0)),
        ((2, 1, 1), (0, -2, 0, 0)),
        ((5, 1, 1), (1, 1, -1, -1)),
    ]
    chosen = []
    span = Basis()
    for (s, x, y), z in candidates:
        if sum(p * q for p, q in zip(z, t, strict=True)):
            continue
        if not span.add(dict(enumerate(z))):
            continue
        w = outer(*phase(*S[s], x, y))
        r = dict(w)
        for k, b in zip(z, requested(True), strict=True):
            sub(r, b, k)
        assert Basis().include(base + [r]) == 7
        chosen.append((w, z))
    assert len(chosen) == 3
    return chosen


def term(t, p, q, u, v):
    # Complex dyadic lines stored as pairs of integers. All adjugates are real.
    a, c, d, e = t
    L = ((e, -c), (-d, a))
    X = {}
    Y = {}
    for i, k in product(range(2), repeat=2):
        f = p[i] * (u + 1j * v)
        X[(2 * i + k) * 4 + 2 * k] = int(f.real)
        X[(2 * i + k) * 4 + 2 * k + 1] = -int(f.imag)
        for j in range(2):
            h = q[i].conjugate() * (u - 1j * v) * L[j][k]
            Y[(2 * k + i) * 4 + j] = int(h.real)
            Y[(2 * k + i) * 4 + j + 2] = -int(h.imag)

    def rk(z):
        return Basis().include(
            [{i: z.get(j * 4 + i, 0) for i in range(4)} for j in range(4)]
        )

    return multiply(X, Y), [rk(X), rk(Y)]


def readings(f):
    ans = []
    for row in range(16):
        z = {k: f.get(row * 16 + k, 0) for k in range(16)}
        g = {}
        for i, j in product(range(2), repeat=2):
            m = z[4 * (2 * i) + j]
            n = z[4 * (2 * i + 1) + j]
            assert m == z[4 * (2 * i + 1) + 2 + j]
            assert -n == z[4 * 2 * i + 2 + j]
            g[2 * i + j] = n
        ans.append(g)
    return ans


def contract(g, t):
    return {i: sum(x[j] * t[j] for j in range(4)) for i, x in enumerate(g)}


class Quotient:
    def __init__(self):
        # Linear coordinates on all forms modulo the 49 old ones and the
        # separate output space. Each stage reuses the same two maps.
        self.pre = Basis()
        self.pre.include(old)
        self.total = Basis()
        self.total.include(old + target)
        self.all = Basis()
        self.all.include(large)

    @staticmethod
    def drop(row, h):
        w = dict(row)
        for j in sorted(h.rows):
            if w.get(j, 0):
                sub(w, h.rows[j], w[j])
        return w

    def series(self, init, add):
        rows = [Basis(), Basis(), Basis()]
        report = []
        for i, f in enumerate(init + add):
            for r, h in zip(rows, (self.pre, self.total, self.all), strict=True):
                r.add(self.drop(f, h))
            if i + 1 >= len(init):
                x, y, d = [len(r.rows) for r in rows]
                report.append([i + 1, x, y, d, x - y])
        return report


def stems(tag):
    if tag == "full":
        return [((1, 1j), (1, s * 1j)) for s in (1, -1)]
    if tag == "row":
        return [((1, 0), (1, 1j)), ((0, 1), (1, 1j))]
    if tag == "column":
        return [((1, 1j), (1, 0)), ((1, 1j), (0, 1))]
    if tag == "skew":
        return [((1, 1j), (1, 1j)), ((1, 1 + 2j), (1, 2 - 3j))]
    raise ValueError(tag)


def assess(t, tag, maps):
    seeds = interior(t)
    slots = [outer(a, x, 16) for x, z in seeds for a in base]
    diff = []
    ranks = []
    banks = []
    for p, q in stems(tag):
        bank = []
        for u, v in [(1, 0), (0, 1), (1, 1)]:
            w, rr = term(t, p, q, u, v)
            bank.append(w)
            ranks.append(rr)
            if v:
                delta = dict(w)
                sub(delta, bank[0], u * u + v * v)
                diff.append(readings(delta))
        banks.append(bank)
    coordinates = [contract(g, t) for g in diff]
    width = Basis().include(coordinates)
    assert Basis().include(coordinates + requested(False)) == 4
    other = []
    for f in [z for w, z in seeds]:
        issues = [contract(g, f) for g in diff]
        other.append(
            [Basis().include(requested(False) + issues), Basis().include(base + issues)]
        )
    orders = []
    for order in ["000111", "010101"]:
        a = iter(banks[0])
        b = iter(banks[1])
        seq = [next(a) if v == "0" else next(b) for v in order]
        stages = maps.series(slots, seq)
        assert stages[0] == [21, 21, 9, 0, 12]
        orders.append(stages)
    return {
        "mark": t,
        "basis": [z for w, z in seeds],
        "axes": tag,
        "ranks": ranks,
        "projected": width,
        "readings": [[int(v[i]) for i in range(16)] for v in coordinates],
        "other": other,
        "orders": orders,
    }


def run(times, inputs):
    maps = Quotient()
    return [
        assess(t, j, maps)
        for t, j in product(tau_set, ("full", "row", "column", "skew"))
    ]
