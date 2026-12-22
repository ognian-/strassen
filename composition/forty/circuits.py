"""Classify every projected cube line coincidence for a full-support circuit."""

from itertools import combinations
from .wires import line, reduce
from functools import cache


@cache
def span(rows):
    piv = {}
    for v in rows:
        for i, b in sorted(piv.items()):
            v = reduce(v, b, i)
        if any(v):
            k = next(i for i, x in enumerate(v) if x)
            piv = {i: line(reduce(b, v, k)) for i, b in piv.items()}
            piv[k] = line(v)
    return tuple(b for i, b in sorted(piv.items()))


def perp(U):
    P = {next(i for i, x in enumerate(v) if x): v for v in U}
    return span(
        tuple(
            tuple((int(i == j) if i not in P else -P[i][j]) for i in range(4))
            for j in range(4)
            if j not in P
        )
    )


def run(times, inputs):
    # Every pivot of a matrix of two distinct nonzero binary rows
    # is one. Orthogonal complement otherwise requires scaling.
    V = [tuple((v >> i) & 1 for i in range(4)) for v in range(1, 16)]
    top = span(tuple(V))
    candidates = {span(t) for t in combinations(V, 2) if all(map(any, zip(*t)))}
    assert all(next(x for x in v if x) == 1 for U in candidates for v in U)
    meets = {span(perp(U) + perp(W)) for U, W in combinations(candidates, 2)}
    singles = set()
    for N in meets:
        if len(N) == 3:
            from math import prod
            from itertools import permutations

            def minor(i):
                g = [j for j in range(4) if j != i]
                return sum(
                    (-1) ** (i + sum(a > b for a, b in combinations(p, 2)))
                    * prod(v[j] for v, j in zip(N, p))
                    for p in permutations(g)
                )

            h = tuple(map(minor, range(4)))
            if all(h):
                singles.add(span((h,)))
    out = []
    for U in sorted(candidates | singles | {top}):
        if len(U) == 1 and U[0] in V:
            continue
        groups = []
        for i, x in enumerate(V):
            for G in groups:
                if len(span((x, V[G[0]], *U))) == 2:
                    G.append(i)
                    break
            else:
                groups.append([i])
        odd = [V[g[0]] for g in groups if len(g) % 2]
        rank = len(span(tuple(odd)))
        assert rank == 4 or len(U) == 1 and len(span((*odd, *U))) == 4
        out.append([U, groups, rank])
    return dict(planes=len(candidates), lines=len(singles), classes=out)
