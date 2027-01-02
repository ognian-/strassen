"""Sparse row tests for the symmetrized rational vector in total degree 21."""

import random
from functools import lru_cache
from itertools import combinations_with_replacement, permutations

from ..sixtythree.product import parts
from ._write import emit
from .product import C, D

SHAPES = [D, C, (0, 2, 3, 5, 9, 10), (1, 3, 4, 6, 7, 8)]


@lru_cache(None)
def rows(z, a):
    out = []

    def step(v, x, s):
        if not v:
            out.append((x, s))
            return
        i = len(x)
        for j, t in enumerate(v):
            if t > z[i]:
                break
            step(v[:j] + v[j + 1 :], x + (z[i] - t,), s * (-1) ** j)

    step(a, (), 1)
    return out


@lru_cache(None)
def table(n):
    r = []
    for z in combinations_with_replacement(range(11), 6):
        for j, a in enumerate(SHAPES):
            if sum(z) == sum(a) + n and rows(z, a):
                r.append((len(rows(z, a)), z, j))
    return sorted(r)


def rank(r):
    n = (21 - sum(r)) // 3
    cols = {x: j for j, x in enumerate(parts(n))}
    target = len(cols) - (7 if n == 7 else int(n == 6))
    piv = {}
    seen = 0
    use = [0] * 4
    rng = random.Random(37)
    permutations6 = list(permutations(range(6)))
    for length, z, j in table(n):
        if rows(z, SHAPES[j ^ 1]):
            continue
        pos = [i for i in range(6) if z[i] == 10]
        for p in rng.sample(permutations6, 14):
            if any(r[i] + j // 2 >= 2 for i, t in enumerate(p) if t in pos):
                continue
            seen += 1
            q = {cols[tuple(u[i] for i in p)]: e for u, e in rows(z, SHAPES[j])}
            while q:
                i = min(q)
                s = q[i]
                if i not in piv:
                    a = pow(s, -1, 331)
                    piv[i] = {k: a * y % 331 for k, y in q.items()}
                    use[j] += 1
                    break
                for k, v in piv[i].items():
                    if u := (q.get(k, 0) - s * v) % 331:
                        q[k] = u
                    else:
                        q.pop(k, None)
            if len(piv) == target or seen >= 15000:
                return [len(cols), len(piv), length, seen, use]
    return [len(cols), len(piv), None, seen, use]


def run():
    return {
        "".join(map(str, r)): rank(r)
        for r in combinations_with_replacement(range(3), 6)
        if sum(r) % 3 == 0
    }


if __name__ == "__main__":
    emit(run)
