"""Rational restrictions on the seven-cell Walsh address populations."""

import argparse
import json
from itertools import product
from math import gcd, isqrt
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftynine.cells import classify
from ..fiftyseven import voidcells as old
from ..fortyseven.common import past


def small():
    return [
        [a, b]
        for a, b in product(range(1, 13), repeat=2)
        if gcd(a, b) == 1
        and isqrt(a * b) ** 2 == a * b
        and isqrt(a * a - 2 * a * b + 5 * b * b) ** 2 == a * a - 2 * a * b + 5 * b * b
    ]


def census():
    source = Path(old.__file__).with_name("_singular.cpp").read_text()
    snippet = Path(__file__).with_name("calibrationscell.cpp").read_text()
    assert (
        source.count("w <= 3")
        == source.count("stage[4]")
        == source.count("R.stage[0] += mul;")
        == 1
    )
    source = source.replace("w <= 3", "w == 7").replace("stage[4]", "stage[5]")
    source = (
        source[: source.index("    auto &R = counts[w];")]
        + snippet
        + source[source.index("    Reduce signs;") :]
    )
    with TemporaryDirectory() as d:
        (Path(d) / "_rect.cpp").write_text(source)
        path = old.compile_solver(d, "_rect", Path(d))
        lines = check_output([path], text=True, input="5 3\n4 4\n").splitlines()
    V = past(57, "voidcells")
    pending = []
    for line in lines:
        head, *vals = line.split()
        if head == "trace":
            assert int(vals[0]) == 7
            pending.append(list(map(int, vals[1:])))
        elif head == "profile":
            n, m, _o, total = map(int, vals)
            assert m == 8 - n and (n, m) in ((5, 3), (4, 4))
            assert total == old.matchings(n)
        else:
            assert int(head) == 7
            c = list(map(int, vals[:5]))
            assert c[0] == V[6 - n]["stages"][7][1][0]
            yield n, [c[0], c[4]] + c[1:4], pending
            pending = []


def run():
    assert small() == [[1, 1]]
    out = {"small": small(), "panels": []}
    for n, counts, words in census():
        print(n, counts, len(words), flush=True)
        record = classify(n, words)
        print(n, record["statuses"], record["dimensions"], flush=True)
        out["panels"].append(dict(n=n, stages=counts, words=len(words), **record))
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), sort_keys=True) + "\n")
