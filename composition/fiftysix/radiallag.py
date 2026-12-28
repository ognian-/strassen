"""A finite menu of primitive radial slopes paired with exact dyadic contacts."""

import json
from functools import cache
from itertools import combinations
from math import gcd
from time import perf_counter

import numpy as np
from sympy import ZZ, Matrix
from sympy.matrices.normalforms import smith_normal_decomp

from ..fiftyfive._ulamsites import rings
from ..lvi_pilot.circles import ANNULI, B, D, enclose, polynomial
from ._oriented import board, hnf, record, rotate, shortcut
from .lagjoint import descend, pair, readings

REQUIRES = ("physicalodd",)
Q = 3**12


def bounds(j):
    a = (j * Q - 1) // 60
    b = j * Q // 60 + 1
    if not a % 3:
        a -= 1
    if not b % 3:
        b += 1
    assert a * 60 < j * Q < b * 60 and gcd(a * b, Q) == 1
    return a, b


def counts(P, a, b, q):
    out = []
    for i, brackets in enumerate(P):
        for x, y in brackets:
            if not (y * q < a * D or x * q > b * D):
                return None, [i, x, y]
        out.append(sum(y * q < a * D for x, y in brackets))
    return np.array(out), None


def radial(m, masks, A):
    s = cache(enclose)
    P = [s(polynomial(t)) for t in combinations(range(2 * m), m)]
    rejected = {}
    good = {}
    for key, a, b, q in [
        *((f"old{i}", a, b, B) for i, (a, b) in enumerate(ANNULI)),
        *((str(j), *bounds(j), Q) for j in range(33, 151)),
    ]:
        Z, loss = counts(P, a, b, q)
        if Z is None:
            i, x, y = loss
            rejected[key] = [int(masks[i]), x, y, bool(x * q > a * D and y * q < b * D)]
        else:
            good[int(key)] = Z
    J = list(good)
    V = np.stack(list(good.values()))
    R = V @ A
    assert record(R) == [A.shape[1], []]
    idx, trace, I = descend(R)
    gidx = idx.copy()
    if I is None:
        H = hnf(R[idx])
        for i in range(len(J)):
            t = hnf(np.vstack([np.asarray(H, dtype=np.int64), R[i]]))
            if t != H:
                gidx.append(i)
                H = t
            if H == Matrix.eye(A.shape[1]):
                break
        assert H == Matrix.eye(A.shape[1])
    used = gidx.copy()
    if I is None:
        used.extend([i for i in range(len(J)) if i not in gidx and any(R[i])][:18])
        E = Matrix(R[used])
        _, X = (8192 * E).row_join(Matrix.eye(E.rows)).lll_transform()
        U = X * E
        nz = [i for i in range(U.rows) if any(U[i, :])]
        Y = U[nz, :].inv() * X[nz, :]
        assert Y * E == Matrix.eye(E.cols) and all(t.is_Integer for t in Y)
        I = [[int(z) for z in row] for row in Y.tolist()]
    return (
        {
            "inverse_list": [J[i] for i in used],
            "polynomials": s.cache_info().currsize,
            "excluded": rejected,
            "rows": [[j, *bounds(j), r.tolist()] for j, r in zip(J, R, strict=True)],
            "unit_list": [J[i] for i in gidx],
            "determinants": trace,
            "inverse": I,
        },
        J,
        V,
        R,
    )


def augment(A, L, H, initial, n, J, R):
    """Where the quotient is cyclic, a single bin can generate it."""
    S, P, Qm = smith_normal_decomp(H, domain=ZZ)
    d = A.shape[1]
    assert P * H * Qm == S and all(abs(S[j, j]) == 1 for j in range(d - 1))
    v = np.array(Qm[:, d - 1], dtype=object).ravel()
    q = int(abs(S[-1, -1])) if H.rows == d else 0
    assert q != 1
    if q:
        v = (v + q // 2) % q - q // 2
    v = v.astype(np.int64)
    best = []
    for cap in range(4, n + 1):
        for s, t in combinations(range(1, min(cap - 3, L.shape[1] + 1)), 2):
            bins, Y = pair(A, L, s, t, cap)
            extra = (int(s not in initial) + int(t not in initial)) * cap
            for b, y in zip(bins, Y, strict=True):
                if gcd(int(y @ v), q) == 1:
                    best.append((extra, cap, s, t, *b))
    radial = [j for j, y in zip(J, R, strict=True) if gcd(int(y @ v), q) == 1]
    if best:
        extra, cap, s, t, p, r = min(best)
        bins, Y = pair(A, L, s, t, cap)
        y = Y[bins.index([p, r])]
        assert record(np.vstack([np.asarray(H, dtype=np.int64), y])) == [d, []]
    if radial:
        assert record(
            np.vstack([np.asarray(H, dtype=np.int64), R[J.index(radial[0])]])
        ) == [d, []]
    return {
        "index": q,
        "witness": v.tolist(),
        "single_slopes": radial,
        "new_bits_and_bin": min(best, default=None),
        "new_lag_and_bin": min((b for b in best if b[0]), default=None),
        "bin_count": len(best),
    }


def verify(m, raw, masks, A, Z):
    """Reassemble both banks from the physical IDs, then apply the probes."""
    _, store, _, reps, _ = board(m)
    result = []
    d = A.shape[1]
    for a, row in raw["bands"].items():
        for key, pool in row["labels"].items():
            if len(row["table"][key]["attained"]) != d:
                continue
            bank = dict(pool)
            W = np.zeros_like(A)
            k = np.zeros(1 << (2 * m), dtype=int)
            k[masks] = np.arange(len(masks))
            for x in reps:
                for i, (_, _, v) in enumerate(bank.get(x, [])):
                    use = np.sign(store[x]) * (abs(store[x]) > i)
                    for t in range(2 * m):
                        W[k[rotate(v, 2 * m, t)]] += use
            assert np.array_equal(W, A)
            rev = [int(f"{x:0{2 * m}b}"[::-1], 2) for x in masks]
            assert np.array_equal(Z @ W[k[rev]], -Z @ A)
            result.append(f"{a}/{key}")
    return result


def residue21(A, L, r, vector):
    _, Y = pair(A, L, 2, 8, 15)
    keys, Z = pair(A, L, 1, 2, 11)
    u = (5 * np.array(vector) + 10) % 21 - 10
    replacement = int(Z[keys.index([4, 10])] @ u)
    assert not np.any((Y @ u) % 21) and gcd(int(r @ u), 21) == gcd(replacement, 21) == 1
    _, C, orbit, reps, _ = board(7)
    need = abs(C @ u)
    side = int(need[reps].sum() // 2)
    checks = {}
    bank = {}
    for a in (4096, 5120):
        for c in (1, 2):
            for s in (7, 8):
                cnt = np.zeros(len(C), dtype=np.int64)
                for radius, h in rings(a, a + 255, 7):
                    y = np.arange(8 * radius) + (2 * radius - 1) ** 2 + c
                    for _ in range((h & -h).bit_length() - 1 + s):
                        y = shortcut(y)
                    W = (1 << np.arange(14)) @ (y.reshape(14, h) & 1)
                    O = orbit[W]
                    np.add.at(cnt, O, 1)
                    if (a, c, s) == (4096, 1, 8):
                        for i in np.flatnonzero(need[O]):
                            x = int(O[i])
                            b = bank.setdefault(x, [])
                            if len(b) < need[x]:
                                b.append([radius, int(i + 1), int(W[i])])
                checks[f"{a}/{c}/{s}"] = int((cnt[reps] - need[reps]).min())
    assert all(len(bank.get(x, [])) == need[x] for x in reps)
    return {
        "u": u.tolist(),
        "spare": checks,
        "radial": int(r @ u),
        "lag": replacement,
        "side": side,
        "labels": sorted(bank.items()),
    }


def panel(m, raw):
    masks, A, L = readings(m)
    out, J, V, R = radial(m, masks, A)
    out["complete_physical"] = verify(m, raw, masks, A, V)
    results = {}
    if m == 6:
        r = R[J.index(108)]
        assert list(r) == [-3, -5]
        for s, t, p, q in ((1, 3, 6, 9), (2, 4, 8, 10)):
            bins, Y = pair(A, L, s, t, 11)
            y = Y[bins.index([p, q])]
            results[f"{s}/{t}"] = [p, q, y.tolist(), record(np.stack([r, y]))]
        results["reverse"] = augment(A, L, hnf(np.array([r, [1, 0]])), (1, 3), 11, J, R)
    else:
        for s, t, n in [(1, 5, 14), (2, 8, 15)]:
            _, Y = pair(A, L, s, t, n)
            results[f"{s}/{t}"] = augment(A, L, hnf(Y), (s, t), n, J, R)
        out["mod21"] = residue21(A, L, R[J.index(35)], results["2/8"]["witness"])
    out["mixed"] = results
    return out


def run(times, inputs):
    result = {}
    old = json.loads((inputs / "physicalodd.json").read_text())
    for m in (6, 7):
        stamp = perf_counter()
        result[2 * m] = panel(m, old[str(2 * m)])
        times[str(2 * m)] = perf_counter() - stamp
    return result
