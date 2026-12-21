"""Measure Python allocation peaks on one graph in a fresh process."""

import gc
import json
import os
import sys
import tracemalloc
from pathlib import Path
from time import perf_counter

from .display import build
from .larch import load


def measure(which):
    load()
    from b15_suffix import truth_table
    from b15_suffix_context import panels

    path = Path(os.environ.get("LARCH_DATA", Path.home() / "matsen/larch/data"))
    g = next(g for name, g in panels(path) if name == "optimized")
    method = {"context": build, "reference": truth_table}[which]
    gc.collect()
    tracemalloc.start(1)
    start = perf_counter()
    (total, support), stats = method(g)
    seconds = perf_counter() - start
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert len(support) == 8545 and total > 0
    return dict(
        method=which,
        seconds=seconds,
        peak_bytes=peak,
        retained_bytes=current,
        gates=stats["gates"],
        states=stats["states"],
    )


if __name__ == "__main__":
    print(json.dumps(measure(sys.argv[1])))
