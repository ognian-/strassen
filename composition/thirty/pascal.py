"""Cover larger positive sectors and use disjoint area coordinates as backups."""

from itertools import combinations

from ..twentynine.pascal import TemporaryDirectory, comb, p
from ..twentynine.private import F, area, contract, work2_loops
from .common import old


def run(times, inputs):
    with TemporaryDirectory() as d:
        exe = p.compile_solver(d)
        (row,) = p.solve(exe, p.prepare(cap=-2, sample=[]) + "448 40\n")
    for i, k in enumerate((448, 40, 40), 1):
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
        for i, (a, b) in enumerate((i + 1, i + 15) for i in range(14)):
            for j, t in enumerate(polys):
                target = F(reference["area"][i]) * (i == j)
                assert area(t, a, b) == target
                for z, sign in ((a, 1), (b, -1)):
                    assert (
                        -sign * sum(area(t, z, q) for q in range(k) if q not in (a, b))
                        == target
                    )
        results.append([k, len(polys), len(list(combinations(polys, 2)))])
    return dict(range=row, erased=results)
