"""Reproduce the local binary searches. Final words checked independently."""

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ..fiftyfive.oddmotion import mask, rows
from ..fiftyseven.closing import compile_solver
from ..fiftysix import highroute, homeward


def main(local=False):
    sites, X, _, _ = rows(8)
    data = [str(len(sites))]
    for t, v in zip(sites, X, strict=True):
        c = sum((int(x) % 2) << j for j, x in enumerate(v))
        data.append(f"{mask(t)} {c}")
    trials_list = [
        (11, 36, homeward.UPPER[1][-1], 40),
        (10, 40, highroute.UNIT[10], 20),
        (10, 38, homeward.UPPER[1][-1], 20),
        (10, 36, homeward.UPPER[1][-1], 25),
    ]
    if local:
        trials_list = [
            (10, 43, highroute.UNIT[10], 0),
            (11, 36, homeward.UPPER[1][-1], 0),
            (10, 42, highroute.UNIT[10], 0),
            (11, 36, highroute.UNIT[11], 0),
            (10, 43, highroute.UNIT[10], 10),
            (10, 42, highroute.UNIT[10], 20),
        ]
    for cap, length, start, trials in trials_list:
        word = [*start, *([0] * max(0, length - len(start)))]
        data.append(" ".join(map(str, [cap, length, len(word), 12000, trials, *word])))
    with TemporaryDirectory() as f:
        app = compile_solver(f, "_repairs", Path(__file__).parent)
        subprocess.run([app], input="\n".join(data) + "\n", text=True, check=True)


if __name__ == "__main__":
    import sys

    main("--local" in sys.argv)
