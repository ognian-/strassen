"""Binary minimax price of issuing the published guarded block policy."""

from collections import Counter

import numpy as np

from ..fiftyseven.movement import read
from ..sixtyfour import movement_gate as g
from ..sixtythree import movement_late as late
from ._write import emit

old = g.old
p = old.p


def bits(w):
    return (sum(1 << j for j in w) - 1).bit_length()


def encode(words):
    value = bits(words)
    length = [value - w for w in words]
    assert sum(2 ** (value - q) for q in length) <= 1 << value
    if value:
        assert sum(2 ** (value - q) for q in length) > 1 << (value - 1)
    return [value, sorted(Counter(length).items())]


def shorter():
    E, _ = old.old.illegal()
    bids = old.pack(E).tolist()
    unresolved = read("movement_pairs", 64)["first"]["lost"]
    order = read("movement_gate", 64)["left"]
    prefix = read("movement_rounds", 64)["prefix"]
    long = [int(prefix[order[i]], 16) for i in unresolved]
    released = []
    for h in range(1, 15):
        m = (1 << (4 * h)) - 1
        gate = {v & m for v in bids}
        four = {v & m for v in long}
        hits = [q for q in long if (q & m) in gate]
        released.append(
            [
                h,
                len(gate),
                len(four),
                len(gate & four),
                len(hits),
                [hex(k) for k in hits[:1]],
            ]
        )
    print("earlier", released, flush=True)
    short = np.unique(E[:, :13], axis=0)
    bad = late.erased(short, 10)
    Z = p.select(short, bad)
    assert len(Z) == 15
    H = old.old.risky(p.expand(Z))
    keep = []
    for i in range(14):
        if any(a == b for a, b in zip(p.C[i], p.C[11])):
            continue
        fails = old.old.fail(H, i, 11)
        used = [j for j in range(len(Z)) if not ((fails >> (12 * j)) & 4095)]
        keep.append([i, used])
    return {"size": len(short), "hard": Z.tolist(), "options": keep, "wait": released}


def run():
    pairs = read("movement_pairs", 64)
    gate = read("movement_gate", 64)
    y = read("movement_rounds", 64)["prefix"]
    G = old.unpack(np.array([int(y[j], 16) for j in gate["left"]], dtype=np.uint64))

    def direct(X, w):
        return g.certify(X, w, old.menus(21 - len(w))[0])

    tail = {}
    record = []

    def compressed(X, w):
        t = direct(X, w)
        assert t.min() >= 0
        count = sorted(Counter(t.tolist()).items())
        record.append([w[16:], len(t), count])
        return encode([0] * len(count))

    first = pairs["first"]
    for w, n, ids, remaining in first["cleared"]:
        if ids:
            tail[tuple(w)] = compressed(p.expand(p.expand(G[ids])), old.A + tuple(w))
    E = G[first["lost"]]
    forb = g.incoming(E, old.A)
    start = [
        min(a for a, r in enumerate(forb) if not r >> j & 1) for j in range(len(E))
    ]
    labels = {i: {j for j, k in hist} for i, n, m, b, hist in gate["steps"] if b}
    suffix = {k: [] for k in labels}
    for i, n, scount, b in pairs["four"]:
        U = p.expand(E[np.array(start) == i])
        M = direct(U, old.A + (i,))
        labels[i].update(M[M >= 0].tolist())
        J = U[M < 0]
        assert len(J) == scount
        for w, _, ix, _ in b["cleared"]:
            if not ix:
                continue
            last = compressed(p.expand(p.expand(J[ix])), old.A + (i,) + tuple(w))
            suffix[i].append(last[0])
    opts = {i: encode([0] * len(s) + suffix[i]) for i, s in labels.items()}
    tab = read("movement_twentyone", 63)["tabs"]
    l, r = [len(x["post"][0]["first"]) for x in tab]
    # The unenumerated ordinary default on the left has one additional list.
    assert (l, r) == (60, 20)
    A = encode(
        [0] * (l + 1) + [v[0] for v in opts.values()] + [v[0] for v in tail.values()]
    )
    B = encode([0] * r)
    return {
        "selected": record,
        "shorter": shorter(),
        "pair": [[p, q] for p, q in sorted(tail.items())],
        "single": opts,
        "sides": [A, B],
        "bits": encode([A[0], B[0]]),
    }


if __name__ == "__main__":
    emit(run)
