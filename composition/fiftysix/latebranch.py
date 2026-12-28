"""One common live prefix before selecting a chronological recomputation."""

from collections import defaultdict
from functools import cache
from itertools import pairwise

import numpy as np

from ..fiftyfive.orderbank import (
    LIFTS,
    boundaries,
    build,
    literal,
    program,
    scenarios,
)
from ..fiftyfour.common import past


def bitset(v):
    return sum(1 << int(i) for i in v)


def letters(mask):
    while mask:
        yield (mask & -mask).bit_length() - 1
        mask &= mask - 1


def variants(pre, end, order, W):
    """Same LV repeated instruction menu using one prefix maximum per use gap."""
    n = len(order)
    base = np.array([W[list(q)].sum(axis=0) for q in boundaries(pre, end, order)])
    prefix = np.maximum.accumulate(base, axis=0)
    suffix = np.maximum.accumulate(base[::-1], axis=0)[::-1]
    endcost = W[list(end)].sum(axis=0)
    zero = np.zeros_like(endcost)
    yield -1, 0, prefix[-1]
    position = {g: i for i, g in enumerate(order)}
    uses = [[] for _ in pre]
    for i, g in enumerate(order):
        for x in pre[g]:
            uses[x].append(i)
    for x in end:
        uses[x].append(n)
    for g, dates in enumerate(uses):
        if not pre[g] or len(dates) < 2:
            continue
        required = sorted((uses[x][-1], x) for x in pre[g])
        assert all(i >= position[g] for i, x in required)
        with_operands = base.copy()
        for last_use, x in required:
            with_operands[last_use + 1 :] += W[x]
        early = np.maximum.accumulate(with_operands, axis=0)
        for first, last in pairwise(dates):
            paid = zero
            previous = early[first]
            tick = 0
            for j in range(first + 1, last + 1):
                while tick < len(required) and required[tick][0] < j:
                    paid = paid + W[required[tick][1]]
                    tick += 1
                insertion = (base[j] - W[order[j]] if j < n else endcost) + paid
                rest = suffix[j] if j < n else zero
                yield g, j, np.maximum(previous, np.maximum(insertion, rest))
                if j < last:
                    previous = np.maximum(previous, base[j] - W[g] + paid)


class Bank:
    def __init__(self, pre, end, W, orders, split):
        self.pre = [bitset(q) for q in pre]
        self.end = bitset(end)
        self.n = len(pre)
        self.split = split
        self.W = W
        self.orders = orders
        self.prefix = [
            [tuple(order[:t]) for t in range(self.n + 1)] for order in orders
        ]
        self.live = []
        self.made = []
        self.data = []
        for i, row in enumerate(orders):
            front = bitset(end)
            seen = (1 << self.n) - 1
            L = [0] * self.n + [front]
            M = [0] * self.n + [seen]
            users = [[self.n] if g in end else [] for g in range(self.n)]
            for j in reversed(range(self.n)):
                h = row[j]
                front = (front & ~(1 << h)) | self.pre[h]
                seen &= ~(1 << h)
                L[j] = front
                M[j] = seen
                for b in pre[h]:
                    users[b].append(j)
            assert not front
            self.live.append(L)
            self.made.append(M)
            for g, j, val in variants(pre, end, row, W):
                first = (
                    max((q for q in users[g] if q < j), default=-1) if g >= 0 else -1
                )
                self.data.append(((i, g, j, first), val))
        self.profiles = np.stack([x[1] for x in self.data])

    def head(self, p, plan):
        i, g, j, first = plan
        if g >= 0 and j < p:
            h = p - 1
            tail = self.live[i][h]
            if tail >> g & 1:
                tail = (tail ^ (1 << g)) | (1 << self.n)
            return (self.prefix[i][h], g, j), tail
        tail = self.live[i][p]
        if g >= 0:
            if first < p:
                tail &= ~(1 << g)
            tail |= self.pre[g] & self.made[i][p]
        return (self.prefix[i][p], -1, 0), tail

    def census(self, a, b, extra, fixture):
        cap = np.array([a] * self.split + [b] * (self.W.shape[1] - self.split))
        flags = self.profiles <= cap
        if fixture:
            flags = np.stack(
                [
                    flags[:, : self.split].all(axis=1),
                    flags[:, self.split :].all(axis=1),
                ],
                axis=1,
            )
        full = (1 << flags.shape[1]) - 1
        masks = [
            int.from_bytes(s.tobytes(), "little")
            for s in np.packbits(flags, axis=1, bitorder="little")
        ]
        options = [
            (self.data[i][0], m)
            for i, m in enumerate(masks)
            if m and (extra or self.data[i][0][1] < 0)
        ]

        def direct(t):
            r, g, j, _ = t
            p, e, o = literal(
                [set(letters(x)) for x in self.pre],
                set(letters(self.end)),
                self.orders[r],
                g,
                j,
            )
            W = self.W if g < 0 else np.vstack([self.W, self.W[g]])
            L = list(boundaries(p, e, o))
            cost = np.stack([W[list(q)].sum(axis=0) for q in L])
            return L, cost.max(axis=0), W

        for plan, m in options:
            if m == full:
                _, v, _ = direct(plan)
                assert np.all(v <= cap)
                return {"single": plan, "prefix": None}

        @cache
        def fee(head, tail):
            o, g, j = head
            W = self.W if g < 0 else np.vstack([self.W, self.W[g]])
            if g >= 0:
                o = o[:j] + (self.n,) + o[j:]
            peaks = [0, 0]
            for i in reversed(range(len(o))):
                y = o[i]
                need = self.pre[g] if y == self.n else self.pre[y]
                if g >= 0 and i > j and need >> g & 1:
                    need = (need ^ (1 << g)) | (1 << self.n)
                tail = (tail & ~(1 << y)) | need
                v = W[list(letters(tail | 1 << y))].sum(axis=0)
                peaks = [
                    max(peaks[0], int(v[: self.split].max())),
                    max(peaks[1], int(v[self.split :].max())),
                ]
            assert not tail
            return peaks

        history = []

        def attempt(p):
            sets = defaultdict(dict)
            for plan, m in options:
                head, tail = self.head(p, plan)
                sets[head].setdefault((tail, m), plan)
            q = [p, len(sets), sum(map(len, sets.values())), 0, 0]
            history.append(q)
            for head, row in sets.items():
                # Enumerate all remaining coverage masks. Group tails only after the cap test.
                by = defaultdict(dict)
                for (tail, m), plan in row.items():
                    by[m][tail] = plan
                for m, r in by.items():
                    for x, t in by.items():
                        if x < m or m | x != full:
                            continue
                        for a1, l in r.items():
                            for b1, h in t.items():
                                q[3] += 1
                                top = fee(head, a1 | b1)
                                if top[0] <= a and top[1] <= b:
                                    return [l, h, top]
                                q[4] += 1
            return None

        lo, hi = 0, self.n + 1
        winner = attempt(lo)
        assert winner
        while hi > lo + 1:
            j = (lo + hi) // 2
            y = attempt(j)
            if y:
                lo = j
                winner = y
            else:
                hi = j
        l, h, peaks = winner
        A, U, X = direct(l)
        B, V, Y = direct(h)
        mask = U > cap
        assert np.all(np.minimum(U, V) <= cap)
        if fixture:
            mask = np.array(
                [bool(mask[: self.split].any())] * self.split
                + [bool(mask[self.split :].any())] * (len(mask) - self.split)
            )
        assert np.all(np.where(mask, V, U) <= cap)
        v = np.zeros(len(U), dtype=np.int64)
        contested = 0
        for i in range(lo):
            s = sorted(A[i] | B[i])
            assert np.array_equal(X[s], Y[s])
            v = np.maximum(v, X[s].sum(axis=0))
            contested += A[i] != B[i]
        assert [int(v[: self.split].max()), int(v[self.split :].max())] == peaks
        out = {
            "pair": [l, h],
            "prefix": lo,
            "peaks": peaks,
            "selector": np.flatnonzero(mask).tolist(),
            "different": contested,
            "search": history,
        }
        fee.cache_clear()
        return out


def run(times, inputs):
    result = {}
    gates = {}
    for code, raw in past(55, "orderbank").items():
        cfg = program(*build(LIFTS[code]))
        for k, r in raw["bank"].items():
            pre, end, names, W = scenarios(cfg, int(k))
            assert names == raw["names"]
            bank = Bank(pre, end, W, raw["orders"], len(names[0]))
            assert len(bank.data) == r["offers"]
            which = defaultdict(list)
            for (i, g, j, _), peak in bank.data:
                which[g].append(
                    [int(max(peak[: bank.split])), int(max(peak[bank.split :])), i, j]
                )
            gates[code + k] = [
                [g, len(rows), min(rows), min(rows, key=lambda y: (y[1], y[0]))]
                for g, rows in sorted(which.items())
            ]
            groups = []
            for e in (0, 1):
                F = r["results"][2 * e][1]
                fixture = [min(row[j] for row in F) for j in (0, 1)]
                for m, rows in ((True, [fixture]), (False, r["results"][2 * e + 1][1])):
                    for a, b, *_ in rows:
                        groups.append([e, m, a, b, bank.census(a, b, e, m)])
            result[code + k] = groups
    return {"groups": result, "gates": gates}
