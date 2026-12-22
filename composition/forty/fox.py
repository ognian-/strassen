"""Two failures among separately purchased additions and four old erasures."""

from functools import cache
from fractions import Fraction as F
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
    primary = set.intersection(*map(set, cuts))
    stored = [old.witness()[-1], old.split(0, 1)[-1], old.split(1, 3)[-1]]
    sheets = []
    for j, w in enumerate(stored):

        def read(rows):
            return tuple(abs(old.f.x.x.dot(row, w)) for row in rows)

        added = [read(old.extra([t])) for t in H]
        for i, S in enumerate(banks):
            base = sorted(read(old.f.bank() + old.extra(sorted(S))))[-5:]
            sheets.append((base, [() if t in S else z for t, z in zip(H, added)], i, j))

    @cache
    def worst(trio):
        ans = None
        for base, Q, i, j in sheets:
            scores = sorted(base + list(sum((Q[k] for k in trio), ())))
            assert scores[-5]
            v = (F(scores[-5], scores[-1]), i, j, trio)
            if not ans or v < ans:
                ans = v
        return ans

    options = []
    for h in combinations(sorted(set(range(len(H))) - primary), 5):
        if not all(sum(k in c for k in h) >= 3 for c in cuts):
            continue
        z = min(worst(t) for t in combinations(h, 3))
        options.append(
            [sum(H[i][2] < 0 for i in h), 5 - len({H[k][:2] for k in h}), z, h]
        )
    assert len(options) == 6909
    from collections import Counter

    counts = Counter((a, b) for a, b, *_ in options)
    winners = []
    for a, b in sorted(counts):
        v = max(z[0] for x, y, z, h in options if (a, b) == (x, y))
        good = [(h, z[1:]) for x, y, z, h in options if (a, b) == (x, y) and z[0] == v]
        winners.append([a, b, counts[a, b], str(v), len(good), *min(good)])
    top = max(z[0] for _, _, z, _ in options)
    best = [row for row in options if row[2][0] == top]
    chosen = min(best, key=lambda t: (t[0] + t[1], t[0], t[3]))
    return dict(
        front=winners,
        tariffs=[
            [u, v, min(u * a + v * b for a, b, *_ in options)]
            for u in range(4)
            for v in range(4)
        ],
        ratio=str(top),
        ties=len(best),
        certification=certify(chosen[-1]),
    )


def certify(purchase):
    H, cuts, banks = covers()
    triple = sorted(set.intersection(*map(set, cuts)))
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
        purchase=purchase,
        checks=checks,
    )
