"""Exact three-replacement neighbourhoods for both budgets on the full deficit set."""

from pathlib import Path
from subprocess import check_output
from subprocess import run as execute
from tempfile import TemporaryDirectory

import numpy as np

from ..sixtythree.survive import array
from ._write import emit

SEVEN = ["5723", "2456", "3647", "5106", "2536", "0617", "1423"]


def run():
    items, A, _ = array()
    anchors = [items.index(w) for w in SEVEN]
    assert A[anchors].any(0).all()
    # Avoid highly correlated obligations at the start of the rejection loop.
    order = np.random.default_rng(42).permutation(A.shape[1])
    material = (
        " ".join(map(str, anchors))
        + "\n"
        + (A[:, order].astype(np.uint8) + 48).tobytes().decode()
    )
    data = material[: material.index("\n") + 1]
    rest = material[len(data) :]
    data += "\n".join(rest[i : i + 2219] for i in range(0, len(rest), 2219))
    with TemporaryDirectory() as d:
        path = Path(d) / "cuts"
        execute(
            [
                "g++",
                "-O3",
                "-std=c++20",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(path),
            ],
            check=True,
        )
        lines = check_output([path], text=True, input=data).splitlines()
    bits = [
        int.from_bytes(b, "little") for b in np.packbits(A, axis=1, bitorder="little")
    ]

    def repair(q):
        defect = (1 << 2219) - 1
        L = [q]
        costs = []
        for _ in range(6):
            defect &= ~bits[L[-1]]
            costs.append(defect.bit_count())
            if not defect:
                break
            L.append(
                max(range(len(bits)), key=lambda i: (defect & bits[i]).bit_count())
            )
        return costs, [items[i] for i in L[: len(costs)]]

    paths = [repair(i) for i in range(len(bits))]
    return {
        "original": SEVEN,
        "neighbourhoods": lines,
        "best_greedy": {str(k): min(paths, key=lambda t: t[0][k - 1]) for k in (5, 6)},
    }


if __name__ == "__main__":
    emit(run)
