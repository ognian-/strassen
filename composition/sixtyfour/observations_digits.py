"""One late adviser for both selectors. Emit all seven actual polynomial decoders."""

import functools
import operator
from collections import defaultdict
from itertools import combinations

from ..fiftyseven.choicesbase import past
from ._write import emit

T = past(61, "observations_digits")["tails"]
D = [
    {
        sum((m >> i & 1) * (x << i) for i, x in enumerate(w)) % 1024: m
        for m in range(512)
    }
    for w, *_ in T
]


def design(a, b):
    # All public z values, including those absent from our sample.
    W = [
        [2 * z, 2 * z] if h == 0 else [(2 * z + a) % 2048, (2 * z + b) % 2048]
        for h in range(2)
        for z in range(1024)
    ]
    K = [
        sum((x[p] >> i & 1) << j for j, x in enumerate(W))
        for p in range(2)
        for i in range(11)
    ]
    C = {}
    B = {}
    for i in range(5):
        for v in combinations(range(22), i):
            c = r = functools.reduce(operator.and_, (K[j] for j in v), (1 << 2048) - 1)
            while r:
                h = r.bit_length()
                if h not in B:
                    B[h] = r
                    C[sum(1 << j for j in v)] = c
                    break
                r ^= B[h]
    # Transpose packed columns, little endian.
    import numpy as np

    raw = np.frombuffer(
        b"".join(c.to_bytes(256, "little") for c in C.values()), dtype=np.uint8
    )
    rows = np.packbits(
        np.unpackbits(raw, bitorder="little").reshape(len(C), 2048).T,
        bitorder="little",
        axis=1,
    )
    return list(C), [int.from_bytes(bytes(x), "little") for x in rows]


from itertools import chain


def offer(B, r, m, install=False):
    while r:
        h = r.bit_length()
        if h not in B:
            if install:
                B[h] = r, m
            return 1
        x, y = B[h]
        r ^= x
        m ^= y
    return 2 if m else 0


def init(drop, X):
    A = defaultdict(list)
    for r, W in enumerate(D):
        for z, m in W.items():
            A[z, m].append(r)
    B = [{} for _ in range(8)]
    packets = {}
    groups = defaultdict(list)
    off = []
    for zm, places in A.items():
        R = tuple(j for j in places if j != drop)
        if not R:
            off.append(zm)
        elif len(R) == 1:
            packets[zm] = R[0]
        else:
            groups[R, zm[0] % 16].append(zm)
    for (z, m), j in packets.items():
        for h in chain([z], [] if len(X) == 1024 else [z + 1024]):
            assert offer(B[j], X[h], m, True) < 2
    for (R, s), P in sorted(groups.items(), key=lambda e: len(e[0][0])):
        choices = []
        for j in R:
            b = B[j].copy()
            for z, m in P:
                assert offer(b, X[z], m, True) < 2
                if len(X) > 1024:
                    assert offer(b, X[z + 1024], m, True) < 2
            choices.append((len(b) - len(B[j]), -len(b), j, b))
        _n, _, j, b = min(choices)
        B[j] = b
        packets.update({zm: j for zm in P})
    return B, off, packets


def more(drop, X):
    B, off, P = init(drop, X)
    S = [j for j in range(8) if j != drop]
    avail = [(z, m, {j for j in S if offer(B[j], X[z], m) < 2}) for z, m in off]
    agreed = 0
    for z, m, c in sorted(avail, key=lambda t: len(t[2])):
        opts = []
        for j in c:
            b = B[j].copy()
            if offer(b, X[z], m, True) == 2:
                continue
            if len(X) > 1024 and offer(b, X[z + 1024], m, True) == 2:
                continue
            opts.append((len(b) - len(B[j]), len(b), j, b))
        if not opts:
            continue
        _cost, _, j, b = min(opts)
        agreed += 1
        B[j] = b
        P[z, m] = j
    return [
        sum(len(b) for b in B),
        agreed,
        len(off),
        [len(b) for b in B],
        sum(not L for z, m, L in avail),
    ], P


def solve(C, X, P, j):
    B = {}
    for (z, m), k in P.items():
        if j == k:
            for h in range(2):
                assert offer(B, X[z + 1024 * h], 2 * m + h, True) < 2
    G = [0] * 10
    R = []
    for p, (x, m) in sorted(B.items()):
        coeff = m ^ sum(((x & g).bit_count() % 2) << j for j, g in enumerate(G))
        if coeff:
            R.append([C[p - 1], coeff])
            for i in range(10):
                G[i] |= ((coeff >> i) & 1) << (p - 1)
    for (z, m), k in P.items():
        if j == k:
            for h in range(2):
                assert (
                    sum(
                        ((X[z + 1024 * h] & g).bit_count() % 2) << i
                        for i, g in enumerate(G)
                    )
                    == 2 * m + h
                )
    return R


def prove(pair):
    C, X = design(*pair)
    Q, P = more(1, X)
    assert Q[1] == Q[2] and len(P) == 2976
    P = {v: j - (j > 1) for v, j in P.items()}
    plan = [
        "".join(
            str(P[z, m]) if (m := A.get(z)) is not None else "." for z in range(1024)
        )
        for A in D
    ]
    G = [solve(C, X, P, j) for j in range(7)]
    return {"pair": pair, "basis": len(C), "greedy": Q, "adviser": plan, "decoder": G}


def run():
    old = past(63, "observations_mixed")
    demands = [[z, sorted({A[z] for A in D if z in A})] for z in range(1024)]
    assert max(len(S) for z, S in demands) == 7
    return {
        "seven": [x for x in demands if len(x[1]) == 7],
        "common": [prove(pair) for pair in old["shared"]],
        "ladder": [x[:2] for x in old["ladder"]],
    }


if __name__ == "__main__":
    emit(run)
