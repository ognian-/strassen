"""Enumerate row signs and audit exact residual rays."""

from itertools import product
from tempfile import TemporaryDirectory
from pathlib import Path
from subprocess import check_output
from ..thirtyone.net import forms, mixed, check
from ..thirtytwo.rays import split, extra, f, kernel, project
from ..thirtytwo.net import tolerance
from .common import get


def run(times, inputs):
    seeds = get("net")["supports"]
    proofs = [split(*pair)[-1] for pair in ((0, 1), (1, 3))]
    planes = [v["plane"] for v in f.get("fox", f.XXV)["planes"]]
    banks = []
    hist = []
    failed = []
    for j, g in enumerate(seeds):
        for signs in product((1, -1), repeat=4):
            rows = [(a, b, s) for (a, b, _), s in zip(g, signs)]
            bank = f.bank() + extra(rows)
            for i, q in enumerate(proofs):
                affected = [left for left, w in enumerate(bank) if f.x.x.dot(w, q)]
                if len(affected) <= 4:
                    failed.append([j, signs, i, affected])
                    break
            else:
                banks.append(bank)
                hist.append([j, signs, 0, [], []])
    p = 1000003
    maps = [a + b + c for (a, b), c in zip(forms(p), mixed(p))]
    raw = (
        str(len(banks))
        + "\n"
        + "\n".join(" ".join(str(x % p) for x in r) for m in maps + banks for r in m)
    )
    with TemporaryDirectory() as d:
        exe = Path(d) / "net"
        check_output(
            [
                "g++",
                "-O3",
                "-std=c++20",
                "-fopenmp",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                exe,
            ]
        )
        lines = check_output([exe], input=raw, text=True).splitlines()
    rays = {}
    for line in lines:
        idx, a, b, c, d, *v = map(int, line.split())
        cut = [a, b, c, d]
        rows = [r for i, r in enumerate(banks[idx]) if i not in cut]
        if idx % 23 == 0:
            assert check(rows, p) == v
        for i, j in [(0, 1), (1, 2), (0, 2)]:
            n, q = kernel(rows + [[int(t == k) for t in range(21)] for k in (i, j)])
            if q and all(
                a == b and z > 0 for (a, b), z in zip(f.x.f.MONOMIALS, q) if z
            ):
                if v == [21 - (3 - sum(bool(t) for t in q)) ** 2] * 3:
                    if q not in rays:
                        rays[q] = project(q, planes)
                    hist[idx][3].append([cut, v[0], list(rays).index(q)])
                    break
        else:
            if check(rows, 1000033) != [21] * 3:
                hist[idx][4].append([cut, v])
    extended = []
    for bank, r in zip(banks, hist):
        r[2] = 7315 - len(r[3]) - len(r[4])
        if not r[4]:
            z = sorted(abs(f.x.x.dot(w, q)) for q in proofs for w in bank)
            extended.append([r[:2], tolerance(bank), sum(bool(x) for x in z)])
    return dict(
        failures=failed, records=hist, rays=list(rays.items()), metrics=extended
    )
