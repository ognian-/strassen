"""Pay the 1653 order on the whole second decision leaf."""

import json
from argparse import ArgumentParser
from itertools import product
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyeight.movement_walk import board
from ..fiftyseven.rightsets import read
from ..fiftythree.walks import source

LABELS = [65, 51, 52, 53, 61, 55, 56, 57, 58, 60, 50, 62, 54, 63, 64, 59, 66]


def run(exe):
    table = read("stopwork")
    K, Y = board(table)
    picks = K[Y == 1]
    assert len(picks) == 5886 and picks[0] == 1653
    menu = [table["names"][14], LABELS]
    payload = source() + "2\n" + "".join(" ".join(map(str, row)) + "\n" for row in menu)
    payload += "".join(f"{i}\n" for i in picks)
    raw = check_output([exe], input=payload.encode())
    rows = np.frombuffer(raw, dtype="=i4").reshape(len(picks), 2, 7)
    assert np.all(rows[:, :, 0] == picks[:, None])
    totals = rows[:, :, 1:].sum(axis=0).tolist()
    old = read("movement_walk", 58)
    base = [v[0] for v in old["charges"]]
    assert totals[0] == base[1]
    outcomes = []
    for new in range(2):
        data = base.copy()
        data[1] = totals[new]
        for modes in product(range(2), repeat=4):
            work = 2 * len(K)
            a = b = 0
            for (x, y, u, v, p, q), use in zip(data, modes, strict=True):
                work += x + use * y
                a += p if use else u
                b += q if use else v
            outcomes.append([work + 1000 * (a + b) + 48 * 4, [a, b], list(modes), new])
    assert outcomes[7][:2] == old["control"][:2]
    deployed = [v for v in outcomes if v[-1]]
    equal = [v for v in deployed if v[1] == old["control"][1]]
    damage = picks[(rows[:, 0, 5:] != rows[:, 1, 5:]).any(1)].tolist()
    hist = []
    for v in [
        rows[:, :, 1],
        rows[:, :, 2],
        rows[:, :, 1:3].sum(2),
        rows[:, :, 5],
        rows[:, :, 6],
    ]:
        delta = v[:, 1] - v[:, 0]
        hist.append(
            [
                [
                    int((delta < 0).sum()),
                    int((delta == 0).sum()),
                    int((delta > 0).sum()),
                ],
                int(delta.min()),
                int(delta.max()),
            ]
        )
    return {
        "charges": totals,
        "damage": damage,
        "sample": rows[0].tolist(),
        "hist": hist,
        "base": outcomes[7],
        "best": min(deployed),
        "equal": equal,
        "rules": outcomes,
    }


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--bin", type=Path)
    arg = p.parse_args()
    with TemporaryDirectory() as t:
        exe = arg.bin or Path(t) / "walk"
        if not arg.bin:
            check_call(
                [
                    "g++",
                    "-std=c++20",
                    "-O3",
                    "-march=native",
                    Path(__file__).parents[1] / "fiftysix/stopwalk.cpp",
                    "-o",
                    exe,
                ]
            )
        arg.out.write_text(json.dumps(run(exe), indent=2) + "\n")
