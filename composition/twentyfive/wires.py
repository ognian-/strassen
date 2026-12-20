"""Principal ideals, the six-coordinate star and ordered ratio bounds."""

from collections import Counter
from functools import cache
from itertools import product
from math import comb, prod
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter
import json

from ..campaign24 import ARCHIVE
from ..twentyfour import wires as prev

x = prev.x
w = x.w


def union(top):
    # Principal ideals intersect by bitwise AND. Combine multiplicities
    # immediately, even when the new intersection has appeared before.
    terms = Counter()
    for j in top:
        more = Counter({j: 1})
        for i, k in terms.items():
            more[i & j] -= k
        terms.update(more)
    return sorted((i, k) for i, k in terms.items() if k)


def principal(a, m):
    v = list(a)
    for i in range(m):
        for j in range(1 << m):
            if j >> i & 1:
                v[j] += v[j ^ (1 << i)]
    return v


def unions():
    out = []
    for mask, factored in prev.ideals(5):
        top = [
            j
            for j in range(32)
            if mask >> j & 1
            and all(not mask >> (j | 1 << i) & 1 for i in range(5) if not j >> i & 1)
        ]
        terms = union(top)
        assert all(
            sum(k for j, k in terms if i & j == i) == (mask >> i & 1) for i in range(32)
        )
        out.append((mask, factored, top, terms))
    return out


@cache
def profile(bg, m):
    f = [1]
    for c, r in bg:
        f = w.multiply(f, [1, r - 1, c - r])
    out = []
    n = len(bg) + m
    for j in reversed(range(m + 1)):
        out.append((sum(f), sum(f[: n - j + 1])))
        f = w.multiply(f, [1, 16, 1])
    return out[::-1]


def cells(bg, mults):
    m = len(mults)
    rows = profile(tuple(map(tuple, bg)), m)
    return [
        tuple(
            t * prod(k for i, k in enumerate(mults) if mask >> i & 1)
            for t in rows[mask.bit_count()]
        )
        for mask in range(1 << m)
    ]


def separate(z, m):
    keys = list(product((0, 1), repeat=m))

    def cut(t):
        names = w.ideal({j: a - t * b for j, (a, b) in zip(keys, z)})
        return sorted(int("".join(map(str, j)), 2) for j in names)

    a = cut(2)
    assert a and not cut(3)
    return a


def replay(table, old):
    bank = old["search"]
    checks = []
    for i, line in enumerate(bank["hits"]):
        n, *r = line
        bg = [bank["types"][j] for j in r[5:]]
        z = cells(bg, r[:5])
        p = principal([a - 2 * b for a, b in z], 5)
        sums = []
        for mask, k, top, terms in table:
            cost = sum(v * p[j] for j, v in terms)
            if cost > 0:
                assert not k
                sums.append((mask, cost))
        live = separate(z, 5)
        packed = sum(1 << j for j in live)
        price = max(k for j, k in sums)
        assert (packed, price) in sums
        before = old["replay"][i]
        if isinstance(before, dict):
            assert z == list(map(tuple, before["cells"])) and sorted(sums) == list(
                map(tuple, before["extra"])
            )
        else:
            assert [i, len(sums), dict(sums)[65815], 3] == before
        checks.append((len(sums), price, packed))
    return checks


def scan(old, tmp, end=17):
    ts = old["search"]["types"]
    d = [v for v, k in prev.ideals(5)]
    data = [len(ts), end, len(d), *(t for r in ts for t in r), *d]
    exe = prev.build(tmp, "wires", Path(__file__).parent)
    out = check_output([exe], input=" ".join(map(str, data)), text=True)
    records = []
    hits = []
    for line in out.splitlines():
        if line.startswith("hit"):
            hits.append(list(map(int, line.split()[1:])))
        else:
            rec = list(map(int, line.split()))
            n, num, visits, first, pairs, wins = rec
            assert num == comb(32 + n - 6, 32) and wins == sum(r[0] == n for r in hits)
            records.append(rec)
    return dict(types=ts, records=records, hits=hits)


def regions(values, margin, sums):
    # Every failing ideal contains the star by the off-coordinate tests.
    # All higher cells cost strictly positive margin. Scan them in numeric
    # order so all required faces are decided before any new cell.
    nodes = [j for j in range(1, 64) if j & (j - 1)]
    parents = [sum(1 << (j ^ i) for i in [1, 2, 4, 8, 16, 32] if j & i) for j in nodes]
    edges = [(j, p) for j, p in zip(nodes, parents) if margin + values[j] > 0]
    star = 1 + sum(1 << (1 << i) for i in range(6))
    counts = Counter()
    smallest = margin
    wide = star

    def visit(live, rem, nextid):
        nonlocal smallest, wide
        counts[live.bit_count()] += 1
        members = live
        top = []
        while members:
            j = (members & -members).bit_length() - 1
            members &= members - 1
            if not any(live >> (j | v) & 1 for v in (1, 2, 4, 8, 16, 32) if not j & v):
                top.append(j)
        assert sum(k * sums[j] for j, k in union(top)) == rem
        smallest = min(smallest, rem)
        if live.bit_count() > wide.bit_count():
            wide = live
        for k in range(nextid, len(edges)):
            j, p = edges[k]
            if live & p == p and rem + values[j] > 0:
                visit(live | (1 << j), rem + values[j], k + 1)

    visit(star, margin, 0)
    top = [
        j
        for j in range(64)
        if wide >> j & 1
        and not any(wide >> (j | v) & 1 for v in (1, 2, 4, 8, 16, 32) if not j & v)
    ]
    assert (
        sum(k * sums[j] for j, k in union(top))
        == sum(v for j, v in enumerate(values) if wide >> j & 1)
        > 0
    )
    return [[counts[k] for k in range(7, max(counts) + 1)], smallest, top]


def verify(search, seeds, table):
    results = []
    detailed = []
    families = []
    for i, line in enumerate(search["hits"]):
        n, *r = line
        bg = [search["types"][j] for j in r[6:]]
        z = cells(bg, r[:6])
        live = separate(z, 6)
        top = [1 << i for i in range(6)]
        assert set(live) == {0, *top}
        values = [a - 2 * b for a, b in z]
        assert all(v < 0 for j, v in enumerate(values) if j.bit_count() >= 2)
        sums = principal(values, 6)
        margin = sum(k * sums[j] for j, k in union(top))
        assert margin == sum(values[j] for j in live) > 0
        # Maximal factored excess via principal unions, using negativity
        # on all faces of degree >=2.
        bounds = []
        for j in top:
            a = [u for u in top if u != j]
            off = union(a)
            gains = [u | j for u in a if values[u] + values[u | j] > 0]
            free = union(gains or [j])
            bounds.extend([sum(k * sums[v] for v, k in terms) for terms in (off, free)])
        assert max(bounds) <= 0
        count = sum(values[u | v] + margin > 0 for u in top for v in top if u < v)
        results.append([margin, max(bounds), count])
        families.append(regions(values, margin, sums))
        if i and (count != 15 or len(detailed) > 1):
            continue
        whole = [(*a, 0) for a in bg] + [(18, 17, k) for k in r[:6]]
        shapes = [seeds[a] for a in whole]
        assert w.price([x.partition(p) for p in shapes], n) == 3
        # Independently replay both extensions of every five-dimensional
        # ideal as a union, including singleton and whole-space comparisons.
        for j in range(6):

            def promote(v):
                return (v & ((1 << j) - 1)) | ((v >> j) << (j + 1))

            for h in (0, 1):
                best = max(
                    sum(t * sums[promote(v) | (h << j)] for v, t in terms)
                    for _, _, _, terms in table
                )
                assert best == bounds[2 * j + h]
        flow = w.mixed([(*a, 1) for a in whole], n)
        assert flow["price"] == 3 and flow["box"] == 2
        detailed.append(
            dict(
                index=i,
                cells=z,
                flow=flow,
                shapes=shapes,
                allbounds=bounds,
                union=union(top),
            )
        )
    return dict(checks=results, detailed=detailed, families=families)


def mixed(seeds, tmp):
    menu = Counter()
    for c, r, k in seeds:
        if k:
            menu[c - r, r - 1] = max(k, menu[c - r, r - 1])
    terms = sorted((*key, t) for key, t in menu.items())
    exe = prev.build(tmp, "sections", Path(__file__).parent)
    src = " ".join(str(a) for row in terms for a in row)
    data = check_output([exe], input=src, text=True).splitlines()
    out = [list(map(int, r.split())) for r in data]
    assert len(out) == comb(18, 7) - sum(
        comb(t + 6, 7) for t in Counter(c for c, r, k in terms).values()
    )
    return dict(types=terms, rows=out, failures=sum(len(t) > 9 for t in out))


def run(times, inputs):
    seeds = x.menu()
    old = json.loads((ARCHIVE / "wires.json").read_text())
    t = perf_counter()
    table = unions()
    controls = replay(table, old)
    times["union"] = perf_counter() - t
    with TemporaryDirectory(prefix="xxv-math-") as tmp:
        t = perf_counter()
        search = scan(old, tmp)
        times["star"] = perf_counter() - t
        t = perf_counter()
        report = verify(search, seeds, table)
        times["flow"] = perf_counter() - t
        t = perf_counter()
        seven = mixed(seeds, tmp)
        times["ratios"] = perf_counter() - t
    return dict(
        union=dict(
            ideals=len(table),
            terms=sum(len(z) for _, _, _, z in table),
            checks=controls,
        ),
        search=search,
        replay=report,
        seven=seven,
    )
