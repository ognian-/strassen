"""Integral spiral certificates and physical supplements to diagonal measurements."""

from math import comb, gcd
from time import perf_counter

import numpy as np

from ..fiftyfour import _addresses as ad
from ..lv_pilot import diagonals as dl
from . import _oddminor as om
from .eightorders import schedule


def measured(p, starts, H, m, raw):
    x, y = np.array(
        [dl.shells.point(1 + int(k) if raw else starts[int(k)]) for k in m]
    ).T
    for v in (x + y, x - y, x + 2 * y, 2 * x + y, np.maximum(abs(x), abs(y))):
        a, b = np.unique(v, return_inverse=True)
        T = np.zeros((len(a), H.shape[1]), np.int64)
        np.add.at(T, b, H[m])
        yield a, T


def table(p, forms):
    for (v, T), plus in zip(forms[:2], (True, False), strict=True):
        classes = np.minimum(v % 4, (-v) % 4) if plus else v % 2
        for c in np.unique(classes):
            assert not np.any(T[classes == c].sum(axis=0))
    S, L, X, Y, R = [u for _, u in forms]
    A = np.vstack([S, L])
    return [
        [len(T), len(om.binary(T)[0])]
        for T in (S, L, X, Y, R, A, np.vstack([A, X]), np.vstack([A, Y]))
    ]


def reduce_row(x, y, piv):
    while x and x.bit_length() - 1 in piv:
        a, b = piv[x.bit_length() - 1]
        x ^= a
        y ^= b
    return x, y


def saturation(A, matrix):
    rows, piv = om.binary(A)
    masks = om.enc(A)
    gap = len(A) - len(rows)
    assert gap == 7
    half = []
    where = []
    for i in sorted(set(range(len(A))) - set(rows)):
        x, y = reduce_row(masks[i], 1 << i, piv)
        assert not x
        idx = [j for j in range(len(A)) if y >> j & 1]
        r = A[idx].sum(axis=0)
        assert not np.any(r & 1)
        if np.any(r):
            half.append(r // 2)
            where.append(i)
    B = np.vstack([A[rows], half])
    idx, full = om.binary(B)
    assert len(idx) == len(A) - 5
    userows = [where[i - len(rows)] for i in idx[len(rows) :]]
    survivors = [
        i for i, x in enumerate(om.enc(matrix)) if reduce_row(x, 0, full)[0] == 0
    ]
    return {
        "rational_rank": len(idx),
        "independent_halves": userows,
        "single_mask_binary_survivors": survivors,
    }, B[idx]


def pairings(a, W):
    archive = om.certificate(a, W)
    assert gcd(archive["det_abs"], archive["other_abs"]) == 1
    return archive


def study(p):
    _, H, M = ad.panel(p)
    d = H.shape[1]
    starts = dl.representatives(p)
    forms = list(measured(p, starts, H, M, False))
    raw = list(measured(p, starts, H, M, True))
    out = {"physical": table(p, forms), "raw": table(p, raw)}
    S, L, X, _, _ = [u for _, u in forms]
    A = np.vstack([S, L])
    if p < 8:
        k = om.binary(A)[0]
        assert len(k) == d
        free = sorted(set(range(len(A))) - set(k))[-8:]
        cert = pairings(A[k], A[free])
        out["diagonal_certificate"] = cert
        out["added_row"] = free[cert["added"]]
        out["one_exchange_candidates"] = om.candidates(A[k], A, cert["det_abs"])
        return out
    out["division"], B = saturation(A, H[M[: len(M) // 2]])
    out["raw_division"], _ = saturation(
        np.vstack([raw[0][1], raw[1][1]]), H[M[: len(M) // 2]]
    )
    w = out["division"]["independent_halves"]
    for name, C in (
        ("plus_twice", X),
        ("open_route", H[ad.route(8, schedule("open"))[1]]),
    ):
        T = np.vstack([A, C])
        k = om.binary(T)[0]
        rational = om.binary(np.vstack([B, C]))[0]
        assert len(k) == len(rational) == d
        cert = pairings(T[k], A[w])
        add = w[cert["added"]]
        assert add not in k
        out[name] = {
            "added_row": add,
            "integral": sum(i >= len(A) for i in k),
            "rational": sum(i >= len(B) for i in rational),
            "minors": cert,
            "last_selected_index": k[-1] - len(A),
        }
        if name == "plus_twice":
            out["one_exchange_candidates"] = om.candidates(T[k], T, cert["det_abs"])
    return out


def run(times, inputs):
    result = {}
    assert comb(18, 9) // 10 > 7 * (1 << 9)
    for p in (6, 7, 8):
        t = perf_counter()
        result[str(p)] = study(p)
        times[str(p)] = perf_counter() - t
    return result
