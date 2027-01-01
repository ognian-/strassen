"""One exceptional plane and controls with the residue XOR, both directed tariffs and all phases."""

from functools import reduce
from itertools import product
from operator import xor

from ..sixty.observations_spectra import audit, past, signvec, transfers
from ._write import emit


def walsh(A):
    a = A[:]
    w = 1
    while w < len(A):
        for i in range(len(A)):
            if not i & w:
                a[i], a[i + w] = a[i] + a[i + w], a[i] - a[i + w]
        w *= 2
    return a


def vertical(g):
    old = past(61, "observations_halves")["demos"][0][1]["g"]
    planes = []
    assert sorted(g) == list(range(128))
    for j in range(64):
        u, v = old.index(j), old.index(j + 64)
        assert g[u] ^ g[v] == 64
    for i in range(11):
        points = sorted({y % 64 for j, y in enumerate(g) if j % 64 % 42 // 2 == i})
        assert len(points) == 4 and reduce(xor, points) == 0
        planes.append(points)
    return planes


def inspect(g):
    A = audit(g)
    H = transfers()["labels"]
    P = vertical(g)
    J = []
    for i, t, q, v, _ in past(60, "observations_spectra")["exchange"]["obstruction"]:
        u = signvec(H[i], t, 64)
        f = [0] * 128
        for y, j in zip(g, u + [-x for x in u], strict=True):
            f[y] = j
        K = []
        for d in (1, -1):
            Z = [(s + d * t) // 2 for s, t in zip(f[:64], f[64:], strict=True)]
            K.append(sum(x != 0 for x in walsh(Z)))
        assert [i, t, v, sum(K)] in A["before_after"]
        J.append([i, t, q, v, *K])
    return {"readings": J, "planes": P, "audit": A}


def shift(g, q, B):
    P = vertical(g)[q]
    M = dict(zip(P[: len(B)], B, strict=True))
    M.update(dict(zip(B, P[: len(B)], strict=True)))
    return [(v & 64) + M.get(v % 64, v % 64) for v in g]


def run():
    base = past(63, "observations_layout")["layout"]["g"]
    D = [base, past(62, "observations_tables")["amended"]["g"]]
    for q, B in product([0, 1, 6, 9], [[48, 49], [48, 52, 56, 60]]):
        D.append(shift(base, q, B))
    V = list(map(inspect, D))
    for M in V[1:]:
        (q,) = [i for i, v in enumerate(M["planes"]) if len({x // 4 for x in v}) != 1]
        for _, _, j, _, a, b in M["readings"]:
            if j != q:
                assert a + b >= 44
    return V


if __name__ == "__main__":
    emit(run)
