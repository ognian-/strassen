"""Eight interacting coloop positions and all their failing ideals."""

from collections import Counter
import json
from math import comb
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter
from ..twentyfive import wires as prior
from .common import get, HERE, XXV
from ..twentysix import wires as old


def scan(types, tmp, end=18):
    data = [len(types), end, *(t for r in types for t in r)]
    exe = prior.prev.build(tmp, "wires", HERE)
    out = check_output([exe], input=" ".join(map(str, data)), text=True)
    records = []
    hits = []
    for line in out.splitlines():
        if line.startswith("hit"):
            hits.append(list(map(int, line.split()[1:])))
        else:
            assert not line.startswith("flow")
            rec = list(map(int, line.split()))
            n, num, visits, first, pairs, wins = rec
            assert num == comb(32 + n - 8, 32) and wins == sum(r[0] == n for r in hits)
            records.append(rec)
    return dict(types=types, records=records, hits=hits)


BITS = tuple(1 << j for j in range(8))
TOP = [
    (j, sum(1 << (j ^ i) for i in BITS if j & i)) for j in range(1, 256) if j & (j - 1)
]
STAR = 1 + sum(1 << j for j in BITS)


def antichain(mask):
    return [
        j
        for j in range(256)
        if mask >> j & 1 and not any(mask >> (j | v) & 1 for v in BITS if not j & v)
    ]


def families(values, margin):
    # No failing ideal can omit a singleton since then it is factored.
    # After the forced star, every extension subtracts positive weight.
    choices = [(j, s) for j, s in TOP if margin + values[j] > 0]
    counts = Counter()
    best = STAR
    least = margin

    def visit(live, rem, k):
        nonlocal best, least
        counts[live.bit_count()] += 1
        if live.bit_count() > best.bit_count():
            best = live
        least = min(least, rem)
        for t in range(k, len(choices)):
            j, s = choices[t]
            if live & s == s and rem + values[j] > 0:
                visit(live | 1 << j, rem + values[j], t + 1)

    visit(STAR, margin, 0)
    top = antichain(best)
    coeff = prior.union(top)
    sums = prior.principal(values, 8)
    assert (
        sum(a * sums[j] for j, a in coeff)
        == sum(q for j, q in enumerate(values) if best >> j & 1)
        > 0
    )
    return [[counts[j] for j in range(9, max(counts) + 1)], least, top]


def check(table, seeds):
    out = []
    detail = []
    seen = set()
    for i, rec in enumerate(table["hits"]):
        n, *r = rec
        bg = [table["types"][k] for k in r[8:]]
        z = prior.cells(bg, r[:8])
        live = prior.separate(z, 8)
        assert sorted(live) == [0, *BITS]
        excess = [a - 2 * b for a, b in z]
        assert all(excess[j] < 0 for j, s in TOP)
        # Exact best excess on each of the sixteen extensions.
        bound = []
        for j in BITS:
            a = [u for u in BITS if u != j]
            off = excess[0] + sum(max(0, excess[u]) for u in a)
            free = (
                excess[0]
                + excess[j]
                + sum(max(0, excess[u] + excess[u | j]) for u in a)
            )
            bound.extend([off, free])
        margin = sum(excess[j] for j in live)
        assert margin > 0 >= max(bound)
        f = families(excess, margin)
        out.append([margin, max(bound), *f])
        key = n, len(f[0]) > 1
        if key in seen:
            continue
        seen.add(key)
        whole = [(*a, 0) for a in bg] + [(18, 17, k) for k in r[:8]]
        shapes = [seeds[a] for a in whole]
        assert prior.w.price([prior.x.partition(y) for y in shapes], n) == 3
        flow = prior.w.mixed([(*a, 1) for a in whole], n)
        assert flow["price"] == 3 and flow["box"] == 2
        detail.append(dict(index=i, cells=z, bounds=bound, flow=flow, shapes=shapes))
    return dict(rows=out, detailed=detail)


def mixed(tmp):
    terms = get("wires", XXV)["seven"]["types"]
    exe = prior.prev.build(tmp, "sections", HERE)
    data = " ".join(str(a) for r in terms for a in r)
    out = [
        list(map(int, q.split()))
        for q in check_output([exe], input=data, text=True).splitlines()
    ]
    assert len(out) == comb(19, 8) - sum(
        comb(t + 7, 8) for t in Counter(c for c, r, k in terms).values()
    )
    assert len(set(tuple(r[:8]) for r in out)) == len(out)
    unresolved = [r for r in out if len(r) > 10]
    return dict(
        types=terms,
        rows=out,
        failures=unresolved,
        accepted=[sum(r[j] for r in out) for j in (8, 9)],
    )


def run(times, inputs):
    seeds = prior.x.menu()
    before = get("wires")
    start = perf_counter()
    prev = old.check(before["search"], seeds)
    assert json.loads(json.dumps(prev)) == before["replay"]
    times["seven"] = perf_counter() - start
    with TemporaryDirectory(prefix="xxvii-math-") as tmp:
        start = perf_counter()
        other = mixed(tmp)
        times["mixed"] = perf_counter() - start
        start = perf_counter()
        search = scan(before["search"]["types"], tmp)
        if not search["hits"]:
            search = scan(before["search"]["types"], tmp, 19)
        times["eight"] = perf_counter() - start
    start = perf_counter()
    result = check(search, seeds)
    times["proofs"] = perf_counter() - start
    hist = Counter()
    for _, _, x, _, _ in result["rows"]:
        hist.update(dict(enumerate(x, 9)))
    return dict(
        search=search,
        replay=result,
        counts=sorted(hist.items()),
        mixed=other,
        prior=[len(prev["rows"]), sum(sum(q[2]) for q in prev["rows"])],
    )
