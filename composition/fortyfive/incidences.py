"""Simultaneous matching for every marked address type and every rational ratio."""

from itertools import combinations, permutations, product
from math import prod

from .wires import roots


def ratios():
    # Coordinates of difference vectors after division by two.
    # Also include tests of proportionality to the centre.
    D = list(product((-1, 0, 1), repeat=2))
    ans = set()
    for (a, b), (c, d), (e, f), (g, h) in product(D, repeat=4):
        ans.update(
            roots(lambda t: (a + b * t) * (c + d * t) - (e + f * t) * (g + h * t)) or ()
        )
    return sorted(ans - {0, 1, -1})


def matching(edges):
    match = {}

    def add(i, used):
        for j in sorted(edges[i]):
            if j in used:
                continue
            used.add(j)
            if j not in match or add(match[j], used):
                match[j] = i
                return True
        return False

    for i in range(len(edges)):
        add(i, set())
    return sorted((i, j) for j, i in match.items())


def cells(P, paired):
    # All collinear point classes with nonzero direction coordinates.
    # A singleton point can use a generic direction.
    def line(z, x):
        d = [i - j for i, j in zip(z, x)]
        if not all(d):
            return False
        return (
            sum(z[i] * d[0] == z[0] * d[i] for i in range(len(z))) < len(z)
            if paired
            else all(
                sum(z[i] * d[k] == z[k] * d[i] for i in range(4)) < 3 for k in range(4)
            )
        )

    def blocks(Q):
        verts = sorted(set(Q))
        masks = {z: sum(1 << j for j, x in enumerate(Q) if z == x) for z in verts}
        hits = set(masks.values())
        for z, x in combinations(verts, 2):
            if line(z, x):
                hits.add(
                    sum(
                        masks[y]
                        for y in verts
                        if all(
                            (y[i] - z[i]) * (x[0] - z[0])
                            == (y[0] - z[0]) * (x[i] - z[i])
                            for i in range(1, len(x))
                        )
                    )
                )
        return hits

    if not paired:
        return blocks(P)
    return {
        u & v
        for u, v in product(blocks([x[:2] for x in P]), blocks([x[2:] for x in P]))
        if u & v
    }


def run(times, inputs):
    # Two classes of marked positions. All marked configurations up to
    # permuting the unmarked pairs and swapping coordinates within each.
    R = ratios()
    tests = R + [max(R) + 1]
    result = []
    partitions = set()
    for p in permutations(range(6)):
        q = tuple(sorted(tuple(sorted(p[i : i + 2])) for i in (0, 2, 4)))
        partitions.add(q)
    patterns = (
        [[(0, 1, 2, 3, 4, 5)]]
        + [[q] for q in combinations(range(6), 4)]
        + [
            [tuple(sorted(a + b)) for a, b in combinations(q, 2)]
            for q in sorted(partitions)
        ]
    )
    for rel in patterns:
        A, B = [
            [
                s
                for s in product((1, -1), repeat=4)
                if all(prod(((1, h) + s)[i] for i in q) == 1 for q in rel)
            ]
            for h in (1, -1)
        ]
        assert len(A) == len(B) and len(A) in (4, 8)
        m = 8 // len(A)
        log = []
        for t in tests:
            a, b = t.denominator, t.numerator
            P = [
                tuple(a * x + b * y for x, y in zip(s, r))
                for s, r in product(A * m, B * m)
            ]
            row = []
            for paired in (True, False):
                L = cells(P, paired)
                upper = max(z.bit_count() for z in L)
                best = []
                for z in sorted(L, key=lambda z: (-z.bit_count(), z)):
                    if z.bit_count() <= len(best):
                        break
                    Q = matching(
                        [
                            [j for j in range(8) if z >> (8 * i + j) & 1]
                            for i in range(8)
                        ]
                    )
                    if len(Q) > len(best):
                        best = Q
                row.append([upper, best])
            log.append(row)
        result.append([rel, m, log])
    return dict(critical=list(map(str, R)), tests=list(map(str, tests)), results=result)
