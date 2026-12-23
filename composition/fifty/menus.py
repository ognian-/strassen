"""An installed code, one delayed job and edge-disjoint three-step routing."""

from itertools import pairwise, permutations, product

from .common import old


def routes(core, req, detour):
    a, b = req

    # Every remote copy is a walk from a request to the single home.
    def walk(v):
        yield (v,)
        assert len(core) == 4
        if detour:
            for x in core:
                if (v ^ x).bit_count() == 1:
                    for z in range(14):
                        if 1 << z != v ^ x:
                            yield (v, v ^ 1 << z, x ^ 1 << z, x)
        for n in range(1, 4):
            for x in core:
                mask = x ^ v
                if mask.bit_count() != n:
                    continue
                for order in permutations(i for i in range(14) if mask >> i & 1):
                    path = [v]
                    for i in order:
                        path.append(path[-1] ^ (1 << i))
                    yield tuple(path)

    plans = []
    for p, q in product(walk(a), walk(b)):
        if p[-1] != q[-1]:
            continue
        arcs = [tuple(sorted(e)) for t in (p, q) for e in pairwise(t)]
        if len(set(arcs)) == len(arcs):
            plans.append((set(arcs), set(p[1:-1] + q[1:-1]), [p, q]))
    best = min(
        (len(B | D), len(A) + len(C), p, q)
        for A, B, p in plans
        for C, D, q in plans
        if not A & C
    )
    return best


def run(times, inputs):
    log = old("menus")
    table = []
    for group in log["motion"]:
        for j, s, n, _, rows, core in group:
            assert n == len(rows) == 8 and all(x < 1 << 14 for x in core)
            x, y = [t for t in rows if len(t) > 1]
            assert x == y and (x[0] ^ x[1]).bit_count() == 1
            table.append([j, s, routes(core, x, False), routes(core, x, True)])
    wait = []
    for request in (2, 3):
        for fee in range(4):
            for weights in permutations((1, 2, 4)):

                def choices(days, arms, *, fee=fee, request=request, weights=weights):
                    for q in product(arms, repeat=3):
                        for t in product(range(days), repeat=3):
                            if len(set(zip(q, t))) < 3 or sum(t) > 1:
                                continue
                            yield (
                                sum(set(q))
                                + fee * sum(x != y for x, y in zip(q, (2, 3, request)))
                                + sum(a * b for a, b in zip(weights, t)),
                                q,
                                t,
                            )

                wait.append(
                    [
                        request,
                        fee,
                        weights,
                        min(choices(2, (2, 3))),
                        min(choices(1, (2, 3, 4))),
                    ]
                )
    assert log["codes"] == [[0, 1, 0]]
    # Each new site constrains the fourth letter against one known symbol.
    codes = []
    for req in product(product(range(3), (0, 1)), repeat=2):

        def solve(k, *, req=req):
            return next(
                (
                    v
                    for v in product(range(k), repeat=4)
                    if v[:3] == (0, 1, 0) and all((v[i] == v[3]) == b for i, b in req)
                ),
                None,
            )

        codes.append([req, solve(2), solve(3)])
    regrets = []
    for i in range(3):
        deficits = [
            [a - b for a, b in zip(rows[i], lower)]
            for _, rows, lower, _ in old("paths")
        ]
        regrets.append(
            [
                i,
                max(map(max, deficits)),
                sum(map(sum, deficits)),
                list(map(max, deficits)),
            ]
        )
    return {"motion": table, "wait": wait, "codes": codes, "regrets": regrets}
