"""Compile the complete cold builder, including both sides of the suffix."""

import gc
import inspect
import sysconfig
from importlib.util import module_from_spec, spec_from_file_location
from random import Random
from subprocess import check_call
from tempfile import TemporaryDirectory
from time import perf_counter, process_time

from ..thirtythree.display import Path, build, load, os


def run(times, inputs, extra=True, schedule=None, process=None):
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
        times["compilation"] = perf_counter() - start
        if process:
            return process(target)
        stamp = perf_counter()
        spec = spec_from_file_location("compiled_build", target)
        compiled = module_from_spec(spec)
        spec.loader.exec_module(compiled)
        times["load"] = perf_counter() - stamp
    data = Path(os.environ.get("LARCH_DATA", Path.home() / "matsen/larch/data"))
    out = []
    rng = Random(4306)
    cases = panels(data)
    if extra:
        from b15_suffix_context import b14

        times["startup"] = perf_counter() - start
        cases = [(str(n), b14.prefix(n, True)) for n in (10, 11)]
    if schedule:
        return schedule(times, cases, build, compiled.build)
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
    from math import floor

    # One mixed pass executes both thresholds on each of the two prefixes.
    mixed = []
    for rep in [0, 1]:
        mixed.append(
            sum(
                (1 - 2 * k)
                * [w for j, s, c, w in times[name] if j == k and s == t][rep]
                for name, *_ in out
                for k in (0, 1)
                for t in (0, 12)
            )
        )
    return dict(
        compilation=times["compilation"],
        load=times["load"],
        trials={n: times[n] for n, *_ in out},
        savings=mixed,
        crossings=[
            [floor(fee / t) + 1 if t > 0 else None for t in mixed]
            for fee in (times["load"], times["load"] + times["compilation"])
        ],
    )
