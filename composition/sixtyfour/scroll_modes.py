"""Seven restrictions against a pair of erased addresses on a lifted scroll."""

import json

import numpy as np

from ..sixtyone.traces import HERE, PRIME, ROOT, specialize
from ..sixtythree.scroll_modes import A, eliminate, evaluation, grid, mod, modes
from ._write import emit


def boxes(ts):
    B = np.zeros((6, 6), int)
    B[:5, :5] = [np.roll([16, -8, 4, -2, 1], i) for i in range(5)]
    B[5, 5] = 11
    base = np.array(modes()[22][1])
    q = np.array([base - np.array(modes()[i][1]) for i in ts])
    r = q @ B
    assert np.all((r - np.outer([22 - i for i in ts], A)) % 33 == 0)
    lo = np.maximum(0, r.max(0))
    hi = 32 + np.minimum(0, r.min(0))
    u = np.indices(hi[:5] - lo[:5] + 1, dtype=np.int16).reshape(5, -1).T + lo[:5]
    end = (395 - u.sum(1)) % 33
    b = u[(end >= lo[5]) & (end <= hi[5]) & (u.sum(1) + end >= 131)].astype(np.int16)
    keep = np.zeros(33**4, dtype=np.uint8)
    hist = []
    for i in range(5):
        h = np.roll(b, i, axis=1)
        shift = 7 * h[:, 0] % 33
        tags = (h[:, 1:5] - shift[:, None] * np.array(A[1:5], np.int16)) % 33
        keep[tags @ np.array([33**i for i in range(4)], np.int32)] = 1
        hist.append(int(keep.sum()))
    return {
        "cubics": q.tolist(),
        "offsets": r.tolist(),
        "lo": lo.tolist(),
        "hi": hi.tolist(),
        "starts": len(b),
        "coverage": hist,
    }


def prepare(sign, ts, n=1055):
    y, w = grid(sign, n)
    # H24 chart pulled back use all 925 monomials z^a t^b
    u = np.random.default_rng(12843).choice(PRIME**2, len(y), replace=False)
    z, t = divmod(u, PRIME)

    def basis(d):
        cols = []
        a = np.ones(len(y), dtype=int)
        for i in range(d + 1):
            b = a
            for j in range(2 * d + 1 - i):
                cols.append(b)
                b = b * t % PRIME
            a = a * z % PRIME
        return np.array(cols, dtype=float).T

    wide = basis(24)
    black = basis(25)
    thin = evaluation(w, 8)
    r, operator = eliminate(np.column_stack((evaluation(w, 9), np.eye(n))), 715)
    assert r == 715
    base = modes()[22][1]
    bs, cs, qs = [], [], []
    for i in ts:
        m, v = modes()[i]
        l = [x - wt for x, wt in zip(base, v, strict=True)]
        assert m == 9 and min(l) >= 0

        def weight(l):
            q = (
                np.prod([y[:, j] for j, k in enumerate(l) for _ in range(k)], axis=0)
                % PRIME
            )
            return mod(q[None, :] * operator)

        E = weight(l)
        bs.append(mod(E @ wide))
        cs.append(mod(E @ thin))
        if i % 3 != 1:
            l[5] -= 1
            qs.append(mod(weight(l) @ black))
    return bs, cs, qs


def run():
    ts = [2, 8, 3, 9, 25, 16]
    data = boxes(ts)
    d = json.loads((HERE / "scroll_basis.json").read_text())["M"]
    subs = [[specialize(row[i]) for i in [1, 2]] for row in d]
    assert all(min(row) > 0 for row in subs)
    data["two_columns"] = subs
    bs, cs, qs = prepare(0, ts)
    q = np.vstack(qs)
    special = [eliminate(q, 1001)[0], eliminate(np.vstack(cs[-2:]), 495)[0]]
    assert special == [1001, 495]
    data["order_three"] = special
    bs = np.vstack(bs)
    dx = np.zeros((len(bs), len(ts) * 495))
    for j, c in enumerate(cs):
        dx[j * len(c) : (j + 1) * len(c), j * 495 : (j + 1) * 495] = c
    r, out = eliminate(np.column_stack((bs, dx)), 925)
    assert r == 925
    data["shared_rank"] = r
    q = np.split(out, len(ts), axis=1)
    del bs, dx
    ranks = []
    for d in range(1, 17):
        if d == 11:
            continue
        u = sum(
            pow(pow(ROOT, (t - 22) * d, PRIME) - 1, -1, PRIME) * f
            for t, f in zip(ts, q, strict=True)
        )
        rank, _ = eliminate(mod(u), 495)
        assert rank == 495
        ranks.append([d, rank])
    data["amplitudes"] = ranks
    return data


if __name__ == "__main__":
    emit(run)
