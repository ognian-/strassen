"""Replay each suffix on identical inputs with four batching policies."""

from ..thirtythree.display import load, build, Path, os
from time import process_time, perf_counter
import gc
from collections import Counter


def run(times, inputs):
    load()
    from b15_suffix_context import panels

    data = Path(os.environ.get("LARCH_DATA", Path.home() / "matsen/larch/data"))
    out = []
    for name, g in panels(data):
        z = []
        counts = Counter()

        def measure(probes):
            n = len(probes)
            counts[n] += 1
            if n < 16:
                return
            rev = list(reversed(probes))
            for batch in (False, True, True, False):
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
        for threshold in (16, 32, 64, 0, 0, 64, 32, 16):
            gc.collect()
            wall = perf_counter()
            c = process_time()
            x = build(g, 6 if threshold else 4, threshold=threshold)
            rows.append([threshold, process_time() - c, perf_counter() - wall])
            assert x == ref
        times[name] = dict(suffix=z, full=rows)
        out.append([name, sorted(counts.items()), len(z), len(rows)])
    return out
