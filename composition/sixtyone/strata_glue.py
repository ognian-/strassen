"""LXI. Mixed plane/residual saturation on the unpermuted signed octic."""

from itertools import product

import numpy as np

from .observations import emit
from .strata import P, bit, encode, parity_eliminate, signed_period, smith_two
from .strata_kummer import rank
from .strata_octic import BASIS, BITS, compact, field, gram, marked, mat, periods


def old_orbit():
    # Coordinates are orientation-pulled to the 293 equations.
    m = mat()
    r = np.array(
        [
            sum((-1) ** j * m[(a + 2 * j) % 8 * 8 + (b + 2 * j) % 8] for j in range(4))
            for a, b in product(range(8), repeat=2)
        ]
    )
    assert len(set(map(tuple, r))) == 16
    v = r[list(range(4)) + list(range(8, 12))]
    k = gram()
    assert np.array_equal(v @ k @ v.T, 1024 * np.eye(8, dtype=np.int64))
    assert np.array_equal(v[0] @ k @ marked().T, [1024, 0, 0, 0])
    p = v @ periods()[[8 * i + j for i, j in BASIS]]
    assert np.all((abs(p) == 1).sum(axis=1) == 8)
    hits = [int(np.flatnonzero(row)[0]) for row in p]
    assert np.array_equal(abs(p[:, hits]), np.eye(8, dtype=np.int64))
    t = np.array([(v @ field(g, h) @ k @ v.T) // 1024 for g, h in BITS])
    for (g, h), u in zip(BITS, t, strict=True):
        assert np.array_equal(v @ field(g, h), u @ v)
    n = t[::2].sum(axis=0)
    assert n.trace() == 8
    return {
        "terms": [compact(row) for row in v],
        "unit": hits,
        "signed_columns": p[:, hits].diagonal().tolist(),
        "norm4": smith_two(n, 2),
        "primitive_square": int(v[0] @ k @ v[0]),
        "half_pairings": (v[0] @ k // 2).tolist(),
    }


def charges():
    n = 8**5

    def vec(x):
        return np.unpackbits(
            np.frombuffer(x.to_bytes(4096, "little"), dtype=np.uint8), bitorder="little"
        ).astype(np.int16)

    def full(r):
        x, y = signed_period(P, r)
        return vec(x) - 2 * vec(y)

    q = np.indices((8,) * 5, dtype=np.int16).reshape(5, -1)
    b, c, d, e, f = q

    def dif(t):
        return ((t % 8) == 1).astype(np.int16) - ((t % 8) == 7)

    # Pulling the residual class back by (1 3) changes the volume sign.
    # This charge is in the chart of the all-plus equation with y0 fixed.
    v = [
        dif(b - 2 * c + 2 + r) * dif(d + e - 2 * f + 2 + s) * (-1) ** (d % 2)
        for r, s in BASIS
    ]
    p = [full(a) for a in product(range(7), repeat=3)]
    p0 = np.array(
        [(1 - (-7) ** a.count(0)) // 8 for a in product(range(7), repeat=3)] + [0] * 36
    )
    assert all(len(t) == n for t in p + v)
    assert set(sum(v[i] for i in [0, 4, 24, 28])) <= {-1, 0, 1}
    uniq, counts = np.unique(np.vstack(v).T, axis=0, return_counts=True)
    assert len(uniq) == 128 and set(counts) == {256}
    return p + v, p0, [(int(x), int((uniq[:, 0] == x).sum())) for x in (-1, 0, 1)]


def verify_rotation(coeff):
    # The unpermuted residual frequencies are k and k+4 at slots 0 and 1.
    # The coefficient at k vanishes unless 2k+4=0 exactly when this test holds.
    w = coeff[343:].reshape(6, 6)
    return bool(np.all(w[2:4] == 0) and np.array_equal(w[:2], w[4:]))


def saturation():
    cols, p0, counts = charges()
    co = 4 * np.eye(379, dtype=np.int64)
    archive = []
    for _ in range(3):
        basis, rel = parity_eliminate(encode(t) for t in cols)
        archive.append([len(basis), [list(bit(t)) for t in rel]])
        if not rel:
            break
        for t in rel:
            j = t.bit_length() - 1
            r = list(bit(t))
            v = sum(cols[k] for k in r)
            w = co[r].sum(axis=0)
            assert not np.any(v % 2) and not np.any(w % 2)
            cols[j] = v // 2
            co[j] = w // 2
    assert [a[0] for a in archive] == [377, 377, 379]
    x = co[np.flatnonzero(np.any(co % 4 != 0, axis=1))]
    assert len(x) == rank(x, 2) == 2
    assert all(verify_rotation(t) for t in x)
    return {
        "elimination": archive,
        "quarter": [compact(t) for t in x],
        "minus_H_numerator": (x @ p0).tolist(),
        "patterns": counts,
    }


def run():
    return {"saturation": saturation(), "S": old_orbit()}


if __name__ == "__main__":
    emit(run)
