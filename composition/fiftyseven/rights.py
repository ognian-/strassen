"""Numbers of future languages on the two all-odd clocks."""

from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fortyseven.common import past


def census(trials):
    with TemporaryDirectory() as loc:
        exe = Path(loc) / "rights"
        check_call(
            [
                "g++",
                "-std=c++17",
                "-O3",
                "-Wall",
                "-Wextra",
                Path(__file__).with_name("_rights.cpp"),
                "-o",
                exe,
            ]
        )
        lines = check_output(
            [exe],
            input="".join(f"{b} {n} {f}\n" for b, n, f in trials),
            text=True,
        ).splitlines()
    result = {}
    for line in lines:
        B, *data = map(int, line.split())
        result.setdefault(str(B), []).append(data)
    return result


def run(times, inputs):
    rights = census([(4, 14, 8), (5, 13, 8)])
    old = past(56, "radialjoins")["rights"]
    for row, (i, N, m, f) in zip(rights["4"][:10], old, strict=True):
        assert row[:3] == [i, N, m]
        assert [row[3 + k] for k in (1, 2, 4, 6)] == f
    for i, N, states, parts, *counts in rights["4"]:
        assert parts <= 2 and states <= 4 * (1 + 4 * ((1 << i) - 2))
        for f, count in enumerate(counts, 1):
            if i >= 2:
                assert count * (3**f + (1 << (i + f - 1))) >= (1 << (i - 2)) * (3**f)
    return rights
