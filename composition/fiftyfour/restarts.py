"""Interleaved physical recompilation and reuse across fresh display workers."""

import json
import os
import pickle
import shutil
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter_ns as tick
from time import process_time_ns as cpu
from time import time_ns

from ..fiftythree.display import family
from .common import old


def system():
    a, *vec = Path("/proc/stat").read_text().splitlines()[0].split()
    assert a == "cpu"
    u, n, s, idle, wait, irq, soft, steal = map(int, vec[:8])
    return [time_ns(), u + n + s + irq + soft + steal, idle + wait, *os.getloadavg()]


def compile_to(binary):
    # All cold builds in their own interpreter, including Cython startup.
    from ..fortyfive.display import run as benchmark

    t = tick()
    T = {}
    benchmark(T, None, process=lambda p: shutil.copyfile(p, binary))
    return [tick() - t, round(10**9 * T["compilation"]), Path(binary).stat().st_size]


def predict(bill, load, n, fee):
    assert len(bill) == 12 and n % 12 == 0
    return sum(a - b for a, b, *_ in bill) * (n // 12) - fee - load


def worker(binary, start, n, fee, prev):
    t0 = tick()
    from ..thirtythree.display import build, load

    load()
    import b15_suffix_context  # noqa:F401

    cases = [family(n) for n in (13, 14, 15)]
    prep = tick() - t0
    t = tick()
    spec = spec_from_file_location("compiled_build", binary)
    m = module_from_spec(spec)
    spec.loader.exec_module(m)
    setup = tick() - t
    values = []
    check = 0
    forecast = None
    for j in range(start, start + n):
        if j == start + 12:
            forecast = predict(values, setup, n, fee)
        inputs = cases[j % 3]
        refs = [None, None]
        bill = [None] * 2
        times = [None] * 2
        sizes = [None] * 2
        for i in [j % 2, 1 - j % 2]:
            t, c = tick(), cpu()
            refs[i] = (build, m.build)[i](inputs, 6, threshold=12)
            encoded = pickle.dumps(refs[i])
            assert pickle.loads(encoded) == refs[i]
            times[i] = cpu() - c
            bill[i] = tick() - t
            sizes[i] = len(encoded)
        t = tick()
        assert refs[0] == refs[1] and sizes[0] == sizes[1]
        check += tick() - t
        values.append([*bill, *times, sizes[0]])
    assert forecast is not None
    return [prep, setup, check, forecast, prev, values, tick() - t0]


def child(*args):
    t = tick()
    z = check_output([sys.executable, "-B", "-m", __name__, *map(str, args)])
    return [tick() - t, json.loads(z)]


def run(times, inputs):
    # Each series gets a new directory and a corresponding build ledger.
    ledger = []
    records = []
    serial = 0

    def new(path):
        start = system()
        cost, work = child("build", path)
        ledger.append([start, system(), cost, work])
        assert cost >= work[0] >= work[1] > 0 and work[-1] > 0
        return len(ledger) - 1

    with TemporaryDirectory() as d:
        ready = Path(d) / "ready.so"
        available = new(ready)
        for n in (36, 96, 288):
            shared = Path(d) / f"shared{n}.so"
            tracked = None
            previous = dict.fromkeys(("cold", "reuse", "ready"))
            for start in range(0, 288, n):
                variants = ["cold", "reuse", "ready"]
                if serial % 2:
                    variants.reverse()
                for kind in variants:
                    if kind == "cold":
                        path = Path(d) / f"cold{serial}.so"
                        source = new(path)
                        purchase = True
                    elif kind == "reuse":
                        path = shared
                        purchase = tracked is None
                        if purchase:
                            tracked = new(shared)
                        source = tracked
                    else:
                        path = ready
                        purchase = False
                        source = available
                    # Give every treatment the same horizon as its actual lifetime.
                    # Shared build is charged once in the measurement of that series.
                    fee = ledger[source][2] if purchase else 0
                    begin = system()
                    wall, data = child("trial", path, start, n, fee, previous[kind])
                    assert wall >= data[-1]
                    previous[kind] = predict(
                        data[5][:12],
                        data[1],
                        n,
                        ledger[source][2] if kind == "cold" else 0,
                    )
                    assert data[3] == predict(data[5][:12], data[1], n, fee)
                    records.append(
                        [
                            n,
                            start,
                            serial,
                            kind,
                            source,
                            fee,
                            begin,
                            system(),
                            wall,
                            data,
                        ]
                    )
                    if kind == "cold":
                        path.unlink()
                serial += 1
    expected = [s for _, _, L in old("display")["orders"][0][1] for s in L]
    assert len(ledger) == 16 and len(records) == 36
    for n, start, _, _, _, _, _, _, _, data in records:
        assert [r[-1] for r in data[5]] == expected[start : start + n]
    return {"build": ledger, "workers": records, "threads": os.cpu_count()}


if __name__ == "__main__":
    if sys.argv[1] == "build":
        print(json.dumps(compile_to(sys.argv[2])))
    else:
        print(
            json.dumps(
                worker(
                    sys.argv[2],
                    *map(int, sys.argv[3:6]),
                    None if sys.argv[6] == "None" else int(sys.argv[6]),
                )
            )
        )
