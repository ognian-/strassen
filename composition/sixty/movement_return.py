"""Re-use a covered tail, and disclose one seller before the initial choice."""

import json
from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path

from ..fiftyfour._borrow import Routes
from ..fiftyseven.rightsets import read
from ..fiftysix.firstvacancy import supplies
from ..fiftysix.latepacking import INDEPENDENT
from ..fiftythree.owners import sources

OLD = [{0, 157, 184}, {45, 147}, {78, 84, 211}]
NEW = [{147, 78}, {45, 166}, {0, 211}]


def barrier(sets, source, target, omit):
    now = source.copy()
    while True:
        t = now | set.union(*(v for v in sets if v != omit and now & v))
        if now == t:
            break
        now = t
    assert not now & target and now & omit and omit - now
    return sorted(now)


def owner(j, b):
    P, _, T = supplies(b)
    sets = P + T
    start = P[2] | P[36]
    finish = P[79] | P[80]
    assert [P[i] for i in [32, 53, 75]] == OLD
    assert all(sets.count(x) == 1 for x in OLD + NEW)
    assert all(x in T for x in NEW)
    cuts = [[sorted(x), barrier(sets, start, finish, x)] for x in OLD + NEW]
    I = set(INDEPENDENT)
    doubles = [x for x in sets if len(I & x) > 1]
    assert doubles == [P[2], P[36]] and len(I) == 83
    assert not I & {22, 208}
    mandatory = []
    for a, d in [(144, 61), (117, 66), (198, 68), (211, 75), (172, 54), (157, 32)]:
        options = [x for x in sets if a in x]
        assert [x for x in options if x & I] == [P[d]]
        mandatory.append([a, d, [sorted(x) for x in options]])
    assert all(not {157, 211} <= x for x in sets)
    assert {84, 184} <= I
    for a, d in [(84, 75), (184, 32)]:
        assert [x for x in sets if a in x] == [P[d], {a}]
    assert P[19] == {114, 208} and {62, 114, 208} in T
    assert {i for i, x in enumerate(P) if 185 in x} == {60, 61}
    assert {i for i, x in enumerate(P) if 207 in x} == {65, 66}
    assert 185 in I and 207 in I
    costs = []
    for path, edited, _, prices, chosen in read("firstvacancy")[j]["rows"]:
        C = set(chosen[-1])
        assert all(not C & x for x in NEW)
        assert not 208 in C and {84, 184} <= C
        assert {19, 32, 53, 65, 66, 75} <= set(edited) and 60 not in edited
        assert path[path.index(69) : path.index(157) + 1] == [
            69,
            114,
            208,
            22,
            166,
            45,
            147,
            78,
            211,
            0,
            157,
        ]
        # Charges in order: prior LVIII, LIX displacements, 185, 208, returns, repeated singletons.
        cases = []
        for doubles, missing, at78 in [(1, 1, 1), (1, 2, 1), (1, 2, 0), (2, 2, 1)]:
            extra = (
                2 * missing
                if path[-1] == 170 and doubles == 1
                else 2
                if path[-1] == 170
                else 0
            )
            occupied = int(doubles == 1 and missing == 2 and at78)
            charges = [
                4 if doubles == 1 else 6,
                extra,
                int(doubles == 1),
                at78,
                5 - occupied,
                3 - doubles - occupied,
            ]
            cases.append([doubles, missing, at78, charges, prices[-1] + sum(charges)])
        costs.append([path[-1], prices[-1], cases])
    return {"cuts": cuts, "mandatory": mandatory, "costs": costs}


def sellers():
    D = read("chargedcuts")[0][0][3][0][1][1]

    def cost(i, j, k):
        c = D[k if k <= i else 0]
        return D[i] - c + max(D[-1] - D[j], D[j - 1] - c if j > i + 1 else 0)

    def row(S):
        return [
            max(
                min(cost(i, j, k) for j in range(i, 16) if j not in S)
                for i in range(15)
            )
            for k in range(16)
        ]

    r = [
        (S, row(S))
        for h in range(3)
        for S in combinations(range(16), h)
        if S != (14, 15)
    ]
    out = []
    for guard in (None, 14, 15):
        R = [(S, a) for S, a in r if guard not in S]
        exact = max(map(min, [a for S, a in R]))
        worst = [S for S, a in R if min(a) == exact]

        def best(U):
            return min((max(a[k] for a in U), k) for k in range(16))

        one = best([a for _, a in R])
        messages = min(
            (max(min(a[k] for k in K) for _, a in R), K)
            for K in combinations(range(16), 2)
        )
        bits = [
            [j, *[best([a for S, a in R if (j in S) == t]) for t in range(2)]]
            for j in range(16)
            if j != guard
        ]
        out.append(
            {
                "guard": guard,
                "exact": exact,
                "worst": worst,
                "one": one,
                "messages": messages,
                "bits": bits,
            }
        )
    return {"D": D, "prices": out}


def run():
    P, plans = sources()
    return {
        "vertices": [owner(j, Routes(P, plan)) for j, plan in enumerate(plans)],
        "sellers": sellers(),
    }


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), indent=2) + "\n")
