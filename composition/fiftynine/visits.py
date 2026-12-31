"""Replay directed visits to both outstanding exterior results."""

from collections import Counter, defaultdict
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortyseven.common import past
from ._dated import Integer
from .loops import inverse, ledger, o


def settle(code, paths):
    core = Integer()
    for i, (_place, p) in sorted(enumerate(paths), key=lambda q: len(q[1][1])):
        core.add(ledger(p), {i: 1})
    word = core.add(ledger(code), {-1: 1})
    assert word is not None and word.pop(-1) == 1
    out = defaultdict(list)
    for i, c in sorted(word.items()):
        place, p = paths[i]
        out[place].extend([p if c > 0 else inverse(p)] * abs(c))
    return out


def adjust(routes, cycles, pairs):
    out = {}
    for j, (b, code, after) in routes.items():
        dates = [1] + after[:-1]
        assert after[-1] == 16
        moves = settle(code, cycles[j])
        prog = []
        closed = {}
        point = None
        for i, (k, e) in enumerate(zip(dates, code, strict=True)):
            for w in moves.get(i, []):
                closed[len(prog)] = len(prog) + len(w)
                prog.extend(o.decode(pairs, k, t) for t in w)
            if i == b:
                point = len(prog)
            prog.append(o.decode(pairs, k, e))
        assert not o.s.ledger(prog)
        out[j] = (point, prog, closed)
    return out


def strict(prog, labels):
    remain = Counter()
    for item in prog:
        _k, d, a, b, u = o.s.normalize(item)
        i = labels[a, b, u]
        if i <= 310:
            continue
        remain[i] += 1 if d == 2 else -1
        if not remain[i]:
            del remain[i]
        assert len(remain) <= 1
    assert not remain


def collect(raw):
    records = []
    cycles = defaultdict(list)
    routes = {}
    steps = defaultdict(list)
    for line in raw.splitlines():
        c, *data = line.split()
        row = list(map(int, data))
        if c == "entry":
            records.append(row)
        elif c == "cycle":
            j, i, *w = row
            cycles[j].append((i, w))
        elif c == "route":
            j, b, *v = row
            routes[j] = (b, v[1::2], v[::2])
        elif c in {"after", "pass", "bridge"}:
            steps[c].append(row)
        elif c == "graph":
            graph = row
        else:
            assert c == "profiles"
            totals = row
    assert totals == [1218, 0, 1218, 150, 55, 55, 56]
    return graph, records, cycles, routes, steps


def check(raw):
    graph, entries, cycles, routes, steps = collect(raw)
    P, pairs, words, _board = o.jobs()
    labels = {w: j for j, w in enumerate(pairs) if j}
    nominal = o.s.history(*P, words[0])["terminal"]
    directed = adjust(routes, cycles, pairs)
    delayed = {j: path for j, to, *path in steps["bridge"]}
    assert len(steps["after"]) == len(entries)
    for a, b in zip(steps["after"], entries, strict=True):
        assert a[:5] == [b[4], *b[:4]]
    for j, (h, w, blocks) in directed.items():
        assert o.s.history(*P, w, blocks)["terminal"] == nominal
        if j not in delayed:
            strict(w, labels)
            continue
        path = delayed[j]
        end = h + len(path) - 1
        assert path[0] == -path[-1] and path[0] > 310
        assert w[h][0] == 6 and w[end][0] == 8
        assert all(w[i] == o.decode(pairs, w[i][0], e) for i, e in enumerate(path, h))
        strict(w[:h] + w[h + 1 : end] + w[end + 1 :], labels)
        slots = o.s.history(*P, w)["slots"]
        data = [
            r for r in steps["pass"] if r[0] == j and r[9] >= 0 and r[10:] == path[1:-1]
        ]
        assert data
        x, y = data[0][1:3]
        assert x in slots[h][2] and all(y in slots[t][2] for t in range(h + 1, end + 1))
    plans = {}
    for x, y, a, b, j, k, k2, d, t, r, s, *q in entries:
        assert k == k2
        if t < 0:
            assert r < 0 and s < 0
            continue
        if q:
            w = words[int(r < 0)]
            slot, *path = q
            assert len(path) == (r if r >= 0 else s) and w[slot][0] == k
            h = slot + len(path)
            u = (
                w[:slot]
                + [o.decode(pairs, k, e) for e in path + inverse(path)]
                + w[slot:]
            )
        else:
            h, u, _ = directed[j]
        assert k == u[h][0]
        strict(u, labels)
        v = u[:h] + [[k, 2, a, b, y], [k, 1, y, a, b]] + u[h:]
        report = o.s.history(*P, v)
        assert not o.s.ledger(v) and report["terminal"] == nominal
        slots = report["slots"]
        assert slots[h] == slots[h + 2]
        assert x in slots[h][2] and y in slots[h + 1][2]
        tag = (j, x, y, a, b)
        assert tag not in plans
        plans[tag] = (h, v)
    return graph, entries, directed, plans, steps


def execute():
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "routes"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O1",
                "-o",
                str(exe),
                str(Path(__file__).with_name("_visits.cpp")),
            ]
        )
        return check_output([exe], text=True, input=o.jobs()[-1])


def carried(plans):
    P, _, words, _ = o.jobs()
    terminal = o.s.history(*P, words[0])["terminal"]
    out = []
    for (j, x, y, a, b), (h, v) in plans.items():
        d = v[h][0]
        u = next((k for k in range(h + 2, len(v)) if v[k][0] > d), None)
        if u is None:
            continue
        pos = next((k for k in range(h + 2, u) if v[k][1:3] == [1, x]), None)
        proposals = [[h + 1]]
        if pos is not None:
            proposals.extend([[pos, h + 1], [h + 1, pos]])
        for re in proposals:
            path = (
                [r for k, r in enumerate(v[:u]) if k not in re]
                + [[v[u][0], *v[k][1:]] for k in re]
                + v[u:]
            )
            try:
                result = o.s.history(*P, path)
            except AssertionError:
                continue
            assert not o.s.ledger(path) and result["terminal"] == terminal
            cost = u - len(re)
            s = result["slots"]
            assert s[cost][0] > d
            reach = s[h + 1 : cost + 1]
            if not all(y in D for k, L, D in reach):
                continue
            both = all(x in D for k, L, D in reach)
            out.append([j, x, y, a, b, h, u, d, s[cost][0], re, both])
    return out


def run(times=None, inputs=None):
    graph, entries, directed, plans, steps = check(execute())
    full = past(58, "choicesdebt")
    info = defaultdict(list)
    for x, y, a, b, j, k, k2, d, t, r, s, *q in entries:
        info[x, y].append([j, a, b, k, d, t, r, s, *q])
    totals = Counter()
    for r in info.values():
        hits = [sum(w[i] >= 0 for w in r) for i in (6, 7, 5)]
        totals[tuple(int(x > 0) for x in hits)] += 1
    assert graph == full["certificate"]["graph"]
    assert {(x, y) for x, y, j, d in full["certificate"]["double"]} == set(info)
    for x, y, j, d in full["certificate"]["double"]:
        assert min([r[6] + 1 for r in info[x, y] if r[6] >= 0], default=-1) == d
    assert len(plans) == 417
    late = carried(plans)
    return {
        "graph": graph,
        "sets": [[k, v] for k, v in sorted(totals.items())],
        "records": [[x, y, r] for (x, y), r in sorted(info.items())],
        "routes": [
            [j, h, len(w), len(b), w] for j, (h, w, b) in sorted(directed.items())
        ],
        "delayed": late,
        "transit": dict(steps),
    }
