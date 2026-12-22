"""Reoptimize the second mask for the worst third alphabet, then for paid bits."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from ..thirty.common import old
from ..twentynine.signed import m
from .common import get


def run(times, inputs):
    _, trials = m.prepare()
    refs = iter(get("sensors")["damaged"])
    text = []
    tests = []
    for trial, report in zip(trials, old("signed")["reports"], strict=True):
        states, bit, goals = trial[3]
        rows = [(p, s, h) for p, _, rs in report["faults"] for s, h, *_ in rs]
        text.append([len(states), len(goals), 2 * bit, len(rows)])
        text.append(states)
        text.append(
            [
                sum(1 << j for j, g in enumerate(goals) if g >> i & 1)
                for i in range(len(states))
            ]
        )
        for p, s, h in rows:
            ref = next(refs)
            assert [p, s] == ref[:2]
            text.append([p, s, ref[5][0]])
            tests.append((states, p, s, ref))
    assert next(refs, None) is None
    with TemporaryDirectory() as d:
        exe = Path(d) / "counts"
        check_output(
            [
                "g++",
                "-O3",
                "-std=c++20",
                Path(__file__).with_name("counts.cpp"),
                "-o",
                exe,
            ]
        )
        lines = check_output(
            [exe], text=True, input="\n".join(" ".join(map(str, row)) for row in text)
        ).splitlines()
    out = []
    for (states, p, s, ref), line in zip(tests, lines, strict=True):
        cap, paid, u, *after = map(int, line.split())
        assert len(after) == u.bit_count() + 1 and cap <= ref[5][0]
        parts = [
            sum(1 << j for j, x in enumerate(states) if (x & u).bit_count() == k)
            for k in range(u.bit_count() + 1)
        ]
        out.append([p, s, ref[2], cap, [paid, u, list(zip(parts, after))]])
    return out
