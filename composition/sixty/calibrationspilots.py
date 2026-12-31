"""Unbounded pilot acquisition at each first strict installation win."""

import argparse
import json
from pathlib import Path

from .calibrationsreset import Price, past


def attempts(x, y, e, N):
    n = x + y
    D = (n * n) << e
    a = [(x * x) << e, (y * y) << e, (2 * x * y) << e]
    b = [x * ((n << e) - y), y * ((n << e) - x), 2 * x * y]
    assert sum(a) == sum(b) == D
    weights = [{(0, 0): (D**N, D**N)}]
    for _ in range(N):
        current = {}
        for (i, j), (u, v) in weights[-1].items():
            for t, k in enumerate(((i + 1, j), (i, j + 1), (i, j))):
                current[k] = (u // D * a[t], v // D * b[t])
        weights.append(current)
    return D, weights


def interval(weights, loss, gain, scale):
    # Unit at (i,j) is scaled by the joint history probability, before 1/2.
    # Both terminals are promised that all future samples are unnecessary.
    low = {}
    high = {}
    for n, W in reversed(list(enumerate(weights))):
        lo, hi = {}, {}
        for (i, j), (u, v) in W.items():
            stop = max(0, v * gain - u * loss)
            if n == len(weights) - 1:
                lo[i, j] = stop
                hi[i, j] = v * gain
            else:
                fee = 2 * scale * (u + v)
                lo[i, j] = max(stop, low[i + 1, j] + low[i, j + 1] + low[i, j] - fee)
                hi[i, j] = max(stop, high[i + 1, j] + high[i, j + 1] + high[i, j] - fee)
        low, high = lo, hi
    bill = 2 * scale * weights[0][0, 0][0]
    return (low[0, 0] - bill) * 10**6 // bill, -((bill - high[0, 0]) * 10**6 // bill)


def run():
    data = []
    for x, y, z, c, _, _, e, T, A in past(60, "calibrationsreset"):
        if A is None:
            continue
        r = Price(x, y, 0)
        N = 32
        _, H = attempts(x, y, e, N)
        fees = []
        for i, S in enumerate(T):
            for m, (kind, tariff, L, blocks, _, k, l, gain, _) in enumerate(S):
                charge = [0, 10, 10 * blocks][m % 3]
                loss = (
                    (r.cost(L, (k, l), i, kind, 0) + (c - z + charge) * r.D)
                    * 10**6
                    // r.D
                )
                assert (
                    r.cost(L, (k, l), i, kind, 1) + (c - z + charge) * r.D
                ) * 10**6 // r.D == loss
                # One DP suffices. Rounding both prices in the buyer's favour
                # adds at most one microbit to the value of any fixed policy.
                low, high = interval(H, loss, gain + 1, 10**6)
                fees.append([i, kind, tariff, gain, loss, low - 1, high])
        extra = []
        if x == 279496:
            p = Price(x, y, e)
            for i, entry in ((1, 8), (0, 5)):
                kind, _, start, _, _, k, l, _, _ = T[i][entry]
                for L in range(start, start + 50):
                    g, w = divmod(x + y, 2 * L - 1 if i else L)
                    blocks = g * (2 if i else 1) + int(w > 0) + int(i and w > L)
                    allowance = z - c - 10 * blocks

                    def price(
                        B, up, L=L, k=k, l=l, i=i, kind=kind, allowance=allowance
                    ):
                        return (
                            (B.cost(L, (k, l), i, kind, up) - allowance * B.D) * 10**6
                        ) // B.D

                    loss = price(r, 0)
                    gain = -price(p, 1)
                    assert price(r, 1) == loss and price(p, 0) == -gain
                    low, high = interval(H, loss, gain, 10**6)
                    extra.append([kind, L, blocks, gain - 1, low - 1, high])
                    if low > 1:
                        break
                    assert high < 0
                else:
                    raise ValueError("No stopping boundary")
        data.append([x, N, fees, extra])
    return data


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
