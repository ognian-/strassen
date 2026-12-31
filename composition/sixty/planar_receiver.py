"""Signed Catalan readings, primitive relations and candidate decoder bills."""

from functools import cmp_to_key
from math import gcd

import numpy as np
from gmpy2 import gcdext, invert, mpz, sign

from ..fiftyeight.calibrations_joint import past, receiver
from ..fiftyfive import _oddminor as om
from ..fiftynine._binpeak import centered, signed_sum
from ..fiftynine._binprices import Instrument, rounding


def adjugate(A, inv, rows, d, h):
    """Known determinant and a verified inverse bound suffice for a one-sided lift."""
    n = len(A)
    bound = h * int(abs(rows).max()) * d
    q = mpz(1)
    parts = []
    m = 1 << 20
    assert int(abs(A).max()) * n * m < 2**53
    C = A.astype(float)
    V = inv.astype(float)
    r = rows.copy()
    while q <= 2 * bound:
        assert int(abs(r).max()) * n * m < 2**53
        t = (r @ V).astype(np.int64) & (m - 1)
        w = r - (t @ C).astype(np.int64)
        assert not np.any(w & (m - 1))
        r = w >> 20
        parts.append(t)
        q *= m

    def unpack(digits):
        v = mpz()
        for t in reversed(digits):
            v = (v << 20) + t
        z = centered(v * d, q)
        assert abs(z) <= bound
        return z

    return [
        [unpack(row) for row in s.T.tolist()]
        for s in np.array(parts).transpose(1, 0, 2)
    ]


class Board(Instrument):
    """Use one binary inverse for row and column lifts."""

    def __init__(self, p, physical):
        self.p = p
        U, chosen = receiver(p)
        n = self.n = len(chosen)
        meta = past(57, "binthree")[str(p)]["anchors"]
        extras = meta["entrants"]
        self.physical = physical
        assert chosen + extras == physical
        stock = past(60, "horizons")["integral"]["stocks"][p - 6]
        self.add = extras + stock["chosen"][:3]
        assert len(set(chosen + self.add)) == n + 5
        A = self.A = U[chosen]
        self.U = U
        self.d = d = mpz(past(56, "binpairs")[str(p)]["physical"]["determinant"])
        z, drop = meta["drop"]
        assert physical[z] == drop
        self.Q, self.Z, self.h, self.round = rounding(A)
        inv = om.inverse(A)
        Y = adjugate(A, inv, U[self.add], d, self.h)
        self.G = G = [*Y[0], -d, mpz(0)]
        self.H = [*Y[1], mpz(0), -d]
        v = invert(G[z], d)
        self.dual = [G]
        for j, t in enumerate(Y[1:], 1):
            t = t + [mpz(0), -d * (j == 1)]
            a = (v * t[z]) % d
            w = [s - a * g for g, s in zip(G, t, strict=True)]
            assert all(x % d == 0 for x in w)
            self.dual.append([x // d for x in w])
        self.W = self.dual[1]
        self.index = [gcd(g, w) for g, w in zip(G, self.W, strict=True)]
        assert self.index == past(58, "calibrations_joint")[p - 6]["indices"]
        e = np.eye(1, n, z, dtype=np.int64)
        col = adjugate(A.T, inv.T, e, d, self.h)[0]
        self.r = [(v * x) % d for x in col]
        self.D = d * self.Z


def nearest(G, H, d, g, only_units):
    """Find the cheapest denominator shared across a pair of damaged slots."""
    live = [i for i, t in enumerate(g) if t == 1 or not only_units]
    v = len(G) - 1
    assert G[v] == 0 and H[v] == -d and g[v] == 1
    a = [abs(x) for x in G]
    b = [h if u > 0 else -h for u, h in zip(G, H, strict=True)]

    def cross(i, j):
        return a[j] * b[i] - a[i] * b[j]

    active = sorted(live[:-1], key=cmp_to_key(lambda i, j: sign(cross(i, j))))
    best = min((a[i], i, v) for i in active)
    least = best[0]
    assert least > 0
    count = len(active)
    for k, i in enumerate(active):
        for j in active[k + 1 :]:
            c = cross(j, i)
            assert c > 0
            # The slope gap increases from here on. All later j obey
            # a[j] >= least and gcd(g[i], g[j]) <= g[i].
            if c * least > best[0] * d * g[i] * a[j]:
                break
            e, r = divmod(c, d * gcd(g[i], g[j]))
            assert not r
            best = min(best, (e, min(i, j), max(i, j)))
            count += 1
    m, i, j = best
    return {
        "count": len(live),
        "pairs": len(live) * (len(live) - 1) // 2,
        "evaluated": count,
        "min": [i, j, int(m)],
        "bits": m.bit_length(),
    }


def cost(B, i, detail=False):
    """Exact buyout of an index rho, including all population clients."""
    n, G, W = B.n, B.G, B.W
    rho, _u, s = gcdext(G[i], W[i])
    assert rho == B.index[i] and G[i]
    beta = G[i]
    b = abs(beta)
    K = [(beta * w - W[i] * g) // rho for g, w in zip(G, W, strict=True)]
    assert gcd(*K) == 1 and K[i] == 0
    lo = min(abs(k) for k in K if k)
    hi = max(map(abs, K))
    assert K.count(0) == 1
    # beta V = rho G + c K. Center to reduce precomputation width.
    c = centered(s * rho, b)
    V = [(rho * g + c * k) // beta for g, k in zip(G, K, strict=True)]
    assert V[i] == rho and all(
        beta * v == rho * g + c * k for g, k, v in zip(G, K, V, strict=True)
    )
    y = [B.entry(j, i) for j in range(n)]
    R = [centered(-c * a, b) for a in y]
    M = [(r + c * a) // beta for r, a in zip(R, y, strict=True)]
    E0 = rho * max(map(abs, G))
    E = B.h * (b * rho + E0)
    rm = max(map(abs, R))
    margin = (b - 2 * rm) * lo // (2 * E)
    phys = (b - 2 * abs(c)) * lo // (2 * E0)
    assert margin > 1 and phys > 1, (i, int(margin), int(phys))
    t = [int(a == i) * rho - v for a, v in enumerate(V)]

    def value(j, a):
        return rho * B.entry(j, a) - y[j] * V[a] + M[j] * K[a]

    slots = [a for a, k in enumerate(K) if (hi - abs(k)) * rm <= 2 * E]
    clients = [j for j, r in enumerate(R) if (rm - abs(r)) * hi <= 2 * E]
    peak, j0, a0 = max((abs(value(j, a)), -j, -a) for j in clients for a in slots)
    assert abs(b * peak - rm * hi) <= E
    signs = [sign(k) for k in K]
    Q = B.Q @ signs[:n]
    p, v, k = (signed_sum(u, signs) for u in (G, V, K))
    total, support, small = 0, 0, []
    rows = []
    for j in range(n):
        if abs(R[j]) * lo > E:
            # Integral projection Y.sign(K), rounded with a verified row norm.
            dot = ((int(Q[j]) + B.Z // 2) * B.d - B.Z * B.r[j] * p) // B.D
            bill = (rho * dot - y[j] * v + M[j] * k) * sign(beta * R[j])
            assert bill > 0
            weight = n + 1
        else:
            small.append(j)
            word = [abs(value(j, a)) for a in range(n + 2)]
            bill = sum(word)
            weight = n + 2 - word.count(0)
        if detail or j == -j0:
            row = [value(j, a) for a in range(n + 2)]
            assert row[i] == 0 and sum(map(abs, row)) == bill
            assert n + 2 - row.count(0) == weight
            assert max(map(abs, row)) <= peak
            rows.append(row)
        total += bill
        support += weight
    receipt = {
        "slot": i,
        "denominator": int(rho),
        "population": [int(peak), int(total), support],
        "client": [-j0, -a0],
        "physical": [int(max(map(abs, t))), int(sum(map(abs, t))), len(t) - t.count(0)],
        "margin_bits": [margin.bit_length(), phys.bit_length()],
        "exceptions": small,
    }
    # Physical coefficient row and extremal client both return to original data.
    U = B.U[B.physical]
    for coeff, wanted in [
        (t, [rho * x for x in U[i].tolist()]),
        (rows[-j0] if detail else rows[0], [rho * (a == -j0) for a in range(n)]),
    ]:
        answer = [0] * n
        for w, row in zip(coeff, U, strict=True):
            for a in row.nonzero()[0].tolist():
                answer[a] += w * int(row[a])
        assert answer == wanted
    return receipt, rows, K
