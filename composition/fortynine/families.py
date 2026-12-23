"""One diagonal frame per site, one shared multiplication per unordered pair."""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import comb

from .shapes import HOSTS, indices


def family(labels):
    # Rows (a_i,b_i) times columns (c_j,d_j).
    terms = []
    for i, t in enumerate(labels):
        terms.append(
            (
                ("P", i),
                {(i, 1): 1},
                {(i, 1): 1, (i, 0): -t},
                {(i, j): 1 if i == j else -1 for j in range(len(labels))},
            )
        )
        terms.append(
            (
                ("Q", i),
                {(i, 0): 1, (i, 1): t},
                {(i, 0): 1},
                {(j, i): 1 for j in range(len(labels))},
            )
        )
    for i, j in combinations(range(len(labels)), 2):
        s, t = labels[i], labels[j]
        h = F(1, s - t)
        # Shared correction and the two directed terms.
        terms.append(
            (
                ("S", i, j),
                {(i, 0): 1, (i, 1): s, (j, 0): -1, (j, 1): -t},
                {(i, 0): -s * h, (i, 1): h, (j, 0): -t * h, (j, 1): h},
                {(i, j): 1, (j, i): 1},
            )
        )
        for a, b in [(i, j), (j, i)]:
            k = F(1, labels[a] - labels[b])
            terms.append(
                (
                    ("L", a, b),
                    {(a, 0): -1, (a, 1): -labels[b], (b, 0): 1, (b, 1): labels[b]},
                    {
                        (q, u): v * k
                        for q in (a, b)
                        for u, v in enumerate((-labels[a], 1))
                    },
                    {(a, b): 1},
                )
            )
    return terms


def verify(n):
    T = family(range(n))
    value = Counter()
    counts = Counter()
    for _, x, y, w in T:
        for i, u in x.items():
            for j, v in y.items():
                for k, r in w.items():
                    value[i, j, k] += u * v * r
                    counts[i, j, k] += int(bool(u * v * r))
    target = {
        ((i, h), (j, h), (i, j)) for i in range(n) for j in range(n) for h in (0, 1)
    }
    assert {q: z for q, z in value.items() if z} == dict.fromkeys(target, 1)
    for t in range(n):
        projected = [
            (tag, x, y, {k: v for k, v in w.items() if t not in k})
            for tag, x, y, w in T
            if t not in tag[1:]
        ]
        smaller = family([k for k in range(n) if k != t])

        def f(k):
            return k + int(k >= t)

        lifted = [
            (
                (tag[0], *map(f, tag[1:])),
                {(f(k), h): v for (k, h), v in x.items()},
                {(f(k), h): v for (k, h), v in y.items()},
                {(f(i), f(j)): v for (i, j), v in w.items()},
            )
            for tag, x, y, w in smaller
        ]
        assert projected == lifted
    return [
        n,
        len(T),
        sorted(Counter(counts[q] for q in target).items()),
        len(value) - len(target),
    ]


def dictionary(sh):
    a, b, c = sh
    V = a * b * c
    d = [b * c, c * a, a * b]
    total = 1
    for m in d:
        total *= comb(m + 1, 2)
    two = comb(V, 2) + sum(m * (m - 1) * comb(k, 2) for m, k in zip(d, sh))
    one = V**3 - 2 * two
    return [total - one - two, one, two]


def run(times, inputs):
    log = []
    from ..geometry import basis

    for sh, H in HOSTS.items():
        a, b, c = sh
        # Boundary of a triangle in the three edge groups.
        edges = [
            (1 << (i * b + j))
            | (1 << (a * b + j * c + k))
            | (1 << (a * b + b * c + k * a + i))
            for i in range(a)
            for j in range(b)
            for k in range(c)
        ]
        beta = len(edges) - len(basis(edges))
        assert beta == (a - 1) * (b - 1) * (c - 1)
        cycles = []
        for i in range(1, a):
            for j in range(1, b):
                for k in range(1, c):
                    m = sum(
                        1 << ((u * b + v) * c + w)
                        for u in (0, i)
                        for v in (0, j)
                        for w in (0, k)
                    )
                    v = 0
                    for h in indices(m):
                        v ^= edges[h]
                    assert v == 0
                    cycles.append(m)
        assert len(basis(cycles)) == beta
        log.append(
            [
                sh,
                beta,
                comb(a, 2) * comb(b, 2) * comb(c, 2),
                dictionary(sh),
                a * b * c - len(H),
            ]
        )
    return dict(
        shapes=log, rational=[verify(n) for n in [2, 3, 4, 5, 6, 8, 12, 16, 24, 32]]
    )
