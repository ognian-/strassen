"""Test one new host for each remaining exception without moving incoming edges."""

from ..forty.fold import simulate, BITS
from .common import get


def run(times, inputs):
    z = get("fold")
    old = z["table"]
    L, R = z["initial"]

    results = []
    for v in z["changed"]:
        H = old + [old[L[v]][:]]
        H[-1][BITS.index(256)] = old[R[v]][BITS.index(256)]
        a, b = L[:], R[:]
        a[v] = b[v] = 233
        bad, outputs = simulate(H, [a, b], None)
        assert not bad
        results.append(
            [
                v,
                H[-1],
                len(outputs),
                [sum(h in row for row in old) for h in (L[v], R[v])],
            ]
        )
    return results
