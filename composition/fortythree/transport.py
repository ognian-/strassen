"""Anchor-independent obstructions, with the cheapest relaxed equation."""

from itertools import product, combinations
from operator import xor
from functools import reduce
from .common import get
from ..twentyfive.transport import solve


def run(times, inputs):
    result = []
    for A, B in product(*get("parity")["equations"]):
        constraints = A + B
        assert A[0] == B[0] == [11, 0]
        ids = [i for i, (_, t) in enumerate(constraints) if t]
        cores = []
        for k in range(1, len(ids) + 1, 2):
            cores = [
                t
                for t in combinations(ids, k)
                if reduce(xor, (constraints[i][0] for i in t)) == 0
            ]
            if cores:
                break
        assert cores
        for n in range(1, len(ids)):
            ok = []
            for dropped in combinations(ids, n):
                keep = [r for i, r in enumerate(constraints) if i not in dropped]
                q = solve(keep)
                if q is not None:
                    assert all((q[0] & x).bit_count() % 2 == t for x, t in keep)
                    ok.append([dropped, q])
            if ok:
                break
        result.append([len(A), cores, n, ok])
    return result
