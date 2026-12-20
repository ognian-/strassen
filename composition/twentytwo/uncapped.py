"""One full extension per host on windows still exposed to the span test."""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import check_output
from subprocess import run as command
from tempfile import TemporaryDirectory
from time import perf_counter

from ..thirteen.matrix import encode, variants


def run(times, inputs):
    rows = json.loads((inputs / "automatic.json").read_text())
    hosts = {k: encode(h) for k, h in variants()}
    with TemporaryDirectory() as d:
        exe = Path(d) / "uncapped"
        command(
            [
                "g++",
                "-O3",
                "-march=native",
                "-std=c++17",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                exe,
            ],
            check=True,
        )

        def process(k):
            m = min((r[4], r[0]) for r in rows[k] if r[1])[1]
            start = perf_counter()
            row = list(
                map(int, check_output([exe], input=hosts[k] + str(m) + "\n", text=True).split())
            )
            assert row[0] == m
            times[k] = perf_counter() - start
            return k, row

        with ThreadPoolExecutor(12) as pool:
            return dict(pool.map(process, hosts))
