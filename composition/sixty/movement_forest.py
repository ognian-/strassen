"""Small independent batches for the unpaid-sum search at 572."""

import json
from argparse import ArgumentParser
from itertools import chain, permutations, product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfour.rulers import verify
from ..fiftynine._jacobitails import critical, minimum
from ..fiftysix.tailguard import palettes


def placement(core):
    singles = sorted(set(range(1, 34)) - set(chain.from_iterable(core)))
    assert len(singles) == 8
    if sum(critical(572, core)) > 1:
        return {"forced": True}
    trials = 0
    best = 99
    for a, b in permutations(core[1:]):
        for i, j in product((1, -1), repeat=2):
            order = [core[0], a[::i], b[::j]]
            for assignment in product(range(3), repeat=8):
                bags = [
                    [u for u, v in zip(singles, assignment, strict=True) if v == k]
                    for k in range(3)
                ]
                c, w, _ = minimum(572, order, bags)
                trials += 1
                best = min(best, c)
                if c <= 1:
                    physical = verify(33, 572, w)
                    assert physical
                    return {"trials": trials, "verified": physical}
    return {"trials": trials, "best": best}


def tasks(index):
    for j, (d, s) in enumerate(palettes(3)):
        for m, n, quota in [(3, 3, 3000000), (3, 4, 62000000), (4, 4, 4500000)]:
            if j == index:
                yield (j, m, n, quota, *d, *s)


def run(index):
    jobs = list(tasks(index))
    with TemporaryDirectory() as t:
        exe = Path(t) / "forest"
        check_output(
            [
                "g++",
                "-std=c++17",
                "-O3",
                "-march=native",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                exe,
            ]
        )
        payload = "".join(" ".join(map(str, v)) + "\n" for v in jobs)
        lines = check_output([exe], text=True, input=payload).splitlines()
    out = []
    long = []
    lifted = []
    for line in lines:
        if line.startswith("w "):
            force, n, *w = map(int, line.split()[1:])
            assert n == len(w)
            long.append((force, w))
        elif line.startswith("s "):
            _, m, n = jobs[len(out)][:3]
            short = list(map(int, line.split()[1:]))
            assert len(short) == m + n
            for force, w in long:
                core = [w, short[:m], short[m:]]
                assert force == sum(critical(572, core))
                lifted.append([core, placement(core)])
            long.clear()
        else:
            assert not long
            row = list(map(int, line.split()))
            assert row[:3] == list(jobs[len(out)][:3])
            assert row[8] == len(lifted) == row[-1] + row[-2]
            out.append({"record": row, "solutions": lifted})
            lifted = []
    assert len(out) == len(jobs)
    return out


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--index", required=True, type=int, choices=range(9))
    args = p.parse_args()
    args.out.write_text(json.dumps(run(args.index), indent=2) + "\n")
