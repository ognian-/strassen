"""Physical quotes for the installed and cold worker menus."""

import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from ..fiftyfive.quotes import expected, observe

OFFERS = (
    ((1000, 9100), (4100, 3900), (2350, 1200)),
    ((2100, 7600), (6900, 8800), (8500, 3400)),
    ((6200, 11400), (16100, 16700), (14300, 7600)),
)
CALLS = (36, 96, 288) * 3
CURRENT = "HBLBLHLHB"
CHANGES = (4, 7)
POST = "LHB"


def alternatives(i):
    return tuple(tuple(v + 11 * (i + 1) for v in m) for m in OFFERS[i % 3])


def offer(i, early=False):
    j = POST.index(CURRENT[i])
    return alternatives(i)[(j + int(early and i in CHANGES)) % 3]


def read(path):
    start = perf_counter_ns()
    v = json.loads(
        check_output(
            [
                sys.executable,
                "-B",
                "-c",
                "import json,sys; print(json.dumps(json.load(open(sys.argv[1]))))",
                str(path),
            ]
        )
    )
    return v, [start, perf_counter_ns()]


def run(times, inputs):
    sizes = expected()
    script = []
    times.update(threads=os.cpu_count(), read=[], build=[], workers=[], overlap=[])
    with TemporaryDirectory() as d, ThreadPoolExecutor(max_workers=1) as reader:
        path = Path(d) / "menu.json"
        old = Path(d) / "old.so"
        times["build"].append(observe("build", old))
        prev = None
        for i, n in enumerate(CALLS):
            path.write_text(json.dumps(offer(i)))
            fee, span = read(path)
            assert fee == list(offer(i))
            assert (fee != prev) == (i in CHANGES or i == 0)
            script.append([n, prev, i in CHANGES, fee])
            times["read"].append(span)
            new = Path(d) / f"new{i}.so"
            times["build"].append(observe("build", new))
            rev = i // 3 % 2
            order = [new, old] if rev else [old, new]
            if i + 1 < len(CALLS):
                path.write_text(json.dumps(offer(i + 1, True)))
                before = perf_counter_ns()
                pending = reader.submit(read, path)

            def trial(target, n=n):
                return observe("trial", target, 0, n, 0, None)

            if i % 2:
                with ThreadPoolExecutor(max_workers=2) as pool:
                    pair = list(pool.map(trial, order))
            else:
                pair = list(map(trial, order))
            end = perf_counter_ns()
            if i + 1 < len(CALLS):
                prev, (a, b) = pending.result()
                assert prev == list(offer(i + 1, True))
                times["overlap"].append([before, end, a, b])
            if rev:
                pair.reverse()
            for item in pair:
                assert [z[-1] for z in item[-1][3]] == sizes[:n]
            times["workers"].append(pair)
            new.unlink()
    return {"script": script, "sizes": sizes}
