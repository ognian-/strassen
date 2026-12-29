"""Seventy-four sites per panel on the eighteen-step population."""

from pathlib import Path
from subprocess import check_output
from subprocess import run as execute
from tempfile import TemporaryDirectory

from ..fortyseven.common import get
from ..liv_pilot.punctures import cells
from .allfaces import feed

REQUIRES = ("allfaces",)


def base():
    return [
        *range(1, 17),
        *range(18, 26),
        *range(37, 43),
        46,
        47,
        *range(73, 98),
        *range(109, 115),
        118,
        119,
        125,
        126,
        127,
        145,
        147,
        148,
        181,
        183,
        184,
    ]


def rotate(n, sites):
    table = {z: i + 1 for i, (z, *_) in enumerate(cells(n))}
    chosen = set(sites)
    return sorted(table[-b, a - b] for j, (a, b) in enumerate(table, 1) if j in chosen)


def bank(n, start):
    rows = [start]
    for _ in range(2):
        rows.append(rotate(n, rows[-1]))
    assert rotate(n, rows[-1]) == rows[0]
    return rows


def run(times, inputs):
    data = get("allfaces", inputs)[-1]
    panels = bank(6, base())
    assert all(len(s) == 74 for s in panels)
    text = feed(6) + "".join(" ".join(map(str, [len(t), *t])) + "\n" for t in panels)
    with TemporaryDirectory() as h:
        f = Path(h) / "threefold"
        source = Path(__file__).with_name("_threefold.cpp")
        execute(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                str(source),
                "-o",
                str(f),
            ],
            check=True,
        )
        a, b, c, m = [
            list(map(int, l.split()))
            for l in check_output([str(f)], input=text, text=True).splitlines()
        ]
    result = {"n": 6, "panels": panels, "summary": m}
    assert m[0] == data["based"]["summary"][0]
    for w, v in zip(["based", "free", "both"], [a, b, c], strict=True):
        assert (
            len(v) == 8
            and v[3] == v[7] == 0
            and [sum(v[:4]), sum(v[4:])] == data["base"][:2]
        )
        result[w] = {"walks": v[:4], "tables": v[4:]}
    return result
