"""Minimum number and order of ternary Hasse probes for a sender optimum."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from . import _sender as se
from .shortclasses import tail
from .visibility import pascal


def fibres(w, M):
    # Keep one representative of each distinct equality partition.
    D = {}
    data = M[list(w.values())]
    for i, ls in enumerate(data.T):
        if not ls.any():
            continue
        a, b = [sum(1 << j for j, x in enumerate(ls) if x == r) for r in (1, 2)]
        key = tuple(sorted(x for x in (a, b, (2**20 - 1) ^ a ^ b) if x))
        if len(key) > 1:
            D.setdefault(key, i)
    return {i: tuple(map(int, data[:, i])) for i in D.values()}


def cover(g, features, cuts, depth, limit):
    # Obligations are graph edges and all pairs crossing a required short cut.
    # This first filter is only necessary. A two-colour tail is checked below.
    edges = [
        (i, j)
        for i, j in combinations(range(20), 2)
        if se.MESSAGES[j] in g[se.MESSAGES[i]]
        or any((m >> i ^ m >> j) & 1 for m in cuts)
    ]
    reject = []
    selectors = [i for i in features if i <= limit]
    for i in selectors:
        q = features[i]
        reject.append(sum(1 << k for k, (a, b) in enumerate(edges) if q[a] == q[b]))
    allow = [
        sum(1 << j for j, r in enumerate(reject) if not r >> k & 1)
        for k in range(len(edges))
    ]
    B = [{u for j, u in enumerate(se.MESSAGES) if m >> j & 1} for m in cuts]
    ceiling = len(selectors)
    best = None
    checks = 0
    for picked in combinations(range(len(selectors)), depth - 1):
        if picked and picked[-1] >= ceiling - 1:
            continue
        miss = (1 << len(edges)) - 1
        for i in picked:
            miss &= reject[i]
        live = (1 << ceiling) - (1 << (picked[-1] + 1) if picked else 1)
        while miss and live:
            x = miss & -miss
            live &= allow[x.bit_length() - 1]
            miss -= x
        while live:
            bit = live & -live
            live -= bit
            index = bit.bit_length() - 1
            q = [selectors[j] for j in (*picked, index)]
            val = dict(
                zip(
                    se.MESSAGES,
                    (
                        sum(3**r * a for r, a in enumerate(v))
                        for v in zip(*(features[j] for j in q), strict=True)
                    ),
                    strict=True,
                )
            )
            tests = [tail(val, g, 3 ** len(q), z) for z in B]
            checks += 1
            if all(tests):
                # Search for an attaining code of strictly smaller maximum order.
                best = (q, tests)
                ceiling = index
                break
    return checks, best


def census(lines):
    cases = {}
    for line in lines:
        s, k, b = line.split()
        m = int(k)
        if b != "1":
            continue
        trade = [sum(z[j] for j in range(20) if m >> j & 1) for z in se.TRADES]
        if m.bit_count() == 10 or max(map(abs, trade)) == 4:
            cases.setdefault(s, {}).setdefault(m.bit_count(), []).append(m)
    return cases


def run(times, inputs):
    with TemporaryDirectory() as td:
        path = Path(td) / "short"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("shortclasses.cpp"),
                "-o",
                path,
            ]
        )
        txt = check_output([path])
    cases = census(txt.decode().splitlines()[:-1])
    M = pascal(3)
    tried = Counter()
    best = {}
    count = Counter()
    tests = Counter()
    for s, indices in cases.items():
        w, _, g = se.channel(s)
        bank = fibres(w, M)
        for size, options in indices.items():
            for m in options:
                tasks = [("uniform" if size == 10 else "slope", [m])]
                if size == 9:
                    assert int(f"{m:020b}"[::-1], 2) in options
                    if m < max(options):
                        tasks.append(("both", sorted(options)))
                        if 10 in indices:
                            tasks.append(("all", indices[10] + sorted(options)))
                for name, targets in tasks:
                    count[name] += 1
                    for length in (1, 2, 3):
                        key = name + str(length)
                        limit = (
                            best[name][1]
                            if name in best and length == best[name][0]
                            else 2047
                        )
                        if name in best and length > best[name][0]:
                            break
                        qty, hit = cover(g, bank, targets, length, limit)
                        tests[key] += qty
                        tried[key] += 1
                        if hit:
                            orders, codes = hit
                            row = (length, max(orders), orders, s, targets, codes)
                            best[name] = min(row, best.get(name, row))
                            break
    assert count["uniform"] == 56 and count["slope"] == 20
    # Training and signal outputs are distinct. Charge each order on each source.
    for name, (_, _, orders, s, masks, codes) in best.items():
        w, rows, g = se.channel(s)
        for mask, code in zip(masks, codes, strict=True):
            address = {i: tuple(int(M[w[i], d]) for d in orders) for i in se.MESSAGES}
            labels = dict(zip(se.MESSAGES, code, strict=True))
            assert all(len({labels[v] for v in r}) == len(r) for r in rows.values())
            assert len(set(address.values())) == len(
                set(zip(address.values(), labels.values(), strict=True))
            )
            assert {u for i, u in enumerate(se.MESSAGES) if mask >> i & 1} == {
                u for u in se.MESSAGES if labels[u] == "0"
            }
    _, _, orders, s, masks, codes = best["all"]
    trade = [sum(row[j] for j in range(20) if masks[-1] >> j & 1) for row in se.TRADES]
    t = next(i for i in se.relabel() if (1 if i > 0 else -1) * trade[abs(i) - 1] == 4)
    actual = se.labelled(s, t)
    w, rows, _ = se.channel(actual)
    named = []
    z = se.trade(se.PROBE)
    for code in codes:
        c = {
            sum(1 << se.relabel()[t][j] for j in range(6) if u >> j & 1): x
            for u, x in zip(se.MESSAGES, code, strict=True)
        }
        assert all(len({c[m] for m in row}) == len(row) for row in rows.values())
        assert len({tuple(M[w[m], j] for j in orders) for m in w}) == len(
            {(tuple(M[w[m], j] for j in orders), c[m]) for m in w}
        )
        named.append(
            [
                "".join(c[m] for m in se.MESSAGES),
                sum(x for x, m in zip(z, se.MESSAGES, strict=True) if c[m] == "0"),
            ]
        )
    assert [r[1] for r in named] == [0, -4, 4]
    first = []
    for j in sorted({3, *orders}):
        f = [int(M[w[m], j]) for m in se.MESSAGES]
        first.append([j, sum(f), sum(a * b for a, b in zip(z, f, strict=True))])
    return {
        "actual": [actual, named, first],
        "digest": sha256(txt).hexdigest(),
        "classes": dict(count),
        "tries": dict(tried),
        "contractions": dict(tests),
        "best": best,
    }
