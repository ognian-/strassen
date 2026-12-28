"""A receiver row before one distance-class request, with a priced return bit."""

import ctypes
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import permutations
from pathlib import Path
from subprocess import check_call
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfive.mixpack import Price, bits, curve, pools, raw, structure
from ..fiftyfour._pack import literal, pattern, rates, rows
from ..fiftyfour.common import past


class Held(Price):
    """With a frozen order, only the exceptional positions need enumerating."""

    def __init__(self, A, G):
        self.G = G
        self.n, self.m, self.t = A.n, A.m, A.t
        self.E, self.U, self.P, self.s, self.rows = A.E, A.U, A.P, A.s, A.rows
        H = rows()
        n, t = self.n, self.t
        full = [pattern(n, t, h) for h in H]
        short = [pattern(n, t, h[:1]) for h in H]
        assert [j for j, R in enumerate(full) if R != full[0]] == [372]
        self.oracle = self.pair = 0
        self.values = []
        for E in self.E:
            R = sorted(set(E) | {i for g in G for i, v in enumerate(g) if v == 372})
            assert len(R) <= 3
            J = np.asarray(list(permutations(range(n), len(R))), np.int16)
            bank = Counter(
                tuple((short if i in E else full)[g[i]] for i in R) for g in G
            )
            W = np.zeros((n,) * len(R), np.int32)
            for C, q in bank.items():
                z = rates(n, t, full[0], C)
                self.oracle += int(z[tuple(J.T)].min()) * q
                W += q * z
            self.pair += int(W[tuple(J.T)].min())
            self.values.append((R, W))
        self.ledger_cache = {}

    def ledger(self, choices):
        bill = [0] * 5
        for i, j in enumerate(choices):
            if (i, j) not in self.ledger_cache:
                P = self.P[j].tolist()
                v = [
                    sum(t)
                    for t in zip(
                        *(literal(g, self.E[i], P, self.t) for g in self.G), strict=True
                    )
                ]
                R, W = self.values[i]
                assert sum(v) == int(W[tuple(P.index(k) for k in R)])
                self.ledger_cache[i, j] = v
            for k, q in enumerate(self.ledger_cache[i, j]):
                bill[k] += q
        return bill


def receiver(lib, scan, leaves, ask, hit):
    ids = {k: j for j, (k, r) in enumerate(scan)}
    base = []
    children = []
    offsets = [0]
    for k, r in scan:
        base.append([*leaves[k][1:3], ask[k]])
        children.extend((ids[u], ids[v]) for j, u, v in r)
        offsets.append(len(children))
    table = np.empty((len(scan), 4), np.int32)
    inputs = [np.array(t, np.int32) for t in (offsets, children, base)]
    pinned = [ctypes.c_void_p(a.ctypes.data) for a in [*inputs, table]]

    def solve(a, b):
        assert max(a, b) < 2**30 and inputs[2].max() < 2**20
        lib.price(len(scan), hit, a, b, *pinned)

        @cache
        def plan(k):
            j = ids[k]
            t, r, d, i = map(int, table[j])
            if i < 0:
                return leaves[k]
            z, x, y = scan[j][1][i]
            return t, r, d, [["read", z], plan(x)[3], plan(y)[3]]

        class Offers:
            def __getitem__(self, k):
                return plan(k)

        return Offers()

    return solve


def model(lib, B):
    scan, send, roots = structure(B.n)
    fees = raw(lib, B, [k for k, _ in scan])
    each = B.s + 1
    leaves = {k: (0, f + each, each, i) for k, (f, i) in fees.items()}
    hit = bits(B.n) + 1
    ask = {k: B.m * k.bit_count() for k, t in scan}
    starts = dict(scan)[B.U]
    solve_read = receiver(lib, scan, leaves, ask, hit) if lib is not None else None
    # Prepared controls and conditional class recognizers.
    conditioned = {}
    for mode in send:
        gaps = list(B.gaps(mode == "cycle").values())
        for i, k, l in starts:
            for m in (k, l):
                g = sum(bool(x & m) for x in gaps)
                queries = sorted(
                    {
                        (x & m, y & m) if x & m < y & m else (y & m, x & m)
                        for _, s, x, y in roots
                        if s == mode and m & x and m & y
                    }
                )
                conditioned[m, mode] = (g, queries)
                assert len(queries) == (1 << (g - 1)) - 1

    def solve(price, fixed):
        a, b = (price.numerator, price.denominator) if price is not None else (1, 0)

        def value(t):
            return a * t[0] + b * t[1], t[0], t[1]

        def joint(g, message, key, children):
            r = message if not fixed else 0
            c = message - r
            return (
                sum(x[0] for x in children) + r,
                sum(x[1] for x in children) + c + g,
                sum(x[2] for x in children) + g,
                [key, *[x[3] for x in children]],
            )

        def select(k, tree, L, g, kind):
            winner = leaves[k]
            best = value(winner)
            m = ask[k]
            left = m if kind == "read" or not fixed else 0
            extra = g + m - left
            for v, h, j in L:
                x, y = tree[h], tree[j]
                q = (left + x[0] + y[0], extra + x[1] + y[1])
                z = value(q)
                if z < best:
                    best = z
                    winner = (*q, g + x[2] + y[2], [[kind, v], x[3], y[3]])
            return winner

        if solve_read:
            R = solve_read(a, b)
        else:
            R = {}
            for k, r in scan:
                R[k] = select(k, R, r, hit, "read")
        pure = [("scan", R[B.U])]
        for mode, groups in send.items():
            T = {}
            for k, (g, L) in groups.items():
                T[k] = select(k, T, [(m, m, q) for m, q in L], g, "send")
            pure.append((mode, T[B.U]))
        mixed = []
        pre = []
        free = []
        paid = []
        for g, mode, x, y in roots:
            mixed.append((mode, joint(g, B.rows, ["send", x], [R[x], R[y]])))
            for i, k, l in starts:
                # One committed question. Do not copy its setup to both children.
                parts = [u & v for u in (k, l) for v in (x, y) if u & v]
                branch = joint(
                    g + hit, B.rows, ["pre", i, x, parts], [R[u] for u in parts]
                )
                pre.append((mode, (branch[0] + B.rows, *branch[1:])))
        for i, k, l in starts:
            for mode in send:
                after = []
                for m in (k, l):
                    g, questions = conditioned[m, mode]
                    acts = [R[m]] + [
                        joint(g, ask[m], ["send", x], [R[x], R[y]])
                        for x, y in questions
                    ]
                    after.append(min(acts, key=value))
                active = any(
                    isinstance(t[3], list) and t[3][0][0] == "send" for t in after
                )
                if active:
                    # At a positive return price, never asking avoids
                    # the whole return bit even if one branch alone
                    # could repay its own distance question.
                    no = joint(hit, 0, ["back", i, 0], [R[k], R[l]])
                    paid.append((mode, (no[0] + B.rows, *no[1:])))
                for P, pricebit in ((free, False), (paid, active)):
                    top = joint(
                        hit, B.rows * pricebit, ["back", i, int(pricebit)], after
                    )
                    P.append((mode, (top[0] + B.rows, *top[1:])))

        def best(L):
            return min(L, key=lambda row: value(row[1])) if L else None

        return [best(H) for H in (pure, mixed, pre, free, paid, pure + mixed + pre)]

    return solve


def read(B, opt, fixed, replay):
    if opt is None:
        return
    mode, (tr, fee, setup, P) = opt
    counts = [0, 0, 0]

    def walk(m, t):
        if type(t) is int:
            return {j: t for j in range(len(B.E)) if m >> j & 1}, B.s + 1
        (code, k, *a), *nodes = t
        cost = B.m * m.bit_count()
        if code == "send":
            hits = k
            Z = B.gaps(mode == "cycle").values()
            assert (
                0 < k < m and not k & ~m and all(not z & k or z & k == z & m for z in Z)
            )
            static = sum(bool(z & m) for z in Z)
            counts[1] += cost
        else:
            hits = B.hits()[k] & m
            static = bits(B.n) + 1
            counts[0] += cost
            if code == "back":
                counts[2] += cost * a[0]
        if code == "pre":
            q, a0 = a
            Z = B.gaps(mode == "cycle").values()
            assert m == B.U and all(not z & q or z & q == z for z in Z)
            sub = [x & y for x in (hits, m ^ hits) for y in (q, m ^ q) if x & y]
            assert a0 == sub
            counts[1] += cost
            static += len(Z)
        else:
            sub = [hits, m ^ hits]
        ids = {}
        for k, u in zip(sub, nodes, strict=True):
            assert k
            A, v = walk(k, u)
            static += v
            ids.update(A)
        return ids, static

    ids, checked = walk(B.U, P)
    assert checked == setup and len(ids) == len(B.E)
    bill = (
        B.ledger([ids[j] for j in range(len(B.E))])
        if replay
        else [sum(int(B.by[j, i]) for j, i in ids.items())]
    )
    flat = sum(counts[1:]) if fixed else 0
    assert tr == sum(counts) - flat
    if not replay:
        assert sum(bill) + setup + flat == fee
    return [tr, sum(bill) + setup + flat, setup, mode, counts, bill]


def branches(B, opt):
    """Reply orientation is immaterial. Compare coexisting questions on the shared classes."""
    mode, t = opt
    root, L, R = t[3]
    assert root[0] == "back"
    k = B.hits()[root[1]]
    g = [c for c in B.gaps(mode == "cycle").values() if c & k and c & (B.U ^ k)]
    Q = [v[0][1] for v in (L, R) if not isinstance(v, int) and v[0][0] == "send"]
    if len(Q) < 2:
        return [len(Q), len(g), 0]
    mismatch = sum(bool(c & Q[0]) != bool(c & Q[1]) for c in g)
    return [2, len(g), min(mismatch, len(g) - mismatch)]


def hull(B, solve, fixed):
    @cache
    def get(x):
        return solve(x, fixed)

    curves = [curve(get, i) for i in range(6)]
    report = []
    for H in curves:
        for _, t in H:
            read(B, t, fixed, False)
        report.append([[str(x), *t[1][:3], t[0]] for x, t in H])
    plans = get(Q(1))
    unit = [read(B, t, fixed, True) for t in plans]
    assert all(
        r is None or r[0] + r[1] == sum(t[1][:2])
        for r, t in zip(unit, plans, strict=True)
    )

    def gaps(H, C):
        if not H:
            return []
        pts = sorted({x for t in (H, C) for x, _ in t})
        out = []
        for x, y in zip(pts, pts[1:] + [None], strict=True):
            a, b = [next(q[1] for u, q in reversed(z) if u <= x) for z in (H, C)]
            m = b[0] - a[0]
            k = b[1] - a[1]
            lo = m * x + k > 0
            hi = (m > 0 or not m and k > 0) if y is None else m * y + k > 0
            if lo or hi:
                out.append(
                    [
                        str(x) if lo else str(Q(-k, m)),
                        str(y) if hi else str(Q(-k, m)),
                        lo,
                        hi,
                    ]
                )
        return out

    for i in (3, 4):
        for x, t in curves[i]:
            C = next(row[1] for u, row in reversed(curves[-1]) if u <= x)
            n, _, d = branches(B, t)
            if n == 0 or n == 2 and d == 0:
                assert t[1][0] * x + t[1][1] >= C[0] * x + C[1]
    return {
        "branches": [[branches(B, t) for x, t in H] for H in curves[3:5]],
        "curves": report,
        "unit": unit,
        "plans": [t and t[1][3] for t in plans],
        "gain": [gaps(h, curves[-1]) for h in curves[3:5]],
    }, plans


def analyze(lib, t, prev):
    n, c, *_ = t["size"]
    A = Price(n, c, pools(n))
    assert A.oracle == t["oracle"] and A.pair == t["pair"][1]
    solve = model(lib, A)
    if n <= 5:
        baseline = model(None, A)
        for fixed in (False, True):
            for rate in (Q(0), Q(1), None):
                assert solve(rate, fixed) == baseline(rate, fixed)
    tables = []
    frozen = []
    for fixed in (False, True):
        z, P = hull(A, solve, fixed)
        orig = prev["weights"][int(fixed)]["unit"]
        assert [r and sum(r[:2]) for r in z["unit"][:2]] == [
            r and sum(r[:2]) for r in orig
        ]
        tables.append(z)
        frozen.append(P)
    rows = []
    for seed in (55108, 55109, 56101, 56102):
        assert sorted(pools(n, seed, "whole")) == sorted(pools(n))
        for mode in ("common", "inside"):
            B = Held(A, pools(n, seed, mode))
            assert A.oracle == B.oracle
            if mode == "common":
                # A common permutation changes both loss labels and
                # orders by a bijection. The pair oracle is invariant.
                assert A.pair == B.pair and [[g[i] for i in B.G[0]] for g in A.G] == B.G
            bills = []
            for j, P in enumerate(frozen):
                out = []
                for opt in P:
                    if not opt:
                        out.append(None)
                        continue
                    a, b, _, _, _, x = read(B, opt, bool(j), True)
                    assert sum(x) >= B.pair >= B.oracle
                    out.append([a + b, sum(x) - B.pair, sum(x) - B.oracle])
                bills.append(out)
            if seed < 56000:
                old = next(r for r in prev["orders"] if r[:2] == [seed, mode])
                assert (
                    old[2] == [u[0] for u in bills[0][:2] if u]
                    and B.pair - B.oracle == old[-1]
                )
            rows.append([seed, mode, B.oracle, B.pair, bills])
    return {
        "size": [n, c],
        "oracle": A.oracle,
        "pair": A.pair,
        "tables": tables,
        "held": rows,
    }


def run(times, inputs):
    live = past(54, "packing")["work"]
    prev = past(55, "mixpack")
    with TemporaryDirectory() as d:
        path = Path(d) / "kernel.so"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                "-fPIC",
                "-shared",
                Path(__file__).with_name("_onesignal.cpp"),
                "-o",
                path,
            ]
        )
        lib = ctypes.CDLL(str(path))
        lib.solve.restype = lib.price.restype = None
        return [analyze(lib, t, p) for t, p in zip(live, prev, strict=True)]
