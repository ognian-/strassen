"""Lifetime costs on a cycle of overlapping two-position restrictions."""

import functools
import json
import operator
import pickle
import sys
from importlib.util import module_from_spec, spec_from_file_location
from subprocess import check_output
from time import perf_counter

from ..fortyfive.display import run as benchmark
from .common import old


def family(n):
    from strassen_suffix import boxes, validate

    tips, nodes = boxes(
        [
            [(0,) if (i - j) % n in (0, 1) else (0, 1) for i in range(n)]
            for j in range(n)
        ]
    )
    return validate({**dict.fromkeys(tips, ()), **nodes}, tips)


def worker(path, start, count):
    from ..thirtythree.display import build, load

    load()
    import b15_suffix_context  # noqa: F401

    cases = [family(n) for n in (13, 14, 15)]
    t = perf_counter()
    spec = spec_from_file_location("compiled_build", path)
    m = module_from_spec(spec)
    spec.loader.exec_module(m)
    setup = perf_counter() - t
    logs = []
    sizes = []
    for j in range(start, start + count):
        g = cases[j % 3]
        refs = [None, None]
        bill = [0.0, 0.0]
        for i in (j % 2, 1 - j % 2):
            t = perf_counter()
            refs[i] = (build, m.build)[i](g, 6, threshold=12)
            encoded = pickle.dumps(refs[i])
            assert pickle.loads(encoded) == refs[i]
            bill[i] = perf_counter() - t
        assert refs[0] == refs[1]
        sizes.append(len(encoded))
        logs.append(bill)
    return [setup, logs, sizes]


def run(times, inputs):
    def series(path):
        records = []
        for life in (36, 96, 288):
            jobs = []
            for j in range(0, 288, life):
                jobs.append(
                    json.loads(
                        check_output(
                            [
                                sys.executable,
                                "-B",
                                "-m",
                                __name__,
                                path,
                                str(j),
                                str(life),
                            ]
                        )
                    )
                )
            records.append([life, jobs])
        return records

    trials = benchmark(times, inputs, process=series)
    sizes = [
        functools.reduce(operator.iadd, (j[2] for j in jobs), [])
        for life, jobs in trials
    ]
    assert sizes[0] == sizes[1] == sizes[2]
    predictions = []
    for src in (old("display"), old_repeat()):
        fee, obs = src
        for rep, load, log in obs:
            steps = (
                max(
                    (i + 1 for i, (x, y) in enumerate(log) if x <= fee + load + y),
                    default=0,
                )
                + 1
            )
            predictions.append([rep, steps])
    return {"build": times["compilation"], "prior": predictions, "orders": trials}


def old_repeat():
    from ..fortyseven.common import ARCHIVE, get

    return get("display", ARCHIVE.parent / "campaign52_repeat")


if __name__ == "__main__":
    print(json.dumps(worker(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))))
