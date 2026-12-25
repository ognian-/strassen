"""Three occupied locations. Generate rank profiles and check all faces."""

from itertools import combinations, pairwise, product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortythree.phase import get, observe
from .common import past


def table():
    _, S, loss, _ = get("optics")["phase"][0]
    L = [
        loss[(k + int(j >= 3)) % len(loss)][j % 3][(j // 3) ^ int(j % 3 == 0)]
        for k, j in product(range(3), range(6))
    ]
    T = [
        t
        for i in [0, 3]
        for t in product(range(i, i + 3), repeat=4)
        if all(a != b for a, b in pairwise(t))
    ]
    assert len(T) == 48
    return S, L, T


def generate():
    S, L, T = table()
    X = [
        (1 + 256 * h) * S + L[i] + L[j] + L[k]
        for h in range(4)
        for i, j, k in product(range(18), repeat=3)
    ]
    A = [-1] + sorted(set(X))
    ranks = {x: i for i, x in enumerate(A)}

    def line(v):
        return " ".join(map(str, v))

    data = [
        line(
            [
                *t[1:],
                *(
                    0 if not q else int(observe(t, d, q - 1))
                    for d in (1, 2, 3)
                    for q in range(4)
                ),
            ]
        )
        for t in T
    ]
    data.append(line(ranks[x] for x in X))
    triples = list(combinations(range(18), 3))
    data.extend(map(line, triples))
    with TemporaryDirectory() as d:
        path = Path(d) / "profiles"
        check_output(
            [
                "g++",
                "-O3",
                "-std=c++20",
                Path(__file__).with_name("profiles.cpp"),
                "-o",
                path,
            ]
        )
        text = check_output([path], text=True, input="\n".join(data) + "\n")
    rows = []
    for q, h in zip(triples, text.splitlines(), strict=True):
        i, j, k, a, b, *r = map(int, h.split())
        assert (i, j, k) == q and len(r) == 27 * (a + b)
        terms = [
            tuple((v, A[t]) for v, t in enumerate(r[27 * l : 27 * l + 27]) if t)
            for l in range(a + b)
        ]
        rows.append((q, terms[:a], terms[a:]))
    return S, rows


def digits(k):
    return k // 9, k // 3 % 3, k % 3


def project(P, j):
    L = set()
    for poly in P:
        x = [-1] * 16
        for k, r in poly:
            a, b = (d for h, d in enumerate(digits(k)) if h != j)
            x[4 * a + b] = max(x[4 * a + b], r)
        L.add(tuple(x))
    Q = []
    for t in sorted(L):
        if not any(all(a <= b for a, b in zip(u, t)) for u in Q):
            Q.append(t)
    return Q


def control(rows):
    _S, T = past(51, "phase")
    panels = {tuple(6 * a + b for a, b in p): (A, B) for p, A, B in T}
    count = 0
    for marks, A, B in rows:
        for j in range(3):
            X, Y = panels[marks[:j] + marks[j + 1 :]]
            assert project(A, j) == list(map(tuple, X))
            assert project(B, j) == list(map(tuple, Y))
            count += 1
    return count
