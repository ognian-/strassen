"""Balanced power classes up to rotation and global sign, with the last step fixed."""

from collections import defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import combinations
from math import comb, gcd, lcm

from ..fiftysix import compasspairs as c


def rot(w, n, i):
    return ((w << i) | (w >> (n - i))) & ((1 << n) - 1)


def canonical(w, n):
    M = (1 << n) - 1
    return min(rot(x, n, i) for i in range(n) for x in (w, w ^ M))


def inverse(w, n):
    return canonical(int(f"{w:0{n}b}"[::-1], 2), n)


def text(w, n):
    return tuple(1 if w >> i & 1 else -1 for i in range(n))


def necklaces(n):
    def generate(t, p, a, w):
        if a < 0 or a > n - t:
            return
        if t == n:
            if n % p == 0 and canonical(w, n) == w:
                yield w
            return
        x = w >> (p - 1) & 1
        yield from generate(t + 1, p, a - x, 2 * w + x)
        if not x:
            yield from generate(t + 1, t + 1, a - 1, 2 * w + 1)

    yield from generate(1, 1, n // 2, 0)


def elements(n):
    B = defaultdict(list)
    for w in necklaces(n):
        U = tuple(n - 2 * (w ^ rot(w, n, j)).bit_count() for j in range(1, n // 2 + 1))
        t = w ^ rot(w, n, 1)
        V = tuple(n - 2 * (t ^ rot(t, n, j)).bit_count() for j in range(1, n // 2 + 1))
        B[U, V].append(w)
    return B


def first(n, M=None):
    def best(s):
        return min(s) if s else None

    if M is None:
        M = elements(n)
    pairs = []
    for group in M.values():
        for u, v in combinations(group, 2):
            pairs.append((u, v, v == inverse(u, n)))
    return best([(a, b) for a, b, r in pairs if r]), best(
        [(a, b) for a, b, r in pairs if not r]
    )


@cache
def weights(n):
    k, K = c.kernel()
    q = lcm(*(2 ** (j * n) - 1 for j in range(1, 5))) * 256
    assert k - sum(z / 4**j for j, z in enumerate(K, 1)) == -Q(135, 128)
    V = [
        sum(a * q // (2 ** (j * n) - 1) * 2 ** (i * j) for j, a in enumerate(K, 1))
        - (135 * q // 128 if i == 2 else 0)
        for i in range(n)
    ]
    return q, tuple(V[i] + (V[-i] if 2 * i < n else 0) for i in range(1, n // 2 + 1))


def delta(A, B):
    return [v - w for v, w in zip(A, B, strict=True)]


def extend(D):
    return [0, *D, *D[:-1][::-1]]


def insert(matrix, D):
    a = D[:]
    for v in matrix:
        pos = next(i for i, c in enumerate(v) if c)
        if a[pos]:
            z = gcd(a[pos], v[pos])
            a = [(v[pos] * t - a[pos] * s) // z for t, s in zip(a, v, strict=True)]
    if not any(a):
        return False
    d = gcd(*a)
    matrix.append([t // d for t in a])
    return True


def study(n):
    panel = elements(n)
    pairs = first(n, panel)
    classes = defaultdict(list)
    size = 0
    for (U, V), g in panel.items():
        classes[U].append((V, g[0]))
        for w in g:
            M = (1 << n) - 1
            orbit = {rot(w, n, j) for j in range(n)}
            size += len(orbit) * (1 if w ^ M in orbit else 2)
    assert size == comb(n, n // 2)
    q, W = weights(n)
    best = None
    number = 0
    largest = 0
    basis = []
    seed = []
    common = []
    for group in classes.values():
        sub = []
        terms = []
        firstv, firstw = group[0]
        if len(group) > 1:
            for V, w in group[1:]:
                A = delta(V, firstv)
                if insert(basis, A):
                    seed.append([w, firstw, A])
                if insert(sub, A):
                    terms.append([w, firstw, A])
        if len(terms) > len(common):
            common = terms
        for (V, w), (Z, y) in combinations(group, 2):
            D = delta(V, Z)
            E = extend(D)
            assert not E[1] and sum(E) == 0 and all(x % 4 == 0 for x in E)
            number += 1
            largest = max(largest, max(map(abs, D)))
            gap = sum(x * y for x, y in zip(D, W, strict=True))
            assert gap
            candidate = [abs(gap), w, y, D]
            if best is None or candidate < best:
                best = candidate
    if best:
        d, w, v, D = best
        assert Q(d, q) == abs(c.formula(extend(D)))
        best = [str(Q(d, q)), w, v, D]
    return {
        "size": n,
        "total": size,
        "orbits": sum(map(len, panel.values())),
        "single": len(classes),
        "double": len(panel),
        "first": pairs,
        "directions": number,
        "amplitude": largest,
        "closest": best,
        "basis": seed,
        "common": common,
    }


def run(times, inputs):
    rows = [study(n) for n in range(4, 27, 2)]
    return rows
