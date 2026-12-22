from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twentyeight.angles import a, fresh


from ..thirtytwo.angles import reroot
from random import Random


def measure(root, shift, offset):
    counts = Counter()
    with TemporaryDirectory() as d:
        exe = a.build(d, "angles", Path(__file__).parent)
        for pos in range(3):
            for i, p, q, L, R in (
                reroot(pos) if root else fresh(pos, 14, 28, regraft=True)
            ):
                same = sorted(L & R)
                Random(33000 + i + pos * 100).shuffle(same)
                if shift:
                    ids = [
                        1 << j
                        for j in range(15)
                        if bool((p ^ q) >> j & 1) == (shift < 0)
                    ]
                    p ^= ids[offset] | ids[offset + 1]
                    assert (p ^ q).bit_count() == 8 + shift
                graphs = [
                    sorted(L - R) + same,
                    sorted(R - L) + same,
                    same,
                    same[1:],
                    same[2:],
                ]
                txt = "".join(
                    " ".join(map(str, [p, q, len(g), *g])) + "\n" for g in graphs
                )
                result = [
                    list(map(int, t.split()))
                    for t in check_output([exe], input=txt, text=True).splitlines()
                ]
                w = len(result) // 5
                assert w and (shift or w == 2450)

                for rows in zip(
                    *[result[j : j + w] for j in range(0, len(result), w)],
                    strict=True,
                ):
                    (z, x, u), (_, y, v), *oracle = rows
                    for k, (other, bill, _) in zip((3, 7, 15), oracle, strict=True):
                        assert (
                            z == other
                            and (bill == x) == bool(u >> k & 1)
                            and (bill == y) == bool(v >> k & 1)
                        )
                    if x == y:
                        m = min(
                            (h.bit_count() for h in range(1, 16) if not (u >> h & 1)),
                            default=0,
                        )
                        n = min(
                            (h.bit_count() for h in range(1, 16) if not (v >> h & 1)),
                            default=0,
                        )
                        old = [
                            min(
                                (
                                    h.bit_count()
                                    for h in range(1, 8)
                                    if not (t >> h & 1)
                                ),
                                default=0,
                            )
                            for t in (u, v)
                        ]
                        counts[
                            pos,
                            i,
                            tuple(graphs[0][:4]),
                            tuple(graphs[1][:4]),
                            p,
                            q,
                            *old,
                            m,
                            n,
                        ] += 1
    return [[k, v] for k, v in sorted(counts.items())]


def job(t):
    root, offset, shift = t
    return [t, measure(root, shift=shift, offset=offset)]


def run(times, inputs):
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(3) as pool:
        return list(
            pool.map(
                job,
                [
                    (r, o, s)
                    for r in (False, True)
                    for o in (0, 2, 4)
                    for s in (-2, 0, 2)
                    if s or not o
                ],
            )
        )
