"""A single simultaneous vector per child and a common orientation per base."""

from itertools import product
from .common import get


def run(times, inputs):
    log = {}
    for mode, P in get("sites").items():
        rows = []
        for g, _, control in P["charges"]:
            ids = [P["sites"].index(i) for i in g]
            for strict in (True, False):
                choices = []
                for states in P["states"]:
                    by = {}
                    for j, v in enumerate(states):
                        cost = tuple(
                            int(any((v[i] == b if strict else v[i] & b) for i in ids))
                            for b in (1, 2, 4, 8)
                        )
                        by.setdefault(cost, j)
                    choices.append(by)
                vectors = {}
                for codes in product(*(list(q) for q in choices)):
                    cost = tuple(map(sum, zip(*codes)))
                    vectors.setdefault(cost, [q[c] for q, c in zip(choices, codes)])
                forced = list(map(min, zip(*vectors)))
                possible = list(map(max, zip(*vectors)))
                assert all(
                    a <= b for a, b in zip(possible, control[int(not strict)][0])
                )
                rows.append([g, strict, forced, possible, sorted(vectors.items())])

        def walls(flag):
            opts = {
                tuple(cost) for _, s, _, _, V in rows if s == flag for cost, path in V
            }
            front = sorted(
                c
                for c in opts
                if not any(d != c and all(x <= y for x, y in zip(d, c)) for d in opts)
            )
            return [
                [
                    c,
                    [
                        i
                        for i, (_, s, _, _, V) in enumerate(rows)
                        if s == flag and c in dict(V)
                    ],
                    [[u - v for u, v in zip(d, c)] for d in front if c != d],
                ]
                for c in front
            ]

        log[mode] = dict(rows=rows, single=walls(True), membership=walls(False))
    return log
