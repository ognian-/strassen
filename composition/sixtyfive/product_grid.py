"""Two-decomposition sums, crossing patterns and the reverse control."""

from collections import Counter
from itertools import combinations, combinations_with_replacement, product

from ._write import emit

S = tuple(range(6))
EDGES = list(combinations(S, 2))
LOOPS = list(combinations_with_replacement(S, 2))


def wt(word):
    a = Counter(word)
    return tuple((a[i] - a[5]) % 3 for i in S[:5])


def spectra(edges):
    c = Counter(wt(a + b) for a, b in combinations_with_replacement(edges, 2))
    return sorted(Counter(c.values()).items())


def patterns():
    g = [
        x
        for x in product(range(3), repeat=6)
        if not x[5] and sum(x) % 3 == 0 and any(x)
    ]
    tables = {
        sum(1 << j for j, (r, s) in enumerate(EDGES) if (x[r] + x[s]) % 3 == y)
        for x in g
        for y in range(3)
    }
    dims = []
    for h in sorted(tables, key=int.bit_count):
        if not any((h & i) == i for i in dims):
            dims.append(h)
    triangles = list(combinations(S, 3))

    def inside(t):
        return sum(1 << j for j, e in enumerate(EDGES) if set(e) <= set(t))

    tri = {t: inside(t) for t in triangles}
    stars = [sum(1 << j for j, e in enumerate(EDGES) if i in e) for i in S]
    dist = Counter()
    for b in range(1 << len(EDGES)):
        if not all(b & h for h in dims):
            continue
        d = [(a & b).bit_count() for a in stars]
        if max(d) > 3:
            continue
        assert min(d) >= 2
        for t, h in tri.items():
            if b & h == h:
                c = tuple(i for i in S if i not in t)
                ty = (b & tri[c]).bit_count()
                k = b.bit_count() - 3 - ty
                if ty == 2:
                    assert k == 3 and sorted(d[i] for i in c) == [2, 2, 3]
                else:
                    assert ty == 3 and 1 <= k <= 3
                dist[ty, k] += 1
    return sorted(dist.items())


def run():
    assert spectra(LOOPS) == [(2, 60), (5, 15), (6, 6)]
    assert spectra(EDGES) == [(1, 60), (4, 15)]
    return {
        "full": spectra(LOOPS),
        "no_loops": spectra(EDGES),
        "marked_triangles": patterns(),
    }


if __name__ == "__main__":
    emit(run)
