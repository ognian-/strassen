"""Two failures among separately purchased additions and four old erasures."""

from collections import defaultdict
from itertools import combinations
from math import comb
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from ..thirtysix import fox as old
from .common import past


def covers():
    H = [tuple(t[0][0]) for t in past(36, "fox")[0]]
    cuts = {}
    banks = [set(map(tuple, s)) for s, *_ in past(35, "fox")["repairs"]]
    for j, w in enumerate(
        [old.witness()[-1], old.split(0, 1)[-1], old.split(1, 3)[-1]]
    ):

        def hit(x):
            return sum(bool(old.f.x.x.dot(row, w)) for row in x)

        active = {t for t in H if hit(old.extra([t]))}
        for i, S in enumerate(banks):
            need = 5 - hit(old.f.bank() + old.extra(sorted(S)))
            if need > 0:
                q = tuple(k for k, t in enumerate(H) if t not in S and t in active)
                cuts[q] = [need + 2, i, j]
    return H, cuts, banks


def run(times, inputs):
    H, cuts, banks = covers()
    assert len(cuts) == 3 and {v[0] for v in cuts.values()} == {3}
    triple = sorted(set.intersection(*map(set, cuts)))
    assert triple == [i for i, t in enumerate(past(36, "fox")[0]) if not t[1]]
    # Count feasible purchases by size and number of individual successes.
    options = []
    for r in range(3, 6):
        hits = {}
        for h in combinations(range(len(H)), r):
            if all(sum(k in c for k in h) >= 3 for c in cuts):
                t = sum(k in triple for k in h)
                n, _ = hits.get(t, (0, h))
                hits[t] = n + 1, h
        options.append([r, sorted(hits.items())])
    purchase = [2, 3, 14, 18, 19]
    assert all(sum(k in c for k in purchase) >= 3 for c in cuts)
    p = 1000003
    maps = [a + b + c for (a, b), c in zip(old.forms(p), old.mixed(p))]
    from ..thirtysix import rays

    assert {H[i] for i in triple} == {
        tuple(g[0]) for g, _, _, left in past(36, "rays") if not left
    }
    planes = [v["plane"] for v in rays.f.get("fox", rays.f.XXV)["planes"]]
    checks = []
    with TemporaryDirectory() as d:
        exe = Path(d) / "check"
        check_output(
            [
                "g++",
                "-O3",
                "-std=c++20",
                "-fopenmp",
                Path(old.__file__).with_name("repair.cpp"),
                "-o",
                exe,
            ]
        )
        for pair in combinations(purchase, 3):
            # Two surviving members of the old cheap triple
            # already carry a certificate across all banks.
            if len(set(pair) & {2, 14, 18}) >= 2:
                continue
            rows = defaultdict(list)
            for S in banks:
                b = old.f.bank() + old.extra(sorted(S | {H[k] for k in pair}))
                rows[len(b)].append(b)
            for width, B in sorted(rows.items()):
                raw = (
                    f"{len(B)}\n"
                    + "\n".join(
                        " ".join(str(t % p) for t in v) for m in maps for v in m
                    )
                    + f"\n{width}\n"
                    + "\n".join(" ".join(str(t % p) for t in v) for m in B for v in m)
                )
                bad = check_output([exe], text=True, input=raw).splitlines()
                cert = rays.resolve(
                    B, [list(map(int, t.split()))[:5] for t in bad], planes
                )
                checks.append(
                    [pair, width, len(B), comb(width, 4) * len(B), len(bad), cert]
                )
    return dict(
        instruments=H,
        cuts=list(cuts.items()),
        triple=triple,
        counts=options,
        purchase=purchase,
        checks=checks,
    )
