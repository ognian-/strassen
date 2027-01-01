"""Reissue four purchased blocks, changing terminal actions but no feedback dates."""

import numpy as np

from ..fiftyseven.movement import read
from ._write import emit
from .movement_codes import bits, g, old, p


def cover(Y, w):
    # For each terminal transcript, a block is safe against all hidden
    # histories or none. Keep the existing guard decisions.
    menu = old.menus(21 - len(w))[0]
    T = old.profile(Y, w)
    mask = (1 << len(Y)) - 1
    hist = []
    left = mask
    safe = [mask & ~p.residual(T, t) for t in menu]
    while left:
        k = max(range(len(menu)), key=lambda i: (safe[i] & left).bit_count())
        assert safe[k] & left
        left &= ~safe[k]
        hist.append([k, menu[k], left.bit_count()])
    print("cover", w[16:], len(Y), len(hist), flush=True)
    return [w[16:], len(Y), hist]


def run():
    pairs = read("movement_pairs", 64)
    gate = read("movement_gate", 64)
    y = read("movement_rounds", 64)["prefix"]
    Y = old.unpack(np.array([int(t, 16) for t in y], dtype=np.uint64))
    G = Y[gate["left"]]
    E = G[pairs["first"]["lost"]]
    forb = g.incoming(E, old.A)
    start = [
        min(a for a, r in enumerate(forb) if not r >> j & 1) for j in range(len(E))
    ]
    table = []
    for w, n, ids, remaining in pairs["first"]["cleared"]:
        if ids:
            table.append(cover(p.expand(p.expand(G[ids])), old.A + tuple(w)))
    for i in [0, 3, 7]:
        w = old.A + (i,)
        B = p.expand(Y[np.array(gate["choices"]) == i])
        for j, n, scount, b in pairs["four"]:
            if i != j:
                continue
            U = p.expand(E[np.array(start) == i])
            M = g.certify(U, w, old.menus(4)[0])
            J = U[M < 0]
            assert len(J) == scount
            B = np.vstack((B, U[M >= 0]))
            for v, _, ix, _ in b["cleared"]:
                if ix:
                    table.append(cover(p.expand(p.expand(J[ix])), w + tuple(v)))
        table.append(cover(B, w))
    D = {w: len(t) for w, n, t in table}
    top = {}
    for w, n in D.items():
        if len(w) <= 2:
            top[w] = bits(
                [0] * n
                + [bits([0] * m) for v, m in D.items() if len(v) == 3 and v[:1] == w]
            )
    A = bits([0] * 61 + list(top.values()))
    B = bits([0] * 20)
    cost = bits([A, B])
    print("charged", cost, A, B, top, flush=True)
    return {"cover": table, "sub": sorted(top.items()), "price": [A, B, cost]}


if __name__ == "__main__":
    emit(run)
