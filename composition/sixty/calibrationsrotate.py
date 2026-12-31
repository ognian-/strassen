"""Exact minimizer counts at the prior, and route replays after every purchase."""

import argparse
import json
from itertools import chain
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory
from types import FunctionType

from ..fiftynine import rotpair as old


def parse(s):
    v = iter(s)

    def node(a):
        if next(v) == "0":
            return (a,), a + 1
        L, b = node(a)
        R, c = node(b)
        return (b, L, R), c

    A, n = node(0)
    assert 2 * n - 1 == len(s)
    return A


def run():
    sets = [
        (j, H) for j in range(len(old.past(56, "missbranch"))) for H in old.address(j)
    ]
    hist = old.past(57, "calibrations_pascal")
    controls = {(i, q): r for i, q, r in old.past(59, "rotpair")["runs"]}
    data = []
    for _, H in sets:
        for q in range(5):
            L, R = old.nav(old.kernel(H, q))
            data.append(
                " ".join(
                    map(str, [len(H), *chain.from_iterable(L), *chain.from_iterable(R)])
                )
            )
    with TemporaryDirectory() as d:
        path = Path(d) / "trees"
        check_call(
            [
                "g++",
                "-std=c++17",
                "-Wall",
                "-Wextra",
                "-O3",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                path,
            ]
        )
        records = iter(
            check_output([path], text=True, input="\n".join(data) + "\n").splitlines()
        )

    def nextrows(_L, _R):
        answers = []
        for _ in range(5):
            z, m, a, b = next(records).split()
            answers.append((int(z), int(m), parse(a), parse(b)))
        return answers

    replay = FunctionType(
        old.trial.__code__, dict(old.trial.__globals__, ordered=nextrows)
    )
    W = []
    for i, (j, H) in enumerate(sets):
        for q in range(5):
            row = replay(H, j, q, hist[i][q])
            if (i, q) in controls:
                assert json.loads(json.dumps(row)) == controls[i, q]
            W.append([i, q, row])
    assert len(W) == 240 and next(records, None) is None
    old.sample.cache_clear()
    return W


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
