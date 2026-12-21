"""One change of compressed Walsh outputs, including signed occurrences through return."""

import json
from collections import Counter
from functools import cache
from itertools import combinations
from time import perf_counter

from ..twentyseven import eml as prior
from .common import XXIV, get


class Patch:
    def __init__(self, X, edits, cold=False):
        self.X = X
        self.width = 16 + len(edits)
        self.edits = edits
        self.inputs = list(range(16))
        self.which = list(range(16))
        self.owners = []
        self.code = []
        self.source = []
        self.dimension = 0
        self.linear = [self.unit(i) for i in range(16)]
        if not cold:
            self.out = list(range(16, 32))
            self.linear.extend(self.expected(q) for q in range(16))
        self.one = len(self.linear)
        self.linear.append(None)
        self.initial = len(self.linear)
        self.open = {}
        self.events = []
        self.fresh = 0
        if cold:
            self.out = [self.total(range(16), q) for q in range(16)]
            self.note("ready")

    def unit(self, i):
        return tuple(int(k == i) for k in range(self.width))

    def expected(self, q, where=None):
        target = [0] * self.width
        for i, k in enumerate(self.which):
            if where is None or i in where:
                target[k] = self.X[i][q]
        return tuple(target)

    def note(self, name):
        assert len({q for q in self.out if q is not None}) == 16 - len(self.open)
        for q, u in enumerate(self.out):
            if u is not None:
                assert self.linear[u] == self.expected(q, self.open.get(q))
        self.events.append([name, len(self.code), len(self.source), list(self.out)])

    def add(self, y, x, sign, H=None):
        assert sign in (1, -1)
        if H is None:
            H = self.loggap(x)
        l, r = (x, H) if sign == 1 else (H, x)
        v = self.gate(l, self.exp(self.gate(r, self.exp(y))))
        self.linear[v] = tuple(
            t + sign * u for t, u in zip(self.linear[y], self.linear[x])
        )
        self.source.append((y, x, sign, H, v))
        return v

    def gate(self, x, y):
        self.code.append((x, y))
        r = len(self.linear)
        assert x < r and y < r
        self.linear.append(None)
        return r

    def exp(self, x):
        return self.gate(x, self.one)

    def loggap(self, x):
        return self.gate(
            self.one, self.exp(self.gate(self.one, self.gate(x, self.exp(x))))
        )

    def total(self, locations, q):
        loc = sorted(locations)
        j = next(i for i in loc if self.X[i][q] == 1)
        y = self.inputs[j]
        for i in loc:
            if i != j:
                y = self.add(y, self.inputs[i], self.X[i][q])
        return y

    def begin(self, pair):
        a, b, s = pair
        C = self.add(self.out[a], self.out[b], s)
        M = half(self.X, pair)
        for i in sorted(M):
            C = self.add(C, self.inputs[i], -self.X[i][a])
        self.out[a] = C
        self.out[b] = None
        self.open[a] = M
        self.note("begin")

    def close(self, pair):
        a, b, s = pair
        C = self.out[a]
        D = self.total(set(range(16)) - self.open.pop(a), a)
        self.out[a] = self.add(C, D, 1)
        self.out[b] = self.add(C, D, -1) if s == 1 else self.add(D, C, -1)
        self.note("close")

    def update(self, pair, count):
        a, b, _s = pair
        assert list(self.open) == [a]
        for t in range(count):
            i = self.edits[self.fresh]
            assert i in self.open[a]
            x = self.gate(-1, i)
            start = len(self.code)
            self.linear[x] = self.unit(16 + self.fresh)
            self.which[i] = 16 + self.fresh
            self.fresh += 1
            d = self.add(self.inputs[i], x, -1)
            h = self.loggap(d)
            self.inputs[i] = x
            for q in range(16):
                if q == b:
                    continue
                self.out[q] = self.add(self.out[q], d, -self.X[i][q], h)
            self.owners.append([x, start, len(self.code), i])
            self.note("update")

    def exchange(self, pair, new, style):
        if style == "disjoint":
            assert not set(pair[:2]) & set(new[:2])
            self.begin(new)
            self.close(pair)
            return
        a, b, s = pair
        x, y, w = new
        assert a == x == 0 and b != y
        C = self.out[0]
        M = self.open[0]
        N = half(self.X, new)
        other = set(range(16)) - M
        if style == "shared":
            J = self.total(other - N, 0)
            P = self.add(self.out[y], J, w)
            D = J
            for k in sorted(other & N):
                D = self.add(D, self.inputs[k], 1)
            debit = M & N
        else:
            assert style == "direct"
            D = self.total(other, 0)
            P = self.add(self.out[y], D, w)
            debit = N
        self.out[b] = self.add(C, D, -1) if s == 1 else self.add(D, C, -1)
        for k in sorted(debit):
            P = self.add(P, self.inputs[k], -w)
        self.out[0] = self.add(C, P, w)
        self.out[y] = None
        self.open[0] = N
        self.note("switch " + style)

    def finish(self, save):
        assert not self.open and self.fresh == len(self.edits)
        roots = self.inputs + self.out
        assert len(set(roots)) == 32
        ends = [0] * len(self.linear)
        for t, (a, b) in enumerate(self.code, 1):
            if a >= 0:
                ends[a] = ends[b] = t
        for i in roots:
            ends[i] = len(self.code) + 1
        release = [[] for t in range(len(self.code) + 2)]
        for i, t in enumerate(ends):
            assert t > 0
            release[t].append(i)
        trace = []
        live = set(range(self.initial))
        for t in range(len(self.code) + 2):
            if 0 < t <= len(self.code):
                a, b = self.code[t - 1]
                if a >= 0:
                    assert a in live and b in live
                live.add(t + self.initial - 1)
            n = sum(start <= t <= end for i, start, end, k in self.owners)
            if t == len(self.code) + 1:
                assert live == set(roots)
            trace.append(len(live) + n)
            live.difference_update(release[t])
        assert not live
        events = []
        last = 0
        for name, t, count, slots in self.events:
            events.append([name, t, count, max(trace[last : t + 1])])
            last = t
        data = {
            "gates": len(self.code) - len(self.edits),
            "source": len(self.source),
            "peak": max(trace),
            "loads": self.initial + self.fresh,
            "owners": len(self.owners),
            "switches": [t for t in events if t[0].startswith("switch")],
        }
        if save:
            data.update(
                code=self.code,
                arithmetic=self.source,
                owner_spans=self.owners,
                events=self.events,
                trace=trace,
                roots=roots,
            )
        return data


def half(X, row):
    a, b, w = row
    return {i for i in range(16) if X[i][a] * X[i][b] == w}


def bridge(X, e, pair, new, cut, style, save=False, cold=False):
    G = Patch(X, e, cold)
    G.begin(pair)
    G.update(pair, cut)
    if new:
        G.exchange(pair, new, style)
        G.update(new, len(e) - cut)
    G.close(new or pair)
    out = G.finish(save)
    cost0 = 240 * int(cold)
    extra = (14 if style == "shared" else 18) if new else 0
    assert out["source"] == cost0 + 18 + extra + 16 * len(e)
    assert out["gates"] == 9 * (cost0 + 18 + extra) + 74 * len(e)
    return out


def options(X, e):
    return [(0, j, s) for j, s in prior.pairs(X, e)]


def variants(X, e):
    for cut in range(1, len(e)):
        for p in options(X, e[:cut]):
            for q in options(X, e[cut:]):
                if p[1] != q[1]:
                    for style in ("direct", "shared"):
                        yield p, q, cut, style
                else:
                    # Use another pair with the identical product pattern.
                    disjoint = [
                        (a, b, q[2])
                        for a, b in combinations(range(1, 16), 2)
                        if p[1] not in (a, b)
                        and all(row[a] * row[b] == row[q[1]] for row in X)
                    ]
                    assert len(disjoint) == 7
                    yield p, disjoint[0], cut, "disjoint"


def rank_obstruction(X, e):
    # A two-column compression with only unchanged auxiliary values
    # requires rank one on the changed input coordinates.
    missing = []
    for a, b in combinations(range(16), 2):
        u = e[0]
        v = next((k for k in e if X[u][a] * X[k][b] != X[u][b] * X[k][a]), None)
        if v is not None:
            missing.append((a, b, u, v))
    return missing


def analyze(X, e, minimum, examples):
    plans = []
    holes = []
    if minimum == 1:
        plans = [(p, None, len(e), "basic") for p in options(X, e)]
    else:
        assert len(rank_obstruction(X, e)) == 120
        if minimum == 2:
            plans = list(variants(X, e))
        else:
            assert not list(variants(X, e))
            for k in range(1, len(e)):
                side = e[:k] if not options(X, e[:k]) else e[k:]
                assert len(rank_obstruction(X, side)) == 120
                holes.append(0 if side == e[:k] else 1)
    if not plans:
        return {"holes": holes}
    classes = Counter()
    best = None
    for p, q, k, style in plans:
        result = bridge(X, e, p, q, k, style)
        assert result["peak"] <= 36
        if style not in examples:
            full = bridge(X, e, p, q, k, style, True)
            examples[style] = [e, p, q, k, full]
        price = (result["gates"], result["source"])
        classes[style, price, result["peak"]] += 1
        score = price, p, q, k, style
        if best is None or score < best:
            best = score
    price, p, q, k, style = best
    cold = bridge(X, e, p, q, k, style, cold=True)
    assert cold["peak"] == 36 and cold["loads"] == 17 + len(e)
    return {"counts": sorted(classes.items()), "chosen": best, "cold": cold["gates"]}


def run(times, inputs):
    begin = perf_counter()
    before = get("eml")
    assert json.loads(json.dumps(prior.run({}, inputs))) == before
    assert Counter(len(v["plan"]) for v in before["rows"]) == {1: 107, 2: 129, 3: 24}
    assert [v["batches"] for v in before["controls"]] == [60, 60, 20]
    times["controls"] = perf_counter() - begin
    start = perf_counter()
    X, *_ = prior.prior.prior.old.prior.walsh_data()
    init = Patch(X, (), True).finish(True)
    examples = {}
    table = {}

    @cache
    def solve(e, n):
        return analyze(X, e, n, examples)

    rows = []
    for t in before["rows"]:
        e = tuple(t["edit"])
        n = len(t["plan"])
        h = solve(e, n)
        if n < 3:
            partial = [(0, len(e), h)]
        else:
            partial = []
            for x in range(1, len(e)):
                for i, j in ((e[:x], e[x:]),):
                    a, b = [prior.plans(X, z)[0] for z in (i, j)]
                    if a + b == 3:
                        partial = [(0, x, solve(i, a)), (x, len(e), solve(j, b))]
                        break
                if partial:
                    break
            assert len(partial) == 2
        fees = [sum(p["chosen"][0][j] for a, b, p in partial) for j in range(2)]
        saving = t["bill"][1] - fees[0]
        assert saving in (0, 36)
        rows.append(
            {
                "edits": e,
                "blocks": n,
                "holes": h.get("holes"),
                "patch": partial,
                "fees": fees,
                "saving": saving,
                "labels": len(e),
                "reloads": 0,
            }
        )
        table[e] = rows[-1]
    times["placements"] = perf_counter() - start
    start = perf_counter()
    selection = [table[tuple(e)] for e in get("eml", XXIV)["chain"]["edits"]]
    bill = [sum(q["fees"][i] for q in selection) for i in range(2)]
    cold = [bill[0] + init["gates"], bill[1] + init["source"]]
    times["stream"] = perf_counter() - start
    return {
        "init": init,
        "examples": examples,
        "rows": rows,
        "bill": bill,
        "cold": cold,
        "control": before["bill"],
    }
