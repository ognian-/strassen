"""Compile the complete cold builder, including both sides of the suffix."""

from ..thirtythree.display import load, build, Path, os
from time import process_time, perf_counter
from random import Random
from tempfile import TemporaryDirectory
from subprocess import check_call
from importlib.util import spec_from_file_location, module_from_spec
import gc
import inspect
import sysconfig


def run(times, inputs, extra=False):
    load()
    from b15_suffix_context import panels

    start = perf_counter()
    with TemporaryDirectory() as d:
        from Cython.Compiler.Main import compile as cython_compile

        pyx = Path(d) / "compiled_build.pyx"
        pyx.write_text(
            "from collections import defaultdict\n" + inspect.getsource(build)
        )
        result = cython_compile(str(pyx), language_level=3)
        assert not result.num_errors
        target = pyx.with_suffix(".so")
        check_call(
            [
                "gcc",
                "-fPIC",
                "-shared",
                "-O3",
                "-I" + sysconfig.get_path("include"),
                result.c_file,
                "-o",
                target,
            ]
        )
        spec = spec_from_file_location("compiled_build", target)
        compiled = module_from_spec(spec)
        spec.loader.exec_module(compiled)
    data = Path(os.environ.get("LARCH_DATA", Path.home() / "matsen/larch/data"))
    out = []
    rng = Random(4306)
    cases = panels(data)
    if extra:
        from b15_suffix_context import b14

        times["startup"] = perf_counter() - start
        cases = [(str(n), b14.prefix(n, True)) for n in (10, 11)]
    for name, g in cases:
        order = [(k, t) for k in range(2) for t in (0, 12)]
        rng.shuffle(order)
        ref = None
        records = []
        for k, t in order + order[::-1]:
            gc.collect()
            wall = perf_counter()
            cpu = process_time()
            z = [build, compiled.build][k](g, 6 if t else 4, threshold=t)
            records.append([k, t, process_time() - cpu, perf_counter() - wall])
            if ref is None:
                ref = z
            assert z == ref
        times[name] = records
        out.append([name, order, len(records), ref[1]])
    return out
