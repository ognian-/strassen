"""Position and attachment tests with the 3,3,5,5 split."""

from concurrent.futures import ProcessPoolExecutor
from itertools import product
from ..twentyfour.angles import a, evaluate
from .common import get


def fresh(position):
    pairs = list(a.cases())
    for i, (left_shape, r) in enumerate(product(a.shapes(5), repeat=2)):
        x, y = a.label(left_shape, 6), a.label(r, 11)
        v, w = (0, (1, 2)), (3, (4, 5))
        left = (v, w), (x, y)
        right = [
            (((v, w), x), y),
            ((((0, 1), 2), w), (x, y)),
            ((v, ((3, 4), 5)), (x, y)),
        ][position]
        gs = [set(a.p.clades(t)[:-1]) for t in (left, right)]
        assert all(len(g) == 30 for g in gs) and len(gs[0] ^ gs[1]) == 2
        _, p, q, _ = pairs[i]
        yield i, p, q, *gs


def run(times, inputs):
    prev = get("angles")
    with ProcessPoolExecutor(max_workers=3) as pool:
        replay = {
            (k, s): pool.submit(evaluate, k == "local", v["graphs"])
            for k, d in prev.items()
            for s, v in d.items()
        }
        out = {
            k: pool.submit(evaluate, bool(i), list(fresh(i)))
            for i, k in enumerate(["root", "first", "second"])
        }
        control = {}
        for (k, s), j in replay.items():
            t = j.result()
            assert all(t[u] == prev[k][s][u] for u in ["pairs", "labels", "misses"])
            control[k + "/" + s] = [t["pairs"], t["rule"], len(t["misses"])]
        return dict(control=control, hold={k: v.result() for k, v in out.items()})
