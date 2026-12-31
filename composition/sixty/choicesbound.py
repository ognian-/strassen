"""A conditioned unrestricted floor at the fifth call of 538."""

import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive.pricecut import FILE
from ..fiftynine.freecut import problem
from ..fiftyseven import outwalk as o
from ..fortyseven.common import past
from .choicesbase import emit


def run():
    with TemporaryDirectory() as d:
        prog = Path(d) / "price"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O2",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(prog),
            ]
        )
        raw = check_output([str(prog)], input=problem(), text=True)
    records = {}
    cuts = []
    for row in raw.splitlines():
        cmd, *words = row.split()
        i, *x = map(int, words)
        if cmd == "root":
            a, b, c, m, *z = x
            records[i] = [a, b, c, z[: len(z) - m], z[len(z) - m :], c]
        if cmd == "cut":
            cuts.append([i, x, []])
        if cmd == "price":
            cuts[-1][2].append([i, *x])
            records[i][-1] = max(records[i][-1], x[0] if x[0] >= 0 else x[1])
    v = next(d for d, (_, r) in enumerate(past(59, "freecut")["buckets"][1]) if r[6])
    assert v == 7
    chart = [[*row, (row[-1] + v + 1) // 2] for row in records.values()]
    p, _, (paid, _), _ = o.jobs()
    stock = o.s.history(*p, paid)["slots"]
    Z = {(a, b): z for a, b, z in json.loads(FILE.read_text())["price"]}
    tally = 0
    proof = []
    for i, (k, n, a, b, c) in enumerate(paid):
        if k in [5, 6] and not any(k == r[0] for r in proof):
            proof.append([k, i, tally])
            if k == 5:
                _, live, debt = stock[i]
                match = [
                    r
                    for r, z in records.items()
                    if z[3:5] == [sorted(live), sorted(debt)]
                ]
                assert len(match) == 1
                proof[-1].append(match[0])
        x, y, _ = o.s.label(n, a, b, c)
        tally += 1 + (1 if n == 2 else -1) * Z.get((x, y), 0)
    assert tally == 130
    return {
        "roots": [[i, *r] for i, r in zip(records, chart, strict=True)],
        "cuts": cuts,
        "control": proof,
        "tail": v,
    }


if __name__ == "__main__":
    emit(run)
