"""Pending edits on uninterrupted bodies and at unpadded public pair checkpoints."""

from collections import deque
from functools import cache
from itertools import product
from os.path import commonprefix

from ..fiftyfour import _lagproof as liv
from ..liv_pilot.frames import VALUES, G, L, record
from ._runio import grammar, price

# Predicted run, fork byte, branches, fixed tail, provisional action, gap, optimum.
CASES = {
    (L, False): ([3, 5, 7], 17, [10, 18], [13, 2], 7, 3, 32),
    (G, False): ([3, 2, 13, 2] * 2, 6, [0, 9], [11, 2], 2, 2, 48),
    (L, True): (
        [3, 5, 7, 11, 13, 17, 19, 23, 19, 17, 13, 11],
        3,
        [1, 6],
        [3, 2],
        2,
        3,
        72,
    ),
    (G, True): ([3, 2, 13, 2], 5, [2, 6], [11, 2], 3, 2, 40),
}
ACTIONS = range(10)
INF = 10**8


def code(q, x, j, mixed):
    return "0" * int(mixed) + record(q, x, j)


def locked(w, r=0):
    return w[: max(0, len(w) - (len(w) + r) % 8)]


class Chart:
    def __init__(self, mode, mixed):
        self.m, self.mixed = mode, mixed
        self.S, self.A = grammar(mode)
        self.n = len(self.S)
        self.widths = (1, 2, 4) if mixed else (1,)

        self.costs = cache(self._costs)

    def _costs(self, x, w):
        return [
            [price(q, x, w, j) - (not self.mixed) for j in ACTIONS] for _, q in self.S
        ]

    def word(self, a, x, j):
        r = code(self.S[a][1], x, j, self.mixed)
        assert len(r) == self.costs(x, 1)[a][j]
        return r

    def floor(self, data, i0, fixed=-1, enter=0, start=None):
        # data includes three bytes of the next word. Pay each record where it starts.
        n = len(data) - 3
        v = [[INF] * self.n for _ in range(n + 4)]
        if start is None:
            v[enter] = [0] * self.n
        else:
            v[enter][start] = 0
        for i in range(enter, n):
            for w in self.widths:
                if i <= i0 < i + w and fixed != -1 and w > 1:
                    continue
                C = self.costs(int.from_bytes(bytes(data[i : i + w]), "big"), w)
                new = v[i + w]
                actions = (fixed,) if i == i0 and fixed != -1 else ACTIONS
                for a, b in enumerate(v[i]):
                    if b == INF:
                        continue
                    for j in actions:
                        f = self.A[a][j]
                        s = b + C[a][j]
                        new[f] = min(new[f], s)
        return [min(d) for d in v[n : n + max(self.widths)]]

    def best(self, a, data):
        # Return to START by singletons. The entire suffix is now public.
        v = {a: (0, [])}
        for x in data:
            u = {}
            C = self.costs(x, 1)
            for s, (b, seq) in v.items():
                for j, t in enumerate(self.A[s]):
                    z = b + C[s][j], seq + [j]
                    if t not in u or u[t] > z:
                        u[t] = z
            v = u
        return v[0]

    def blocks(self):
        u, x, choices, tail, j, gap, opt = CASES[self.m, self.mixed]
        a = 0
        pre = ""
        for z in u:
            k = self.S[a][1]
            assert VALUES[k - 1] == z
            pre += self.word(a, z, k)
            a = self.A[a][k]
        old = pre + self.word(a, x, j)
        assert locked(old) == locked(pre) and opt % 8 == 0
        samples = []
        D = range(max(self.widths))
        floors = [[INF] * len(D) for _ in D]
        for y in choices:
            source = u + [x, y] + tail + u[:3]
            rows = []
            for mark in [-1, *ACTIONS]:
                rows.append([self.floor(source, len(u), mark, r) for r in D])
            for r, d in product(D, repeat=2):
                floors[r][d] = min(floors[r][d], rows[0][r][d] - opt)
            bill, labels = self.best(a, [x, y, *tail])
            keep, others = self.best(self.A[a][j], [y, *tail])
            assert len(pre) + bill == opt
            assert len(old) + keep <= opt + gap
            assert (pre + self.word(a, x, labels[0])).startswith(locked(old))
            samples.append(
                {
                    "y": y,
                    "rows": rows,
                    "optimal": labels,
                    "retain": [j, *others],
                    "excess": len(old) + keep - opt,
                }
            )
        force = []
        for k in ACTIONS:
            # One disclosed y for this j must work against ALL parses and phases.
            M = [s["rows"][k + 1] for s in samples]
            b = max(
                range(2),
                key=lambda h: min(
                    M[h][r][d] + 6 * (r - d) for r, d in product(D, repeat=2)
                ),
            )
            force.append(choices[b])
            for r, d in product(D, repeat=2):
                floors[r][d] = min(floors[r][d], M[b][r][d] - opt - gap)
        assert all(floors[r][d] >= 6 * (d - r) for r, d in product(D, repeat=2))
        return {
            "predicted": u,
            "fork": x,
            "tail": tail,
            "bill": opt,
            "provisional": j,
            "gain": gap,
            "prior": pre,
            "old": old,
            "reply": force,
            "floors": floors,
            "samples": samples,
        }

    def sharp(self):
        # Produce a real byte-aligned approach to the selected state and phase.
        s = self.S.index((2 if self.m == L else 4, 1))
        goal = s, 7 - int(self.mixed)
        Q = deque([((0, 0), [], "")])
        seen = set()
        while Q:
            key, path, bits = Q.popleft()
            if key == goal:
                break
            if key in seen:
                continue
            seen.add(key)
            a, r = key
            for j in ACTIONS:
                x = VALUES[j - 1] if j else 0
                w = self.word(a, x, j)
                Q.append(((self.A[a][j], (r + len(w)) % 8), path + [[x, j]], bits + w))
        else:
            raise AssertionError("unreachable phase")
        old, new = (bits + self.word(s, 2, j) for j in (2, 1))
        assert new.startswith(locked(old)) and len(old) - len(new) == 5
        tail = [3, 5] if self.m == L else [19, 2]
        prices = [self.floor(tail + [0] * 3, 0, start=self.A[s][j])[0] for j in (2, 1)]
        assert prices[0] - prices[1] == (5 if self.m == L else 6)
        return {
            "prefix": path,
            "before": old,
            "after": new,
            "state": self.S[s],
            "phase": goal[1],
            "tail": tail,
            "prices": prices,
        }

    def checkpoints(self):
        # Affine induction with two possible price intervals, [0,2] and [2,3].
        # Give an unlimited budget for the lower bound. Keep ALL last actions.
        square = self.m == G and not self.mixed
        b = 9 if self.mixed else 3
        out = []
        for r in range(8):
            for p0, p1 in [(0, 2), (2, 3)]:
                x = (
                    0
                    if self.mixed
                    else 9
                    if self.m == L
                    else (5 + 4 * (r - 6) if r >= 6 and p0 == 0 else 12)
                )
                words = [self.word(0, x, j) for j in ACTIONS]
                ys = []
                for j in ACTIONS:
                    allowed = [
                        i for i in ACTIONS if words[i].startswith(locked(words[j], r))
                    ]
                    for y in range(256):
                        C = self.costs(y, 1)
                        B = [
                            [len(words[k]) + t for t in C[self.A[0][k]]]
                            for k in ACTIONS
                        ]
                        low = min(map(min, B))
                        if self.mixed:
                            low = min(low, min(self.costs(256 * x + y, 2)[0]))
                        if all(
                            z
                            - low
                            + p * (j != k)
                            - square
                            * min(1, 3 - p)
                            * (((r + z) % 8 >= 6) - int(r >= 6))
                            >= b
                            for k in allowed
                            for z in B[k]
                            for p in (p0, p1)
                        ):
                            ys.append(y)
                            break
                    else:
                        raise AssertionError((self.m, self.mixed, r, p0, x, j))
                out.append([r, p0, x, ys])
        return out


def extension(chart, pilot=False):
    """The actual two pairs in LIV, with a continuous incoming bit phase."""
    m = chart.m
    if pilot:
        assert m == G and not chart.mixed
        head, pad = (2,), 23
        choices = ((2, 7, 7), (17, 2, 7))
        labels, triggers = (), (2, 1)
        check, jump = 3, 6
    else:
        head, pad, choices = liv.head(m), 255, liv.ENDS[m]
        labels, triggers = liv.HEAD_LABELS[m], (1, 2)
        check, jump = 4, (35 if chart.mixed else 9)
    W = max(chart.widths)

    def back(data):
        # z[j] is the vector of all prices on the last j bytes.
        z = [[0] * chart.n]
        for j in range(1, len(data) + 1):
            opts = [
                (w, chart.costs(int.from_bytes(bytes(data[-j:][:w]), "big"), w))
                for w in chart.widths
                if w <= j
            ]
            z.append(
                [
                    min(
                        C[a][k] + z[j - w][chart.A[a][k]]
                        for w, C in opts
                        for k in ACTIONS
                    )
                    for a in range(chart.n)
                ]
            )
        return z

    def prefix(path):
        a, bits = 0, ""
        for x, j in zip(head, path, strict=True):
            bits += chart.word(a, x, j)
            a = chart.A[a][j]
        return a, bits

    def winners(data, z, i, a):
        if i >= len(head):
            return {()}
        out = set()
        for w in chart.widths:
            C = chart.costs(int.from_bytes(bytes(data[i : i + w]), "big"), w)
            for k, b in enumerate(chart.A[a]):
                l = len(data) - i
                if C[a][k] + z[l - w][b] == z[l][a]:
                    out.update(((w, k),) + s for s in winners(data, z, i + w, b))
        return out

    prices = []
    actual = []
    for end, trigger in zip(choices, triggers, strict=True):
        data = head + (pad,) * check + end
        z = back(data)
        # Compare enough consecutive vectors for induction through width W.
        seed = back((pad,) * (check + W - 1) + end)
        for t in range(check, check + W):
            j = len(end) + t
            assert seed[j] == [v + jump for v in seed[j - W]]
        assert winners(data, z, 0, 0) == {tuple((1, j) for j in (*labels, trigger))}
        s, bits = prefix((*labels, trigger))
        assert z[-1][0] == len(bits) + z[len(data) - len(head)][s]
        prices.append(z[-1][0])
        actual.append(bits)
    small = min(range(2), key=lambda k: len(actual[k]))
    x0 = actual[small]
    early = [chart.floor(head + (pad,) * (3 + i), -1, start=0) for i in [0, 1]]
    assert min(early[0]) == len(x0)
    common = len(commonprefix(actual))
    good = [r for r in range(8) if len(locked(x0, r)) <= common]
    assert all(min(early[1]) - (min(early[1]) + r) % 8 > common for r in range(8))

    # A true provisional path with cost no more than one over either optimum.
    s, _ = prefix((*labels, triggers[small]))
    raw = 0
    if pilot:
        q = chart.A[s][9]
        assert s != q == chart.A[q][9]
        assert chart.costs(23, 1)[q][9] == chart.costs(23, 1)[s][9] == 6
        s, raw = q, 6 * check
    else:
        assert chart.A[s][0] == s
        raw = jump * (check // W)
    excess = [
        len(x0) + raw + back(end)[-1][s] - b
        for end, b in zip(choices, prices, strict=True)
    ]
    assert sorted(excess) == [0, 1]
    return {
        "unknown": check,
        "heads": actual,
        "common": common,
        "costs": prices,
        "early": early,
        "gain_phases": good,
        "keep": small,
        "excess": excess,
    }


def reset(chart):
    """Recheck the physical two-piece tariff before a reset is charged."""
    left, right = ((11, 23), (3, 2)) if chart.m == G else ((3, 7), (4, 5))
    controls = [left]
    if chart.m == G and chart.mixed:
        controls.append((2, 2, 5))
    rows = []
    for u in controls:
        d = [chart.floor(x + (0,) * 3, -1, start=0)[0] for x in [u + right, u, right]]
        rows.append([u, right, d, d[0] - sum(d[1:])])
    assert [row[-1] for row in rows] == ([5, 6] if len(rows) > 1 else [6])
    return rows


def pair_value(n, q, fee, good, *, continuous=False, mixed=False):
    """Excess in public pairs. 'good' is their supplied count or the one initial flag."""
    if min(n, q, fee, good) < 0 or good > n or (continuous and good > 1):
        raise ValueError("invalid pair tariff")
    if mixed:
        return 9 * n
    benefit = max(0, 3 - fee)
    saving = min(good, benefit if continuous and q else q * benefit)
    return 3 * n - saving


def block_value(n, q, fee, mode):
    if min(n, q, fee) < 0 or mode not in (G, L):
        raise ValueError("invalid block tariff")
    g = 2 if mode == G else 3
    return n * g - min(n, q) * max(0, g - fee)


def run(times, inputs):
    results = {}
    for mode, name in [(L, "line"), (G, "square")]:
        for w in (False, True):
            chart = Chart(mode, w)
            results[name + ("_mixed" if w else "")] = {
                "delayed": extension(chart),
                "reset": reset(chart),
                "approach": chart.sharp(),
                "continuous": chart.checkpoints(),
                "blocks": chart.blocks(),
            }
    results["pilot"] = extension(Chart(G, False), pilot=True)
    return results
