"""Combine independent transfer obstructions with exact physical schedules."""

from ..fiftyfour._borrow import Routes
from ..fiftythree.owners import sources
from ..fortyseven.common import get, past
from ._carried import replay
from .gateproof import bits
from .transfercuts import INF, Obstacles, contact, tree

REQUIRES = ("lastowners", "transfercuts", "carrypair", "fourcarry", "gateproof")


def swaps(B, g):
    def item(h, *x):
        return [h, B.unused[bits(*x)][0]]

    def restore(h):
        return [h, B.P[h]]

    def post(h, k):
        return [h, B.P[k]]

    relay = [
        item(50, 140, 214),
        item(60, 112),
        item(80, 174),
        item(59, 133),
        post(80, 59),
        post(59, 80),
        restore(60),
        restore(50),
    ]
    closed = [
        item(60, 119),
        item(71, 189),
        post(60, 71),
        item(71, 149),
        item(12, 164),
        post(71, 12),
        item(12, 119),
        item(60, 189),
        post(12, 71),
        restore(60),
    ]
    tasks = [(59, 80, relay, 105)]
    if not g:
        tasks.append((12, 71, closed, INF))
    traces = []
    old = {(i, j): len(q) for i, j, _, q, *_ in past(54, "swaptime")[g]["swaps"]}
    for i, j, path, limit in tasks:
        v, steps = replay(B, path, True)
        assert v == 96 and len(path) == old[i, j]
        Q = B.P[:]
        for h, x in path:
            Q[h] = x
        Q[i], Q[j] = Q[j], Q[i]
        assert Q == B.P
        G = Obstacles(B, True)
        b, cert = G.estimate(i, j, B.H[B.P[i]])
        assert b == limit
        # Independent shortest-path rerun with the given exemption.
        costs = [z & ((1 << j) - 1) & ~(1 << i) for z in G.bits]
        h = tree(G.graph, costs, G.X[j])
        c, word = contact(h, G.X[i], costs)
        assert c == cert[0][0]
        if c < INF:
            other = {t for x in word for t in range(j) if costs[x] >> t & 1}
            assert len(other) * 2 + len(word) - 1 == c
        traces.append([i, j, steps, b, cert])
    return traces


def run(times, inputs):
    P, L = sources()
    components, weighted, paired, short, gate = [get(n, inputs) for n in REQUIRES]
    result = []
    for g, F in enumerate(L):
        rates = past(55, "longdates")[g]["fees"]
        c = components[g]
        m = weighted[g]
        total = sum(v for _, v in rates)
        long = sum(v for (k, d, t, p), v in rates if t == 95 and d > 4)
        assert long == sum(n for _, n in m["minimum"])
        blocked = sum(n for (v, w), n in m["minimum"] if v == INF)
        compulsory = sum(n for (v, w), n in m["minimum"] if w == INF)
        expensive = sum(v for (_, d, t, p), v in rates if d <= 4 and t == 95 and p > 96)
        early = c["blocked"] - blocked - expensive
        initial = paired[g]["extra"] + short[g]["floor"] + short[g]["better"]
        B = Routes(P, F)
        assert len(gate[g]["gate"]["traces"][1]) == 10
        named = len(B.unused[bits(149)])
        both = initial + early + named
        high = sum(n for (d, p), n in m["closed"] if p == 96)
        result.append(
            {
                "total": total,
                "first": initial,
                "early": early,
                "both": both,
                "ordinary": both + high,
                "forced_late": blocked,
                "private_late": compulsory,
                "examples": swaps(B, g),
            }
        )
    return result
