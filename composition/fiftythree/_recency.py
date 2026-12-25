"""Independent cache evaluation by global and within-role reuse distances."""

from functools import cache

import numpy as np

from ._frames import FRAMES, MENU, addresses, physical


@cache
def profile(z):
    a = physical(z)
    # Product of rows is not used. Normalize the low nibble by
    # row operations that need no distinguished product witness.
    for j in range(4):
        h = next(i for i in range(j, 4) if a[i] >> j & 1)
        a[j], a[h] = a[h], a[j]
        for i in range(4):
            if i != j and a[i] >> j & 1:
                a[i] ^= a[j]
    return tuple(a)


class Last:
    def __init__(self, n):
        self.x = [0] * (n + 1)
        self.n = 0

    def change(self, t, b):
        self.n += b
        while t < len(self.x):
            self.x[t] += b
            t += t & -t

    def depth(self, t):
        count = 0
        while t:
            count += self.x[t]
            t -= t & -t
        return self.n - count + 1


def distances(lane):
    seq = list(addresses(lane))
    n = len(seq)
    all_keys, low, high = [Last(n) for _ in range(3)]
    p = [0] * n
    h = [False] * n
    a = [n + 1] * n
    b = [n + 1] * n
    last = {}
    for i, (z, variant) in enumerate(seq):
        k = profile(z)
        tag = len(set(MENU[z // (2 * FRAMES)])) == 1
        h[i] = tag
        group = high if tag else low
        t = last.get(k, 0)
        if t:
            assert h[t - 1] == tag
            a[i], b[i] = all_keys.depth(t), group.depth(t)
            assert b[i] <= a[i]
            all_keys.change(t, -1)
            group.change(t, -1)
        all_keys.change(i + 1, 1)
        group.change(i + 1, 1)
        last[k] = i + 1
        p[i] = t
    ok = np.array(p) > np.arange(n) // 4096 * 4096
    return np.array(a), np.array(b), np.array(h), ok


def signed_runs(gaps):
    out = []
    for i, g in enumerate(gaps):
        k = int(g > 0) - int(g < 0)
        if not out or out[-1][2] != k:
            out.append([i, i, k])
        else:
            out[-1][1] = i
    return out


def curve(data, end):
    a, b, hot, _ = data

    def run(x):
        return np.bincount(x, minlength=end + 1)[: end + 1].cumsum()

    entire = run(a)
    normal = run(b[~hot])
    urgent = run(b[hot])
    best = []
    fixed = []
    for c in range(end + 1):
        y = urgent[: c + 1] + normal[c::-1]
        q = c - (3 * c) // 4
        best.append(int(np.max(y) - entire[c]))
        fixed.append(int(y[q] - entire[c]))

    def report(g):
        return {
            "runs": signed_runs(g),
            "best": [max(g), g.index(max(g))],
            "worst": [min(g), g.index(min(g))],
            "positive": sum(t > 0 for t in g),
            "negative": sum(t < 0 for t in g),
            "integral": sum(g),
        }

    def ranges(x):
        result = []
        for i in x:
            if result and result[-1][1] + 1 == i:
                result[-1][1] = int(i)
            else:
                result.append([int(i), int(i)])
        return result

    at = {}
    for limit in (4096, 16384, 32768):
        for size in (32, 5):
            n = (limit - 128) // (size + 9)
            y = urgent[: n + 1] + normal[n::-1]
            at[n] = [
                int(entire[n]),
                fixed[n],
                best[n],
                ranges(np.flatnonzero(y == np.max(y))),
            ]
    return {"variable": report(best), "quarter": report(fixed), "at": at}


def gains(data, n, q):
    a, b, hot, ok = data
    g = a <= n
    r = (b <= np.where(hot, q, n - q)) if q else (a <= n)
    H = []
    for i in range(0, len(a), 4096):
        w = slice(i, i + 4096)
        U = g[w] & ok[w]
        V = r[w] & ok[w]
        H.append(
            list(
                map(
                    int,
                    [
                        len(U),
                        U.sum(),
                        V.sum(),
                        (V & ~U).sum(),
                        (U & ~V).sum(),
                        (U & hot[w]).sum(),
                        (V & hot[w]).sum(),
                    ],
                )
            )
        )
    return int(g.sum()), int(r.sum()), H


def action(H, mode, q):
    active = mode == 6
    hits = hot = moves = balance = arms = 0
    chosen = regrets = won = lost = 0
    checks = []
    for j, (n, u, v, w, l, hu, hv) in enumerate(H):
        assert v - u == w - l
        if mode == 9:
            use = balance >= q
            moves += use != active
            active = use
            balance -= q * active
        arms += active
        hits += v if active else u
        hot += hv if active else (hu if mode == 9 else 0)
        if mode == 9:
            balance += hv if active else hu
        gap = (u - v) if active else (v - u)
        regrets += max(gap, 0)
        chosen += int(gap > 0)
        won += int(active and v > u)
        lost += int(active and v < u)
        checks.append((int(active), gap))
        if (
            mode in (7, 8)
            and j + 1 < len(H)
            and 15 * (gap - q) >= (n if mode == 8 else 0)
        ):
            active = not active
            moves += 1
    return [hits, hot, moves, arms, balance, chosen, regrets, won, lost]
