"""Orbits of directed count tables, with a choice of one image per coset."""

from itertools import permutations
from math import comb
from pathlib import Path
from subprocess import check_output
from subprocess import run as execute
from tempfile import TemporaryDirectory

from ..fiftyfive._motionmenus import dual
from ..fortyseven.common import get
from ..liv_pilot.punctures import cells
from . import allfaces

REQUIRES = ("allfaces",)


def actions():
    for s in (1, -1):
        for p in permutations(range(3)):

            def image(t, s=s, p=p):
                v = (*t, 0)
                return tuple(s * (v[i] - v[p[2]]) for i in p[:2])

            yield s, image


def edge_table(n):
    D = {e: i for i, e in enumerate(sorted(dual(n)))}
    result = []
    for s, image in actions():
        result.append([D[tuple(map(image, e[::s]))] for e in D])
    return result


def site_table(n):
    D = {c[0]: i + 1 for i, c in enumerate(cells(n))}
    return [[D[image(site)] for site in D] for _, image in actions()]


def feed(n):
    return allfaces.feed(n) + "".join(
        " ".join(map(str, row)) + "\n" for row in edge_table(n)
    )


def build(tmp):
    source = Path(__file__).with_name("_symfaces.cpp")
    obj = Path(tmp) / "sfaces"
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
            str(obj),
        ],
        check=True,
    )
    return obj


def parse(n, text):
    a, b, *lines = text.splitlines()
    base = list(map(int, a.split()[1:]))
    freq = {int(t): int(w) for x in b.split() for t, w in [x.split(":")]}
    assert (
        base[1] == comb(3 * n, n) * comb(2 * n, n)
        and sum(k * v for k, v in freq.items()) == base[2]
        and sum(freq.values()) == base[5]
    )
    # The per-mode histograms in this file are on representatives.
    ref = allfaces.parse(n, "\n".join(["base " + str(base[1]), *lines]))
    return {
        "n": n,
        "base": base,
        "multiplicity": freq,
        "based": ref["based"],
        "free": ref["free"],
    }


def finish(data, inputs):
    for control, row in zip(get("allfaces", inputs), data[:-1], strict=True):
        assert control["n"] == row["n"]
        assert row["base"][1:5] == [
            *control["base"][:2],
            *control["based"]["summary"][:2],
        ]
    return data


def run(times, inputs):
    with TemporaryDirectory() as h:
        f = build(h)
        return finish(
            [
                parse(n, check_output([str(f)], input=feed(n), text=True))
                for n in range(3, 8)
            ],
            inputs,
        )
