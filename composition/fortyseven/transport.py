"""Exclude the known minimum and find inequivalent minimum sets by additive triples."""

import random

from pysat.examples.hitman import Hitman

from ..fortyfive.transport import run as rebuild
from .common import get


def profile(g):
    S = set(g)
    return sorted(sum(1 for b in S if a ^ b in S) // 2 for a in S)


def run(times, inputs):
    ids = iter(get("transport")["failures"])
    tables = []

    def audit(G, possible, req):
        _, (n, k, first, _) = next(ids)
        assert len(G) == n and not possible(first)
        if k == 7:
            return [k, profile(first)]
        tables.append((req, first))
        R = random.Random(47)
        opts = [first]
        steps = 0
        with Hitman(bootstrap_with=[G], htype="sorted") as h:
            h.hit(sorted(set(G) - set(first)))
            while len(opts) < 10:
                s = h.get()
                if s is None or len(s) > k:
                    return [k, steps, "exhausted", opts]
                if not possible(s):
                    assert len(s) == k
                    opts.append(sorted(s))
                    if profile(s) != profile(first):
                        return [
                            k,
                            steps,
                            "different",
                            opts,
                            [profile(first), profile(s)],
                        ]
                else:
                    order = list(G)
                    R.shuffle(order)
                    for x in order:
                        if x not in s and possible(s + [x]):
                            s.append(x)
                    steps += 1
                h.hit(sorted(set(G) - set(s)))
        return [k, steps, "limit", opts]

    out = rebuild(times, inputs, audit, originals=True)
    physical = []
    for (req, first), (_, r) in zip(tables, out["failures"][1:3], strict=True):
        assert first == r[3][0]
        physical.append([[req[t] for t in s] for s in r[3]])
    out["shared"] = [
        [i, j, len(set(a) | set(b)), sorted(set(a) & set(b))]
        for i, a in enumerate(physical[0])
        for j, b in enumerate(physical[1])
    ]
    out["physical"] = physical
    return out
