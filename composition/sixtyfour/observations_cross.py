"""Simultaneous ownership on six-cycle holes, 18-letter Pappus fibres and one shared address."""

from collections import Counter
from itertools import combinations as choose
from itertools import product

from ..sixtythree.observations_joint import trace
from ..sixtytwo.observations_joint import (
    PRICE,
    N,
    letters,
    masks,
    past,
    proof,
    reconstruct,
    six,
)
from ._write import emit


def levy():
    P = proof()
    G = P["good"]
    C = P["aligned"]
    tests = []
    for m, h, r, *_, z in P["local"]:
        q = max(0, h + m - r - 9)
        tax3 = 3 * (m - 6) + h + 3 * r - 9 - q
        assert tax3 >= 0
        assert (z * G ** (m - 7)) ** 3 * 3**tax3 > C ** (3 * (m - 6)) * 55**tax3
        tests.append([m, h, r, q, tax3])
    _, d, b, *_ = PRICE.values()
    assert ((b * d) ** 9 * G**2) * 3**6 > C**3 * 55**6
    assert G * 3**2 > C * 55**2
    assert 9 ** (18 * 223) * G**217 * (55 * C) ** 6 > N ** (18 * 223) * 3**6
    # True 7 x 7 x 6 product. A single physical request may repeat in several directions.
    charts = [
        [letters(o) for _, o, *_ in chart] for chart in reconstruct()["seven"]
    ] + [[letters(o) for o in six()]]
    L = list(product(*charts))
    hits = Counter(t for cell in L for t in product(*cell))
    assert len(hits) == 5832 and len(L) == 294
    sizes = Counter()
    for cell in L:
        for i in range(3):
            for req in product(*(a for j, a in enumerate(cell) if j != i)):
                sizes[i, req] += 1
    H = Counter()
    for T, k in hits.items():
        r = sum(len(a) == 2 for a in T)
        S = [sizes[i, T[:i] + T[i + 1 :]] for i in range(3)]
        h = sum(len(t) == 3 and s <= 8 for t, s in zip(T, S, strict=True))
        H[k, r, h] += 1
        assert (k - 1) * (h - r) <= 7 * max(0, 3 - 2 * r)
    assert sum(v for (k, *_), v in H.items() if k == 4) == 162
    return {
        "tax": tests,
        "calendar": [[k, r, h, v] for (k, r, h), v in sorted(H.items())],
        "base": len(L),
    }


def hole():
    S = past(63, "observations_boards")["six"]
    labels = dict(S["labels"])
    T = [{labels[1 << i ^ 1 << k] for k in range(15)} for i in range(6)]
    Q = [{1 << j for j in L} for L in S["masks"]]
    D = []
    for i, j in choose(range(6), 2):
        x = labels[(1 << i) ^ (1 << j)]
        assert T[i] & T[j] == {0, x}
        if x.bit_count() == 2:
            D.append([i, j])
            assert x == (1 << i) ^ (1 << j)
    triples = []
    for i, j, k in choose(range(6), 3):
        triangle = [[i, j], [j, k], [i, k]]
        if sum(t in D for t in triangle) == 2:
            (p,) = set.intersection(*[set(t) for t in triangle if t in D])
            u, v = sorted({i, j, k} - {p})
            assert Q[u] & Q[v] == {1 << p}
            assert labels[1 << u ^ 1 << v] == 1 << p
            triples.append([u, p, v])
    assert len(triples) == 6
    return {"diagonal": D, "forced": triples, "checked": len(labels)}


def service():
    d = past(63, "rightsets_palette")
    A = d["controls"][4]
    B, C = [next(v for v in d["rows"] if v[0] == j) for j in (283, 85)]
    assert A[:2] == [6, 13] and {i for n, i in A[2] if i} == {6}
    assert B[5] == B[6] == 12 and C[5] == 5
    R = [[6], [40], sorted(C[-1])]
    assert R[2] == [264, 768]
    subsets = [
        sorted({a for i in g for a in R[i]})
        for k in (1, 2, 3)
        for g in choose(range(3), k)
    ]
    assert list(map(len, subsets)) == [1, 1, 2, 2, 3, 3, 4]
    assert not any(v & 256 and v & ~507 == 0 for v in [6, 40, 768])
    return {"sources": [A, B, C], "menus": subsets, "sender": masks()}


def run():
    return {"pappus": levy(), "corner": hole(), "fourth": service(), "walsh": trace()}


if __name__ == "__main__":
    emit(run)
