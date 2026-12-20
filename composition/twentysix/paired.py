"""Charge physical writes and code length separately on each frame."""

from subprocess import check_output
from tempfile import TemporaryDirectory
from ..twentyfive.paired import inverse, lift, rank3, solve
from ..nine.matrix import build
from .common import get, XXIII, HERE


def run(times, inputs):
    panel = get("paired")
    out = []
    with TemporaryDirectory() as d:
        exe = build(d, "paired", HERE)
        for k, records in get("lifts", XXIII)["cuts"].items():
            valid = [t["best"] for t in records if t["best"]]
            for i, (t, (strict, old)) in enumerate(zip(valid, panel[k], strict=True)):
                P, F = t["projection"], t["frames"]
                if "blocked" in strict:
                    assert solve(P, F, True) == strict
                source = [[[(x & y).bit_count() for y in B] for x in P] for B in F]
                ranks = list(map(rank3, source))
                assert ranks == old["ranks"]
                opts = []
                for j in range(17):
                    for y in range(64):
                        mask = sum((u[j] >> y & 1) << h for h, u in enumerate(F))
                        val = sum((x >> y & 1) << a for a, x in enumerate(P))
                        if mask and val:
                            opts.append((j, y, mask, val))
                edits = old["edits"]
                cost = sum(x[2].bit_count() for x in edits)
                data = [len(edits), cost]
                for a in source:
                    for col in zip(*a):
                        for b in (1, 2):
                            data.append(
                                sum((v % 3 == b) << h for h, v in enumerate(col))
                            )
                data.extend([len(opts), *(x for t in opts for x in t)])
                txt = check_output([exe], input=" ".join(map(str, data)), text=True)

                def verify(edits):
                    det = []
                    for h, (a, f) in enumerate(zip(source, F)):
                        z = [row[:] for row in a]
                        for j, y, m, e in edits:
                            assert m == sum(
                                (u[j] >> y & 1) << l for l, u in enumerate(F)
                            )
                            if m >> h & 1:
                                for row, x in zip(z, P):
                                    row[j] += 256 * e * (x >> y & 1)
                        u, g = inverse(z, 256 * 81)
                        assert [[v % 256 for v in r] for r in g] == lift(a)[0]
                        det.append(u)
                    return det

                frontier = []
                for line in txt.splitlines()[:-1]:
                    n, w, steps, count, *z = map(int, line.split())
                    if count:
                        edits = list(zip(*[iter(z)] * 4))
                    assert sum(x[2].bit_count() for x in edits) == w and len(edits) <= n
                    frontier.append([n, w, steps, edits, verify(edits)])
                out.append(
                    dict(
                        id=[k, i],
                        blocked="blocked" in strict,
                        ranks=ranks,
                        old=cost,
                        frontier=frontier,
                    )
                )
    return out
