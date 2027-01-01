"""Full signed obligations after dispersed starts on ADVANCED."""

from pathlib import Path
from subprocess import check_output
from subprocess import run as execute
from tempfile import TemporaryDirectory

import numpy as np

from ..sixtythree.survive import array
from ._write import emit


def run():
    names, A, _ = array()
    order = np.random.default_rng(42).permutation(A.shape[1])
    data = A[:, order].astype(np.uint8).tobytes()
    with TemporaryDirectory() as d:
        path = Path(d) / "spread"
        # Only the previous two-address elimination, without the histogram driver.
        old = Path(__file__).parents[1] / "sixtyfour" / "repair.cpp"
        engine, sep, _ = old.read_text().partition("int main()")
        assert sep
        (Path(d) / "repair.hpp").write_text(engine)
        execute(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                "-I",
                d,
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(path),
            ],
            check=True,
        )
        result = check_output([path], input=data).decode().splitlines()
    out = {"near": [], "greedy": {}}

    def price(v):
        return int((~A[v].any(0)).sum())

    for line in result:
        head, *vals = line.split()
        if head == "counts":
            out["counts"] = list(map(int, vals))
            continue
        n, d, *v = map(int, vals)
        assert price(v) == d
        if head == "best":
            out["near"].append([n + 5, d, [names[i] for i in v]])
        else:
            assert head == "path" and len(v) == n
            offer = [d, [names[i] for i in v]]
            out["greedy"][str(n)] = min(offer, out["greedy"].get(str(n), offer))
    return out


if __name__ == "__main__":
    emit(run)
