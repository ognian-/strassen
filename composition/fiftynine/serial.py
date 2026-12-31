"""The earlier stopped serial projection with the true price/debt boundary."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from .loops import o


def graph(tmp):
    exe = Path(tmp) / "build"
    out = Path(tmp) / "arcs"
    check_output(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-o",
            str(exe),
            str(Path(__file__).with_name("_serial.cpp")),
        ]
    )
    raw = check_output([exe, out], text=True, input=o.jobs()[-1])
    record = {"strip": []}
    for l in raw.splitlines():
        name, *values = l.split()
        row = list(map(int, values))
        if name == "strip":
            record[name].append(row)
        else:
            assert name not in record
            record[name] = row
    n, m, _f, c, _s = record["graph"]
    assert sum(record["dates"]) == sum(record["distances"]) == n - 1
    assert (n, m, c) == (1572241, 7512179, 48)
    first, second, old = record["strip"]
    assert first[2:] == [m, 227313, 48, 48]
    assert second == [54053, 557, 227313, 227313, 48, 48]
    assert old[-2:] == [-278, -278]
    return record, out


def run(times=None, inputs=None):
    with TemporaryDirectory() as td:
        return graph(td)[0]
