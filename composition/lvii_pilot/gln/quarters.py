"""Check the quarter-turn construction as Laurent matrices with integral coefficients."""

from collections import Counter
from itertools import combinations, product
from math import comb

from . import clifford as c


def turn(h, a):
    """Signed basis action of R, determined by the image of the vacuum."""
    b = sum(1 << (2 * i) for i in range(h))
    sign = 1
    for j in reversed(range(2 * h)):
        if a & (1 << j):
            # In each adjacent pair p1 goes to p2, p2 to q1.
            i = 1 << (j ^ 1)
            assert bool(b & i) == bool(j % 2)
            sign *= c.side(i, b)
            b ^= i
    return b, sign


def cover(h):
    rows = [turn(h, a) for a in range(4**h)]
    assert len({b for b, _ in rows}) == 4**h
    for a, (b, s) in enumerate(rows):
        assert (a ^ b).bit_count() == h
        for j in range(2 * h):
            i = 1 << j
            k = 1 << (j ^ 1)
            assert bool(a & i) == (bool(b & k) ^ bool(j % 2))
            u, t = rows[a ^ i]
            assert u == b ^ k and t * c.side(i, a) == s * c.side(k, b)
    return rows


def laurent(h):
    """Compute E directly from a L_d(a^-1), keeping signs and all monomials."""
    assert h > 0 and h % 2 == 0
    n = 2 * h
    d = c.bits(n)
    rows = cover(h)
    out = Counter()
    for a, (b, m) in enumerate(rows):
        for j, (u, v), z in c.entries(n, a, b):
            r, k = rows[u]
            e = tuple(int(bool(i & r)) - int(bool(i & b)) for i in d)
            for s in range((n - j) // 2 + 1):
                out[j + 2 * s, r, v, e] += z * m * k * comb(h // 2 + s - 1, s)
    return {k: z for k, z in out.items() if z}


def local(h, a, I):
    """Hit each indicated pair once, in the two-bit basis."""
    b, m, e = a, 1, [0] * (2 * h)
    for i in I:
        x = (a >> (2 * i)) & 3
        sign = -1 if x & 2 else 1
        e[2 * i + int(x in (1, 2))] = sign
        m *= sign
        b ^= 3 << (2 * i)
    return b, m, tuple(e)


def predicted(h):
    table = {}
    for j in range(h + 1):
        for I in combinations(range(h), j):
            for a in range(4**h):
                b, m, e = local(h, a, I)
                table[j, b, a, e] = m
    return table


def trace_polynomial(h, types):
    """Trace E_h(R) times selected E_j(gR), keeping a separate variable per type."""
    assert sum(types) == h
    positions = range(h)
    table = [Counter(), Counter()]
    z = (0,) * (2 * h)
    choices = [tuple(combinations(positions, m)) for m in types]
    for L in product(*choices):
        for a in range(4**h):
            b, m, mon = a, 1, []
            for i in L:
                b, s, e = local(h, b, i)
                m *= s
                mon.append(e)
            b, s, _ = local(h, b, positions)
            if a == b:
                assert all(e != z for e in mon)
                table[a.bit_count() % 2][tuple(mon)] += m * s
    assert not (table[0].keys() & table[1].keys())
    for t in table:
        assert set(t.values()) == {1}
    return [len(x) for x in table]


def run():
    data = []
    for h in (2, 4):
        t = laurent(h)
        assert t == predicted(h)
        data.append(
            {
                "pairs": h,
                "entries": len(t),
                "per_degree": [sum(k[0] == j for k in t) for j in range(2 * h + 1)],
            }
        )
    checks = []
    for a in [(2,), (1, 1), (4,), (3, 1), (2, 2), (2, 1, 1), (1, 1, 1, 1)]:
        counts = trace_polynomial(sum(a), a)
        checks.append({"multiplicities": a, "parities": counts})
    return {"symbolic": data, "full_support": checks}
