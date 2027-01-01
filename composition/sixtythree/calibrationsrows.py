"""LXIII. Price of relaxing one more physical position on the two systems."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..fiftyfour._reserve import TABLE
from ..sixty.calibrationskits import P, U, extend, names
from ..sixtyone.calibrations import old
from ._write import emit


@cache
def supports(row):
    return frozenset(names(extend(row)))


def try_kit(A, K, Y, x, other):
    fixed = (set(K) | {34} | set(other)) - {x}
    t = fixed & supports(Y)
    if t:
        return [None, min(t)]
    for j in Y:
        for i in sorted(fixed):
            t = fixed & supports(tuple(sorted([b for b in Y if b != j] + [i])))
            if t:
                return [j, i, min(t)]
    return []


def menu(A, K):
    fixed = set(K) | {34}
    S = Counter()
    W = []
    for Y in combinations(A, 7):
        for x in sorted(set(K) & supports(Y)):
            if (fixed - {x}) & supports(Y):
                S[1] += 1
                continue
            r = try_kit(A, K, Y, x, [])
            W.append([Y, x, r])
            S[len(r)] += 1
    bad = [w for w in W if not w[-1]]
    singles = []
    if bad:
        singles = [
            i
            for i in range(len(P))
            if P[i] <= 3613
            and i not in fixed
            and i not in A
            and all(try_kit(A, K, Y, x, [i]) for Y, x, _ in bad)
        ]
    return [K, sorted(S.items()), W, singles]


def run():
    data = []
    for j, b in enumerate(old(59, "cohort")["spares"]):
        A, K = b["start"], b["kit"]
        viable = []
        for system in TABLE["systems"]:
            assert not any(system[A[k]][-1] for k in U if k not in (5, 7, 9))
            viable.append([i for i in range(len(P)) if i not in A and system[i][-1]])
        M = old(61, "calibrationsrights")[j]
        kits = {tuple(K), *(tuple(r["matched"][0][1][0]) for r in M)}
        data.append([A, viable, [menu(A, K) for K in sorted(kits)]])
    return data


if __name__ == "__main__":
    emit(run)
