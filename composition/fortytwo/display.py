"""Measure contiguous reversal, materialization and packing on the same records."""

from ..thirtythree.display import load, build, Path, os
from time import process_time, perf_counter
import gc
from random import Random
from collections import Counter


def run(times, inputs):
    from tempfile import TemporaryDirectory
    from subprocess import check_output
    import ctypes as ct

    with TemporaryDirectory() as d:
        target = Path(d) / "suffix.so"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-fPIC",
                "-shared",
                Path(__file__).with_name("suffix.cpp"),
                "-o",
                target,
            ]
        )
        revptr = ct.CDLL(str(target)).reverse_items
    revptr.argtypes = [ct.c_void_p, ct.c_void_p, ct.c_size_t]
    revptr.restype = None
    load()
    rng = Random(4206)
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
            rng.randrange(2)  # Keep the original randomized stream.

            array = ct.py_object * n
            src, dst = array(*probes), array()

            def native(pack, materialize):
                # References are borrowed from probes, which outlives both arrays.
                revptr(array(*probes) if pack else src, dst, n)
                return list(dst) if materialize else dst

            modes = [0, 1, 2, 3]
            rng.shuffle(modes)
            for batch in modes + modes[::-1]:
                t = perf_counter()
                c = process_time()
                for _ in range(32):
                    if batch:
                        v = native(batch == 3, batch > 1)
                    else:
                        p = probes.copy()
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
