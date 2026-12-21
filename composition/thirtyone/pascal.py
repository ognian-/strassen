"""Cover larger positive sectors and use disjoint area coordinates as backups."""

from collections import Counter
from itertools import combinations
from math import lcm

from ..persistence_pilot import homology
from ..twentynine.pascal import TemporaryDirectory, comb, p
from ..twentynine.private import F, contract, work2_loops
from .common import earlier as old


def run(times, inputs):
    with TemporaryDirectory() as d:
        exe = p.compile_solver(d)
        (row,) = p.solve(exe, p.prepare(cap=-2, sample=[]) + "512 48\n")
    for i, k in enumerate((512, 48, 48), 1):
        assert row[2 * i - 2] == sum(
            comb(3, i) * comb(g - 1, i - 1) * (19 + 32 * g) for g in range(i, k + 1)
        )
    # A polygon on the probability simplex is closed, hence each row
    # of its antisymmetric area array sums to zero.
    results = []
    for trial, reference in enumerate(old("private")):
        k = reference["dimension"]
        loops = list(work2_loops().values())
        if k == 29:
            loops = [(0, *contract(t)[1:3]) for t in loops]
        w = [
            [1] * k,
            [1 + i % 4 for i in range(k)],
            [1 + (i * i + 2 * i) % 17 for i in range(k)],
        ][trial // 2 % 3]
        H = [F(x * (1 + 2 * (i % 3 if trial % 2 else 0)), 2) for i, x in enumerate(w)]

        def v(*a):
            return tuple(
                (h + w[i] * a.count(i)) / (sum(H) + sum(w[j] for j in a))
                for i, h in enumerate(H)
            )

        polys = [
            [x for i, j in zip(t, t[1:] + t[:1]) for x in (v(i), v(i, j))]
            for t in loops
        ]
        den = lcm(*(x.denominator for t in polys for z in t for x in z))
        paths = [[[int(den * x) for x in z] for z in t] for t in polys]
        # All surviving private area rows are diagonal and can be eliminated.
        # At most two remaining columns require a rank check.
        private = [(i, i + 14) for i in range(1, 15)]
        coords = list(combinations(range(k), 2))

        def areas(t):
            edges = list(zip(t, t[1:] + t[:1]))
            return {
                (a, b): sum(x[a] * y[b] - x[b] * y[a] for x, y in edges)
                for a, b in coords
            }

        cross = list(map(areas, paths))
        for i, pair in enumerate(private):
            assert all(
                q[pair] == 2 * den**2 * F(reference["area"][i]) * (i == j)
                for j, q in enumerate(cross)
            )

        def rank(drop):
            unseen = [i for i, pair in enumerate(private) if set(pair) & drop]
            if not unseen:
                return 14
            pivot = None
            for pair in coords:
                if set(pair) & drop:
                    continue
                q = [cross[i][pair] for i in unseen]
                if not any(q):
                    continue
                if len(q) == 1:
                    return 14
                if pivot and q[0] * pivot[1] != q[1] * pivot[0]:
                    return 14
                pivot = q
            return 14 - len(unseen) + bool(pivot)

        # Compare neighbouring routes on both sides of their private edge.
        # Omit the common terminal axis which fills all cliques at once.
        distances = {}
        for i, j in combinations(range(14), 2):
            for h in range(1, 6):
                terms = [(x - y) ** 2 for x, y in zip(paths[i][h], paths[j][h])]
                distances[i, j, h] = sum(terms), terms
        cuts = sorted(s for s, _ in distances.values())
        limits = sorted({cuts[len(cuts) * q // 10] for q in (1, 3, 5)})

        def profile(drop):
            out = []
            for limit in limits:
                graphs = [set() for _ in range(6)]
                for (i, j, h), (s, diffs) in distances.items():
                    if s - sum(diffs[a] for a in drop) <= limit:
                        graphs[h].add((i, j))
                full = set.union(*graphs)
                out.append(
                    [
                        homology(14, set.union(*graphs[1:4]), full),
                        homology(14, set.union(*graphs[3:]), full),
                    ]
                )
            return out

        base = profile(())
        counts = Counter()
        witnesses = {}
        for a, b in coords:
            h = rank({a, b})
            for t in paths:
                for x in t:
                    m = den - sum(x[j] for j in range(k) if j not in (a, b))
                    u = sum((j + 1) * v for j, v in enumerate(x)) - sum(
                        (j + 1) * x[j] for j in range(k) if j not in (a, b)
                    )
                    assert u - (a + 1) * m == (b - a) * x[b] and m == x[a] + x[b]
            obs = profile((a, b))
            key = h, int(obs != base)
            counts[key] += 1
            witnesses.setdefault(key, [a, b, obs])
        results.append(
            dict(
                k=k,
                scale=den,
                limits=limits,
                base=base,
                counts=sorted(counts.items()),
                examples=sorted(witnesses.items()),
            )
        )
    return dict(range=row, erased=results)
