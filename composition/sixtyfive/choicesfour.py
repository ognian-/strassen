"""A geometric four-hit flag from an explicit partition of the binary cube."""

from collections import Counter
from itertools import combinations, pairwise, permutations
from math import prod

from ..sixtyfour.choicestriple import activate, cat, intervals
from ._write import emit


def quadratic():
    def dot(u, v):
        return (u & v).bit_count() % 2

    def find(c):
        i = len(c)
        if i == 8:
            return c
        for t in range(8):
            if all(dot(i ^ j, t ^ u) for j, u in enumerate(c)):
                w = find(c + [t])
                if w:
                    return w

    c = find([0])

    def form(b, d):
        return sum(
            (
                (i >> 3) * dot(b, i)
                ^ dot(d, ((i & 6) == 6) + 2 * ((i & 5) == 5) + 4 * ((i & 3) == 3))
            )
            << (i - 1)
            for i in range(1, 16)
        )

    affine = [
        sum((dot(i, v) ^ w) << (i - 1) for i in range(1, 16))
        for v in range(16)
        for w in range(2)
    ]
    code = [q ^ form(i, c[i]) for i in range(8) for q in affine]
    shifts = [0]
    for m in (3, 5, 6, 7, 11, 13, 14):
        h = sum(int((i & m) == m) << (i - 1) for i in range(1, 16))
        shifts += [z ^ h for z in shifts]
    balls = Counter((x ^ y).bit_count() for x, y in combinations(code, 2))
    assert min(balls) == 5
    flag = {x ^ y: k for k, y in enumerate(shifts) for x in code}
    assert len(flag) == 32768
    return c, code, shifts, sorted(balls.items()), flag


def erase(d, flag):
    positions = list(intervals(d))
    possible = [(i, j, k) for k, (i, j) in enumerate(positions) if i < j]
    k = (d + 1) // 3
    trees = Counter()
    for w in permutations(range(d)):
        v = {}
        for i in range(d):
            m = i
            for j in range(i, d):
                if w[j] > w[m]:
                    m = j
                v[i, j] = m
        trees[bytes(v[x] for x in positions)] += 1
    assert len(trees) == cat(d)
    f = {}
    for t in trees:
        b = 0
        for i, j, z in possible:
            assert i <= 3 * (i // 3) + 2 <= j + 1
            if t[z] == i:
                b ^= 1 << (i // 3)
        f[t] = b
        assert b < 2**k
    answer = []

    def select(end, left, H):
        if not left:
            yield H
            return
        for i, j, z in possible:
            if i >= end and d - j - 1 >= 2 * (left - 1):
                yield from select(j + 1, left - 1, [*H, (i, j, z)])

    for G in select(0, 4, []):
        a, b, c, e = sorted(z for i, j, z in G)
        seen = {}
        for t in trees:
            v = t[:a] + t[a + 1 : b] + t[b + 1 : c] + t[c + 1 : e] + t[e + 1 :]
            old = seen.setdefault(v, [])
            assert all(flag[f[t]] != flag[f[u]] for u in old)
            old.append(t)
        q = Counter(map(len, seen.values()))
        assert set(q) <= {1, 2, 4, 8, 16}
        r = [j - i + 1 for i, j, z in G]
        assert q[16] == all(u[1] + 1 < v[0] for u, v in pairwise(G)) * prod(
            cat(x - 2) for x in r
        ) * cat(d - sum(r))
        answer.append([G, [q[n] for n in (1, 2, 4, 8, 16)]])
    return d, k, len(trees), answer


def run():
    c, code, shifts, weights, ids = quadratic()
    return {
        "assignment": c,
        "cell": code,
        "shifts": shifts,
        "distances": weights,
        "used": [[k, len({ids[j] for j in range(2**k)})] for k in range(8, 16)],
        "supplier": activate(),
        "erasures": [erase(8, ids), erase(9, ids)],
    }


if __name__ == "__main__":
    emit(run)
