"""Promote labels to enumerate, restore every purchase before pricing."""

import subprocess
from collections import Counter
from functools import cache
from itertools import permutations, product
from pathlib import Path
from tempfile import TemporaryDirectory

from ._triangle import G, P, S, box, canonical, decode, eligible, nonzero
from .triangles import private

FULL = (1 << 729) - 1
BASE = (3, 12, 9, 18, 10, 33)
TRIP = tuple(product(BASE, repeat=3))


def dense():
    # The C++ worker uses spokes in line order and sides in reverse order.
    expected = [
        (1 << j) | 56 if not q else (7 ^ (1 << j)) | (8 << j)
        for j in range(3)
        for q in range(2)
    ]

    def translate(p):
        return sum(((S[p] >> u) & 1) << i for i, u in enumerate((0, 1, 2, 5, 4, 3)))

    assert list(map(translate, BASE)) == expected
    assert {g[p] for p in BASE for g in G} == set(BASE)
    for g in G:
        for i, p in enumerate(BASE):
            assert (
                BASE.index(g[p]) % 2 == i % 2
                and BASE[BASE.index(g[p]) ^ 1] == g[BASE[i ^ 1]]
            )
    assert all(any(not S[q] & ~S[p] for p in BASE) for q in P)
    assert all(
        {x for x in BASE if translate(p) | translate(x) == 63} == {BASE[i ^ 1]}
        for i, p in enumerate(BASE)
    )
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "dense"
        subprocess.run(
            [
                "c++",
                "-std=c++20",
                "-O3",
                "-o",
                exe,
                Path(__file__).with_name("_dense.cpp"),
            ],
            check=True,
        )
        a = subprocess.run([exe], check=True, text=True, capture_output=True)
    return [
        tuple(map(int, x.split())) for x in a.stdout.splitlines()
    ], a.stderr.splitlines()


@cache
def children(p):
    return [box(w) for w in product(*(eligible[z] for z in p))]


@cache
def local(p, m):
    if not m:
        return 1
    items = []
    for q in sorted(
        {x & m for x in children(p) if x & m}, key=lambda z: (-z.bit_count(), z)
    ):
        if all(q & ~t for t in items):
            items.append(q)
    v = private(m, tuple(items))
    private.cache_clear()
    return v


def unique(w):
    a = b = 0
    for p in w:
        x = box(p)
        b |= a & x
        a |= x
    return (a & ~b) if a == FULL else None


def lift(reps, limit):
    subs = {
        p: list(product(*([q for q in P if not S[q] & ~S[u]] for u in p))) for p in TRIP
    }
    hist = Counter()
    accepted = Counter()
    results = {}
    for i, words in enumerate(reps):
        w = [TRIP[x] for x in words]
        m = unique(w)
        assert m is not None
        options = []
        for p in w:
            x = m & box(p)
            options.append([(q, local(q, x)) for q in subs[p] if not x & ~box(q)])
        low = sum(min(c for q, c in a) for a in options)
        hist[low] += 1
        if low > limit:
            continue
        for items in product(*options):
            if sum(c for q, c in items) > limit:
                continue
            row = tuple(q for q, c in items)
            if len(set(row)) != 9:
                continue
            m = unique(row)
            if m is None:
                continue
            prices = tuple(local(p, m & box(p)) for p in row)
            if sum(prices) > limit:
                continue
            accepted[sum(prices)] += 1
            key = canonical(tuple(zip(*row, strict=True)))
            results.setdefault(key, (i, row, prices, m))
    return sorted(hist.items()), sorted(accepted.items()), list(results.values())


# Shared demands priced in units of 1/88. Row indices are base-nine numbers.
TARIFF = {
    48: (5, 45, 93, 119, 184, 190, 262, 335, 405),
    5: (60, 152, 241, 492, 540, 584, 632, 673, 721),
    4: (
        305,
        312,
        385,
        402,
        475,
        485,
        521,
        529,
        553,
        561,
        600,
        619,
        625,
        644,
        690,
        701,
        705,
        716,
    ),
}


def weighted(row, m):
    slots = {j: t for t, lst in TARIFF.items() for j in lst}
    assert all(not m >> j & 1 for j in slots)
    result = []
    for p in row:
        items = [
            (x & m, 88 - sum(slots.get(j, 0) for j in nonzero(x))) for x in children(p)
        ]
        assert all(t >= 0 for x, t in items)

        @cache
        def value(u, items=items):
            if not u:
                return 0
            j = u & -u
            return min(t + value(u & ~x) for x, t in items if j & x)

        result.append(value(m & box(p)))
        value.cache_clear()
    return result, sum(slots.values())


LINES = tuple(map(decode, ["cd", "be", "af", "ce", "cf", "ef", "abc", "ade", "bdf"]))


def permute(w):
    for p in permutations(range(3)):
        for g in product(G, repeat=3):
            trans = [tuple(g[i][v[p[i]]] for i in range(3)) for v in w]
            if set(trans) == set(w):
                yield p, g, [w.index(x) for x in trans]


def orbit(w):
    H = TARIFF[48]
    ops = []
    for p, g, h in permute(w):

        def f(k, g=g, p=p):
            a = k // 81, k // 9 % 9, k % 9
            return sum(
                9 ** (2 - i) * LINES.index(g[i][LINES[a[p[i]]]]) for i in range(3)
            )

        b = [H.index(f(k)) for k in H]
        ops.append(([b.index(j) for j in range(9)], h))

    def rep(a):
        return all([h[a[j]] for j in b] >= list(a) for b, h in ops)

    return len(ops), rep


@cache
def info(p, m):
    opt = children(p)
    keys = sorted({x & m for x in opt if x & m}, key=lambda p: -p.bit_count())
    keep = []
    for x in keys:
        if all(x & ~y for y in keep):
            keep.append(x)
    B = [(j, [v for v in keep if v >> j & 1]) for j in nonzero(m)]
    B.sort(key=lambda t: len(t[1]))

    @cache
    def cost(x):
        if not x:
            return 0
        return 1 + min(cost(x & ~q) for q in next(t for j, t in B if x >> j & 1))

    c = cost(m)
    z = [i for i, h in enumerate(opt) if cost(m & ~h) < c]
    cost.cache_clear()
    return c, z


@cache
def global_test(w):
    clauses = [[] for j in range(729)]
    for t, p in enumerate(w):
        for i, x in enumerate(children(p)):
            for j in nonzero(x):
                clauses[j].append(64 * t + i + 1)
    return clauses


def refuse(w, X, limit):
    from pysat.card import ITotalizer
    from pysat.solvers import Solver

    meta = [info(p, x) for p, x in zip(w, X)]
    slack = limit - sum(t[0] for t in meta)
    assert slack >= 0 and all(X)
    used = 576
    allc = []
    extra = []
    for t, (c, ex) in enumerate(meta):
        l = 64 * t
        active = range(64) if slack else ex
        allowed = [1 + l + i for i in active]
        for j in nonzero(X[t]):
            allc.append([1 + l + i for i in active if children(w[t])[i] >> j & 1])
        with ITotalizer(lits=allowed, ubound=c + slack, top_id=used) as a:
            allc += a.cnf.clauses
            used = a.top_id
            if len(allowed) > c + slack:
                allc.append([-a.rhs[c + slack]])
            extra += a.rhs[c : c + slack]
            for j in range(64):
                if j not in ex:
                    allc.append([-(1 + l + j), a.rhs[c]] if slack else [-(1 + l + j)])
    if len(extra) > slack:
        with ITotalizer(lits=extra, ubound=slack, top_id=used) as a:
            allc += a.cnf.clauses
            allc.append([-a.rhs[slack]])
    with Solver(name="cadical195", bootstrap_with=allc + global_test(w)) as s:
        s.conf_budget(18000)
        ans = s.solve_limited()
        if ans is None:
            # Try to spend one compulsory extra leaf. The union is over all
            # optimal local menus, not just over one preferred controller.
            covered = 0
            for p, x in zip(w, X, strict=True):
                covered |= reach(p, x)[1]
            if covered == FULL:
                s.conf_budget(-1)
                assert s.solve() is False
                return
            if not slack:
                return
            j = min(
                nonzero(FULL ^ covered), key=lambda j: sum((box(p) >> j) & 1 for p in w)
            )
            for i, p in enumerate(w):
                if box(p) >> j & 1:
                    more = list(X)
                    more[i] |= 1 << j
                    refuse(w, more, limit)
        else:
            assert not ans


@cache
def reach(p, m):
    c, z = info(p, m)
    union = 0
    for j in z:
        union |= children(p)[j]
    return c, union


@cache
def charge(v):
    if not v:
        return 0
    t = min(v, key=int.bit_count)
    return 1 + min(charge(tuple(a for a in v if not a >> j & 1)) for j in nonzero(t))


def prices(w, m, cap):
    providers = [
        sum(1 << j for j, p in enumerate(w) if box(p) >> k & 1) for k in range(729)
    ]
    high = TARIFF[48]
    weights, tax = weighted(w, m)
    assert sum(weights) + tax == 39 * 88 + 549
    sym, keep = orbit(w)
    level = Counter()
    hist = Counter()
    tests = Counter()
    for a in product(*(tuple(nonzero(providers[j])) for j in high)):
        X = [m & box(p) for p in w]
        for j, r in zip(high, a, strict=True):
            X[r] |= 1 << j
        z = q = 0
        for p, s in zip(w, X, strict=True):
            b, v = reach(p, s)
            q += b
            z |= v
        # A request outside the union requires at least one expensive owner.
        add = charge(tuple(sorted({providers[j] for j in nonzero(FULL ^ z)})))
        low = q + add
        level[low] += 1
        hist[q, add] += 1
        if low <= cap and keep(a):
            refuse(w, X, cap)
            tests[low, q] += 1
    assert sum(level.values()) == 3**9
    return {
        "parents": w,
        "scaled": weights,
        "tax": tax,
        "symmetry": sym,
        "assigned": [[*k, v] for k, v in sorted(hist.items())],
        "bounds": sorted(level.items()),
        "refused": [[*k, v] for k, v in sorted(tests.items())],
    }


def optional(w, c, m):
    i = next(i for i, p in enumerate(w) if not m & box(p))
    others = w[:i] + w[i + 1 :]
    alone = unique(others)
    assert alone and sum(c) == 48 and c[i] == 1
    # Each role of the extra parent can now be tried separately. Every
    # original parent must meet its private price even after this choice.
    for z in children(w[i]):
        if not any(
            local(p, box(p) & alone & ~z) > cost
            for p, cost in zip(w, c, strict=True)
            if p != w[i]
        ):
            raise AssertionError((w, z))
    return i


def run(times, inputs):
    cap = 48
    free = Counter()
    reps, log = dense()
    hist, passed, rows = lift(reps, cap)
    extra = []
    hard = None
    for i, w, c, m in rows:
        if sum(c) == 39:
            assert hard is None
            hard = prices(w, m, cap)
        elif min(c) == 1:
            optional(w, c, m)
            free[i] += 1
        else:
            X = [m & box(p) for p in w]
            assert all(X)
            z = 0
            for p, x in zip(w, X, strict=True):
                z |= reach(p, x)[1]
            add = charge(
                tuple(
                    sorted(
                        {
                            sum(1 << j for j, p in enumerate(w) if box(p) >> x & 1)
                            for x in nonzero(FULL ^ z)
                        }
                    )
                )
            )
            if sum(c) + add <= cap:
                refuse(w, X, cap)
            extra.append([i, w, c, add])
    assert hard and len(reps) == 6288
    return {
        "worker": log,
        "promoted": hist,
        "restored": passed,
        "difficult": hard,
        "other": extra,
        "optional": sorted(free.items()),
        "lower": cap + 1,
    }
