"""Resource measurement separate from deterministic motionfiles results.

Run with python -B -m composition.fiftyfour._motionmemory in a fresh process.
The native DP vector lives outside Python's allocation tracker.
"""

import json
import tracemalloc

from ._files import source
from ._motion import ACCESS, MODELS, WIDTHS, table
from ._motioncodec import library, read, write
from ._prioritysets import build
from .motionfiles import choose


def peak(f, *args):
    tracemalloc.start()
    try:
        value = f(*args)
        _, size = tracemalloc.get_traced_memory()
        return value, size
    finally:
        tracemalloc.stop()


def measure():
    # The longest source in the registered cohort. For an independent
    # installation measure the table maker separately from import and build.
    data = source(2, 15)
    tables, setup = peak(lambda: {m: table(m) for m in MODELS})
    answer = {"tables": setup, "input": len(data)}
    with build("motion", ("-fPIC", "-shared")) as path:
        lib = library(path)
        for m in MODELS:
            for d in ACCESS:
                t = tables[m]
                (_, win), search = peak(choose, lib, data, t, d)
                n, _, j, p, decisions = win
                (msg, _, _), writer = peak(write, data, t, WIDTHS[j], d, p, decisions)
                restored, reader = peak(read, msg)
                assert restored == data and len(msg) == n
                answer[f"{m}/{d}"] = [search, writer, reader]
    return answer


if __name__ == "__main__":
    print(json.dumps(measure()))
