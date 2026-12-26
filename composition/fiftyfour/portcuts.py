"""Minimum edits at the sharp reserve on the original starts, including strict loss."""

from functools import cache
from multiprocessing import Pool

from ..fiftythree._cut import check, layers, preprocess, source, table
from ..fiftythree._swaps import Language, common
from ..fortyseven.common import get
from ._excess import Near, corridor, replay
from ._serialbatch import price
from .common import old


class Endpoints(Language):
    """Evolve through paid intermediates. Expose eligible endpoints only."""

    def __init__(self, G, data, p, h, X, extra):
        self.M = M = Near(corridor(data, p, h))
        self.nodes = M.nodes
        self.sizes = M.sizes
        self.total = M.total if extra else None
        L = Language(G, X)
        M.front = [M.conv(L)]
        self.front = M.front[:]
        self.closed = False
        if not extra:
            L.front = [L.total]
            self.total = M.conv(L)
            assert self.sizes[self.total] == L.sizes[L.total]

    def advance(self):
        if self.closed:
            return
        M = self.M
        u = M.image(M.front[-1])
        self.closed = u == M.front[-1] or u == M.total
        if u != M.front[-1]:
            M.front.append(u)

            @cache
            def intersect(a, b):
                if a == b:
                    return a
                D = dict(M.nodes[b])
                return M.record(
                    tuple(
                        (x, v)
                        for x, t in M.nodes[a]
                        if x in D and (v := intersect(t, D[x]))
                    )
                )

            self.front.append(intersect(u, self.total))
            intersect.cache_clear()

    def trail(self, k, out):
        return self.M.trail(k, out)


def search(S, p, h, v, data, G, extra):
    A, B = [
        Endpoints(g, a, p, h, x, extra == l) if h else Language(g, x)
        for l, (g, a, x) in enumerate(zip(G, data, v["paths"]))
    ]
    n, b, moves = common(A, B)
    log = [[L.sizes[q] for q in L.front] for L in (A, B)]
    if not moves:
        return [extra, n, log, None]
    final = []
    ledger = []
    for l, X in enumerate(v["paths"]):
        Y, costs = replay(S, l, p, v["bills"][l], X, moves[l])
        ledger.append(costs)
        assert not costs[0] and costs[-1] == (l == extra)
        final.append(Y)
    assert all(not y & ~x for x, y in zip(*final)) and max(map(max, ledger)) == h
    assert min(u + len(moves[1]) for u, _ in b) == sum(map(len, moves))
    return [extra, n, log, [b, moves, ledger]]


def station(args):
    _j, _c, S, P, b, r = args
    data = [preprocess(table(S, l)) for l in range(2)]
    rows = []
    for p, w, k in zip(P, b["cases"], [{"selected": 0}] + r["cases"], strict=True):
        h = k["selected"]
        G = [layers(a, p)[1] for a in data]
        tests = (
            [search(S, p, h or 1, w, data, G, l) for l in (0, 1)]
            if h is None
            else [search(S, p, h, w, data, G, None)]
        )
        assert any(z[-1] for z in tests)
        known = []
        for l, (X, bill) in enumerate(zip(w["paths"], w["bills"])):
            steps = []
            for q in w.get("exchanges", [[], []])[l]:
                d, ops = price(p, X, q)
                X, log = replay(S, l, p, bill, X, ops)
                assert max(log) == d and check(S, l, p, X) == bill
                steps.append([ops, log])
            known.append(steps)
        rows.append({"tests": tests, "reordered": known})
    return rows


def run(times, inputs):
    with Pool(4) as Q:
        return Q.map(
            station,
            [
                (*t, b, r)
                for t, b, r in zip(
                    source(), old("compiler"), get("serialcuts", inputs), strict=True
                )
            ],
        )
