"""Replay each suffix on identical inputs with four batching policies."""

from ..thirtythree.display import load, build, Path, os
from time import process_time, perf_counter
import gc
from random import Random
from collections import Counter


def run(times, inputs):
    load()
    rng = Random(4106)
    from b15_suffix_context import panels

    data = Path(os.environ.get("LARCH_DATA", Path.home() / "matsen/larch/data"))
    out = []
    for name, g in panels(data):
        z = []
        counts = Counter()

        def measure(probes):
            n = len(probes)
            counts[n] += 1
            if n < 7:
                return
            rev = list(reversed(probes))
            first = bool(rng.randrange(2))
            for batch in (first, not first, not first, first):
                t = perf_counter()
                c = process_time()
                for _ in range(32):
                    p = probes.copy()
                    if batch:
                        v = []
                        while p:
                            v.extend([p.pop() for _ in range(min(2, len(p)))])
                    else:
                        v = [p.pop() for _ in range(n)]
                z.append([n, int(batch), process_time() - c, perf_counter() - t])
                assert all(a is b for a, b in zip(v, rev, strict=True))

        ref = build(g, 4, measure=measure)
        rows = []
        order = [8, 12, 14, 0]
        rng.shuffle(order)
        for threshold in order + order[::-1]:
            gc.collect()
            wall = perf_counter()
            c = process_time()
            x = build(g, 6 if threshold else 4, threshold=threshold)
            rows.append([threshold, process_time() - c, perf_counter() - wall])
            assert x == ref
        times[name] = dict(suffix=z, full=rows)
        out.append([name, sorted(counts.items()), len(z), len(rows)])
    return out
