"""Restoration with a corrupted mixed socket marker. Distinguish the two sides of the arrow."""

from collections import Counter
from itertools import combinations, product
from math import factorial

from ..sixtyfour.rightsets_return import read, tariffs
from ._write import emit

R = 13


def exchange(v, a, b):
    return b if v == a else a if v == b else v


def action(x, y, loss):
    # The returned permutation acts on all fourteen numbers, only some of
    # which are needed for interpreting the twelve dedicated entries.
    if len(loss) == 1:
        (a,) = loss
        return lambda u: exchange(u, a, R)
    if not loss:
        return lambda u: exchange(u, y, R) if x != y else u
    absent = sorted(loss - {x, R})
    spare = sorted({x, R} - loss)
    P = dict(zip(absent, spare, strict=True))
    P.update(dict(zip(spare, absent, strict=True)))
    return lambda u: P.get(u, u)


def table(L, F):
    homes, x, y, d = L
    z = [None, None]
    out = []
    for j in range(2):
        a, b = ((x, y), (y, x))[j]
        H = {f % 14 for f in F if f // 14 == j}
        g = action(a, b, H)
        out.extend(14 * j + g(v) for v in homes[j])
        if len(H) < 2:
            z[d ^ j] = 14 * j + g(a)
            if not H:
                z[1 - (d ^ j)] = 14 * j + g(R)
    V = tuple(out + z)
    assert set(V) == set(range(28)) - set(F)
    return V


def invert(V, F):
    j = V[24] // 14
    if V[25] // 14 != j:
        d = j
        E = [
            v if v != R else next(t % 14 for t in F if t // 14 == k)
            for k, v in enumerate([V[24 + d] % 14, V[25 - d] % 14])
        ]
        O = [(*E, d)]
    else:
        O = []
        for d in (0, 1):
            a = V[24 + (j ^ d)] % 14
            if a == R:
                continue
            b = V[25 - (j ^ d)] % 14
            if b == R:
                b = a
            O.append((a, b, d) if j == 0 else (b, a, d))
    for x, y, d in O:
        homes = []
        for k in (0, 1):
            a, b = ((x, y), (y, x))[k]
            g = action(a, b, {t % 14 for t in F if t // 14 == k})
            T = tuple(g(t % 14) for t in V[12 * k : 12 * (k + 1)])
            assert set(T) == set(range(14)) - {a, R}
            homes.append(T)
        yield tuple(homes), x, y, d


def run():
    losses = list(combinations(range(28), 2))
    E = [
        (e, (min(a, b), max(a, b)))
        for e in losses
        for a in e
        for b in range(28)
        if b not in e
    ]
    old = read("rightsets_return", 64)
    assert len(E) == 19656
    tests = []
    for x, y, d in [(0, 0, 0), (0, 1, 1), (12, 0, 1), (0, 12, 0)]:
        H = tuple(tuple(i for i in range(14) if i not in (v, R)) for v in (x, y))
        L = (H, x, y, d)
        V = {f: table(L, f) for f in losses}
        menu = {f: sorted(invert(V[f], f)) for f in losses}
        for f, M in menu.items():
            assert L in M and all(table(K, f) == V[f] for K in M)
            assert len(M) <= 2
            if f[0] < 14 <= f[1]:
                assert len(M) == 1
                for bit in (None, 0, 1):  # ignored before emitting the new table
                    assert M[0] == L
        bills = Counter(tariffs(V[e], V[f]) for e, f in E)
        assert all(c <= 5 and p <= 6 for c, p in bills)
        tests.append(
            [
                x,
                y,
                d,
                sorted(bills.items()),
                sorted(Counter(map(len, menu.values())).items()),
            ]
        )
    profiles = []
    for e in [(0, 1), (0, 14), (0, 15), (13, 27), (2, 25), (14, 27)]:
        H = Counter()
        for x, y, d in product(range(R), range(R), range(2)):
            V = table(
                (
                    tuple(
                        tuple(i for i in range(14) if i not in (v, R)) for v in (x, y)
                    ),
                    x,
                    y,
                    d,
                ),
                e,
            )
            H[V[-2:]] += 1
        profiles.append([e, sorted(Counter(H.values()).items())])
    # Projection after formation of the pure state, or corruption on every move.
    return {
        "old": old["profiles"],
        "triangles": old["triangles"],
        "mixed": 2 * factorial(13) ** 2,
        "pure": factorial(12) * factorial(14),
        "profiles": profiles,
        "tests": tests,
    }


if __name__ == "__main__":
    emit(run)
