"""Positive preview in the old single-byte game."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive.motiondelay import G, L, autom


def build(d):
    path = Path(d) / "ahead"
    check_output(
        [
            "g++",
            "-std=c++17",
            "-Wall",
            "-O3",
            "-mavx2",
            Path(__file__).with_name("_ahead.cpp"),
            "-o",
            path,
        ]
    )
    return path


def instance(mode, jobs, alphabet=None):
    _, N, C = autom(mode)
    rows = {}
    for x in range(256) if alphabet is None else alphabet:
        rows.setdefault(tuple(min(15, int(j)) for j in C[x].ravel()), x)
    return " ".join(
        map(
            str,
            [
                len(N),
                len(rows),
                *N.ravel(),
                *(v for row, x in rows.items() for v in (x, *row)),
                len(jobs),
                *(v for z in jobs for v in z),
            ],
        )
    )


def trial(exe, m, jobs, alphabet=None):
    return check_output([exe], input=instance(m, jobs, alphabet), text=True)


def replay(raw, jobs):
    sections = raw.split("job ")[1:]
    out = []
    for j, (block, (kind, scale, charge, horizon)) in enumerate(
        zip(sections, jobs, strict=True)
    ):
        num, *lines = block.splitlines()
        assert int(num) == j
        if lines[-1] == "limit":
            lines.pop()
        assert all(t.startswith("a ") for t in lines)
        rows = [list(map(int, t.split()[1:])) for t in lines]
        assert [x[0] for x in rows] == list(range(len(rows)))
        k, end, value, _, _, start = rows[-1]
        assert start >= 1 or k == horizon
        receipt = {"test": [kind, scale, charge, horizon], "records": rows}
        if start >= 1:
            gain = end - rows[start][1]
            assert value == rows[start][2] + gain
            receipt["rate"] = [gain, scale * (k - start)]
        out.append(receipt)
    return out


def run(times, inputs):
    result = {}
    with TemporaryDirectory() as d:
        exe = build(d)
        for m, name in [(L, "line"), (G, "square")]:
            jobs = [
                (1, 1, 0, 45),
                (0, 1, 0, 12 if m == L else 3),
                (2, 2, 3 if m == L else 4, 16),
            ]
            public, hidden, cap = replay(trial(exe, m, jobs), jobs)
            assert public["rate"] == ([5, 4] if m == L else [6, 4])
            assert cap["rate"] == ([3, 2] if m == L else [4, 2])
            assert all(t[1] == t[2] for t in cap["records"])
            result[name] = {"disclosed": public, "hidden": hidden, "envelope": cap}
    return result
