"""Calendar aliases, joint pin tests and executable extensions."""

from collections import Counter, defaultdict
from functools import cache
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyeight.rightsets_eml import complete
from ..fiftyfive import fourthlight as lv
from ..fiftynine._coded_eml import alias
from ..fiftynine._coded_witness import TRIPLE, TRIPLE_PINS
from ..fiftyseven.rightsets import read
from ..fiftyseven.rightsets_eml import close
from .rightsets_common import emit

TRIES = 24


def deals(g, W):
    import numpy as np
    from scipy.optimize import linear_sum_assignment

    E = lv.Extension(g)
    legacy = read("cycleprice")["proof"]["codes"]
    old = {x: legacy[x] for x in E.old}
    assert sorted(E.new) == list(E.new)
    fees = E.rows[-1]
    sel = fees[0][:, -1] >= 63
    H, Q, N = [a[sel] for a in fees]
    orig = np.asarray(list(old.values()))[H[:, :-1]]
    prior = E.dist[orig[:, 1:], orig[:, :-1]].sum(1)
    D = E.dist[orig[:, -1, None], np.arange(128)]
    costs = D * N[:, None]
    costs[D + prior[:, None] + Q[:, None] > 12] = 1000000
    A = np.zeros((63, 128), dtype=np.int64)
    np.add.at(A, H[:, -1] - 63, costs)
    visible = {W[q] for q in g.dates[-1]}
    families = alias(candidate=g)
    assert Counter(families.values()) == {14027: 3, 14029: 1, 14031: 1, 14033: 7}
    for links, price in sorted(families.items(), key=lambda m: (m[1], m[0])):
        M = A.copy()
        M[:, list(old.values())] = 1000000
        for u, v in links:
            assert v not in visible
            i, j = E.new.index(u), old[v]
            M[i, :] = 1000000
            M[i, j] = A[i, j]
        r, t = linear_sum_assignment(M)
        assert price == 11949 + int(M[r, t].sum())
        C = old | dict(zip(E.new, map(int, t), strict=True))
        assert set(links) == {(x, y) for x in E.new for y in E.old if C[x] == C[y]}
        yield links, price, C


class Graph:
    def __init__(self, g, W, C, held=()):
        nodes = sorted(g.nodes)
        self.id = {x: i for i, x in enumerate(nodes)}
        groups = defaultdict(list)
        for t in sorted({x for R in g.dates for x in R}):
            groups[C[W[t]]].append(t)
        for t, j in held:
            groups[j].append(nodes[t])
        root, own = close(g.next, list(groups.values()))
        self.root = root
        self.G = {
            x: {k: root(y) for k, y in own.get(x, g.next[x]).items()}
            for x in nodes
            if root(x) == x
        }
        self.pins = {root(L[0]): key for key, L in groups.items()}
        assert len(self.pins) == len(groups)
        self.reverse = {v: x for x, v in self.pins.items()}
        self.pref = defaultdict(Counter)
        self.sunk = Counter()
        for x in nodes:
            w = W[x]
            j = C.get(w, C.get(w.replace("k", "")))
            if j is not None:
                if root(x) in self.pins:
                    self.sunk[self.pins[root(x)] == j] += 1
                else:
                    self.pref[root(x)][j] += 1
        self.input = [f"{len(self.G)} {TRIES}"]
        index = {x: i for i, x in enumerate(self.G)}
        for x, edges in self.G.items():
            row = [self.id[x], self.pins.get(x, -1), len(self.pref[x])]
            for j, n in sorted(self.pref[x].items()):
                row.extend([j, n])
            row.append(len(edges))
            for k, y in sorted(edges.items()):
                row.extend([k, index[y]])
            self.input.append(" ".join(map(str, row)))
        self.pref = {x: q for x, q in self.pref.items() if q}
        self.pending = {
            x
            for x, row in self.G.items()
            if x not in self.pins and any(y in self.pins for y in row.values())
        }

    def transfer(self, g, C, good):
        phi = {}
        for w, j in good.items():
            assert phi.setdefault(j, C[w]) == C[w]
        spare = iter(sorted(set(range(128)) - set(C.values())))
        for j in sorted({k for t, k in TRIPLE_PINS} - set(phi)):
            phi[j] = next(spare)
        nodes = sorted(g.nodes)
        offers = [[t, phi[j]] for t, j in TRIPLE_PINS]

        @cache
        def usable(S):
            groups = defaultdict(list)
            for x, j in self.pins.items():
                groups[j].append(x)
            for i in sorted(S):
                t, j = offers[i]
                groups[j].append(self.root(nodes[t]))
            root, _ = close(self.G, list(groups.values()))
            return len({root(v[0]) for v in groups.values()}) == len(groups)

        indexes = frozenset(range(len(offers)))
        blocked = {i for i in indexes if not usable(frozenset([i]))}
        keys = indexes - blocked
        cores = []
        work = keys
        while not usable(work):
            Q = work
            for i in sorted(work):
                if not usable(Q - {i}):
                    Q = Q - {i}
            assert all(usable(Q - {i}) for i in Q)
            cores.append(sorted(Q))
            work -= Q
        plans = []

        def attempt(order):
            kept = frozenset()
            for i in order:
                if usable(kept | {i}):
                    kept |= {i}
            plans.append(sorted(indexes - kept))

        attempt(sorted(keys))
        attempt(sorted(keys, reverse=True))
        attempt([*sorted(work), *sorted(keys - work)])
        drop = min(plans, key=lambda t: (len(t), t))
        held = [offers[i] for i in sorted(indexes - set(drop))]
        return {
            "offers": offers,
            "blocked": sorted(blocked),
            "cores": cores,
            "remove": drop,
            "plans": plans,
        }, held

    def consistent(self, req):
        root, _ = close(self.G, [(x, self.reverse[j]) for x, j in req])
        # Every named group must keep its own color.
        return len({root(x) for x in self.pins}) == len(self.pins)

    def separator(self, x, j):
        # At prescribed color j, is there already a single suffix
        # separating the two vertices before re-closing the new equation?
        u = self.reverse[j]
        seen = {(x, u)}
        todo = [(x, u, ())]
        for a, b, w in todo:
            if a in self.pins and b in self.pins and a != b:
                return [w, self.pins[a], self.pins[b]]
            for k in sorted(self.G[a].keys() & self.G[b].keys()):
                p, q = self.G[a][k], self.G[b][k]
                if p != q and (p, q) not in seen:
                    seen.add((p, q))
                    todo.append((p, q, (*w, k)))
        return None

    def preferences(self):
        names = [(x, j) for x in sorted(self.pref) for j in sorted(self.pref[x])]
        labels = [[self.id[x], j, self.pref[x][j]] for x, j in names]

        @cache
        def ok(P):
            return self.consistent([names[i] for i in sorted(P)])

        alone = {i for i in range(len(names)) if not ok(frozenset([i]))}
        C = {frozenset([i]) for i in alone}
        S = frozenset(range(len(names))) - alone

        @cache
        def search(P):
            if ok(P):
                return (0, ())
            Z = next(
                (x for x in sorted(C, key=lambda y: (len(y), sorted(y))) if x <= P), P
            )
            if Z == P and P not in C:
                for i in sorted(P):
                    if not ok(Z - {i}):
                        Z = Z - {i}
                C.add(Z)
            return min(
                (v + 1, (i, *t)) for i in sorted(Z) for v, t in [search(P - {i})]
            )

        cost, drop = search(S)
        assert ok(S - set(drop))
        assert all(not ok(Z) and all(ok(Z - {i}) for i in Z) for Z in C)
        return {
            "requests": labels,
            "suffixes": [[i, self.separator(*names[i])] for i in sorted(alone)],
            "conflicts": sorted(sorted(v) for v in C),
            "misses": sorted(alone),
            "add": cost,
            "omit": sorted(drop),
            "paid": sorted(self.sunk.items()),
        }

    def parse(self, line):
        v = iter(map(int, line.split()))
        assert next(v) == len(self.pending)
        clashes = [[next(v), next(v)] for _ in range(next(v))]
        want = []
        for x in sorted(self.pending):
            if x in self.pref:
                j = min(self.pref[x], key=lambda t: (-self.pref[x][t], t))
                if not self.consistent([(x, j)]):
                    want.append([self.id[x], j])
        assert want == clashes
        sizes = [[next(v), next(v)] for _ in range(TRIES)]
        assignments = [[next(v), next(v)] for _ in range(next(v))]
        assert not list(v)
        return {
            "blocked": clashes,
            "sizes": sizes,
            "pins": assignments,
            "quotient": [len(self.G), len(self.pins), len(self.pending)],
        }


def inspect(g, W, C, pins, goal):
    nodes = sorted(g.nodes)
    groups = defaultdict(list)
    for R in g.dates:
        assert len({C[W[x]] for x in R}) == len({W[x] for x in R})
        for x in R:
            groups[C[W[x]]].append(x)
    for t, j in pins:
        groups[j].append(nodes[t])
    root, _ = close(g.next, list(groups.values()))
    forced = {root(L[0]): c for c, L in groups.items()}
    assert len(forced) == len(groups)
    sink = min(set(range(512)) - set(groups))
    real = {x: forced.get(root(x), sink) for x in nodes}
    assert all(real[x] == j for j, L in groups.items() for x in L)
    table = {}
    for x, k, y in g.edges:
        assert table.setdefault((real[x], k), real[y]) == real[y]
    width = max(7, max(real.values()).bit_length())
    result = g.buy([0, 0], width, lambda c, j: table[c, j], 4)
    assert result["graph"] == [4129, 17679, [(1, 4129)]]
    dates = result["dates"]
    assert sum(r[5][0] for r in dates) == goal and sum(r[0] for r in dates) == 3740
    assert result["price"] == width + 12
    return {
        "size": len(set(real.values())),
        "sink": sink,
        "entries": len(table),
        "peak": result["price"],
        "dates": dates,
    }


def run():
    g = lv.extend()
    W = {x: lv.name(g, x) for x in g.nodes}
    options = list(deals(g, W))
    graphs = [Graph(g, W, C) for _, _, C in options]
    E = lv.Extension(g)
    good = {x: options[0][2][x] for x in E.old} | dict(zip(E.new, TRIPLE, strict=True))
    changes = [
        graph.transfer(g, C, good)
        for graph, (_, _, C) in zip(graphs[:3], options[:3], strict=True)
    ]
    altered = [
        Graph(g, W, C, pins)
        for (_, pins), (_, _, C) in zip(changes, options[:3], strict=True)
    ]
    with TemporaryDirectory() as d:
        path = Path(d) / "color"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                str(Path(__file__).with_name("rightsets_colors.cpp")),
                "-o",
                str(path),
            ]
        )
        text = "\n".join(row for g1 in graphs + altered for row in g1.input) + "\n"
        records = check_output([path], input=text.encode()).splitlines()
    out = []
    for z, record, (links, price, C) in zip(graphs, records[:12], options, strict=True):
        trial = z.parse(record)
        print(price, trial["quotient"], min(trial["sizes"]), flush=True)
        proof = z.preferences()
        print(
            len(proof["requests"]),
            len(proof["misses"]),
            proof["add"],
            len(proof["conflicts"]),
            flush=True,
        )
        q = inspect(g, W, C, trial["pins"], price)
        assert q["size"] <= min(trial["sizes"])[0]
        out.append(
            {
                "links": links,
                "goal": price,
                "codes": C,
                "preferred": proof,
                "trial": trial,
                "full": q,
            }
        )
    for i, ((cert, held), z, record) in enumerate(
        zip(changes, altered, records[12:], strict=True)
    ):
        trial = z.parse(record)
        print(
            "transfer",
            len(cert["blocked"]),
            len(cert["cores"]),
            len(cert["remove"]),
            min(trial["sizes"]),
            flush=True,
        )
        q = inspect(g, W, out[i]["codes"], held + trial["pins"], 14027)
        out[i]["transfer"] = {"certificate": cert, "trial": trial, "full": q}
    check = inspect(g, W, good, TRIPLE_PINS, 14035)
    observed = defaultdict(list)
    for t in {x for B in g.dates for x in B}:
        observed[W[t]].append(t)
    prior = read("coded", 59)["eml"]
    bad = prior["offcalendar"][1][-1]
    # The failed trial did not archive its own assignment.
    assert not bad
    base = read("rightsets_eml", 58)["aliases"]["assign"]
    old = complete(g, W, base, g.next, observed)
    failure = complete(g, W, good, g.next, observed)
    assert failure[:3] == ["failed", 10, 42]
    assert old[0] == "failed"
    return {"options": out, "old": old, "stall": failure, "control": check}


if __name__ == "__main__":
    emit(run)
