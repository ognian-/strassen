"""One symbol alphabet before and after the pilot loss on both gain plates."""

from fractions import Fraction as Q
from itertools import product

from pysat.solvers import Solver

from ..sixtytwo.renewal_clients import read
from ..sixtytwo.renewal_live import green
from ..sixtytwo.renewal_marks import subjects
from ._write import emit


def trial(p, R, M, w, blind, split=None):
    def rank(i):
        return min(i, p - i) if blind else i

    def var(i, x):
        return 1 + x + (w + 1) * (rank(i) - 1)

    def later(i):
        return var(i, w)

    with Solver(name="g3") as S:
        for i in range(1, p):
            S.add_clause([var(i, c) for c in range(w)])
            for c in range(w):
                for h in range(c):
                    S.add_clause([-var(i, c), -var(i, h)])
                if split is not None:
                    S.add_clause([-var(i, c), later(i) if c < split else -later(i)])
                if c > 1 and c != split:
                    S.add_clause([-var(i, c), *[var(j, c - 1) for j in range(1, i)]])
                for r in R:
                    S.add_clause([-var(i, c), -var(i * r % p, c)])
                for r in M:
                    u = i * r % p
                    S.add_clause([-var(i, c), -var(u, c), later(u)])
                    if c == 0:
                        S.add_clause([-var(i, 0), -later(u)])
        if not S.solve():
            return
        m = set(S.get_model())
        return [
            [next(c for c in range(w) if var(i, c) in m), int(later(i) in m)]
            for i in range(1, p)
        ]


def plate(p, cols, r):
    a = r["a"]
    out = []
    for blind in (False, True):
        states = []
        for named in (False, True):
            witness = None
            for w in range(1, p + 1):
                for split in range(w + 1) if named else (None,):
                    plan = trial(p, r["both"], r["mixed"], w, blind, split)
                    if plan is not None:
                        if blind:
                            assert plan == plan[::-1]
                        tags = {}
                        for target, row in subjects(p, p == 17):
                            values = [row[i] for i in cols] + [a]
                            for g, j in product(range(1, p), range(len(values) + 1)):
                                c, later = plan[g - 1]
                                code = 0 if j == len(cols) and later else c
                                bag = tuple(
                                    sorted(
                                        x * g % p for x in values[:j] + values[j + 1 :]
                                    )
                                )
                                assert tags.setdefault((code, bag), target) == target
                        witness = [w, split, plan, len(tags)]
                        break
                if witness:
                    break
            states.append(witness)
        out.append(states)
    return [a, *out]


def direct():
    col = read("campaign61/renewal_references")["green"]["bins"]
    moves = []
    for *_, v, t, m in col:
        v, t, m = map(Q, (v, t, m))
        groups = []
        for g in (Q(1, 2), Q(4, 5), Q(1)):
            for rho in (Q(1, 8), Q(2, 9), Q(1, 3)):
                A, B, C = g * v, g * rho * v, g * (1 - rho) * v
                Y = g * t + g * rho * (m - t)
                for pos, (small, large) in enumerate(((B, A), (C, A), (B, C))):
                    if pos == 2:
                        a, b = small + large, small
                    else:
                        a, b = large, small if 3 * small <= large else large - small
                    assert (a, b) == (A, B)
                    assert t + (v * Y - a * t) / b == m
                    groups.append(
                        [str(g), str(rho), int(pos != 2), str(small), str(large)]
                    )
        moves.append(groups)
    return {"runs": sum(map(len, moves)), "first": moves[0], "old": green()}


def run():
    return {
        "marks": [
            [d["p"], [plate(d["p"], d["positions"], a) for a in d["arms"]]]
            for d in read("campaign62/renewal_marks")
        ],
        "green": direct(),
    }


if __name__ == "__main__":
    emit(run)
