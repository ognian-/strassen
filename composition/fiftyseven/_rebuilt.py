"""Norms of a one-relation frame without a dense large integer inverse."""

from math import gcd

import gmpy2 as gm
import numpy as np

from ..fiftyfive import _oddminor as om
from ..fiftysix import readback as rb
from ._puncture import scaled


def ratio(a, b):
    v, r = divmod(a, b)
    assert not r
    return v


def bound(R, V):
    # The smallest selected minor can magnify a coordinate above the
    # one-product range. Multiply the rounded inverse in two pieces.
    n = len(R)
    b = np.linalg.inv(R)
    maximum = max(int(abs(R).max()), int(abs(V).max()))
    s = 1 << 27
    while n * maximum * (1 + int(abs(b).max())) * s >= 1 << 61:
        s //= 2
    assert s >= 1 << 12
    q = np.rint(s * b).astype(np.int64)
    assert int(np.max(abs(q))) * maximum * n < 1 << 61
    hi, lo = np.divmod(q, 1 << 18)
    U = om.exact(R, lo) + (om.exact(R, hi) << 18)
    residual = U - s * np.eye(n, dtype=int)
    err = int(abs(residual).sum(axis=0).max())
    assert err < s
    h = 1 + int(abs(q).sum(axis=0).max()) // (s - err)
    return h, (q, s, err)


def screen(R, V, d, z, Z):
    """Certify the least peak prices. Keep every overlapping interval."""
    h, (q, s, err) = bound(R, V)
    hi, lo = np.divmod(q, 1 << 18)
    U = om.exact(V, lo) + (om.exact(V, hi) << 18)
    scale = np.max(abs(U), axis=1).tolist()
    eligible = [j for j, u in enumerate(Z) if gcd(u, d) == 1]
    guard = h * int(abs(V).max())
    D = gm.mpz(d)
    values = scale, guard, s, err
    return h, len(eligible), intervals(D, Z, [z, Z], eligible, values), (q, s), values


def intervals(D, Z, columns, eligible, values):
    scale, guard, s, err = values
    D = gm.mpz(D)
    winners = []
    for coeffs in columns:
        b = [gm.mpz(v) for v in coeffs if v]
        prices = []
        high = None
        for j in sorted(eligible, key=lambda j: scale[j]):
            inv = gm.invert(Z[j], D)
            m = 0
            for v in b:
                u = v * inv % D
                a = min(u, D - u)
                if a > m:
                    m = a
                    low = max(m, (scale[j] * m) // (s + err)) - guard
                    if high is not None and low > high:
                        break
            else:
                cost = max(m, -((-scale[j] * m) // (s - err))) + guard
                high = cost if high is None else min(high, cost)
                prices.append((j, int(low), int(cost)))
        winners.append([v for v in prices if v[1] <= high])
    return winners


class Revised:
    def __init__(self, A, d, w, j, V):
        self.A = A
        self.d = d
        self.V = V
        self.j = j
        self.R = A.copy()
        self.R[j] = w
        self.y = next(scaled(A, w[None, :], d))
        self.a = self.y[j]
        self.D = abs(self.a)
        self.sign = 1 if self.a > 0 else -1
        assert gcd(d, self.D) == 1 and self.D > 1
        self.col = rb.column(A, j, d)
        v = pow(d, -1, self.D)
        self.z = [k * v % self.D for k in self.col]
        self.Z = [k % self.D for k in rb.evaluate(V, self.z)]
        self.h, self.eligible, self.winners, self.rounded, self.values = screen(
            self.R, V, self.D, self.z, self.Z
        )

    def relations(self, addresses):
        for v in scaled(self.A, self.V[addresses], self.d):
            g = [
                ratio(self.a * x - v[self.j] * y, self.d)
                for x, y in zip(v, self.y, strict=True)
            ]
            g[self.j] = v[self.j]
            yield [self.sign * a for a in g]

    def project(self, C):
        """Columns of D R^-1 C^T by lifting only in the odd determinant A."""
        for v, q in zip(C, scaled(self.A.T, C, self.d), strict=True):
            c = self.d * int(v[self.j]) - sum(
                a * int(b) for a, b in zip(self.y, v, strict=True)
            )
            yield [
                self.sign * ratio(self.a * x + c * u, self.d)
                for x, u in zip(q, self.col, strict=True)
            ]


def local_responses(obj, extra, pop, requests):
    """Short residue rows may be integral even before adding the last reading."""
    if not requests:
        return {}
    n = len(obj.A)
    queries = np.zeros((len(requests), n), dtype=np.int64)
    for k, i in enumerate(requests):
        if pop:
            queries[k, i] = 1
        else:
            queries[k] = obj.V[i]
    out = {}
    if all(abs(x) < 1 << 15 for x in requests.values()):
        rhs = (
            queries
            - np.array(list(requests.values()), dtype=np.int64)[:, None] * obj.V[extra]
        )
        q, s = obj.rounded
        exact = np.rint((rhs.astype(float) @ q.astype(float)) / s)
        if abs(exact).max() < 2**40:
            candidates = exact.astype(np.int64)
            if np.array_equal(om.exact(candidates, obj.R), rhs):
                return {
                    i: c.tolist() for i, c in zip(requests, candidates, strict=True)
                }
    # Exact fallback for a poor rounded trial, including a large coefficient.
    for i, words in zip(requests, scaled(obj.A, queries, obj.d), strict=True):
        x = words[obj.j]
        b = [ratio(obj.a * v - x * u, obj.d) for v, u in zip(words, obj.y, strict=True)]
        b[obj.j] = x
        if not out:
            g = next(obj.relations([extra]))
        out[i] = [
            ratio(obj.sign * t - requests[i] * u, obj.D)
            for t, u in zip(b, g, strict=True)
        ]
    return out


def price(D, g, z, T, bounds, known, obj, extra, pop):
    """Price a family with a common adjugate projection at a largest entry."""
    # T consists of the peak column, the signed sum, and individual zero columns.
    order = sorted(range(len(g)), key=lambda i: -abs(g[i]))
    peak = order[0]
    L = sum(map(abs, g))
    unit = max(D, abs(g[peak]))
    next_high = max(D, abs(g[order[1]]))
    gap = unit - next_high
    assert gap > 0 or D >= abs(g[peak])
    totals = 0
    worst = 0
    peak_row = None
    smallest = min(abs(v) for v in g if v)
    margins = []
    direct = {}
    for i, v in enumerate(z):
        x = v if v * 2 <= D else v - D
        if i not in known and (
            abs(x) * smallest <= D * bounds or gap * abs(x) <= 2 * D * bounds
        ):
            direct[i] = x
    local = local_responses(obj, extra, pop, direct)
    for i, zz in enumerate(z):
        if i in known:
            assert zz == known[i]
            totals += 1
            worst = max(worst, 1)
            continue
        x = zz if 2 * zz <= D else zz - D
        gap_letter = abs(x) * smallest - D * bounds
        if i in local:
            v = local[i]
            best = max(abs(x), *map(abs, v))
            total = abs(x) + sum(map(abs, v))
            assert (D - abs(x)) * unit > (best + bounds) * D
            assert (D - abs(x)) * (L + D) > (total + len(g) * bounds) * D
            if best > worst:
                worst = best
                peak_row = i
            totals += total
            continue
        assert gap_letter > 0
        a, b, *zeros = [v[i] for v in T]
        if D >= abs(g[peak]):
            assert (D - abs(g[peak])) * abs(x) > D * bounds
            best = abs(x)
        else:
            assert gap * abs(x) > 2 * D * bounds
            coeff = ratio(a - x * g[peak], D)
            best = abs(coeff)
        all_zero = sum(abs(ratio(v, D)) for v in zeros)
        signed = ratio(L * abs(x) - (b if x > 0 else -b), D)
        total = abs(x) + signed + all_zero
        # Check separation from the other endpoint in both prices.
        assert (D - abs(x)) * unit > (best + bounds) * D
        assert (D - abs(x)) * (L + D) > (total + len(g) * bounds) * D
        margins.append(gap_letter)
        if best > worst:
            worst = best
            peak_row = i
        totals += total
    assert peak_row is not None
    return {
        "cap": worst,
        "minimum_sum": totals,
        "location": peak_row,
        "separated": len(margins),
        "short": len(local),
        "sign_margin": min(margins),
    }


def costs(obj, group, base):
    n = len(obj.A)
    D = obj.D
    result = []
    C = []
    specs = []
    for i, g in zip(group, obj.relations(group), strict=True):
        assert gcd(D, *g) == 1
        idx = max(range(n), key=lambda j: abs(g[j]))
        zero = [j for j, v in enumerate(g) if not v]
        S = np.eye(n, dtype=int)[[idx, *zero]]
        s = np.array([1 if v > 0 else -1 if v < 0 else 0 for v in g], dtype=np.int64)
        a = len(C)
        C.extend([S[0], s, *S[1:]])
        specs.append((i, g, idx, slice(a, len(C))))
    columns = list(obj.project(np.stack(C)))
    values = [rb.evaluate(obj.V, col) for col in columns]
    for i, g, idx, span in specs:
        unit = pow(obj.Z[i], -1, D)
        known = {j: 0 for j in base}
        known[i] = 1
        population = price(
            D, g, [x * unit % D for x in obj.z], columns[span], obj.h, {}, obj, i, True
        )
        catalogue = price(
            D,
            g,
            [x * unit % D for x in obj.Z],
            values[span],
            obj.h * int(abs(obj.V).max()),
            known,
            obj,
            i,
            False,
        )
        entry = {
            "added": i,
            "population": population,
            "catalogue": catalogue,
            "peak": idx,
            "unit_losses": sum(abs(x) == 1 for x in g),
            "blind_losses": g.count(0),
            "largest_minor": max(D, *map(abs, g)),
        }
        result.append((entry, columns[span][0]))
    return result
