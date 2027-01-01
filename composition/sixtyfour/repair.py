"""First-stage optima and all completions attaining at most one defect."""

from math import comb
from pathlib import Path
from subprocess import check_output
from subprocess import run as execute
from tempfile import TemporaryDirectory

import numpy as np

from ..sixtythree.survive import array
from ._write import emit


def run():
    items, A, _ = array()
    order = np.random.default_rng(42).permutation(A.shape[1])
    material = (A[:, order].astype(np.uint8) + 48).tobytes().decode()
    data = "\n".join(material[i : i + 2219] for i in range(0, len(material), 2219))
    with TemporaryDirectory() as d:
        path = Path(d) / "repair"
        execute(
            [
                "g++",
                "-O3",
                "-march=native",
                "-std=c++20",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(path),
            ],
            check=True,
        )
        lines = check_output([path], text=True, input=data).splitlines()
    h = {}
    hits = []
    for line in lines:
        key, *v = line.split()
        vals = list(map(int, v))
        if key == "score":
            k, count = vals
            h[k] = count
        if key == "best":
            _level, g, *ix = vals
            missing = np.flatnonzero(~A[ix].any(axis=0)).tolist()
            assert len(missing) == g
            hits.append([[items[i] for i in ix], missing])
        if key == "counts":
            cap, total, sets, best, five, six = vals
    assert sum(h.values()) == comb(len(items), 3)
    assert sum(v for i, v in h.items() if i <= cap) == total
    return {
        "histogram": h,
        "cutoff": cap,
        "triples": total,
        "quartets": sets,
        "least4": best,
        "capped_misses": [five, six],
        "hits": hits,
    }


if __name__ == "__main__":
    emit(run)
