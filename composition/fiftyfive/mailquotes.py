"""Issue the next lease quote asynchronously while a fresh display job runs."""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from .quotes import COST, choose, expected, observe

NOW = (3000, 1000, 1000, 3000, 3000, 1000)
POST = (1000, 3000, 3000, 1000, 1000)
REVISED = (2, 4)


def read(path):
    start = perf_counter_ns()
    text = check_output(
        [
            sys.executable,
            "-B",
            "-c",
            "import json,sys; print(json.load(open(sys.argv[1])))",
            str(path),
        ]
    )
    return int(text), [start, perf_counter_ns()]


def decisions(k, current, delayed):
    flag = k in REVISED
    prices = [3000, delayed, current if flag else delayed, current]
    queries = [0, int(k > 0), int(k > 0) + int(flag), 1]
    result = []
    for quote, q in zip(prices, queries, strict=True):
        a = choose(36, (quote, 10000))
        assert a in (0, 1)
        loss = max(0, 1799 - current) - a * (1799 - current) + COST * q
        result.append([a, q, loss])
    return result


def run(times, inputs):
    result = []
    with TemporaryDirectory() as d, ThreadPoolExecutor(max_workers=1) as pool:
        dest = Path(d) / "installed.so"
        path = Path(d) / "fee.json"
        times["build"] = observe("build", dest)
        times["immediate"] = []
        times["overlap"] = []
        times["workers"] = []
        delayed = 3000
        for k, rent in enumerate(NOW):
            path.write_text(json.dumps(rent))
            current, reading = read(path)
            times["immediate"].append(reading)
            assert current == rent
            assert k in REVISED or current == delayed
            result.append(decisions(k, current, delayed))
            if k < len(POST):
                path.write_text(json.dumps(POST[k]))
            # Receive the next posting only after this worker finishes.
            start = perf_counter_ns()
            if k < len(POST):
                pending = pool.submit(read, path)
            item = observe("trial", dest, 0, 36, 0, None)
            end = perf_counter_ns()
            times["workers"].append(item)
            assert [v[-1] for v in item[-1][3]] == expected()[:36]
            if k < len(POST):
                delayed, (a, b) = pending.result()
                assert delayed == POST[k]
                times["overlap"].append([start, end, a, b])
    return {"now": NOW, "post": POST, "revision": REVISED, "decisions": result}
