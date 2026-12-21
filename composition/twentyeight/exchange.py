"""First-return prices through a prescribed minimizing tree."""

import json
from collections import Counter
from functools import lru_cache
from heapq import heappop, heappush
from itertools import pairwise
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..nine.matrix import build
from ..twentyseven import exchange as old
from .common import HERE, get


def blocks(tag):
    push, read = old.old.pair(*old.signatures()[tag])
    raw = []
    size = 1
    while len(raw) < size:
        i = len(raw)
        x, y = read(i)
        raw.append([x - y, *(push(i, t) for t in (0, 1, 2))])
        size = max(size, 1 + max(raw[-1][1:]))
    labels = [v[0] for v in raw]
    while True:
        index = {}
        fresh = [
            index.setdefault((labels[i], *(labels[q] for q in row[1:])), len(index))
            for i, row in enumerate(raw)
        ]
        if fresh == labels:
            break
        labels = fresh
    table = [None] * len(index)
    for j, row in enumerate(raw):
        q = labels[j]
        v = [row[0], *(labels[k] for k in row[1:])]
        assert table[q] in (None, v)
        table[q] = v
    return table, {
        "count": len(raw),
        "sizes": sorted(Counter(labels).values()),
        "reduced": len(table),
        "outputs": sorted(Counter(v[0] for v in table).items()),
    }


def jobs():
    cases = {}
    for (side, n), vs in old.catalog().items():
        for j, v in enumerate(vs):
            for goal in v["goals"]:
                if goal == v["root"]:
                    continue
                for c in range(2):
                    cases.setdefault((side, j, c, goal), []).append(n)
    return cases


def graph(case):
    side, j, _c, _goal = case
    return old.catalog()[side, jobs()[case][0]][j]


def data(case):
    _side, j, c, target = case
    v = graph(case)
    out = [f"{v['root']} {target} {len(v['charges'])}"]
    for (a, b), cost in sorted(v["charges"].items()):
        # Reload is the price of newly installed rule tables.
        raw = records_by_placement(j)
        common = shapes()
        reload = sum(raw[x] for x in common[b] - common[a])
        mix = cost - reload - 1
        assert mix in (0, 1, 2)
        d = old.old.ALPHABET.index(v["labels"][a, b][c])
        out.append(f"{a} {b} {d} {reload} {mix} {cost}")
    return "\n".join(out)


@lru_cache(None)
def shapes():
    return old.p.graph()[0]


@lru_cache(None)
def records_by_placement(i):
    return {(a, b): k for a, b, k in old.get("paths", old.XXV)["records"][i]["tables"]}


def inputs(tables, cases):
    raw = [str(len(tables))]
    configs = [data(k) for k in cases]
    for tab in tables:
        raw.append(f"{len(tab)} {len(cases)}")
        raw.extend(" ".join(map(str, v)) for v in tab)
        raw.extend(configs)
    return "\n".join(raw) + "\n"


def edges(case):
    vs = graph(case)
    p = records_by_placement(case[1])
    s = shapes()
    for (a, b), cost in sorted(vs["charges"].items()):
        z = sum(p[x] for x in s[b] - s[a])
        yield a, b, (cost, 1, z)


def travel(case, w):
    v = graph(case)
    tables = records_by_placement(case[1])
    nodes = shapes()
    raw = sum(sum(tables[t] for t in nodes[j] - nodes[i]) for i, j in pairwise(w))
    fee = sum(v["charges"][e] for e in pairwise(w))
    rotations = len(w) - 1
    return [fee, rotations, raw, fee - rotations - raw]


def direct(case, metric):
    # Independent unrestricted simultaneous search on the small gap pair.
    v = graph(case)
    root = v["root"]
    goal = case[3]
    adj = [[] for i in range(858)]
    back = [[] for i in range(858)]
    for i, j, fees in edges(case):
        for state in (i, i + 429):
            if state in (goal, root + 429):
                continue
            u = j + 429 * int(state >= 429 or j == goal)
            if u == root:
                continue
            e = fees[metric]
            adj[state].append((u, e, v["labels"][i, j][case[2]]))
            back[u].append((state, e))
    low = [100000] * 858
    low[root + 429] = 0
    queue = [(0, root + 429)]
    while queue:
        d, y = heappop(queue)
        if d != low[y]:
            continue
        for u, w in back[y]:
            if d + w < low[u]:
                low[u] = d + w
                heappush(queue, (d + w, u))
    start, step, read = old.machine("gap")
    here = root, start
    queue = [(low[root], 0, root, start)]
    seen = {here: [0, 1, (root,)]}
    result = [None, None]
    work = 0
    while queue:
        estimate, d, u, s = heappop(queue)
        if result[1] and estimate > result[1][0]:
            break
        best, n, w = seen[u, s]
        if d != best:
            continue
        work += 1
        if u == root + 429:
            for j, success in enumerate(old.selections(read(s))):
                if success and not result[j]:
                    result[j] = [d, 1, 0, 0, w]
                if success and result[j][0] == d:
                    result[j][2] += n
            continue
        for y, c, letter in adj[u]:
            v1 = step(s, letter)
            k = y, v1
            if k not in seen or d + c < seen[k][0]:
                heappush(queue, (d + c + low[y], d + c, y, v1))
                seen[k] = [d + c, n, (*w, y % 429)]
            elif d + c == seen[k][0]:
                seen[k][1] += n
    assert all(result)
    return low[root], [*result, work, len(seen)]


def unpack(line):
    f = iter(map(int, line.split()))
    low = next(f)
    assert low >= 0
    results = []
    for i in range(2):
        price, iterations, ties, memo, n = (next(f) for j in range(5))
        results.append([price, iterations, ties, memo, [next(f) for j in range(n)]])
    assert results[0][0] == low
    return [*results, *f]


def verify(case, tag, cost, result):
    v = graph(case)
    for k, item in enumerate(result[:2]):
        w = item[4]
        assert v["root"] == w[0] == w[-1] and v["root"] not in w[1:-1] and case[3] in w
        bill = travel(case, w)
        assert bill[cost] == item[0]
        word = old.spelling(v, w, case[2])
        obs = old.reading(tag, word)
        assert old.selections(obs)[k]
        if tag == "late2":
            for j in ("late3", "late4"):
                r = old.reading(j, word)
                assert [a - b for a, b in zip(obs, obs[9:])] == [
                    a - b for a, b in zip(r, r[9:])
                ]
        item.extend([bill, word, obs])


def run(times, archive):
    started = perf_counter()
    before = get("exchange")
    control = old.run({}, archive)
    assert json.loads(json.dumps(control)) == before
    times["XXVII"] = perf_counter() - started
    started = perf_counter()
    tables = []
    reports = []
    for j in range(1, 5):
        d, r = blocks(f"late{j}")
        tables.append(d)
        reports.append(r)
    assert tables[1] == tables[2] == tables[3]
    cases = jobs()
    times["automata"] = perf_counter() - started
    started = perf_counter()
    with TemporaryDirectory() as d:
        raw = check_output(
            [build(d, "exchange", HERE)], input=inputs(tables[:2], cases), text=True
        )
    by = iter(raw.splitlines())
    results = {k: {} for k in cases}
    for t in (1, 2):
        for k in cases:
            results[k][f"late{t}"] = [unpack(next(by)) for metric in range(3)]
    assert next(by, None) is None
    times["late"] = perf_counter() - started
    started = perf_counter()
    rows = []
    for k, r in results.items():
        data_ = [direct(k, i) for i in range(3)]
        base = [q for q, w in data_]
        r["gap"] = [w for q, w in data_]
        v = graph(k)
        obs = [travel(k, w) for h, w in v["trips"] if h and k[3] in w]
        assert min(x[0] for x in obs) == base[0]
        for tag, z in r.items():
            for i, series in enumerate(z):
                verify(k, tag, i, series)
                assert series[0][0] >= base[i]
        rows.append(
            {
                "case": k,
                "repetitions": cases[k],
                "base": base,
                "tight": sorted(Counter(map(tuple, obs)).items()),
                "targets": r,
            }
        )
    times["check"] = perf_counter() - started
    return {"blocks": reports, "rows": rows, "previous": before["summary"]}
