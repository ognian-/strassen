"""Optimal face revisions when the next insertion has a Boolean label."""

from collections import defaultdict
from time import perf_counter
from zlib import decompress

from ..twentyseven import faces as old
from .common import XXV, XXVI, get


def positions(m):
    while m:
        b = m & -m
        yield b.bit_length() - 1
        m -= b


def csp(d, rows, fixed, gates=(), limit=None):
    # A conditional row is active exactly at its named gate value.
    initial = d.copy()
    for i, x in fixed.items():
        initial[i] &= 1 << x
    todo = [initial]
    visits = 0
    while todo:
        dom = todo.pop()
        visits += 1
        if not all(dom):
            continue
        again = True
        while again:
            again = False
            if limit is not None:
                used = sum(dom[j] == 2 for j in gates)
                if used > limit:
                    break
                if used == limit:
                    for j in gates:
                        if dom[j] == 3:
                            dom[j] = 1
            bad = None
            for i, j, c, gate, rel in rows:
                if c >= 0 and not dom[c] & gate:
                    continue
                a, b = dom[i], dom[j]
                u = w = 0
                for l in positions(a):
                    v = b & rel[l]
                    if v:
                        u |= 1 << l
                        w |= v
                if not u:
                    if c < 0 or dom[c] == gate:
                        break
                    dom[c] ^= gate
                    again = True
                    continue
                if (c < 0 or dom[c] == gate) and (a != u or b != w):
                    dom[i] = u
                    dom[j] = w
                    again = True
                if (c < 0 or dom[c] & -dom[c] == gate) and not (b & -b) & rel[
                    (a & -a).bit_length() - 1
                ]:
                    bad = (c, i, j) if c >= 0 else (i, j)
            else:
                if again:
                    continue
                if bad is None:
                    answer = [(x & -x).bit_length() - 1 for x in dom]
                    assert all(
                        (c >= 0 and 1 << answer[c] != gate)
                        or rel[answer[i]] >> answer[j] & 1
                        for i, j, c, gate, rel in rows
                    )
                    return answer, visits
                x = next(i for i in bad if dom[i].bit_count() > 1)
                for k in reversed(list(positions(dom[x]))):
                    dd = dom.copy()
                    dd[x] = 1 << k
                    todo.append(dd)
            break
    return None, visits


def masks(keys, mode):
    return [((x,) if mode == "low" else tuple(x)) for x in keys[int(mode != "low")]]


def prepare():
    panel = get("faces", XXV)
    prior = get("faces")
    old_choices = get("faces", XXVI)["simultaneous"]
    triples = {tuple(v): [x, y] for v, x, y in prior["triples"]}
    charts = {(i,): r[3:] for i, r in enumerate(panel["types"][:166])}
    pairs = [((i, j), [x, y]) for i, j, m, x, y in panel["answers"] if j < 166]
    charts.update(pairs)
    charts.update(triples)
    extensions = defaultdict(list)
    for t in triples:
        for i, k in enumerate(t):
            extensions[t[:i] + t[i + 1 :]].append(k)
    fixed = {
        p: k
        for (p, _), k in zip(
            pairs, decompress(bytes.fromhex(old_choices["targets"])), strict=True
        )
    }
    return charts, extensions, old_choices["limits"], fixed


def precompute(mode, charts, extensions, limits):
    chart = {i: masks(q, mode) for i, q in charts.items()}

    def price(x, y, hit, final=False):
        vals = old.revision(x, y, hit)
        if mode == "low":
            return vals[0] if final or vals[0] <= 17 else 1000
        if mode == "high":
            return vals[0] if vals[2] <= 30 else 1000
        return vals[0] if all(a <= b for a, b in zip(vals, limits)) else 1000

    def first(p):
        return [
            tuple(
                sum(1 << j for j, y in enumerate(chart[p]) if price(x, y, 1 - l) < 1000)
                for x in chart[i,]
            )
            for l, i in enumerate(p)
        ]

    initial = []
    second = {}
    # Untouched pairs can be issued privately whenever the chosen
    # singleton labels admit a common pair answer.
    for p, candidates in chart.items():
        if len(p) != 2:
            continue
        a, b = first(p)
        if p in extensions:
            second[p] = [a, b, {}]
            for k in extensions[p]:
                q = tuple(sorted((*p, k)))
                second[p][2][k] = tuple(
                    tuple(price(x, y, q.index(k), True) for y in chart[q])
                    for x in candidates
                )
        else:
            rel = tuple(
                sum(
                    1 << j
                    for j, v in enumerate(b)
                    if u & v and (p[0] != p[1] or i == j)
                )
                for i, u in enumerate(a)
            )
            if min(rel) < (1 << len(b)) - 1 and (
                p[0] != p[1] or any(not row >> i & 1 for i, row in enumerate(rel))
            ):
                initial.append((p[0], p[1], -1, 0, rel))
    return chart, initial, second


def instance(bank, adv, cap):
    chart, initial, second = bank
    ids = {}
    domain = []

    def var(key, n):
        if key not in ids:
            ids[key] = len(domain)
            domain.append((1 << n) - 1)
        return ids[key]

    for i in range(166):
        var(("s", i), len(chart[i,]))
    rows = initial.copy()
    gates = {}
    for p, (a, b, edges) in second.items():
        kind = "zero" if len(edges) == 1 or len(chart[p]) == 1 else adv
        copies = list(edges) if kind == "full" else range(1 if kind == "zero" else 2)
        for t in copies:
            i = var(("p", *p, t), len(chart[p]))
            for m, rel in zip(p, (a, b)):
                if min(rel) != domain[i]:
                    rows.append((m, i, -1, 0, rel))
            for k, table in edges.items():
                if kind == "full" and k != t:
                    continue
                q = tuple(sorted((*p, k)))
                j = var(("t", *q), len(chart[q]))
                z = tuple(
                    sum(1 << h for h, r in enumerate(s) if r <= cap) for s in table
                )
                if min(z) == domain[j]:
                    continue
                c = -1
                if kind in ("global", "pair"):
                    key = ("b", k) if kind == "global" else ("b", *p, k)
                    c = var(key, 2)
                    gates[key] = c
                rows.append((i, j, c, 1 << t, z))
    return list(ids), domain, rows, gates


def search(bank, kind, cap):
    _labels, d, rows, gates = instance(bank, kind, cap)
    # A complement of one entire answer rule is merely a renaming.
    symmetry = {}
    if kind == "global" and gates:
        symmetry[next(iter(gates.values()))] = 0
    if kind == "pair":
        for key, j in gates.items():
            symmetry.setdefault(key[1:3], j)
        symmetry = {j: 0 for j in symmetry.values()}
    sol, n = csp(d, rows, symmetry)
    out = {
        "cap": cap,
        "n": len(d),
        "rows": len(rows),
        "visits": n,
        "feasible": sol is not None,
    }
    if sol is not None:
        out["choice"] = bytes(sol).hex()
        out["yes"] = [key[1:] for key, j in gates.items() if sol[j]]
    return out


def evaluate(mode, charts, extensions, limits):
    bank = precompute(mode, charts, extensions, limits)
    result = {}
    for adv in ("full", "zero", "global", "pair"):
        records = []
        for cap in range(16 if mode == "low" else 18, 0, -1):
            v = search(bank, adv, cap)
            records.append(v)
            if not v["feasible"]:
                break
        assert records[0]["feasible"]
        result[adv] = records
    if mode == "low":
        sparse = []
        for kind in ("global", "pair"):
            _labels, d, rows, gates = instance(bank, kind, 14)
            tries = []
            for h in range(7):
                sol, n = csp(d, rows, {}, list(gates.values()), h)
                tries.append(n)
                if sol is not None:
                    break
            assert sol
            sparse.append(
                [
                    kind,
                    tries,
                    [v[1:] for v, j in gates.items() if sol[j]],
                    bytes(sol).hex(),
                ]
            )
        result["sparse"] = sparse
    else:
        result["forced"] = [
            [p, k, g]
            for p, (a, b, rows) in bank[2].items()
            for k, g in rows.items()
            if min(map(min, g)) >= 18
        ]
    return result


def run(times, inputs):
    started = perf_counter()
    charts, extensions, limits, fixed = prepare()
    assert len(extensions) == 1134
    p = 108, 161
    assert charts[p][0] == [67303441, 83968346, 83968810, 83971114]
    check = []
    for j in [59, 80]:
        (y,) = charts[j, 108, 161][0]
        check.append([old.revision((x,), (y,), 0)[0] for x in charts[p][0]])
    assert [min(max(v) for v in zip(*check)), len(charts[p][1])] == [16, 1]
    z = 13, 28, 161
    cost = old.revision(charts[z[:2]][1][fixed[z[:2]]], charts[z][1][0], 2)
    assert cost == (17, 8, 30, 22, 13)
    times["frames"] = perf_counter() - started
    out = {"conflict": check, "extra": cost}
    for mode in ("low", "high", "joint"):
        started = perf_counter()
        out[mode] = evaluate(mode, charts, extensions, limits)
        times[mode] = perf_counter() - started
    return out
