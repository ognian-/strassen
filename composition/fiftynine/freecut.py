"""A cut at an incoming edge of a suffix ball, with all signed moves legal."""

import json
from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive import pricecut as lv
from ..fiftyseven import outwalk as o


def problem():
    P, _, (paid, _), _ = o.jobs()
    live, protected, fixed = P
    tariff = json.loads(lv.FILE.read_text())["price"]
    assert Counter(w for a, b, w in tariff) == {-1: 485, 1: 412}
    msg = [
        [len(live), *live],
        [len(protected), *protected],
        [1, *paid[0][2:]],
        *fixed,
        *o.s.F,
        [len(tariff)],
        *tariff,
        o.s.history(*P, paid)["terminal"],
    ]
    return "".join(" ".join(map(str, row)) + "\n" for row in msg)


def check(lines, cap, r):
    records = [[], []]
    for row in lines[:-1]:
        side, d, total, *hist = map(int, row.split())
        assert len(hist) == 17 and d == len(records[side])
        records[side].append([total, hist])
    title, *end = lines[-1].split()
    assert title == "result" and list(map(int, end)) == [cap + 1, 0, 0, 0]
    assert [len(t) for t in records] == [cap - r, r + 1]
    for group in records:
        assert sum(sum(row) for n, row in group) == group[-1][0]
    return {
        "radii": [cap - 1 - r, r],
        "buckets": records,
        "crossings": 0,
        "minimum": cap // 2 + 1,
    }


def run(times=None, inputs=None):
    cap, r = 64, 7
    with TemporaryDirectory() as td:
        prog = Path(td) / "price"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-o",
                str(prog),
                str(Path(__file__).with_name("_freecut.cpp")),
            ]
        )
        raw = check_output([prog, str(cap), str(r)], input=problem(), text=True)
    return check(raw.splitlines(), cap, r)
