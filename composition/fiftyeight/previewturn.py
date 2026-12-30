"""A marked parity experiment in a single fifteen-step count class."""

from collections import Counter
from itertools import combinations, pairwise, product

from ..liv_pilot.punctures import conjugacy, ordered, ray_reader, third


def path(bits, lane):
    V = [(0, 0)]
    ports = [(0, 0), (1, 0), (1, 1)]
    moves = [(1, 0), (0, 1), (-1, -1)]
    L = []
    for j in range(6):
        i = j % 3
        assert V[-1] == ports[i]
        L.append((i, lane))
        for d in [i] if not lane else [i - 1, i, i, (i + 1) % 3]:
            V.append(tuple(x + y for x, y in zip(V[-1], moves[d], strict=True)))
        lane ^= bits[(i + 1) % 3]
    assert V[-1] == V[0]
    return V, len(set(L)) == 6


def projections(paths):
    P = [(2, 1), (1, -1), (4, 2), (1, 2)]
    out = []
    for j in range(16):
        keys = [q for i, q in enumerate(P) if j >> i & 1]
        read = ray_reader(5, keys)
        R = [read(pairwise(p)) for p in paths]
        assert len({ordered(w)[0] for w in R}) == 1
        sets = (
            R,
            list(map(conjugacy, R)),
            [ordered(w)[1] for w in R],
            [third(*ordered(w)) for w in R],
        )
        out.append([j, *[len(set(Z)) for Z in sets]])
    return out


def run(times, inputs):
    live = []
    for b in product((0, 1), repeat=3):
        for k in (0, 1):
            p, ok = path(b, k)
            assert ok == (sum(b) % 2 == 1)
            if ok:
                live.append([b, k, p])
    E = [Counter(pairwise(p)) for _, _, p in live]
    assert all(c == E[0] for c in E) and len(E[0]) == 15
    for i in range(3):
        assert len({(b[i - 1], b[i]) for b, _, p in live}) == 4
    first = [p for _, k, p in live if not k]
    return {
        "series": [repeated(m) for m in (1, 2, 3)],
        "paths": live,
        "fixed": projections(first),
        "any": projections([p for _, _, p in live]),
    }


def repeated(m):
    from fractions import Fraction as Q
    from math import comb

    C = [sum(1 << j for j in v) for v in combinations(range(2 * m), m)]
    mass = 0
    pair = Counter()
    for a, b, c in product(C, repeat=3):
        x = (a & ~b).bit_count()
        y = (b & ~c).bit_count()
        z = (c & ~((a >> 1) | ((a & 1) << (2 * m - 1)))).bit_count()
        pair[x, y] += 1
        mass += (2 * x - m) * (2 * y - m) * (2 * z - m)
    q = comb(2 * m, m)
    assert sum(pair.values()) == q**3
    assert all(
        pair[x, y] == q * comb(m, x) ** 2 * comb(m, y) ** 2
        for x, y in product(range(m + 1), repeat=2)
    )
    k = Q(mass, 8 * q**3)
    assert k == Q(m**3, 8 * (2 * m - 1) ** 3)
    return [m, q**3, str(k)]
