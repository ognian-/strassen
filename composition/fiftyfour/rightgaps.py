"""Exact local gap heights and the two-coordinate separator check."""

from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftythree._loads import indices, union
from ..fiftythree.barriers import loads
from ._vertex import local


def witness(L, M, p, J):
    # Reinsert every drain and every repeated occurrence.
    remaining = set(range(len(L)))
    x = union(M[i] for i in indices(p))
    X = list(J)[::-1]
    result = []
    while True:
        free = sorted(i for i in remaining if not L[i] & ~x)
        result.extend(free)
        remaining.difference_update(free)
        if not remaining:
            break
        j = X.pop()
        assert j in remaining
        remaining.remove(j)
        result.append(j)
        x |= L[j]
    assert not X
    return result


def height(B, M, p, P):
    assert sorted(P) == list(range(81))
    U = [M[i] for i in indices(p)]
    V = [M[i] for i in indices(7 ^ p)]
    return max(list(loads(U + [B[j] for j in P] + V))[len(U) : len(U) + 82])


def run(times, inputs):
    B, M = local(1, 3)
    assert len(B) == 81 and len(M) == 3
    with TemporaryDirectory() as td:
        exe = Path(td) / "rightgaps"
        check_output(
            [
                "g++",
                "-std=c++17",
                "-O3",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(exe),
            ]
        )
        result = check_output([str(exe)], input=" ".join(map(str, B + M)), text=True)
    trials = [list(map(int, x.split())) for x in result.splitlines()]
    H = {}
    for p, h, count, *J in trials:
        if J:
            H[p] = witness(B, M, p, J)
    H[3] = H[2]
    orders = []
    for p in range(8):
        U = H[p] if p in H else H[7 - p][::-1]
        k = height(B, M, p, U)
        assert k == [16, 17, 18, 18, 18, 18, 17, 16][p]
        orders.append([k, U])
    # Before either private mark, all three marked coordinates remain
    # future. Future membership propagates through every nonlive bit.
    limits = []
    for a, b in combinations(range(36), 2):
        s = (1 << a) | (1 << b)
        y = union(M)
        while (v := y | union(x for x in B if x & y & ~s)) != y:
            y = v
        C = [x for x in B if not x & y & ~s]
        limits.append((len(C), max((union(C) | m).bit_count() for m in M[1:])))
    assert max(a for a, b in limits) <= 3 and max(b for a, b in limits) <= 4
    return {
        "visits": trials,
        "orders": orders,
        "separators": [
            len(limits),
            max(a for a, b in limits),
            max(b for a, b in limits),
        ],
    }
