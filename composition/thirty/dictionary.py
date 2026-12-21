"""Early installation, two disclosed classes, two requests after selection."""

from fractions import Fraction as F
from math import gcd, lcm

from .common import earlier, old


def run(times, inputs):
    panel = earlier("paired")
    alphabet = panel["masks"]
    n = len(alphabet)
    N = 1 << n
    classes = {}
    for r in panel["cuts"]:
        d = {}
        for i, (ms, b, ops, ds) in enumerate(r["prices"]):
            if not set(ms) <= set(alphabet):
                continue
            assert len(ds) == 8 and all(gcd(det, 6) == 1 for det in ds)
            assert b == len(ops) + sum(m.bit_count() for j, c, m, s in ops)
            u = sum(1 << alphabet.index(m) for m in set(ms))
            h = u, len(ms)
            d[h] = min(d.get(h, (10**6,)), (b, i))
        classes.setdefault(r["id"][0], []).append(d)
    inf = 10**9

    def solve(ds, x, y, unit):
        dp = {0: (0, ())}
        for d in ds:
            step = {}
            for (u, m), (b, i) in d.items():
                c = b * unit + y * m
                for a, (t, p) in dp.items():
                    h = u | a
                    if h not in step or step[h][0] > c + t:
                        step[h] = (c + t, p + (i,))
            dp = step
        costs = [inf] * N
        origins = [None] * N
        for a, (t, p) in dp.items():
            costs[a], origins[a] = t, a
        for j in range(n):
            bit = 1 << j
            for a in range(N):
                if a & bit and costs[a ^ bit] < costs[a]:
                    costs[a], origins[a] = costs[a ^ bit], origins[a ^ bit]
        installed = list(range(N))
        for a, t in enumerate(costs):
            costs[a] = t + 2 * x * min(n, a.bit_count() + 2)
        for j in range(n):
            bit = 1 << j
            for a in range(N):
                if not a & bit and costs[a | bit] < costs[a]:
                    costs[a], installed[a] = costs[a | bit], installed[a | bit]

        def show(s):
            h = installed[s]
            return [costs[s] - 2 * x * s.bit_count(), h, origins[h], dp[origins[h]][1]]

        return costs, show

    out = []
    for row in old("lifts")["results"][:15]:
        a, b = map(F, [row["x"], row["y"]])
        u = lcm(a.denominator, b.denominator)
        x, y = int(a * u), int(b * u)
        (l, v), (r, w) = [solve(classes[k], x, y, u) for k in ("2", "9")]
        vals = [max(c, d) - x * i.bit_count() for i, (c, d) in enumerate(zip(l, r))]
        t = min(vals)
        i = vals.index(t)
        out.append([str(a), str(b), u, t, vals[0], vals.count(t), i, v(i), w(i)])
    return out
