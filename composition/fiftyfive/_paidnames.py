"""Measure the original directed walk, its optional repair and capacity losses."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from random import Random
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfour.smoothcuts import keys
from ..fiftythree.walks import source
from ..fortyseven.common import past

MOVABLE = [50, 51, 52, 54, 56, 57, 58, 60, 62, 63]
REP = [
    [51, 52, 54, 57, 62, 63, 56, 50, 58, 60],
    [51, 52, 54, 58, 50, 56, 57, 63, 62, 60],
    [51, 54, 56, 57, 58, 62, 63, 50, 60, 52],
]


def full(names):
    d = dict(zip(MOVABLE, names, strict=True))
    return [d.get(i, i) for i in range(50, 67)]


def menus():
    old = past(54, "namepolicies")
    rows = [full(MOVABLE), old["first"], old["second"]] + [full(x) for x in REP]
    for i in range(55180, 55188):
        x = MOVABLE.copy()
        Random(i).shuffle(x)
        rows.append(full(x))
    return rows


def physical():
    menu = menus()
    start = (
        source()
        + str(len(menu))
        + "\n"
        + "".join(" ".join(map(str, row)) + "\n" for row in menu)
    )
    dtype = np.dtype([("data", "=i4", 11), ("harm", "u1", 48)])
    with TemporaryDirectory() as d:
        path = Path(d) / "walk"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                Path(__file__).with_name("namedwork.cpp"),
                "-o",
                path,
            ]
        )

        def solve(chunk):
            raw = check_output(
                [path], input=(start + "".join(str(i) + "\n" for i in chunk)).encode()
            )
            z = np.frombuffer(raw, dtype=dtype).reshape(len(chunk), len(menu) * 2)
            v = z["data"]
            assert np.all(v[:, :, 0] == chunk[:, None])
            assert np.all(v[:, :, 4] + v[:, :, 5] - v[:, :, 8] == z["harm"].sum(axis=2))
            return z

        with ThreadPoolExecutor(max_workers=2) as pool:
            return np.concatenate(list(pool.map(solve, np.array_split(keys(), 12))))
