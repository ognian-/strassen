"""Transfer a clade signature to the rooted run. Compare two independent fault weights."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from .common import get


def run(times, inputs):
    summaries = []
    train = {}
    for tag, rows in get("angles", inputs):

        def pattern(g, t, p, q, k):
            vals = [(x & t).bit_count() for x in g[:3]]
            if k >= 1:
                vals.extend((x & t).bit_count() for x in [p, q, p ^ q])
            if k >= 2:
                vals.extend((x & y).bit_count() for x in g[:2] for y in [p, q, p ^ q])
            return tuple(vals)

        by = defaultdict(Counter)
        for (pos, i, L, R, p, q, u, v, x, y, a, b), n in rows:
            by[pos, i, p, q, tuple(L), tuple(R)][a, b] += n
        rate = defaultdict(set)
        obs = []
        for (pos, i, p, q, L, R), hist in by.items():
            assert L[-1] == R[-1]
            score = sum((a - b) * n for (a, b), n in hist.items())
            total = hist.total()
            rate[pos, i, p, q].add(F(score, total))
            obs.append([L, R, p, q, score, total])
        tally = []
        for k in range(3):
            groups = defaultdict(Counter)
            for L, R, p, q, s, w in obs:
                t = L[-1]
                key = tuple(pattern(g, t, p, q, k) for g in [L, R])
                groups[key][(s > 0) - (s < 0)] += 1
            if not tag[0]:
                train[k] = {
                    h: min((-n, j) for j, n in V.items())[1] for h, V in groups.items()
                }
            hits = [
                (V.total(), V[train[k][h]]) for h, V in groups.items() if h in train[k]
            ]
            tally.append(
                [
                    k,
                    len(groups),
                    sum(len(G) > 1 for G in groups.values()),
                    sum(n for n, v in hits),
                    sum(v for n, v in hits),
                ]
            )
        summaries.append(
            [
                tag,
                len(obs),
                len(rate),
                sum(len(t) > 1 for t in rate.values()),
                sum(s == 0 for *_, s, w in obs),
                tally,
            ]
        )
    changes = []
    tests = 0
    for p, s, maxcap, n, rows in get("witness", inputs):
        for fee, branches in rows:
            for sub, parts in branches:
                # Each open segment has one selected cap. Preserve endpoint ties.
                ordinary = [x for x in parts if F(x[0]) < F(x[1])]
                assert ordinary[0][0] == "0" and ordinary[-1][1] == "1"
                tests += 1
                for a, b in zip(ordinary, ordinary[1:]):
                    assert a[1] == b[0]
                    if a[2] != b[2]:
                        changes.append([fee, sub, p, s, a, b])
    return dict(angles=summaries, tests=tests, changes=changes)
