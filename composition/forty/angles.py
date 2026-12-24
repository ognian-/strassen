from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twentyeight.angles import a, fresh


from ..thirtytwo.angles import reroot
from random import Random


def measure(root, shift, offset, *, generator=None):
    counts = Counter()
    with TemporaryDirectory() as d:
        exe = a.build(d, "angles", Path(__file__).parents[1] / "thirtyeight")
        for pos in range(3) if generator is None else [3]:
            for i, p, q, L, R in (
                generator(pos)
                if generator is not None
                else (reroot(pos) if root else fresh(pos, 14, 28, regraft=True))
            ):
                same = sorted(L & R)
                Random(33000 + i + pos * 100).shuffle(same)
                # Exchange the second common clade in the actual
                # four-label readout, keeping its cardinality.
                if len(same) < 2:
                    continue
                choices = [
                    j
                    for j in range(1, len(same))
                    if same[j].bit_count() == same[1].bit_count()
                ]
                if len(choices) < 2:
                    continue
                original = same[:]
                for offset, j in enumerate(choices):
                    same = original[:]
                    same[1], same[j] = same[j], same[1]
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
                    ]
                    txt = "".join(
                        " ".join(map(str, [p, q, len(g), *g])) + "\n" for g in graphs
                    )
                    result = [
                        list(map(int, t.split()))
                        for t in check_output([exe], input=txt, text=True).splitlines()
                    ]
                    w = len(result) // 3
                    assert w and (shift or w == 2450)

                    for rows in zip(
                        *[result[j : j + w] for j in range(0, len(result), w)],
                        strict=True,
                    ):
                        (z, x, u), (_, y, v), *oracle = rows
                        for k, (other, bill, _) in zip((3,), oracle, strict=True):
                            assert (
                                z == other
                                and (bill == x) == bool(u >> k & 1)
                                and (bill == y) == bool(v >> k & 1)
                            )
                        if x == y:
                            m = min(
                                (
                                    h.bit_count()
                                    for h in range(1, 16)
                                    if not (u >> h & 1)
                                ),
                                default=0,
                            )
                            n = min(
                                (
                                    h.bit_count()
                                    for h in range(1, 16)
                                    if not (v >> h & 1)
                                ),
                                default=0,
                            )
                            counts[
                                pos,
                                i,
                                tuple(graphs[0][:4]),
                                tuple(graphs[1][:4]),
                                p,
                                q,
                                int(u >> 7 & 1),
                                int(v >> 7 & 1),
                                int(u >> 15 & 1),
                                int(v >> 15 & 1),
                                m,
                                n,
                            ] += 1
    return [[k, v] for k, v in sorted(counts.items())]


def job(t):
    root, offset, shift = t
    return [t, measure(root, shift=shift, offset=offset)]


def run(times, inputs):
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(2) as pool:
        return list(
            pool.map(
                job,
                [(r, o, s) for r in (False, True) for o in (0,) for s in (0,)],
            )
        )
