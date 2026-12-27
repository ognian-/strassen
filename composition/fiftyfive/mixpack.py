"""A single separation question followed by charged arbitrary row tests."""

import ctypes
from fractions import Fraction as F
from functools import cache
from pathlib import Path
from subprocess import check_call
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfour._pack import Price, pools
from ..fiftyfour._packtrees import bits
from ..fiftyfour.common import past
from ..fiftyfour.poolorders import rank, transport


@cache
def structure(n):
    from itertools import combinations

    E = list(combinations(range(n), 2))
    hits = [sum(1 << j for j, e in enumerate(E) if k in e) for k in range(n)]
    U = (1 << len(E)) - 1
    scan = {}

    def add(m):
        if m not in scan:
            scan[m] = [(k, m & x, m & ~x) for k, x in enumerate(hits) if 0 < m & x < m]
            for k, a, b in scan[m]:
                add(a)
                add(b)

    roots = []
    send = {}
    for mode in ("line", "cycle"):
        G = {}
        for i, (l, r) in enumerate(E):
            k = r - l
            if mode == "cycle":
                k = min(k, n - k)
            G[k] = G.get(k, 0) | (1 << i)
        T = list(G.values())
        D = [sum(v for j, v in enumerate(T) if u >> j & 1) for u in range(1 << len(T))]
        send[mode] = {}
        for u, m in enumerate(D[1:], 1):
            add(m)
            h = u.bit_count()
            sub = (u - 1) & u
            L = []
            while sub:
                x, y = D[sub], D[u ^ sub]
                if x < y:
                    L.append((x, y))
                sub = (sub - 1) & u
            send[mode][m] = (h, L)
            if m < U ^ m:
                roots.append((len(T), mode, m, U ^ m))
    return sorted(scan.items()), send, roots


def raw(lib, B, masks):
    if B.n < 9:
        return {k: B.leaf(k)[:2] for k in masks}
    base = B.by.min(axis=1)
    A = (B.by - base[:, None]).astype(np.uint16)
    assert int(A.max(axis=1).sum()) < 65535 and A.flags.c_contiguous
    M = np.array(masks, np.uint64)
    output = np.full((len(M), 2), 65535, np.int32)
    lib.solve(
        *A.shape, len(M), *(ctypes.c_void_p(a.ctypes.data) for a in (A, M, output))
    )
    shift = {0: 0}
    out = {}
    for z, (fee, i) in zip(masks, output, strict=True):
        m = z
        while m not in shift:
            # One block per checked mask. Do not retain all subset totals.
            shift[m] = sum(int(base[j]) for j in range(len(base)) if m >> j & 1)
        out[z] = (shift[z] + int(fee), int(i))
    assert out[B.U] == B.shared[:2]
    return out


def contract(lib, B):
    scan, send, roots = structure(B.n)
    fees = raw(lib, B, [k for k, _ in scan])
    M = B.m
    # (traffic, base, deployment, rule)
    idle = {k: (0, f + B.s + 1, B.s + 1, i) for k, (f, i) in fees.items()}
    ask = {k: M * k.bit_count() for k, _ in scan}

    def solve(frac, fixed):
        a, b = (frac.numerator, frac.denominator) if frac is not None else (1, 0)

        def price(row):
            return (row[0] * a + row[1] * b, row[0])

        def join(r, x, y, g, signal, charge):
            return (
                x[0] + y[0] + (0 if charge else r),
                x[1] + y[1] + g + (r if charge else 0),
                x[2] + y[2] + g,
                [signal, x[3], y[3]],
            )

        def step(k, L, T, g, charge):
            v = idle[k]
            cap = price(v)
            for tag, m, q in L:
                x, y = T[m], T[q]
                cost = (
                    x[0] + y[0] + (0 if charge else ask[k]),
                    x[1] + y[1] + g + (ask[k] if charge else 0),
                )
                u = price(cost)
                if u < cap:
                    cap = u
                    v = join(ask[k], x, y, g, tag, charge)
            return v

        R = {}
        for k, L in scan:
            R[k] = step(k, L, R, bits(B.n) + 1, False)
        pure = [("scan", R[B.U])]
        for mode, groups in send.items():
            T = {}
            for k, (g, L) in groups.items():
                T[k] = step(k, [(m, m, q) for m, q in L], T, g, fixed)
            pure.append((mode, T[B.U]))
        mixed = [
            (mode, join(B.rows, R[x], R[y], g, x, fixed)) for g, mode, x, y in roots
        ]
        low = lambda L: min(L, key=lambda row: price(row[1])) if L else None
        return [low(pure), low(mixed), pure]

    return solve, len(scan)


def unpack(B, plan, mixed, fixed, rerun=True):
    mode, (tr, fee, setup, tree) = plan

    def expand(v):
        return B.P[v].tolist() if type(v) is int else [v[0], expand(v[1]), expand(v[2])]

    tree = expand(tree)
    service, actual, tests = verify(B, mode, tree, mixed, fixed, rerun)
    assert tests == tr and fee == actual + setup
    return [tr, fee, setup, mode, tree, service]


def verify(B, mode, T, mixed, fixed, rerun=True):
    actions = []
    tests = sent = 0
    for j, e in enumerate(B.E):
        q = T
        send = mode != "scan"
        while len(q) == 3 and type(q[1]) is list:
            v, x, y = q
            q = x if (v >> j & 1 if send else v in e) else y
            if send and fixed:
                sent += B.m
            else:
                tests += B.m
            send = send and not mixed
        actions.append(q)
    ids = rank(np.asarray(actions)).tolist()
    bill = B.ledger(ids) if rerun else [sum(int(B.by[j, i]) for j, i in enumerate(ids))]
    return bill, sum(bill) + sent, tests


def curve(solve, j):
    def point(p):
        return solve(p)[j]

    l = point(F(0))
    r = point(None)
    if l is None:
        return []

    def walk(l, r):
        x, y = l[1][:2]
        z, w = r[1][:2]
        if x == z:
            return []
        t = F(w - y, x - z)
        m = point(t)
        if m[1][0] * t + m[1][1] == x * t + y:
            return [(t, r)]
        return walk(l, m) + walk(m, r)

    return [(F(0), l), *walk(l, r)]


def envelope(B, solver, fixed):
    @cache
    def get(p):
        return solver(p, fixed)

    hull = [curve(get, k) for k in (0, 1)]
    unit = [
        unpack(B, r, bool(i), fixed) if r else None for i, r in enumerate(get(F(1))[:2])
    ]
    saved = []
    if hull[1]:
        pts = sorted({t for z in hull for t, _ in z})

        def gap(t):
            acts = [next(r[1] for v, r in reversed(z) if v <= t) for z in hull]
            return acts[0][0] - acts[1][0], acts[0][1] - acts[1][1]

        for x, y in zip(pts, pts[1:] + [None], strict=True):
            m, k = gap(x)
            good = m * x + k > 0
            far = (m > 0 or not m and k > 0) if y is None else m * y + k > 0
            if good or far:
                saved.append(
                    [
                        str(x) if good else str(F(-k, m)),
                        str(y) if far else str(F(-k, m)),
                        good,
                        far,
                    ]
                )
    rows = [
        [[str(t), *unpack(B, r, bool(i), fixed, False)[:4]] for t, r in z]
        for i, z in enumerate(hull)
    ]
    # At a strict gap replay the best gain certificate at a finite endpoint.
    exhibit = None
    if saved:
        t = max(pts, key=lambda x: gap(x)[0] * x + gap(x)[1])
        exhibit = [
            str(t),
            *[unpack(B, r, bool(i), fixed) for i, r in enumerate(get(t)[:2])],
        ]
    pure = [r[1][0] + r[1][1] for r in get(F(1))[2]]
    return {
        "curve": rows,
        "unit": unit,
        "gain": saved,
        "example": exhibit,
        "pure": pure,
    }


def analyze(lib, t):
    n, c, _, _, _ = t["size"]
    A = Price(n, c, pools(n))
    assert A.oracle == t["oracle"] and A.pair == t["pair"][1]
    solve, size = contract(lib, A)
    row = [envelope(A, solve, q) for q in (False, True)]
    old = [t["scan"]["unit"][0], *[x[3]["unit"][0] for x in t["separation"]]]
    assert row[0]["pure"] == row[1]["pure"] == old
    changes = []
    for seed in (55108, 55109):
        assert sorted(pools(n, seed, "whole")) == sorted(pools(n))
        for mode in ("common", "inside"):
            B = Price(n, c, pools(n, seed, mode))
            if mode == "common":
                transport(A, B)
            charged = []
            for j, opt in enumerate(row[0]["unit"]):
                if not opt:
                    continue
                _, z, u = verify(B, opt[3], opt[4], bool(j), False)
                charged.append(z + u + opt[2])
            fit, _ = contract(lib, B)
            best = [
                unpack(B, g, bool(j), False)
                for j, g in enumerate(fit(F(1), False)[:2])
                if g
            ]
            changes.append(
                [seed, mode, charged, [z[0] + z[1] for z in best], B.pair - B.oracle]
            )
    return {
        "n": n,
        "t": c,
        "oracle_gap": A.pair - A.oracle,
        "states": size,
        "weights": row,
        "orders": changes,
    }


def run(times, inputs):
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
                Path(__file__).with_name("_mixpack.cpp"),
                "-o",
                path,
            ]
        )
        lib = ctypes.CDLL(str(path))
        lib.solve.restype = None
        return [analyze(lib, t) for t in past(54, "packing")["work"]]
