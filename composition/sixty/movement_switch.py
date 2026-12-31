"""One within-cell label swap on every second-leaf tuple."""

import json
from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyeight.movement_walk import board
from ..fiftynine.spiralwalk import play, repair
from ..fiftyseven.rightsets import read
from ..fiftythree.walks import source
from .movement_walk import LABELS


def measure(exe, idx, menu):
    payload = (
        source()
        + str(len(menu))
        + "\n"
        + "".join(" ".join(map(str, row)) + "\n" for row in menu)
    )
    payload += "".join(f"{i}\n" for i in idx)
    data = np.frombuffer(
        check_output([exe], input=payload.encode()), dtype="=i4"
    ).reshape(len(idx), len(menu), 7)
    assert np.all(data[:, :, 0] == np.array(idx)[:, None])
    return data


def run(exe):
    info = read("stopwork")
    K, Y = board(info)
    S = K[Y == 1]
    src = Path(__file__).parents[2] / "artifacts/campaign60/movement_walk.json"
    archived = json.loads(src.read_text())
    cell = next(
        r for r in read("spiralwalk", 59)["groups"][1]["paths"] if r[1] == LABELS
    )
    choices = []
    for i, j in combinations(range(17), 2):
        v = LABELS.copy()
        v[i], v[j] = v[j], v[i]
        if all(v[x - 50] < v[y - 50] for x, y in cell[-2]):
            choices.append(([i + 50, j + 50], v))
    menu = [info["names"][14], *[v for _, v in choices]]
    P = measure(exe, archived["damage"], menu)
    D = P[:, :, 5:].sum(axis=0)
    good = [t for i, t in enumerate(choices, 1) if np.array_equal(D[i], D[0])]
    X = measure(exe, S, [v for _, v in good[:2]])
    outcomes = []
    base = archived["charges"][0]
    for j, (move, v) in enumerate(good[:2]):
        path, work = play(1653, v)
        assert list(path) == cell[-1]
        assert X[0, j, 1:].tolist() == [work, *repair(1653, path)]
        row = X[:, j, 1:].sum(0).tolist()
        assert row[4:] == base[4:]
        gain = sum(base[:2]) - sum(row[:2])
        bill = archived["base"][0] - gain
        outcomes.append(
            {"swap": move, "labels": v, "charges": row, "gain": gain, "bill": bill}
        )
    return {"tested": len(choices), "screen": [u for u, v in good], "full": outcomes}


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
