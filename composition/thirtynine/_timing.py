"""Uninstrumented CPU and wall controls in a dedicated process."""

from ..thirtythree.display import load, build, Path, os
from time import process_time, perf_counter
import gc
import json


def repeat():
    load()
    from b15_suffix_context import panels

    out = {}
    path = Path(os.environ.get("LARCH_DATA", Path.home() / "matsen/larch/data"))
    for name, g in panels(path):
        actual = build(g, 4)
        out[name] = []
        for variant in (6, 4, 4, 6):
            gc.collect()
            wall = perf_counter()
            cpu = process_time()
            result = build(g, variant)
            out[name].append([variant, process_time() - cpu, perf_counter() - wall])
            assert actual == result
    return out


if __name__ == "__main__":
    print(json.dumps(repeat()))
