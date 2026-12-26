"""Price mixed endpoint writes on the 57m family with one unit per retained product."""

from collections import defaultdict, deque
from functools import cache

from ..fiftythree._loads import packed
from ..fiftythree.barriers import loads
from ..fiftythree.lineage import build, check
from ._cubics import Table, adj, recipe
from ._vertex import local, ports


def orientation(a, early):
    return (0, a, 3 - a) if early else (a, 3 - a, 0)


def words(E, path):
    L, _R = adj(E)
    assert sorted(u for u, a, q in path) == list(range(len(L)))
    gaps = [[] for _ in range(len(L) + 1)]
    for i, (u, a, early) in enumerate(path):
        for j, r in enumerate(L[u]):
            gaps[i + int(j != a and (j != 0 or not early))].append((u, r))
    return gaps


def scores(E, path, paid):
    gaps = words(E, path)
    starts = {}
    last = {}
    for i, g in enumerate(gaps):
        for u, r in g:
            if (u, r) not in paid:
                starts.setdefault(r, i)
                last[r] = i
    return [sum(starts[r] <= i < last[r] for r in starts) for i in range(len(path))]


def script(E, path, paid):
    # A right block sits in the middle gap of its unpaid endpoints.
    # With two, settle immediately after the first left star.
    L, R = adj(E)
    rank = {u: i for i, (u, *_) in enumerate(path)}
    G = [[] for _ in range(len(L) + 1)]
    for r, Y in enumerate(R):
        A = sorted(rank[u] for u in Y if (u, r) not in paid)
        if len(A) < 1:
            t = kind = 0
        elif len(A) == 2:
            t = A[0] + 1
            kind = 1
        else:
            j = A[len(A) // 2]
            u, a, b = path[j]
            i = L[u].index(r)
            enter = i == a or (not i and b)
            t = j + int(not enter)
            kind = 2 * int(enter)
        k = sum(i < t for i in A)
        G[t].append((kind, r, int(k > len(A) - k)))
    out = []
    for j, g in enumerate(G):
        for kind, r, reverse in sorted(g):
            out.append(("block", r, reverse))
        if j < len(path):
            u, a, early = path[j]
            out.append(("left", u, orientation(a, early)))
    return out


class Physical:
    """Map packed local occurrences back to the original input forms once."""

    def __init__(self, E, orders):
        self.E = E
        self.orders = orders
        self.G = ports(E)[1]
        T, M, _ = build(E)
        m = len(E)
        self.T = T
        for k in (0, 1):
            assert build(E, k)[0] == T
        pool = defaultdict(deque)
        for i, (_, _, z) in enumerate(T):
            pool[packed(z, 2 * m)].append(i)
        self.split = {}
        self.mark = {}
        for i, z in M.items():
            j = pool[packed(z, 2 * m)].popleft()
            self.mark[i] = j
            left = z & sum(
                15 << (8 * m * k + 4 * 2 * e) for e in range(m) for k in range(3)
            )
            self.split[j] = (left, z ^ left)
            assert all(self.split[j])
        self.by_vertex = {}
        for v, I in self.G.items():
            s = v[0]
            Q = defaultdict(list)
            for x in local(s, 3)[0]:
                z = sum(
                    (x >> (j * 12) & 4095) << (12 * (2 * e + s))
                    for j, e in enumerate(I)
                )
                Q[x].append(pool[z].popleft())
            self.by_vertex[v] = Q
        assert all(not q for q in pool.values())

    def replay(self, commands, mode, cap, full=True):
        # mode maps edge index to 0 for paid reevaluation, 1 for retention.
        paid = {self.mark[i] for i in mode if not mode[i]}
        split = {self.mark[i] for i in mode}
        calls = []
        blocks = []
        B, _M = local(1, 3)

        def run(s, v, order):
            Q = {x: vals[:] for x, vals in self.by_vertex[s, v].items()}
            for x in order:
                if Q.get(x):
                    calls.append((Q[x].pop(), 2))
                else:
                    assert not s
                    i = self.G[s, v][local(0, 3)[1].index(x)]
                    calls.append((self.mark[i], 0 if i in mode else 2))
            assert all(not u for u in Q.values())

        for op, v, t in commands:
            blocks.append(len(calls))
            if op == "left":
                run(0, v, recipe(tuple(t)))
            elif op == "split":
                calls.append((self.mark[v], 1))
            elif op == "prep":
                run(1, v, [B[j] for j in self.orders[t][1]])
            else:
                assert op == "block"
                marks = [(self.mark[i], 1) for i in self.G[1, v]]
                if t:
                    calls.extend(marks[::-1])
                I = self.orders[0][1]
                run(1, v, [B[j] for j in (I[::-1] if t else I)])
                if not t:
                    calls.extend(marks)
        # Reconstruct both endpoint writes, actual register lifetimes and all tensor entries.
        seen = set()
        held = set()
        tgt = []
        expected = {
            (i, s) for i in range(len(self.T)) for s in ([0, 1] if i in split else [2])
        }
        tokens = [0]
        evaluations = 0
        for i, s in calls:
            expected.remove((i, s))
            x, y, z = self.T[i]
            if s != 2:
                z = self.split[i][s]
                if i not in paid:
                    held.symmetric_difference_update([i])
            evaluations += int(i not in seen or i in paid)
            tokens.append(len(held))
            seen.add(i)
            tgt.append((x, y, z))
        assert not held and not expected and evaluations == len(self.T) + len(paid)
        sums = list(loads([z for x, y, z in tgt]))
        peak = max(a + b for a, b in zip(sums, tokens, strict=True))
        assert peak == cap, (peak, cap, commands)
        if full:
            check((8 * len(self.E), 2, 3), tuple(tgt))
        return {
            "commands": commands,
            "blocks": blocks,
            "prices": [peak, evaluations, len(tgt), max(sums), max(tokens)],
            "calls": calls if full else [],
            "partial": sums if full else [],
            "held": tokens if full else [],
        }


def charged(E, paid, path, desk, cap):
    P = {E[i] for i in paid}
    Y = scores(E, path, P)
    assert max(Y) + 18 == cap
    Q = script(E, path, P)
    T = desk.replay(Q, {i: int(i not in paid) for i in range(len(E))}, cap)
    return {"paid": paid, "path": path, "mixed": Y, "replay": T}


def tariffs(G, options):
    # Convolution of minimum right loads with the price of changing right status.
    W = Table.__new__(Table)
    W.__dict__.update(G.__dict__)
    W.priv = G.priv[:]
    W.rows = []
    for r, Y in enumerate(G.R):
        m, t = G.rows[r]
        U = [(k, options[k, r]) for k in Y if (k, r) in options]
        if U:
            free = sum(1 << j for j, c in U)
            hold = sum(1 << j for j, c in U if c)
            q = {
                x: min(
                    t[y] + ((x ^ y) & hold).bit_count()
                    for y in t
                    if not (x ^ y) & ~free
                )
                for x in t
            }
            if any(k != Y[0] for k, c in U):
                for u in Y:
                    W.priv[u] &= ~(1 << r)
            W.rows.append((m, q))
        else:
            W.rows.append((m, t))
    W.live = [sum(q[m & x] for m, q in W.rows) for x in range(1 << W.n)]
    return W


def single(G, u, r, c, h):
    """Positive witnesses only. Right locals stay together. The remote write can move."""
    L, R = G.L, G.R
    n = len(L)
    target = (1 << n) - 1
    pos = R[r].index(u)
    base = [0, 1, 2, 2, 2, 2, 3, 3]
    height = [16, 17, 18, 18, 18, 18, 17, 16]

    @cache
    def status(x, b):
        v = [sum((x >> k & 1) << i for i, k in enumerate(q)) for q in R]
        v[r] = (v[r] & ~(1 << pos)) | b << pos
        return tuple(v)

    @cache
    def rec(x, y, b):
        t = status(x, b)
        v = c * (b ^ (x >> u & 1)) + sum(
            base[p ^ 7] if y >> j & 1 else base[p] for j, p in enumerate(t)
        )
        if v > h:
            return None
        if y == x == target and b:
            return ()
        if not b:
            s = rec(x, y, 1)
            if s is not None:
                return (("split", -1, 0),) + s
        for j, p in enumerate(t):
            if not (y >> j & 1) and v - base[p] + height[p] <= h:
                s = rec(x, y | 1 << j, b)
                if s is not None:
                    return (("prep", j, p),) + s
        for w, Z in enumerate(L):
            if x >> w & 1:
                continue
            z = x | 1 << w
            t1 = status(z, b)
            D = [
                (
                    base[t1[j] ^ 7] - base[t[j] ^ 7]
                    if (y >> j & 1)
                    else base[t1[j]] - base[t[j]]
                )
                if (w, j) != (u, r)
                else c * (1 - 2 * b)
                for j in Z
            ]
            for a in [1, 2]:
                if 18 + v + min(0, D[0]) + D[a] <= h:
                    s = rec(z, y, b)
                    if s is not None:
                        return (("left", w, orientation(a, D[0] < 0)),) + s
        return None

    return rec(0, 0, 0)
