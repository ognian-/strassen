"""All words on the first six-entry Catalan extension, in both fields."""

from ..sixtyone import horizons_stocks as S
from ._write import emit


def check(W, p):
    import numpy as np

    H = S.relations(W, len(W[0]), p)
    r, n = H.shape
    assert r <= 32
    z = [0]
    for i in [1, 2][: p - 1]:
        z.append(np.array(S.om.enc(H.T % p == i), dtype=np.uint64))
    if p == 2:
        z.append(z[1] * 0)
    x, y = z[1:]

    def add(a, b, c, d):
        if p == 2:
            return a ^ c, b
        return (a & ~(c | d)) | (c & ~(a | b)) | (b & d), (b & ~(c | d)) | (
            d & ~(a | b)
        ) | (a & c)

    def code(a, b):
        hi = np.maximum(a, b)
        return (hi << 32) | np.minimum(a, b)

    def ext(a, b, c, d):
        for u, v in [(c, d), (d, c)][: p - 1]:
            yield add(a, b, u, v)

    pairs = np.triu_indices(n, 1)
    i, j = pairs
    duo = list(ext(x[i], y[i], x[j], y[j]))
    keys = np.concatenate(
        [np.zeros(1, dtype=np.uint64), code(x, y), *(code(*e) for e in duo)]
    )
    assert len(np.unique(keys)) == len(keys)
    keys.sort()
    size = 0
    for i in range(n - 2):
        a, b = np.triu_indices(n - i - 1, 1)
        a += i + 1
        b += i + 1
        for u, v in ext(x[i], y[i], x[a], y[a]):
            for h, k in ext(u, v, x[b], y[b]):
                w = code(h, k)
                z = np.searchsorted(keys, w)
                t = np.flatnonzero(keys[np.minimum(len(keys) - 1, z)] == w)
                if len(t):
                    l = t[0]
                    return [
                        p,
                        r,
                        n,
                        len(keys),
                        size,
                        [i, int(a[l]), int(b[l]), int(w[l])],
                    ]
                size += len(w)
    return [p, r, n, len(keys), size, None]


def run():
    data = S.old(60, "horizons")["integral"]["stocks"][0]
    b, c = S.receiver(6)
    d = S.old(65, "horizons_stocks")[0]["spares"]
    order = c + data["entrants"] + data["chosen"]
    X = S.old(66, "horizons_bank")["purchases"][0][-1]
    chosen = [d[i] for i in X]
    B = b[order + chosen].astype("int16")
    rows = [check(B, p) for p in (2, 3)]
    print(rows, flush=True)
    return [chosen, rows]


if __name__ == "__main__":
    emit(run)
