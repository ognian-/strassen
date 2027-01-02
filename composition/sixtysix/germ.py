"""Two-dimensional transverse tangent at the dependent 45."""

import numpy as np

from ..sixtyfive.mirror import select
from ..sixtyfour.motion import D, E, P, inverse, jet, pivots
from ._write import emit


def run():
    z, J, _, _, _, _, _, labels, _ = select(45, -1, 7)
    cols = [i for i, e in enumerate(E) if max(e) < 5] + list(range(29, 56))
    # Keep only equations accompanied by their sign mates. Twenty
    # antisymmetric equations already kill every odd chart variable.
    by_point = {tuple(u): i for i, u in enumerate(z)}
    mate = [by_point[tuple(u * [1, -1, 1, -1] % P)] for u in z]
    paired = [i for i in labels if i < mate[i] and mate[i] in labels]
    forced = sorted({mate[i] for i in labels} - set(labels))
    odd = [i for i in cols if E[i % 28][2] % 2]
    difference = (J[paired] - J[[mate[i] for i in paired]]) % P
    assert not difference[:, sorted(set(cols) - set(odd))].any()
    assert len(paired) == len(odd) == len(list(pivots(difference[:, odd]))) == 20
    assert forced == [5, 12, 43, 58]
    p = [cols[k] for k in pivots(J[labels][:, cols])]
    f = sorted(set(cols) - set(p))
    r = [labels[k] for k in pivots(J[labels][:, p].T)]
    assert len(f) == 2 and len(r) == len(p) == 44
    miss = next(iter(set(labels) - set(r)))
    c = np.zeros((3, 56), int)
    for i in range(3):
        for s in range(2):
            c[0, 28 * s + E.index(tuple(6 * int(i == b) for b in range(3)))] = D[s][i]
    w = np.zeros((3, len(z), 4), int)
    w[0] = z

    def unit(t):
        t[1] = 1
        e = jet(w[:2], c[:2])[1]
        t[1] = 0
        return e[:, :4]

    A = np.stack([unit(w[:, :, i]) for i in range(4)], axis=2)
    B = np.stack([unit(c[:, i]) for i in range(56)], axis=2)
    U = inverse(J[r][:, p])
    V = np.stack([inverse(m) for m in A])

    def trial(s, t):
        w[1:] = 0
        c[1:] = 0
        c[1, f] = s, t
        for i in range(1, len(c)):
            err = jet(w[: i + 1], c[: i + 1])[-1]
            h = -U @ (err[r, 0] + err[r, 1] - 6 * err[r, 4]) % P
            c[i, p] = h
            w[i] = (-V @ (err[:, :4] + B[:, :, p] @ h)[:, :, None])[:, :, 0] % P
        e = jet(w, c)
        assert not e[:, :, :4].any() and not e[:, r].any() and not e[1, labels].any()
        return e[1:, :, 4]

    h, k, d = trial(1, 0), trial(0, 1), trial(1, 1)
    q = np.stack((h[1], (d[1] - h[1] - k[1]) % P, k[1]), axis=1)
    order = 7
    w = np.pad(w, ((0, order - 2), (0, 0), (0, 0)))
    c = np.pad(c, ((0, order - 2), (0, 0)))

    def follow(t):
        w[1:] = 0
        c[1:] = 0
        c[1, f] = 1, t
        slope = (q[miss, 1] + 2 * t * q[miss, 2]) % P
        assert slope
        d = np.zeros(56, int)
        d[f[1]] = 1
        d[p] = -U @ J[r, f[1]] % P
        dw = (-V @ (B @ d)[:, :, None])[:, :, 0] % P
        for i in range(1, len(c)):
            err = jet(w[: i + 1], c[: i + 1])[-1]
            debt = (err[:, 0] + err[:, 1] - 6 * err[:, 4]) % P
            a = -U @ debt[r] % P
            over = (debt[miss] + J[miss, p] @ a) % P
            if i >= 3:
                delta = over * pow(6 * int(slope), -1, P) % P
                c[i - 1] = (c[i - 1] + delta * d) % P
                w[i - 1] = (w[i - 1] + delta * dw) % P
                err = jet(w[: i + 1], c[: i + 1])[-1]
                a = -U @ (err[r, 0] + err[r, 1] - 6 * err[r, 4]) % P
            c[i, p] = a
            w[i] = (-V @ (err[:, :4] + B[:, :, p] @ a)[:, :, None])[:, :, 0] % P
        e = jet(w, c)
        assert not e[:, :, :4].any() and not e[:, labels].any()
        return {
            "t": t,
            "curve": c.tolist(),
            "retained": [
                i for i in range(len(z)) if not e[:-1, i, 4].any() and i not in labels
            ],
            "orders": e[:-1, :, 4].T.tolist(),
        }

    slopes = [t for t in range(P) if int(q[miss] @ [1, t, t * t]) % P == 0]
    assert len(slopes) == 2
    branches = [follow(t) for t in slopes]
    return {
        "pairs": [[i, mate[i]] for i in paired],
        "forced": forced,
        "odd": odd,
        "pivots": p,
        "branches": branches,
        "parameters": f,
        "dropped": miss,
        "rows": r,
        "nodes": [
            {"linear": [int(h[0, i]), int(k[0, i])], "quadratic": q[i].tolist()}
            for i in range(78)
        ],
    }


if __name__ == "__main__":
    emit(run)
