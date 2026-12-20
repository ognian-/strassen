"""Charge physical writes and code length separately on each frame."""

from subprocess import check_output
from tempfile import TemporaryDirectory
from ..twentyfive.paired import inverse, lift, rank3, solve
from ..nine.matrix import build
from .common import get, XXIII, XXV, HERE


def run(times, inputs):
    panel = get("paired", XXV)
    prev = iter(get("paired"))
    out = []
    with TemporaryDirectory() as d:
        exe = build(d, "selector", HERE)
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
                row = next(prev)
                assert row["id"] == [k, i]
                minimum = min((w + len(z), z) for cap, w, _, z, _ in row["frontier"])
                low = sum(17 - v for v in ranks) + 17 - min(ranks)
                data = [minimum[0], low]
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
                            assert (
                                m
                                and m
                                & sum(
                                    (u[j] >> y & 1) << frame
                                    for frame, u in enumerate(F)
                                )
                                == m
                            )
                            if m >> h & 1:
                                for row, x in zip(z, P):
                                    row[j] += 256 * e * (x >> y & 1)
                        u, g = inverse(z, 256 * 81)
                        assert [[v % 256 for v in r] for r in g] == lift(a)[0]
                        det.append(u)
                    return det

                frontier = [[0, minimum[0], minimum[1], verify(minimum[1])]]
                work = []
                for line in txt.splitlines():
                    sel, bill, steps, n, *tail = map(int, line.split())
                    work.append([sel, bill, steps])
                    if not n:
                        continue
                    ed = list(zip(*[iter(tail)] * 5))
                    assert (
                        len(ed) == n
                        and sum(m != full for _, _, m, _, full in ed) == sel
                    )
                    assert bill == n + sum(m.bit_count() for _, _, m, _, _ in ed)
                    assert all(
                        full == sum(((v[j] >> q) & 1) << h for h, v in enumerate(F))
                        for j, q, m, sign, full in ed
                    )
                    edits = [list(t[:4]) for t in ed]
                    frontier.append([sel, bill, edits, verify(edits)])
                out.append(dict(id=[k, i], lower=low, prices=frontier, work=work))
    assert not list(prev)
    return out
