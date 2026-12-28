"""Where does a signed program first leave its old alphabet?"""

import json
from collections import Counter, defaultdict
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ._outstock import board, fringe, params, pen, s


def pair(entry, S):
    v = sorted(set(entry[:3]) - S)
    assert 1 <= len(v) <= 2
    return tuple(v if len(v) == 2 else [0, *v])


def graph(edges):
    g = defaultdict(set)
    for x, y in edges:
        assert x < y
        g[x].add(y)
        g[y].add(x)
    return g


def parity(g):
    color = {}
    data = []
    for r in sorted(g):
        if r in color:
            continue
        color[r] = 0
        q = [r]
        for x in q:
            for y in sorted(g[x]):
                v = 1 - color[x]
                if y in color and color[y] != v:
                    return None
                if y not in color:
                    q.append(y)
                    color[y] = v
        data.append(len(q))
    return color, data


def summary(edges):
    g = graph(edges)
    n = len(g)
    triangles = sorted(
        (x, y, z) for x in g for y in g[x] if x < y for z in g[x] & g[y] if y < z
    )
    unmarked = graph([(x, y) for x, y in edges if x])
    c, data = parity(unmarked)
    # First bit tests odd weight. Second bit is a side in each
    # bipartite component left after deleting the distinguished address.
    for x, y in edges:
        assert not x or c[x] != c[y]
    fit = parity(g)
    out = {
        "vertices": n,
        "edges": len(set(edges)),
        "components_without_anchor": len(data),
        "triangles": triangles,
        "bits": int(bool(edges)) + int(fit is None),
    }
    if fit:
        out["components"] = len(fit[1])
    return out


def agenda(P, W, S, raw):
    """Test both directions of a two-action excursion at every date."""
    _, protected, T = P
    trace = s.history(*P, W)
    visits = defaultdict(list)
    for j, (k, stock, D) in enumerate(trace["slots"]):
        if not j or k == 16:
            continue
        h = set(stock)
        debt = set(D)
        want = set(s.sides(T[k])[0])
        cols = set(map(s.column, h))
        for a, b, u, op in raw:
            if a in protected or b in protected:
                continue
            if a in want or b in want or a in debt or b in debt:
                continue
            if op == 1:
                if want <= h:
                    continue
                if a not in h or b not in h or s.column(u) in cols:
                    continue
                g = (h - {a, b}) | {u}
            else:
                if (
                    u not in h
                    or u not in debt
                    or s.column(a) in cols
                    or s.column(b) in cols
                ):
                    continue
                g = (h - {u}) | {a, b}
            # No greedy advance may intervene. At an opening the
            # two inputs of the inverse are the removed old columns.
            if want <= g:
                if op < 0:
                    continue
                assert len(want - (g - {u})) == 1 and u in want
                if all(
                    s.column(x) not in set(map(s.column, g - want))
                    for x in s.sides(T[k])[1]
                ):
                    continue
            visits[a, b, u, op].append(j)
    return visits


def witnesses(P, W, S, visits, edges):
    selected = []
    for xy in edges:
        r = min(
            (v[0], entry) for entry, v in visits.items() if pair(entry, S) == tuple(xy)
        )
        index, (a, b, u, op) = r
        k = W[index][0]
        extra = [[k, 2, a, b, u], [k, 1, u, a, b]]
        if op < 0:
            extra.reverse()
        word = W[:index] + extra + W[index:]
        assert not s.ledger(word)
        history = s.history(*P, word, closed={index: index + 2})
        assert history["peak"] == 31
        selected.append([index, extra])
    return selected


def service(P, W, S, visits, triangle):
    """Offer one of three addresses on the same fixed word.

    Each paid excursion is an adjacent move and inverse. Insertion
    times are slots in W. Disclosure uses the actual paid action count.
    """
    _, x, y = triangle
    choices = [(0, x), (0, y), (x, y)]
    slots = [set() for _ in range(3)]
    for entry, dates in visits.items():
        if pair(entry, S) in choices:
            slots[choices.index(pair(entry, S))].update(dates)
    # A common script can be cut at an ordinary action, or midway
    # through a committed two-action loop. Both legs earn one service.
    done = {}
    seen = set()
    for allowance in range(1, 4):
        wave = [(0, 0, 0)]
        while wave:
            j, paid, mask = wave.pop()
            key = (allowance, j, paid, mask)
            if key in seen:
                continue
            seen.add(key)
            if all(
                mask >> h & 1 or (paid < allowance and max(t) >= j)
                for h, t in enumerate(slots)
            ):
                done[allowance] = max(done.get(allowance, 0), j + 2 * paid)
            if j < len(W):
                wave.append((j + 1, paid, mask))
            if paid < allowance:
                for h, t in enumerate(slots):
                    if j in t:
                        wave.append((j, paid + 1, mask | (1 << h)))
    # Full witness before the last request. Simultaneous letters may
    # need distinct loops. The nominal program admits the sorted dates.
    examples = []
    for h, t in enumerate(slots):
        q = choices[h]
        k = max(t)
        entry = min(e for e, v in visits.items() if pair(e, S) == q and k in v)
        [sample] = witnesses(P, W, S, {entry: [k]}, [q])
        examples.append(sample)
    script, marks, start = [], {}, 0
    for j, extra in sorted(examples):
        script.extend(W[start:j])
        marks[len(script)] = len(script) + 2
        script.extend(extra)
        start = j
    script.extend(W[start:])
    assert not s.ledger(script)
    assert (
        s.history(*P, script, closed=marks)["terminal"] == s.history(*P, W)["terminal"]
    )
    return {
        "requested": choices,
        "slots": list(map(sorted, slots)),
        "deadlines": sorted(done.items()),
        "prefix_prices": [
            65 + min(a for a, r in done.items() if r >= k) for k in range(133)
        ],
        "latest": sorted(examples),
    }


def walk(raw):
    P, _, S, _ = params()
    data = fringe(S)
    source = json.loads((pen.HERE / "_paid538.json").read_text())
    levels = []
    records = {}
    for line in raw.splitlines():
        flag, *values = line.split()
        row = list(map(int, values))
        if flag == "base":
            base = row
        elif flag == "level":
            levels.append(row)
        else:
            assert flag == "exit"
            entry = tuple(row[:4])
            a, b, u, op = entry
            s.axis(a, b, u)
            assert op in (-1, 1) and entry not in records
            records[entry] = row[4:]
    edges = {q: pair(q, S) for q in records}
    all_bags = summary(list(edges.values()))
    short = {}
    for q, (x, y) in edges.items():
        skip = records[q][-1]
        short[x, y] = min(short.get((x, y), (100,)), (skip, q))
    root = 2
    while parity(graph([e for e, (n, _) in short.items() if n <= root])) is not None:
        root += 1
    triangle = next(
        t
        for t in all_bags["triangles"]
        if max(short[x, y][0] for x, y in ((t[0], t[1]), (t[0], t[2]), (t[1], t[2])))
        == root
    )
    original = agenda(P, source, S, records)
    injected = summary([edges[e] for e in original])
    choose = injected["triangles"][:1]
    needed = [(a, b) for u, v, z in choose for a, b in ((u, v), (u, z), (v, z))]
    if not needed:
        needed = sorted({edges[q] for q in original})[:2]
    control = witnesses(P, source, S, original, needed)
    groups = Counter()
    for q, row in records.items():
        groups[1 + int(edges[q][0] != 0), q[-1]] += row[0]
    assert sum(x[-1] for x in levels) == sum(groups.values())
    return {
        "base": base,
        "fringe": [len(data), sum(map(len, data.values()))],
        "levels": levels,
        "groups": [[a, b, z] for (a, b), z in sorted(groups.items())],
        "keys": len(records),
        "singles": sorted({y for x, y in edges.values() if not x}),
        "exits": all_bags,
        "last_one": root - 1,
        "triangle": triangle,
        "clock": [
            short[e]
            for e in (
                (triangle[0], triangle[1]),
                (triangle[0], triangle[2]),
                (triangle[1], triangle[2]),
            )
        ],
        "progress": summary([edges[q] for q, z in records.items() if z[3]]),
        "closed": injected,
        "dates": len(original),
        "positions": sum(map(len, original.values())),
        "edits": control,
        "service": service(P, source, S, original, triangle),
        "closed_singles": sorted({edges[v][1] for v in original if not edges[v][0]}),
    }


def run(times, inputs):
    with TemporaryDirectory() as td:
        binary = str(Path(td) / "exits")
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                str(Path(__file__).with_name("_exits.cpp")),
                "-o",
                binary,
            ]
        )
        raw = check_output([binary], input=board(), text=True)
    return walk(raw)
