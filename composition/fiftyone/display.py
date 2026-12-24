"""Measure resident code with a fresh loader per run."""

import json
import sys
from subprocess import check_output
from time import perf_counter

from ..fortyfive.display import run as benchmark


def worker(path, rep):
    from importlib.util import module_from_spec, spec_from_file_location

    from ..thirtythree.display import build, load

    load()
    from b15_suffix_context import b14

    cases = [b14.prefix(n, bool(rep)) for n in (12, 13, 14)]
    t = perf_counter()
    spec = spec_from_file_location("compiled_build", path)
    m = module_from_spec(spec)
    spec.loader.exec_module(m)
    fee = perf_counter() - t
    bills = [0.0, 0.0]
    log = []
    for j in range(512):
        g = cases[(j + rep // 2) % 3]
        refs = []
        for i in [(rep + j) % 2, 1 - (rep + j) % 2]:
            t = perf_counter()
            refs.append((build, m.build)[i](g, 6, threshold=12))
            import pickle

            assert pickle.loads(pickle.dumps(refs[-1])) == refs[-1]
            bills[i] += perf_counter() - t
        assert refs[0] == refs[1]
        log.append(bills[:])
        if bills[0] - bills[1] > float(sys.argv[3]) + fee:
            break
    return [rep, fee, log]


def run(times, inputs):
    def process(path):
        return [
            json.loads(
                check_output(
                    [
                        sys.executable,
                        "-B",
                        "-m",
                        __name__,
                        path,
                        str(r),
                        str(times["compilation"]),
                    ]
                )
            )
            for r in range(2)
        ]

    trials = benchmark(times, inputs, process=process)
    return [times["compilation"], trials]


if __name__ == "__main__":
    print(json.dumps(worker(sys.argv[1], int(sys.argv[2]))))
