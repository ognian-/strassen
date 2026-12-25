"""Stock at arbitrary depth. Original witness and selector replay."""

from collections import Counter, defaultdict
from itertools import combinations
from os import getenv
from pathlib import Path
from subprocess import check_output
from subprocess import run as compile_cpp
from tempfile import TemporaryDirectory

from ..fiftytwo._canonical import verify
from ..fortythree import stock
from ._blocked import audit as blocked
from ._dates import forecast, local, trade
from ._inventory import Language, sparse, step, target
from .common import old


def calendar(lang, words):
    # Rebuild every possible close time from actual column legality.
    history = old("stock_history")
    names = {
        str(sparse(v)): v
        for U, _, _, _, _ in words
        for op in U
        for side in op
        for v in side
    }
    donor = names[str(history["donor"])]
    family = [
        b for b in lang.returns(donor) if list(map(sparse, b)) in history["splits"]
    ]
    assert len(family) == len(history["splits"]) == 41
    count = Counter()
    stats = Counter()
    no_space = Counter()
    for T, k, stop, pair, v in words:

        def score(X, j, T=T, k=k):
            h = lang.live
            peak = len(h)
            for i, op in enumerate(T):
                if i == k or i == j:
                    h = step(h, X if i == k else X[::-1])
                    if not h:
                        return None
                    peak = max(peak, len(h))
                h = step(h, op)
                if not h:
                    return None
                peak = max(peak, len(h))
            return peak

        X = pair, (v,)
        A = {j: p for j in range(k + 1, len(T)) if (p := score(X, j))}
        a = min(A)
        b = max(A)
        assert k == 5 and a >= 7 and b == stop and set(A) == set(range(a, b + 1))
        count[a, b] += 1
        for d, p in A.items():
            W, H = forecast(a, b, d)
            assert W == p
            assert {score(((donor,), B), d) for B in family} == {H}
            stats[45, W] += 1
            stats[44, H] += 41
        if b == 15:
            h = lang.live
            for idx, op in enumerate(T[:b]):
                if idx == k:
                    h = step(h, X)
                h = step(h, op)
            assert len(h) == 31 and not h.issuperset(T[b][0])
            avoid = lang.protected | set(T[b][0]) | {v}
            joins = [
                z
                for x, y in combinations(sorted(h - avoid), 2)
                for z in stock.s.joins(x, y)
                if step(h, z)
            ]
            assert not joins
            no_space[b] += 1
    assert count == Counter({(a, b): 2 for a in range(7, 16) for b in range(a, 16)})
    assert sorted(stats.items()) == [(tuple(x), y) for x, y in history["peaks"]]
    return {
        "intervals": sorted(count.items()),
        "peaks": sorted(stats.items()),
        "menus": trade(),
        "vertices": local(),
        "forced": sorted(no_space.items()),
    }


def build(tmp, name):
    f = Path(__file__).with_name(name + ".cpp")
    out = str(Path(tmp) / name)
    control = ["-DUNFILTERED"] if name == "pairs" and getenv("STOCK_UNFILTERED") else []
    compile_cpp(
        ["g++", "-std=c++20", "-O3", "-Wall", *control, str(f), "-o", out], check=True
    )
    return out


def cycles(lang, T, k, j, pair, v, h):
    # Explicit exact-endpoint loop inside the first outstanding loan.
    A, B, C, D = ((-3, 4), (1, 3), (-1, 7), (1, 2))

    def t(X):
        return v[:2] + (tuple(int(i in X) - int(-i in X) for i in range(1, 10)),)

    ops = [(k, pair, (v,))]
    for a, b, x, y in [
        (A, B, (-2, 4), D),
        (C, D, (-1, 2), (1, 7)),
        ((-1, 2), (-2, 4), (-1, 3), A),
        ((-1, 3), (1, 7), C, B),
    ]:
        (Z,) = stock.s.joins(t(a), t(b))
        ops.extend([(j, *Z), (j, Z[1], tuple(sorted((t(x), t(y)))))])
    ops.append((j, (v,), pair))
    return ops


def physical(bank, selector, routes):
    results = []
    for endpoint, W in sorted(routes.items(), key=lambda z: sorted(z[0])):
        V = sorted(
            set(bank.live) | {v for w in W for op in w for side in op for v in side}
        )
        idx = {v: i for i, v in enumerate(V)}

        def key(side, idx=idx):
            return tuple(sorted(idx[v] for v in side))

        words = {tuple((key(a), key(b)) for a, b in w): [mode] for w, mode in W.items()}
        results.append(
            verify(bank, selector, words, V, key(endpoint), every_single=False)
        )
    return results


def examine(tmp, cases, lang, bank, selector):
    work = build(tmp, "pairs")
    totals = Counter()
    logs = []
    routes = defaultdict(dict)
    changes = Counter()
    peaks = Counter()
    for j in range(7, 16):
        group = [q for q in cases if q[2] == 5 and q[3] == j]
        assert (
            len({(tuple(T[j:]), pair, v, h) for _, T, k, _, pair, v, h in group}) == 1
        )
        label, T, k, _, pair, v, h = group[0]
        if j == 8:
            w, out, p, perm, _ = lang.replay(T, k, cycles(lang, T, k, j, pair, v, h))
            assert not perm and p == 31 and out == target(lang.live, T)
            routes[out][w] = (5, j)
        rows = iter(
            check_output([work], input=lang.dump(T, k, pair, v), text=True).splitlines()
        )
        paths = orders = 0
        log = []
        for row in rows:
            mode, *data = row.split()
            nums = list(map(int, data))
            if mode == "path":
                depth, tag = nums
                assert (depth, tag) == (8, 2)
                ops = list(
                    lang.decodeorder(
                        [list(map(int, next(rows).split())) for i in range(depth)]
                    )
                )
                paths += 1
                for _, U, k, _, pair, v, h in group:
                    w, out, p, perm, _ = lang.replay(U, k, ops)
                    goal = target(lang.live, U)
                    assert not perm and goal != out
                    assert p <= 32
                    changes[tuple(sorted(goal - out)), tuple(sorted(out - goal))] += 1
                    peaks[p] += 1
                    assert w not in routes[out]
                    routes[out][w] = (4, j)
            elif mode == "orders":
                depth, same, closed, diff = nums
                assert closed == 0
                orders += diff
                totals[depth, 0] += same * len(group)
                totals[depth, 1] += diff * len(group)
                log.append([depth, same, diff])
            else:
                assert mode == "visits"
                log.append(nums)
        assert paths == orders
        logs.append([label, j, len(group), log[:4], log[4:]])
    assert [totals[r, 0] for r in (1, 2, 3)] == [90, 3788, 192164]
    return {
        "classes": logs,
        "orders": sorted(totals.items()),
        "changes": [
            [list(map(sparse, a)), list(map(sparse, b)), n]
            for (a, b), n in changes.items()
        ],
        "peaks": sorted(peaks.items()),
        "verified": physical(bank, selector, routes),
    }


def run(times, inputs):
    result = {}
    words = []

    def visit(T, k, bank, near):
        words.append((tuple(T), k))

    def audit(bank, near, selector):
        lang = Language(bank.live, bank.sealed | {bank.G, bank.Z}, near)
        cases = [
            (idx, T, k, *x)
            for idx, (T, k) in enumerate(words)
            for x in lang.openings(T, k)
        ]
        assert len(words) == 594 and Counter(q[2] for q in cases) == {1: 45, 5: 90}
        result["dates"] = calendar(
            lang, [(T, k, j, pair, v) for _, T, k, j, pair, v, h in cases if k == 5]
        )
        with TemporaryDirectory() as tmp:
            result["blocked"] = blocked(
                build(tmp, "checkpoints"),
                [q for q in cases if q[2] == 1],
                lang,
                bank,
                selector,
            )
            result["pairs"] = examine(tmp, cases, lang, bank, selector)

    stock.run(times, inputs, visit, normalize=True, audit=audit)
    return result
