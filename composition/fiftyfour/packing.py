"""Charge both loss locations, either separation message, full installation and the receiver's scans."""

from ._pack import SIZES, Price, pools, rows
from ._packtrees import bits, direct, front, stable
from .common import old


def single(n, t, G):
    A = next(x for x in old("shorter") if x["n"] == n and x["tick"] == t)
    B = Price(n, t, G, 1)
    Q = front(B, "single")
    assert Q["unit"][:4] == A["prefix"][:4]
    assert B.shared[0] == A["common"][0] and B.pair == A["by"][0]
    assert (
        B.oracle == A["oracle"] and B.rows == A["rows"] and B.total[0] == A["identity"]
    )
    comp = min(B.leaf(v)[0] + B.leaf(B.U ^ v)[0] for v in B.hits())
    assert comp == A["one"][0]
    return [int(B.total[0]), B.shared[0], B.oracle, comp, B.pair, Q["unit"]]


def two(B):
    K = len(B.E)
    exact = direct(B, "pair", {e: 1 << j for j, e in enumerate(B.E)})
    signals = []
    for cycle in (False, True):
        name = "cycle" if cycle else "line"
        G = B.gaps(cycle)
        D = direct(B, name, G)
        free = D[1] + len(G) * B.s
        paid = free + bits(len(G)) * B.rows
        S = front(B, name)
        F = front(B, name, True)
        signals.append([D, free, paid, S, F])
    A = front(B, "scan")
    T = front(B, "scan", True)
    p = B.pair + K * B.s
    return {
        "size": [B.n, B.t, B.m, B.rows, B.s],
        "separation": signals,
        "common": B.show(B.U),
        "ledger": B.ledger([B.shared[1]] * K),
        "oracle": B.oracle,
        "pair": exact,
        "lengths": [p, p + bits(K) * B.rows],
        "scan": A,
        "exact_scan": T,
        "stable": stable(B),
        "groups": B.groups,
    }


def run(times, inputs):
    S = []
    for i, (a, b) in enumerate(rows()):
        z = sorted([a, b], key=lambda v: (v[0].bit_count(), v[1].bit_length()))
        if z[0][2] is None or a[2] is not None or 1 < a[3] <= 45:
            S.append([i, a, b, z])
    work = []
    for n in SIZES:
        G = pools(n)
        for t in (2, 3, 4, 5):
            H = single(n, t, G)
            B = Price(n, t, G)
            work.append({"one": H, **two(B)})
    return {"relevant": S, "work": work}
