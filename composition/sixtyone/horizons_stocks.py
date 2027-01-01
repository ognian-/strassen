"""Common ordered Catalan insurance, including erasures on the extra stock."""

import numpy as np

from ..fiftynine.addressjets import old
from ..sixty.horizons_integral import om, receiver
from .horizons import emit


def relations(B, n, p):
    # The arrival order is retained even when initial rows are dependent.
    H = {}
    out = []
    v = om.enc((B % p) == 1)
    w = om.enc((B % p) == 2)
    for i, (x, y) in enumerate(zip(v, w, strict=True)):
        x |= 1 << (n + i)
        while (x | y) & ((1 << n) - 1):
            k = ((x | y) & -(x | y)).bit_length() - 1
            if y >> k & 1:
                x, y = y, x
            if k not in H:
                H[k] = x, y
                break
            u, t = H[k]
            if p == 2:
                x ^= u
            else:
                x, y = (
                    x & ~(u | t) | t & ~(x | y) | y & u,
                    y & ~(u | t) | u & ~(x | y) | x & t,
                )
                assert not ((x | y) >> k) & 1
        else:
            out.append([(x >> (n + j) & 1) - (y >> (n + j) & 1) for j in range(len(B))])
    S = np.array(out, np.int16)
    assert S.shape == (len(B) - n, len(B)) and not ((S @ B) % p).any()
    return S


def keys(S, p):
    r, n = S.shape
    powers = 1 << np.arange(r - 1, -1, -1, dtype=np.uint64)
    x = powers @ np.array(S == 1, dtype=np.uint64)
    i, j = np.triu_indices(n, 1)
    if p == 2:
        return np.concatenate([np.zeros(1, np.uint64), x, x[i] ^ x[j]])
    y = powers @ np.array(S == -1, dtype=np.uint64)

    def pack(a, b):
        # Normalize the first nonzero trit to 1. Collapse two bitplanes
        # to a single base-three integer without a float conversion.
        w = np.maximum(a, b)
        z = np.minimum(a, b)
        out = np.zeros_like(w)
        d = np.array(
            [sum(3**k for k in range(8) if q >> k & 1) for q in range(256)], np.uint64
        )
        for h in range(0, r, 8):
            out += (d[(w >> h) & 255] + 2 * d[(z >> h) & 255]) * 3**h
        return out

    def merge(a, b, u, v):
        return pack(
            a & ~(u | v) | u & ~(a | b) | b & v, b & ~(u | v) | v & ~(a | b) | a & u
        )

    return np.concatenate(
        [
            np.zeros(1, np.uint64),
            pack(x, y),
            merge(x[i], y[i], x[j], y[j]),
            merge(x[i], y[i], y[j], x[j]),
        ]
    )


def scan(S, p):
    K = keys(S, p)
    ids = np.argsort(K, kind="stable")
    u = K[ids]
    r, n = S.shape
    j = np.where(u[1:] == u[:-1])[0]
    upper = r
    if not len(j):
        lo = 0
        while upper > lo + 1:
            m = (lo + upper) // 2
            q = u // (p ** (r - m))
            if np.any(q[:-1] == q[1:]):
                lo = m
            else:
                upper = m
        q = u // (p ** (r - upper + 1))
        j = np.where(q[1:] == q[:-1])[0]
    else:
        upper = r + 1
    a, b = np.triu_indices(n, 1)

    def decode(h):
        if not h:
            return []
        if h <= n:
            return [[int(h - 1), 1]]
        t = int(h) - 1 - n
        i = t % len(a)
        return [[int(a[i]), 1], [int(b[i]), -1 if t >= len(a) else 1]]

    witness = [decode(ids[int(j[0]) + i]) for i in range(2)]

    def evalkey(row):
        return (
            sum((c * S[: upper - 1, j] for j, c in row), np.zeros(upper - 1, np.int32))
            % p
        )

    x, y = map(evalkey, witness)
    assert np.array_equal(x, y) or np.array_equal(x, (-y) % p)
    return {
        "p": p,
        "labels": n,
        "entries": len(K),
        "checks": r,
        "minimum": None if upper == r + 1 else upper,
        "previous_equalities": len(j),
        "witness": witness,
    }


def run():
    data = old(60, "horizons")["integral"]["stocks"]
    receipts = []
    for h, stock in enumerate(data, 6):
        U, ids = receiver(h)
        n = len(ids)
        assert n == stock["states"]
        B = U[ids + stock["entrants"] + stock["chosen"]].astype(np.int16)
        results = []
        for p in (2, 3):
            S = relations(B, n, p)
            dates = [int(np.flatnonzero(row)[-1]) + 1 for row in S]
            assert dates == sorted(set(dates))
            initial = scan(S[:, : n + 2], p)
            full = scan(S, p)
            initial["dates"] = dates
            results.append([initial, full])
        receipts.append({"pairs": h, "cases": results})
    return receipts


if __name__ == "__main__":
    emit(run)
