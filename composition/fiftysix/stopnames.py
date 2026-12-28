"""Audit all depth-eight naming leaves with both the old and improved repair."""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfour.allnames import describe, expand, old
from ..fiftythree.walks import source
from ..fortyseven.common import past


def census(keys):
    # Instrument the exact LIV walk rather than changing tie or depth logic.
    folder = Path(__file__).parents[1] / "fiftyfour"
    s = (folder / "allnames.cpp").read_text()
    for before, after in (
        (
            "  int low = 999",
            "  int effective_min=999, effective_max=-1;\n  int low = 999",
        ),
        (
            "floorPeak = max(floorPeak",
            "effective_min=min(effective_min,p[0]); effective_max=max(effective_max,p[0]); floorPeak = max(floorPeak",
        ),
        ("<< saved;", "<< saved << ' ' << effective_min << ' ' << effective_max;"),
    ):
        assert s.count(before) == 1
        s = s.replace(before, after)
    data = source()
    with TemporaryDirectory() as d:
        path = Path(d) / "all"
        h = path.with_suffix(".cpp")
        h.write_text(s)
        check_call(
            ["g++", "-std=c++20", "-O3", "-march=native", "-I", folder, h, "-o", path]
        )

        def solve(t):
            row = check_output(
                [path], text=True, input=data + "".join(f"{i}\n" for i in t)
            )
            v = np.fromstring(row, dtype=np.int64, sep=" ").reshape(len(t), 32)
            assert np.array_equal(v[:, 0], t)
            return v

        with ThreadPoolExecutor(max_workers=2) as pool:
            return np.concatenate(list(pool.map(solve, np.array_split(keys, 16))))


def run(times, inputs):
    p = expand(old("forests")["index"]).min(1).astype(np.int64)
    k = np.flatnonzero(p)
    raw = census(k)
    a = raw[:, 11] < raw[:, 12]
    b = raw[:, 15] < raw[:, 16]
    c = raw[:, 30] < raw[:, 31]
    assert json.loads(json.dumps(describe(raw[:, :30], p[k]))) == past(54, "allnames")
    assert (
        (a & b).sum() == 371
        and raw[:, 23].max() == 1506
        and np.array_equal(raw[:, 17] - raw[:, 29], raw[:, 27])
    )
    delta = (
        (raw[:, 15] != raw[:, 30])
        | (raw[:, 16] != raw[:, 31])
        | (raw[:, 17] != raw[:, 27])
    )
    assert np.all(raw[delta, 20] > 0)
    return {
        "totals": [int(raw[:, j].sum()) for j in (15, 16, 30, 31, 24, 25, 26, 27, 29)],
        "patterns": np.bincount(4 * a + 2 * b + c, minlength=8).tolist(),
        "changed": raw[delta][:, [0, 15, 16, 17, 20, 30, 31, 27]].tolist(),
        "records": raw[c][:, [0, 11, 12, 30, 31, 27]].tolist(),
    }
