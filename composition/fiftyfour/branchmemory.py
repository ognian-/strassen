"""Independent simultaneous interpolation tests under a menu of future insertions."""

from itertools import combinations, product
from random import Random

from ..liv_pilot.branches import image, orthogonal, reduce_rows
from ._insertions import equal_price, future, multi


def free(a, groups, s, q, N):
    rows = []
    d = len(a) - 2
    tests = 0
    for H in combinations(groups, s):
        for Z in product(*H):
            v = (*a, *Z)
            A = image(q, N, v)
            for w in orthogonal(A, q, N * len(v)):
                rows.append(w[2 * N : len(a) * N])
            tests += 1
    return d * N - len(reduce_rows(rows, q)), tests


def check(q, r, N, A, groups, s):
    a = tuple(q**r * x for x in (0, 1, *A))
    g = [[q**r * z for z in G] for G in groups]
    expected = multi(q, N, r, len(a), groups, s)
    f, t = free(a, g, s, q, N)
    assert f == expected["block_log"], (q, N, r, A, groups, s, f, expected)
    single = all(len(G) == 1 for G in g)
    if single:
        p = equal_price(q, N, r, len(a), len(A), len(groups), s)
        assert p["block"] == q**f
    if s == 1:
        p = future(a, [u for G in g for u in G], q, N)
        assert p["block"] == q**f
    return {
        "q": q,
        "r": r,
        "N": N,
        "A": A,
        "menu": groups,
        "s": s,
        "readings": t,
        **expected,
    }


def run(times, inputs):
    result = []
    rng = Random(471121)
    for q, r, d, h in (
        (5, 1, 1, 2),
        (5, 2, 2, 1),
        (7, 1, 2, 3),
        (7, 1, 3, 2),
        (7, 2, 3, 2),
        (11, 1, 4, 4),
        (11, 2, 5, 3),
        (13, 1, 6, 3),
    ):
        for N in sorted(
            {r + 1, 2 * r + 1, (2 + d) * r, (d + h + 1) * r, (d + h + 1) * r + 2}
        ):
            n = q ** (N - r - 1)
            a = [j + q * rng.randrange(n) for j in range(2, d + 2)]
            positions = range(d + 2, d + 2 + h)
            for s in range(1, h + 1):
                g = [(j + q * rng.randrange(n),) for j in positions]
                result.append(check(q, r, N, a, g, s))
                if n > 1 and (h <= 3 or s <= 2) and N * d <= 100:
                    # Include very close addresses, also in groups with three choices.
                    m = [
                        tuple(
                            sorted(
                                {
                                    J[0],
                                    J[0] % q + q * ((J[0] // q + n // q) % n),
                                    J[0] % q + q * ((J[0] // q + 1) % n),
                                }
                            )
                        )
                        for J in g
                    ]
                    result.append(check(q, r, N, a, m, s))
    specific = []
    for q, d in ((7, 3), (11, 4)):
        for s in (1, 2):
            for m in (1, 2, 3):
                g = [tuple(range(u, u + m * q, q)) for u in range(d + 2, d + 4)]
                specific.append(check(q, 1, d + s + 2, list(range(2, d + 2)), g, s))
    result += specific
    return {
        "experiments": len(result),
        "menus": sum(p["readings"] for p in result),
        "cases": result,
        "tails": specific,
    }
