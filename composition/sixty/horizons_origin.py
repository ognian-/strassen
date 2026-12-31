"""One hidden transposition in two actual sine charts, with damaged reports."""

from itertools import combinations

import numpy as np

from ..fiftyeight import _horizons_freq as ff

P = ff.P
PANEL = (
    4,
    6,
    11,
    13,
    16,
    24,
    40,
    51,
    53,
    87,
    100,
    103,
    115,
    117,
    1,
    2,
    3,
    5,
    7,
    8,
    9,
    10,
)


def rows(rootid):
    # exp(pi*i/257) = -zeta^129. The common constant 16 is harmless.
    coeff = []
    for label, x in ff.schedules(4):
        if label in ("2_4", "3_5"):
            y = 8 * np.arange(8) + x
            coeff.append(ff.integers(y))
    C = np.hstack(coeff)
    total = C.shape[0] - 1
    R = np.array([pow(ff.F, rootid * k, P) for k in range(257)])
    r = np.array(PANEL)[:, None]
    return (
        R[(r * (np.arange(len(C)) - 129 * total)) % 257] @ C * ((-1) ** (r * total))
    ) % P


def certify(d):
    # Remove d coordinates, leaving twenty. Project the possible transposition
    # differences and errors to the 2-space of checks on the surviving rows.
    n = 20 + d
    i, j = np.triu_indices(21 if d else 20, k=1)
    pairs = len(i)
    fail = {e: None for e in combinations(range(n), d)}
    track = []
    empty = 0
    for root in (1, 2, 3, 4, 5):
        S = rows(root)[:n]
        nxt = {}
        for e, missing in fail.items():
            B = np.delete(S, e, axis=0)
            _, J = ff.rref(B)
            if len(J) != 18:
                nxt[e] = missing
                continue
            _, piv = ff.rref(B[:, J].T)
            A = B[piv][:, J]
            K, _ = ff.rref(np.hstack((A, np.eye(18, dtype=np.int64))))
            D = (B[:, J] @ K[:, 18:]) % P
            assert np.array_equal(D @ B[piv] % P, B)
            H = np.zeros((21, 2), dtype=np.int64)
            for t, k in enumerate(sorted(set(range(20)) - set(piv))):
                H[k, t] = 1
                H[piv, t] = -D[k] % P
            assert not np.any(H[:20].T @ B % P)
            x, y = (H[i] - H[j]).T
            if missing is None:
                # Equal projective ratios detect every dependent pair.
                a, b = np.triu_indices(pairs, k=1)
            else:
                a, b = missing
            bad = (x[a] * y[b] - x[b] * y[a]) % P == 0
            if bad.any():
                nxt[e] = (a[bad], b[bad])
            else:
                empty += 1
        fail = nxt
        track.append(
            [
                root,
                len(fail),
                sum(
                    len(t[0]) if t is not None else pairs * (pairs - 1) // 2
                    for t in fail.values()
                ),
            ]
        )
        if not fail:
            break
    assert not fail, track
    return {"n": n, "deleted": d, "subsets": empty, "directions": pairs, "track": track}


def run():
    return {"frequencies": PANEL, "damage": [certify(d) for d in (0, 1, 2)]}
