"""Parity of cross-block carries and larger exact omission classes."""

from pathlib import Path
from subprocess import check_call
from tempfile import TemporaryDirectory

from ..fortyseven.common import get
from .firsteven import test
from .omissions import sweep

REQUIRES = ("omissions", "firsteven")


def build(h):
    exe = Path(h) / "omit"
    check_call(
        [
            "g++",
            "-std=c++17",
            "-Wall",
            "-Wextra",
            "-O3",
            "-march=native",
            Path(__file__).with_name("_halves.cpp"),
            "-o",
            exe,
        ]
    )
    return exe


def expand(exe, waves, depth, limit):
    k0 = waves[-1][-1]
    direct = []
    for k in k0[1 : 1 + limit]:
        t = next((b for b in range(depth + 1, 52) if test(exe, k, b)), None)
        direct.append([k, t])
        if not t:
            break
    return direct, direct[-1][0] if not direct[-1][1] else k0[len(direct) + 1]


def run(times, inputs):
    depth = 41
    with TemporaryDirectory() as h:
        exe = build(h)
        waves = sweep(exe, depth)
        prior = get("omissions", inputs)
        assert waves[:27] == prior["waves"]
        for k, r in get("firsteven", inputs)["columns"]:
            assert r == next((b for b in range(28, 35) if test(exe, k, b)), None)
            assert r == next(
                (b for b, _, _, _, s in waves[:34] if k % (1 << b) not in s), None
            )
        direct, first = expand(exe, waves, depth, 20)
    return {"waves": waves[27:], "direct": direct, "first_open": first}
