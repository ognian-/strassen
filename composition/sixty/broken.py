"""Loss of purchased products on the two nonintegral Coxeter galleries."""

import argparse
import json
from fractions import Fraction as Q
from functools import cache
from itertools import combinations
from math import isqrt
from pathlib import Path

import numpy as np

from ..fiftynine.gocstep import E, F, I, J, apply, mm, purchase, response, steps
from .broken_seeds import FRESH, RAILS, SECTIONS
from .calibrations_localfresh import add, dot, gallery, mix, normals, testing
from .calibrations_localmetric import EPS, pack

UNIT = 1 << 34
TINY = Q(11, 10000)
LARGE = Q(31, 10000)
LINE = (Q("0.0012727271"), Q("0.0012727272"))
PLANE = (Q("0.0031296128"), Q("0.0031296129"))


def exact_floor(m, z, h=1):
    """Floor using the sign of the irrational residue."""
    a, b, d = pack(z)
    if m == 5:
        a, d = 2 * a + b, 2 * d
    t = isqrt((5 if m == 5 else 3) * (b * h) ** 2)
    return (a * h + (t if b >= 0 else -1 - t)) // d


def fixed(m, A):
    return np.array([[exact_floor(m, x, UNIT) for x in v] for v in A], dtype=np.int64)


def transpose(x):
    return x[0], x[2], x[1], x[3]


def gallery_d(m):
    x = gallery(m)[0][1]
    return (x, -2, 2, -x)


def inner(a, b):
    return dot(a, b) * Q(1, 2)


def orth(a, b):
    return add(a, -inner(a, b) / inner(b, b), b)


@cache
def pivots(m, j):
    seq = [I]
    pair = gallery(m)
    for k in range(m):
        seq.append(mm(seq[-1], pair[(j + k) % 2]))
    A = []
    for h, row, _ in steps(seq):
        A.extend(purchase(h, I)[k] for k in row[-1])
    assert len(A) == 13
    for p in A:
        a, b, c, d = [
            p[4 * i + k] + p[4 * (2 + i) + k + 1] for i in range(2) for k in (0, 2)
        ]
        assert not (a - d or b or c)
    return A


def traces(m, p, s=0):
    D = gallery_d(m)
    if p == 3:
        return [E, F, J]
    if not s:
        return [D, E][:p]
    assert m == 6
    x = D[0]
    f = add(tuple(2 * v for v in F), -x, J)
    if p == 1:
        return [add(add(D, Q(s * 27272784, 10**11), E), Q(-171774, 10**11), f)]
    t = PLANE[0]
    h = add(D, -t * x / 6, f)
    c = inner(D, f) / inner(D, D)
    k = add(E, -s * 2 / (2 * x - c * t), add(f, -c, D))
    return [h, k]


def amplitudes(m, p, s):
    if p == 1:
        return LINE[0] if s else EPS
    if p == 2:
        return PLANE[0] if s else Q(1, 250)
    return Q(1, 16)


@cache
def trace_targets(m, p, s):
    H = traces(m, p, s)
    if p == 2:
        H[1] = orth(H[1], H[0])
    t = amplitudes(m, p, s)
    requests = testing(m, t, s)
    Y = requests[:4]
    errors = []
    for j in range(4, len(requests), 4):
        rows = requests[j : j + 4]
        w = tuple(rows[0][q] for q in (0, 2, 4, 6))
        v = w
        for h in H:
            v = orth(v, h)
        errors.append(inner(v, v))
        if p != 2 or s:
            assert exact_floor(m, EPS**2 - errors[-1]) >= 0
        if p == 3:
            assert not any(v)
        Z = response(v)
        for k, r in enumerate(rows):
            if k in (0, 3):
                r = add(r, -Q(1, 2), add(Z[0], 1, Z[3]))
            Y.append(r)
    return Y, errors


def thresholds():
    x = gallery_d(6)[0]
    assert (
        exact_floor(
            6, 9 * PLANE[1] ** 2 - EPS**2 * (88 + 48 * PLANE[1] + 7 * PLANE[1] ** 2)
        )
        >= 0
    )
    # A short convex combination excludes a single line at the upper endpoint.
    r = testing(6, LINE[1], 1)
    H = [tuple(row[q] for q in (0, 2, 4, 6)) for row in r[4::4]]
    weights = (47619000, 26084007, 26296993)
    assert sum(weights) == 10**8
    scale = 10**22
    floors = [isqrt(exact_floor(6, inner(h, h) - EPS**2, scale**2)) for h in H]
    assert min(floors) > 2 * scale
    y = mix([Q(a * scale, 10**8 * b) for a, b in zip(weights, floors, strict=True)], H)
    # All pairings are positive, so lowering each denominator is safe.
    assert all(exact_floor(6, inner(a, b)) > 0 for a in H for b in H)
    slack = exact_floor(6, 1 - inner(y, y), scale)
    assert slack > 0 and x * x == 3
    return {
        "line": list(map(str, LINE)),
        "plane": list(map(str, PLANE)),
        "slack_1e22": slack,
    }


def test_basis(m, B):
    # Quantitative spanning test for the original seven and four inserted rows.
    R = fixed(m, B)
    P = np.linalg.pinv(R / UNIT)
    U = cert_inverse(R[None], P[None])
    assert 2 * EPS * 16 * int(U[0]) < 1


def cert_inverse(M, P):
    """Bound infinity norm of a right inverse with a checked residual."""
    # M has 34 fractional bits. Use 21 for this perturbation argument.
    scale = 1 << 16
    assert np.isfinite(P).all() and np.abs(P).max() < 10**6
    R = np.rint(P * scale).astype(np.int64)
    L = np.abs(R).sum(axis=2).max(axis=1)
    K = M >> 13
    assert 16 * int(np.max(abs(K))) * int(np.max(abs(R))) < 2**62
    h = scale << 21
    A = K @ R - h * np.eye(M.shape[1], dtype=np.int64)
    assert np.abs(A).max() < 1 << 56
    err = np.abs(A).sum(axis=2).max(axis=1) + 16 * L
    assert np.all(err < h)
    assert int(np.max(L)) * (1 << 21) < 2**62
    return (L * (1 << 21) + h - err - 1) // (h - err)


def receipt(m, A, W, n, loss, exact, choices=None, masks=None):
    """Verify every physical deletion, with no numerical decision near a boundary."""
    D = fixed(m, A)
    T = fixed(m, W)
    assert np.abs(D).max() < 500 * UNIT and np.abs(T).max() < 32 * UNIT
    if masks is None:
        masks = list(combinations(range(len(A)), loss))
    ids = np.arange(len(A))
    if choices is not None:
        keep = np.array([choices(k) for k in masks])
    elif len(A) == n + loss:
        keep = np.array([np.delete(ids, k) for k in masks])
    else:
        # Try one more omission among all surviving purchases.
        assert len(A) == n + loss + 1
        trial = list(combinations(range(len(A)), loss + 1))
        z = {v: i for i, v in enumerate(trial)}
        L = np.array([np.delete(ids, k) for k in trial])
        P = np.linalg.pinv(D[L] / UNIT)
        W0 = T / UNIT
        Y = W0 @ P
        gain = np.max(np.sum(abs(Y), axis=2), axis=1)
        defect = np.max(np.linalg.norm(Y @ (D[L] / UNIT) - W0, axis=2), axis=1)
        gain += 1e6 * np.maximum(defect - (0 if exact else float(EPS)), 0)
        keep = L[
            [
                min(
                    (z[tuple(sorted((*k, j)))] for j in ids if j not in k),
                    key=gain.__getitem__,
                )
                for k in masks
            ]
        ]
    assert keep.shape == (len(masks), n)
    assert all(
        len(set(k)) == n and not set(k).intersection(e)
        for k, e in zip(keep, masks, strict=True)
    )
    M = D[keep]
    P = np.linalg.pinv(M / UNIT)
    Y = (T / UNIT) @ P
    assert np.isfinite(Y).all() and np.max(np.sum(abs(Y), axis=2)) < 100
    Z = np.rint(Y * UNIT).astype(np.int64)
    G = np.abs(Z).sum(axis=2)
    # Integer residual at 42 fractional bits. Two discarded remainders
    # are less than one unit each. Both M and T are lower endpoints.
    assert int(G.max()) <= 100 * UNIT
    lo = (1 << 13) - 1
    Z0, Z1 = Z >> 13, Z & lo
    M0, M1 = M >> 13, M & lo
    assert int(np.abs(Z0).sum(axis=2).max()) * int(abs(M0).max()) < 2**61
    E0 = Z0 @ M0 + ((Z1 @ M0 + Z0 @ M1) >> 13) + ((Z1 @ M1) >> 26) - (T << 8)
    E1 = abs(E0) + 2 + (((G + UNIT - 1) // UNIT + 1) << 8)[:, :, None]
    assert E1.max() < 1 << 34
    out = {"count": len(A), "loss": loss, "patterns": len(masks), "width": n}
    if exact:
        # The target and surviving purchases share an exact n-space.
        # Convert the candidate decoder to an exact one by a right inverse.
        U = cert_inverse(M, P)
        D1 = E1.sum(axis=2).max(axis=1)
        assert int(D1.max()) * int(U.max()) < 2**61
        fees = (G.max(axis=1) << 8) + D1 * U
        assert np.all(fees <= 100 << 42)
        out["inverse"] = int(U.max())
        out["gain_milli"] = (1000 * int(fees.max()) + (1 << 42) - 1) >> 42
        which = np.argmax(fees)
    else:
        # Round the absolute residuals outwards to 31 fractional bits.
        err = np.square((E1 + 2047) >> 11).sum(axis=2)
        assert int(err.max()) * 10**6 <= 1 << 62
        out["squared_error_1e12"] = (int(err.max()) * 10**12 + (1 << 62) - 1) >> 62
        out["gain_milli"] = (1000 * int(G.max()) + UNIT - 1) // UNIT
        which = np.argmax(G.max(axis=1))
    out["peak_gain_loss"] = list(masks[which])
    if len(A) > n + loss:
        out["keep_bits"] = [sum(1 << int(i) for i in k) for k in keep]
    return out


def conic(x, j, a, b):
    if j == 0:
        u = (-b, -a, a, x * a - b)
        return u, u
    if j == 1:
        return (0, 0, a, b), ((x - 1) * a - b, 0, b - a, 0)
    if j == 2:
        return (a, b, 0, 0), (0, a - b, 0, -a + (x - 1) * b)
    return (-a, -b, a, b), (a, a, -b, -b)


def outside(m):
    p, q, a, b, d, r, s, t, u = (
        (-2, 3, 1, 1, 0, -3, -3, 1, -3) if m == 5 else (-1, 3, -2, -2, 4, 3, 1, -4, -2)
    )
    x = gallery_d(m)[0]
    L = ((a, a + b), (-a + (1 - x) * d, -a))
    H = ((0, -b), (d, 0))

    def turn(k, l, h, i, j):
        A = add(L[i], -h, L[j])
        B = add(H[i], -h, H[j])
        den = k * k - x * k * l + l * l
        return tuple((k * z + l * y) / den for z, y in zip(A, B, strict=True)) + tuple(
            ((k - l * x) * y - l * z) / den for z, y in zip(A, B, strict=True)
        )

    v = turn(r, s, p, 0, 1)
    z = turn(t, u, q, 1, 0)
    return [
        tuple(10 * w for w in apply((r, s, q * r, q * s), v)),
        tuple(10 * w for w in apply((p * t, p * u, t, u), z)),
    ]


def conic_control(m):
    x = gallery_d(m)[0]
    A = purchase(I, I)[:]
    B = A + response(gallery_d(m))
    test_basis(m, B)
    N = normals(B)
    for j, a, b in ((0, 1, 0), (0, 1, x), (1, 1, 0), (2, 0, 1), (3, 1, 1)):
        A.append(tuple(10 * z for z in apply(*conic(x, j, a, b))))
    one = receipt(m, A, B[7:] + response(I), 11, 1, True)
    groups = [[0, 7, 8], [1, 3, 9], [2, 4, 10], [5, 6, 11]]
    for j, b in enumerate((6, 1, 8, 6) if m == 5 else (6, 6, 6, 5)):
        A.append(tuple(10 * z for z in apply(*conic(x, j, 3, b))))
    assert all(not dot(w, n) for w in A for n in N)

    def choices(k):
        left = [sorted(set(g + [12 + i]) - set(k))[:3] for i, g in enumerate(groups)]
        if all(len(row) == 3 for row in left):
            left[0].pop()
        return [v for group in left for v in group]

    two = receipt(m, A, B[7:] + response(I), 11, 2, True, choices)
    repairs = []
    for k, g in enumerate(groups):
        masks = [(i, j) for i in g for j in range(13) if i != j]
        repairs.append(
            receipt(
                m, A[:12] + [A[12 + k]], B[7:] + response(I), 11, 2, True, masks=masks
            )
        )
    C = outside(m)
    assert all(any(dot(w, n) for n in N) for w in C)
    assert all(not dot(add(C[0], 1, C[1]), n) for n in N)
    # Loss of both external settings leaves the entire one-loss installation.
    masks = list(combinations(range(14), 2))[:-1]
    pair = receipt(m, A[:12] + C, B[7:] + response(I), 12, 2, True, masks=masks)
    return [one, two, repairs, pair]


def kernel(M):
    def minor(A):
        (a, b, c), (d, e, f), (g, h, i) = A
        return a * (e * i - f * h) + b * (f * g - d * i) + c * (d * h - e * g)

    return tuple((-1) ** j * minor([w[:j] + w[j + 1 :] for w in M]) for j in range(4))


def scale(m, v, maximum):
    n = max(abs(exact_floor(m, z, 10**18)) for z in v)
    assert n
    return tuple(z * Q(maximum * 10**18, n) for z in v)


def section(m, N, k, a, b, t):
    D = gallery_d(m)
    p, q, c, d = add(tuple(a * u for u in I), b, transpose(add(D, t, E)))
    C, H = [
        ((a, b, 0, 0), (0, 0, -a, -b)),
        ((p, q, 0, 0), (0, 0, c, d)),
        ((p, q, -p, -q), (0, 0, p + c, q + d)),
        ((-c, -d, c, d), (p + c, q + d, 0, 0)),
    ][k]

    def mat(X):
        return [tuple(dot(X, n[i::4]) for i in range(4)) for n in N]

    def det(X):
        A = mat(X)
        return dot(A[0], kernel(A[1:]))

    assert not (det(C) or det(H) or det(add(C, 1, H)))
    v = det(add(C, -1, H))
    w = det(add(C, 2, H))
    X = scale(m, add(tuple((w - v) * u for u in C), -2 * v - w, H), 1)
    A = mat(X)
    for K in combinations(A, 3):
        Y = kernel(K)
        if any(Y):
            assert all(not dot(r, Y) for r in A)
            return apply(X, scale(m, Y, 200))
    raise AssertionError("no simple fourth point")


def twelve_offer(m, s):
    t = TINY / 5 if s else Q(0)
    P = purchase(I, I)[:]
    U = P + response(add(gallery_d(m), t, E)) + [apply(E, (2, 1, 1, 2))]
    N = normals(U)
    assert len(N) == 4
    B = [section(m, N, *point, t) for point in SECTIONS[61 if s else m]]
    if s:
        B.insert(0, tuple(100 * q for q in apply(E, (2, 1, 1, 2))))
    return P + ([v[::-1] for v in B] if s < 0 else B)


def twelve(m, s):
    A = twelve_offer(m, s)
    if s:
        W = testing(m, TINY, s)
        return [receipt(m, A[:-1], W, 12, 1, False), receipt(m, A, W, 12, 2, False)]
    return [receipt(m, A, response(I) + response(gallery_d(m)), 12, 2, True)]


def gallery_offer(m, j, p, s, seed):
    A = pivots(m, j)
    H = traces(m, p, s)
    if p == 3:
        H = [(0, 1, 0, 0), (0, 0, 1, 0), F]
    for v in seed:
        a, b, c, d = v[:4]
        assert a * d != b * c
        X = (a, b, c, d)
        Z = mix(v[4:], [I] + H)
        Y = mm(transpose(Z), (d, -b, -c, a))
        A = A + [scale(m, apply(X, Y), 120)]
    return A


def check_gallery(m, j, p, s, seed, r):
    A = gallery_offer(m, j, p, s, seed)
    assert len(A) == 13 + p + r
    Y = trace_targets(m, p, s)[0]
    return receipt(m, A, Y, 13 + p, min(2, r), True)


def fresh_offer(m, n, s):
    A = purchase(I, I)[:]
    for v in FRESH[m, n]:
        z = tuple(Q(120 * x, 10**24) for x in apply(v[:4], v[4:]))
        A.append(z[::-1] if s < 0 and len(A) >= 12 else z)
    return A


def check_fresh(m, n, s):
    A = fresh_offer(m, n, s)
    W = testing(m, TINY if n == 13 else LARGE if n < 16 else Q(1, 16), s)
    return [receipt(m, A[:-1], W, n, 1, n == 16), receipt(m, A, W, n, 2, n == 16)]


def select(m, j, p, r, s):
    return RAILS.get((m, j, p, r, s), RAILS[m, j, p, r, 0])


def run():
    from .broken_bounds import verify
    from .broken_return import run as return_test

    galleries = []
    for m in (5, 6):
        for p in (1, 2, 3):
            for s in (0, 1, -1) if m == 6 and p < 3 else (0,):
                _, errors = trace_targets(m, p, s)
                for j in (0, 1):
                    proofs = []
                    for r in (1, 3):
                        params = select(m, j, p, r, s)
                        if s and p == 2:
                            other = select(m, j, p, r, -s)
                            assert (
                                gallery_offer(m, j, p, s, params)[13]
                                == gallery_offer(m, j, p, -s, other)[13]
                            )
                        proofs.append(check_gallery(m, j, p, s, params, r))
                    galleries.append(
                        {
                            "order": m,
                            "start": j,
                            "planes": p,
                            "sign": s,
                            "t": str(amplitudes(m, p, s)),
                            "residual": [pack(z) for z in errors],
                            "proofs": proofs,
                        }
                    )
    fresh = []
    for m in (5, 6):
        controls = conic_control(m)
        for n in (13, 15, 16):
            fresh.append(
                {"order": m, "width": n, "sign": 0, "proofs": check_fresh(m, n, 0)}
            )
        fresh.append(
            {
                "order": m,
                "width": 11,
                "sign": 0,
                "proofs": [controls[0], *twelve(m, 0)],
                "inside_only": controls[1],
                "late": controls[2],
                "out_of_span": controls[3],
            }
        )
    assert twelve_offer(6, 1)[:8] == twelve_offer(6, -1)[:8]
    assert fresh_offer(6, 14, 1)[:12] == fresh_offer(6, 14, -1)[:12]
    for s in (1, -1):
        fresh.append({"order": 6, "width": 12, "sign": s, "proofs": twelve(6, s)})
        fresh.append(
            {"order": 6, "width": 14, "sign": s, "proofs": check_fresh(6, 14, s)}
        )
    return {
        "boundaries": thresholds(),
        "common_prefix": {"fresh_small": 8, "fresh_large": verify()},
        "retained": galleries,
        "fresh": fresh,
        "transfer": return_test(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
