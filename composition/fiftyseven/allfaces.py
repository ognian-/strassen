"""Both bounded-face obstruction systems on the entire eighteen-step population."""

from math import comb
from pathlib import Path
from subprocess import check_output
from subprocess import run as execute
from tempfile import TemporaryDirectory

from ..fiftyfive._motionmenus import dual
from ..fiftysix.trianglebank import steps
from ..liv_pilot.punctures import cells, ray_reader


def feed(n):
    F = list(cells(n))
    read = ray_reader(n, [x[0] for x in F])
    G = dual(n)
    E = sorted(G)
    L = [n, len(E), *(int(t[2] < n) for t in F)]
    V = {(0, 0): 0}
    for e, d in zip(E, steps(E), strict=True):
        a, b = e
        x = read((e,))
        left, right = G[e] if len(G[e]) == 2 else (*G[e], 0)
        L.extend(
            [
                V.setdefault(a, len(V)),
                d,
                V.setdefault(b, len(V)),
                left,
                right,
                len(x),
                *x,
            ]
        )
    return " ".join(map(str, L)) + "\n"


def build(tmp):
    source = Path(__file__).with_name("_allfaces.cpp")
    obj = Path(tmp) / "faces"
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
    lines = iter(text.splitlines())
    base = list(map(int, next(lines).split()[1:]))
    assert base[0] == comb(3 * n, n) * comb(2 * n, n)
    out = {"n": n, "base": base}

    def hist():
        return {int(a): int(b) for x in next(lines).split() for a, b in [x.split(":")]}

    for key in ["based", "free"]:
        s = list(map(int, next(lines).split()[1:]))
        m = hist()
        w = hist()
        sizes = hist()
        assert sum(m.values()) == out.get("based", {"summary": s})["summary"][0]
        assert sum(w.values()) == sum(sizes.values())
        assert sum(k * v for k, v in m.items()) == sizes.get(1, 0)
        assert s[3] == sum(v for k, v in m.items() if k)
        assert s[0] == s[3] + s[5]
        out[key] = {"summary": s, "single": m, "faces": w, "cells": sizes}
    assert next(lines, None) is None
    return out


def run(times, inputs):
    with TemporaryDirectory() as h:
        f = build(h)
        return [
            parse(n, check_output([str(f)], input=feed(n), text=True))
            for n in range(3, 7)
        ]
