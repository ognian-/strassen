"""What can be transported backwards given the exact prefix and geometric readings?"""

from collections import Counter
from itertools import pairwise, product

from ..fiftytwo.histories import offset
from ._cutdata import audit, row, rows


def triples(a, code, u):
    # Use sparse positions, indexed from zero. The first fixed suffix one is at 1.
    k = len(u)
    assert sum(u) == a and len(code) == a
    z = [i for i, t in enumerate(u) if t] + [k + 1]
    for j, r in enumerate(code):
        i = 3 + 3 * j  # last displaced suffix one, indexed from 1
        m = 2 * 3 ** (i + j - 1)
        for t in ((r + 1) % 3, (r + 2) % 3, r):
            z.append(z[-1] + 1 + t * m)
    return z[-1] + 1, z


def sparse(n, pos):
    h = 3 ** len(pos)
    B = 0
    for i in pos:
        B = (3 * B + pow(2, i, h)) % h
    g = n - pos[-1] + pos[0]
    Q = g * g + sum((j - i) ** 2 for i, j in pairwise(pos))
    G = n - g + pos[1] if pos[0] == 0 else 0
    return B, (g, n * n + Q - 2 * n * g, G)


def sharp(a, u):
    k = len(u)
    old = set()
    public = set()
    for code in product(range(3), repeat=a):
        n, P = triples(a, code, u)
        B, here = sparse(n, P)
        D, there = sparse(n, [i - k for i in P[a:]] + [i + n - k for i in P[:a]])
        h = 3 ** len(P)
        assert (pow(2, k, h) * D - 3**a * B - pow(2, n, h) * offset(u)) % h == 0
        public.add((n, len(P), D, here, there))
        old.add(B)
        if a <= 2:
            bits = [0] * n
            for i in P:
                bits[i] = 1
            w = tuple(bits)
            for W, Z, L in ((w, B, here), (w[k:] + w[:k], D, there)):
                x = row(W)
                audit(x)
                assert Z == x.z and L == (x.g[0], x.R[0], x.G[0])
    assert len(public) == 1 and len(old) == 3**a
    return [u, *next(iter(public)), len(old), min(old), max(old)]


def bits(w):
    return "".join(map(str, w))


def examine(n, fails):
    W = rows(n)
    data = {x.w: (x, offset(x.w), audit(x)) for x in W}
    units = Counter((x.s, x.z) for x in W)
    audits = []
    for k in range(1, n + 1):
        maps = [{} for _ in range(4)]
        bad = [set() for _ in maps]
        sizes = {}
        for w, (x, B, Y) in data.items():
            u, v = w[:k], w[k:]
            U = offset(u)
            a = sum(u)
            h = 3**x.s
            y, D, H = data[v + u]
            assert D * (1 << k) == B * 3**a + ((1 << n) - h) * U
            assert (pow(2, n, h) * H - y.z) % h == 0
            assert (pow(2, n, h) * Y - x.z) % h == 0
            price = 3**a
            t = ((1 << k) * (D % (price * h)) - ((1 << n) - h) * U) % (price * h)
            assert t == price * x.z
            assert y.g == x.g[k:] + x.g[:k]
            assert y.R == x.R[k:] + x.R[:k]
            assert y.G == x.G[k:] + x.G[:k]
            base = (x.s, y.z, u)
            r = (x.R[0], x.G[0])
            rg = (*r, x.g[0])
            both = (*rg, y.R[0], y.G[0], y.g[0])
            for j, readings in enumerate(((), r, rg, both)):
                key = (*base, readings)
                first, old = maps[j].setdefault(key, (w, x.z))
                if old != x.z:
                    bad[j].add(key)
                    fails.setdefault(
                        str(j),
                        [
                            n,
                            k,
                            x.s,
                            y.z,
                            bits(u),
                            readings,
                            bits(first),
                            old,
                            bits(w),
                            x.z,
                        ],
                    )
            sizes.setdefault(key, set()).add(x.z)
        mult = Counter(map(len, sizes.values()))
        assert sum(count for size, count in mult.items() if size > 1) == len(bad[-1])
        audits.append(
            [k, [len(m) for m in maps], [len(m) for m in bad], sorted(mult.items())]
        )
    return [n, len(W), len(units), max(units.values()), audits]


def run(times, inputs):
    fails = {}
    tests = [examine(n, fails) for n in range(1, 17)]
    first = row(tuple(map(int, "1100000011")))
    second = row(tuple(map(int, "1110000001")))
    assert [(x.z, x.R[0], x.G[0]) for x in (first, second)] == [
        (29, 132, 10),
        (2, 132, 10),
    ]
    return {
        "byLength": tests,
        "first": fails,
        "LIII": [first, second],
        "families": [
            sharp(a, u) for a in range(1, 8) for u in [(1,) * a, (0, 1) * a + (0,)]
        ],
    }
