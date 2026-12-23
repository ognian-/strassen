"""Minimum unsatisfied nonzero requirements via a hitting-set oracle."""

from itertools import combinations

from pysat.examples.hitman import Hitman

from ..fortyfive.transport import run as rebuild


def minimum(G, possible):
    P = set(G)
    # Any blocking set for codimension two has at least seven points.
    for a, b in combinations(G, 2):
        if a ^ b in P:
            for c in G:
                S = {a, b, c, a ^ b, a ^ c, b ^ c, a ^ b ^ c}
                if len(S) == 7 and S <= P:
                    assert not possible(S)
                    return [len(G), 7, sorted(S), 0]
    # Each maximal satisfiable set supplies a dual cut on the hitting set.
    import random

    rng = random.Random(46)
    steps = 0
    with Hitman(bootstrap_with=[G], htype="sorted") as h:
        while True:
            s = set(h.get())
            if not possible(s):
                return [len(G), len(s), sorted(s), steps]
            steps += 1
            order = G[:]
            rng.shuffle(order)
            for x in order:
                if x not in s and possible(s | {x}):
                    s.add(x)
            h.hit(sorted(P - s))


def run(times, inputs):
    return rebuild(times, inputs, minimum)
