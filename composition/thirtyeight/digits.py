"""Separate pairs on each installed menu. Count endpoint footprints on each triangle."""

from .common import get, past
from ..thirtyseven.digits import layout
from itertools import combinations, permutations
from concurrent.futures import ProcessPoolExecutor
from functools import cache


@cache
def layouts():
    return past(34, "digits")[0]["rows"]


def one(task):
    j, c, m = task
    row = layout(task)
    if row[1]:
        return row
    # layout has already verified the full integer proof.
    return [j, [], len(row[2]), len(str(row[3]["tree"]))]


def footprint(pair, g):
    tri = sorted({i for edge in g if len(edge) > 1 for i in edge})
    assert len(tri) == 3

    # Relabel the three arms together. Keep the public and other arm supports.
    def key(t):
        return sorted(
            tuple(
                (x >> (132 * (a + 1))) & ((1 << 132) - 1)
                for a in [-1, *t, *sorted(set(range(6)) - set(t))]
            )
            for x in pair
        )

    return min(map(key, permutations(tri)))


def run(times, inputs):
    S = sorted(set.intersection(*(set(q["separate"][0]) for q in past(30, "digits"))))
    out = []
    with ProcessPoolExecutor(4) as pool:
        for e, ref, cs, h in get("digits"):
            hits = []
            fails = []
            trials = []
            for pair in combinations(range(len(e)), 2):
                if not all(set(pair) & set(q[1]) for q in cs + fails):
                    continue
                if list(pair) == ref:
                    answers = [[j, [], len(b), len(str(d["tree"]))] for j, _, b, d in h]
                else:
                    answers = []
                    for start in range(360, 400, 8):
                        answers += list(
                            pool.map(
                                one,
                                [(j, S + e, pair) for j in range(start, start + 8, 2)],
                            )
                        )
                        if any(t[1] for t in answers):
                            break
                trials.append([pair, answers])
                if any(t[1] for t in answers):
                    fails.extend(t for t in answers if t[1])
                else:
                    assert len(answers) == 20
                    hits.append(pair)
            assert hits == [
                p
                for p in combinations(range(len(e)), 2)
                if all(set(p) & set(q[1]) for q in cs + fails)
            ]
            orbits = []
            for j in range(360, 400, 2):
                f = {}
                for p in hits:
                    f.setdefault(
                        tuple(footprint([e[i] for i in p], layouts()[j][0])), []
                    ).append(p)
                orbits.append([j, list(f.values())])
            out.append(dict(hits=hits, trials=trials, orbits=orbits))
    return out
