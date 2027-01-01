"""Re-derive simultaneous forbidden paths and replay each learned clause by unit propagation."""

from functools import lru_cache
from itertools import combinations

from pysat.card import CardEnc
from pysat.solvers import Glucose42, Minisat22

from ..fiftynine.nine import box, children, nonzero, unique
from ..fiftyseven.choicesbase import past
from ..sixtytwo.observations_routes import own
from ._write import emit


@lru_cache(maxsize=256)
def rights(p, m, U):
    arc = own(p, U, m)
    pair = [0] * 64
    descendants = []
    for row in arc:
        use = 0
        for i, k in row:
            after = descendants[k] if k is not None else 0
            pair[i] |= after
            use |= after | 1 << i
        descendants.append(use)
    use = tuple(nonzero(descendants[-1]))
    forbidden = [
        (a, b)
        for a, b in combinations(use, 2)
        if not (pair[a] >> b & 1 or pair[b] >> a & 1)
    ]
    loads = []
    for s in (1, 4, 16):
        for g in (1, 2, 4, 8, 3, 5, 6, 9, 10, 12):
            values = [int(g >> (i // s % 4) & 1) for i in range(64)]
            paid = []
            for row in arc:
                paid.append(
                    max(values[i] + (paid[k] if k is not None else 0) for i, k in row)
                )
            z = [i for i in use if values[i]]
            if paid[-1] < min(m, len(z)):
                loads.append((z, paid[-1]))
    return use, forbidden, loads


def cnf(T, B, X=None, D=None):
    if X is None:
        U = unique(T)
        X = [U & box(p) for p in T]
    if D is None:
        D = B
    hits = [[] for _ in range(729)]
    Q = []
    n = 576
    for j, (p, m) in enumerate(zip(T, B, strict=True)):
        if m == D[j]:
            use, forbid, loads = rights(p, m, X[j])
        else:
            use, forbid, loads = tuple(range(64)), [], []
        z = 1 + 64 * j
        Q.extend([-(a + z), -(b + z)] for a, b in forbid)
        for i in use:
            for a in nonzero(children(p)[i]):
                hits[a].append(z + i)
        for active, k in [*loads, (use, m)]:
            if k >= len(active):
                continue
            R = CardEnc.atmost([i + z for i in active], bound=k, top_id=n)
            n = R.nv
            Q.extend(R.clauses)
        for a in nonzero(X[j]):
            Q.append([i + z for i in use if children(p)[i] >> a & 1])
    Q.extend(sorted(set(map(tuple, hits)), key=lambda t: (len(t), t)))
    return Q


def rup(Q, proof):
    learned = tests = 0
    prooflog = []
    with Minisat22(bootstrap_with=Q) as v:
        for line in proof:
            if line.startswith("d"):
                continue
            items = [int(s) for s in line.split()]
            assert items[-1] == 0
            C = items[:-1]
            if not C:
                assert not v.propagate()[0]
                return [learned, tests, prooflog]
            ok, _ = v.propagate(assumptions=[-x for x in C])
            if ok:
                raise ValueError((learned, C))
            tests += len(C)
            prooflog.append(line)
            learned += 1
            if not v.add_clause(C, no_return=False):
                return [learned, tests, prooflog]
        raise ValueError("No final conflict")


def trial(T, B):
    Q = cnf(T, B)
    with Glucose42(bootstrap_with=Q, with_proof=True) as g:
        g.conf_budget(18000)
        answer = g.solve_limited()
        if answer is None:
            return
        assert answer is False
        H = g.get_proof()
    return [len(Q), len(H), rup(Q, H)]


def run():
    T = past(63, "observations_restore")["fresh"]
    return [
        [j, trial(tuple(map(tuple, T[j][1])), T[j][2])]
        for j, *_ in past(63, "observations_pairpaths")
    ]


if __name__ == "__main__":
    emit(run)
