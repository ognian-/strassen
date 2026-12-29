"""Search all punctured physical receivers with two fresh measurements."""

from tempfile import TemporaryDirectory
from time import perf_counter

from ._puncture import native, readings, screening


def run(times, inputs):
    out = {}
    with TemporaryDirectory() as loc:
        exe = native(loc)
        for p in (6, 7):
            start = perf_counter()
            _W, base, extra, Q, t, d = readings(p)
            result = screening(exe, len(base), Q, t, d)
            result["base"] = base
            result["extra"] = extra
            result["determinant"] = d
            out[str(p)] = result
            times[str(p)] = perf_counter() - start
    return out
