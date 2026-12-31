"""Partially carried Rice packets, a stopping rule, script tariffs and paid pilots."""

import argparse
import json
from functools import cache
from pathlib import Path

from ..fiftyeight.calibrations_stream import SCALE as S
from ..fiftyeight.calibrations_stream import series
from ..fortyseven.common import past


def updiv(a, b, up):
    return (a + up * (b - 1)) // b


class Price:
    def __init__(self, u, v, e):
        self.x = (u, v)
        self.n = u + v
        self.w = self.n.bit_length()
        self.c = u * v
        self.T = self.n << e
        self.D = S * self.T * self.n
        self.sum = cache(
            lambda x, k, j, up: series(self.T - (self.n - x), self.T, k, j, up)
        )

    def rates(self, x, k):
        y, z = (self.sum(x, k, 1, t)[0] for t in (0, 1))
        assert z < S
        r = (k + 1) * S + y * S // (S - y)
        # For a lower intercept keep only the fixed-token surplus. Extending
        # the negative quotient correction is safe since omitted multiples
        # satisfy i*d >= L. Extending the positive surplus need not be.
        add = max(
            0,
            (x * self.T - self.c) * (k + 1) * S
            - 1
            - (self.c << k) * z * S * S // (S - z) ** 2,
        )
        return self.c * r, add

    def leg(self, L, x, k, up):
        d = 1 << k
        j, r = divmod(L - 1, d)
        s, t = self.sum(x, k, j, up)
        M = x * self.T
        return (
            S * (k + 1) * (M + (L - 1) * self.c) + (M + r * self.c) * s + self.c * d * t
        )

    def extra(self, L, x, k, up):
        # s times q, plus the endpoint if L is a multiple of the modulus.
        j = (L - 1) >> k
        s = self.sum(x, k, j, up)[0]
        if L % (1 << k):
            return 0, s
        last = self.sum(x, k, j + 1, up)[0] - self.sum(x, k, j, 1 - up)[0]
        return last, s

    def carry(self, L, x, k, up):
        last, s = self.extra(L, x, k, up)
        return self.c * ((k + 1) * S + s) + x * self.T * last

    def gain(self, L, x, k, up):
        last, s = self.extra(L, x, k, 1 - up)
        return self.c * updiv(
            (self.T - self.n + x) * (k + 1) * S - (self.n - x) * s - self.T * last,
            self.T,
            up,
        )

    def cost(self, D, K, split, kind, up):
        n = self.n
        q, r = divmod(n, D)
        fees = (self.w + 3 + K[0] + 1 + split * (K[1] + 1)) * self.D

        def packet(L):
            return fees + sum(
                self.leg(L, x, k, up) for x, k in zip(self.x, K, strict=True)
            )

        if kind == "observe":
            pairs, rem = divmod(n, 2 * D - 1)
            assert D >= 2

            def price(L):
                return packet(L) - sum(
                    self.gain(L, x, k, 1 - up) for x, k in zip(self.x, K, strict=True)
                )

            z = pairs * (packet(D) + price(D - 1))
            if rem <= D:
                return z + (packet(rem) if rem else 0)
            return z + packet(D) + price(rem - D)
        v = q * packet(D) + (packet(r) if r else 0)
        if kind == "carry":

            def adjust(L):
                return (
                    sum(self.carry(L, x, k, up) for x, k in zip(self.x, K, strict=True))
                    - self.D
                )

            v += (q - 1) * adjust(D) + (adjust(r) if r else 0)
        return v

    def trial(self, delta, split):
        budget = delta * self.D
        m = range(self.w + 1)
        options = []
        low = budget
        for k in m:
            for l in m if split else (k,):
                x, a = self.rates(self.x[0], k)
                y, b = self.rates(self.x[1], l)
                low = min(low, (x + y) * self.n)
                if (x + y) * self.n >= budget:
                    continue
                recurring = (self.w + 2 + k + 1 + split * (l + 1)) * self.D + a + b
                cap = (budget - (x + y) * self.n - 1) // recurring
                if cap:
                    options.append(((self.n + cap - 1) // cap, (k, l)))
        if not options:
            return []
        # The observed shift saves at most one per pair at these prices, and a
        # retained flag is worth at most one per packet.
        assert 2 * self.c * (self.w + 1) * S <= self.D
        rows = []
        for kind in ("plain", "carry", "observe"):
            remaining = {"none": 0, "once": 1, "always": 2}
            for D in range(min(t for t, K in options), min(self.n, 60000) + 1):
                K0 = [K for t, K in options if t <= D]
                lo = min(self.cost(D, K, split, kind, 0) for K in K0)
                if lo >= budget:
                    continue
                q, r = divmod(self.n, D if kind != "observe" else 2 * D - 1)
                blocks = (
                    q + int(r > 0)
                    if kind != "observe"
                    else 2 * q + int(r > 0) + int(r > D)
                )
                for name, t in list(remaining.items()):
                    fee = (0, 10, 10 * blocks)[t] * self.D
                    if lo + fee >= budget:
                        continue
                    hi, K = min((self.cost(D, K, split, kind, 1), K) for K in K0)
                    assert hi + fee < budget
                    row = [
                        kind,
                        name,
                        D,
                        blocks,
                        r,
                        *K,
                        (budget - fee - hi) * 10**6 // self.D,
                    ]
                    assert row[-1] == (budget - fee - lo) * 10**6 // self.D
                    q2, r2 = divmod(self.n, 2 * D if kind != "observe" else 4 * D - 1)
                    b2 = (
                        q2 + int(r2 > 0)
                        if kind != "observe"
                        else 2 * q2 + int(r2 > 0) + int(r2 > 2 * D)
                    )
                    floor = (
                        (budget - self.cost(2 * D, K, split, kind, 1)) * 10**6 // self.D
                    )
                    assert (
                        floor
                        == (budget - self.cost(2 * D, K, split, kind, 0))
                        * 10**6
                        // self.D
                    )
                    row.append([b2, r2, floor, floor - 10**7, floor - b2 * 10**7])
                    rows.append(row)
                    del remaining[name]
                if not remaining:
                    break
            assert not remaining
        return rows

    def training(self, D, k, delta):
        zero = Price(*self.x, 0)

        def fee(m, up):
            s = (2 * m + 1) * S
            for P in (self, zero):
                d = P.cost(D, (k, k), False, "plain", up) - delta * P.D
                s += updiv(d * S * (P.D - 2 * P.c * S) ** m, 2 * P.D ** (m + 1), up)
            return s

        assert zero.cost(D, (k, k), False, "plain", 0) > delta * zero.D
        upper = (
            (delta * self.D - self.cost(D, (k, k), False, "plain", 0))
            * S
            // (2 * self.D)
        )
        candidates = []
        for m in range(129):
            a, b = fee(m, 0), fee(m, 1)
            assert a * 10**6 // S == b * 10**6 // S
            candidates.append((a * 10**6 // S, m))
            if (2 * m + 1) * S - upper > (
                min(candidates)[0] + 1
            ) * S // 10**6 and m >= 8:
                break
        assert (2 * m + 1) * S - upper > (min(candidates)[0] + 1) * S // 10**6
        return [min(candidates), candidates]


def run():
    out = []
    for base, e, plans in past(59, "renewals")["packing"]:
        for u, v, a, geometry, row, hist in plans:
            X = Price(u, v, e)
            z = Price(u, v, 0)
            assert not z.trial(base - a, True)
            data = []
            for split in (False, True):
                T = X.trial(base - a, split)
                assert (T[0][2] if T else None) == (hist[2 + split][2] or [None])[0]
                data.append(T)
            pilots = (
                X.training(data[0][0][2], data[0][0][5], base - a) if data[0] else None
            )
            print(u, v, str(data), pilots[0] if pilots else None, flush=True)
            out.append([u, v, base, a, geometry, row, e, data, pilots])
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
