"""One ordinary bit across windows. Charge only actual second-denial questions."""

from itertools import product

from pysat.card import CardEnc
from pysat.solvers import Solver

from ..sixtyfour.horizons_clock import board
from ._write import emit


def policy(menus, b, U, s, extra):
    def after(V, t):
        W = set.intersection(*(menus[b][x][0] for x in V))
        return min((a for a in W if a > t), default=None)

    first = after(U, -1)
    if first is None:
        return
    plan = []
    for c in range(2):
        V = [x for x in U if (menus[b][x][1] % 3 != s) == bool(c)]
        if not V:
            continue
        second = after(V, min(first, 63))
        if second is None:
            return
        third = []
        for e in range(2):
            R = [x for x in V if int(extra and menus[b][x][1] % 3 == (s + 1) % 3) == e]
            if not R:
                continue
            t = after(R, min(second, 63))
            if t is None:
                return
            third.append([e, t])
        plan.append([c, second, third])
    return first, plan


def solve(data, s, indices, budget, dryshared=False):
    menus, blocks = data
    variables = {}

    def var(*u):
        return variables.setdefault(u, len(variables) + 1)

    ordinary = [[var("ordinary", b, x) for x in range(128)] for b in (0, 1)]
    dry = {
        i: [[var("dry", -1 if dryshared else i, t) for t in V] for V in blocks[i][0]]
        for i in indices
    }
    cells = list(product(indices, range(2), range(2), range(2)))
    paid = {c: var("extra", *c) for c in cells}
    reasons = []
    with Solver(name="g3") as S:
        for b in (0, 1):
            S.add_clause([ordinary[b][0]])
        seen = set()
        for i in indices:
            if not dryshared or i == indices[0]:
                S.add_clause([dry[i][0][0]])
            for b, x, q, early in blocks[i][1]:
                key = (
                    b,
                    x,
                    q,
                    early,
                    (-1 if early or dryshared and dry[i][b][x] == dry[i][b][q] else i),
                )
                if key in seen and early:
                    continue
                seen.add(key)
                for t in (-1, 1):
                    line = [t * ordinary[b][x], t * ordinary[b][q]]
                    if early:
                        S.add_clause(line)
                    else:
                        for a in (-1, 1):
                            S.add_clause(line + [a * dry[i][b][x], a * dry[i][b][q]])
        if budget < len(cells):
            S.append_formula(
                CardEnc.atmost(
                    list(paid.values()), bound=budget, top_id=len(variables)
                ).clauses
            )
        while S.solve():
            m = set(S.get_model())
            found = []
            n = 0
            for i, b, y, z in cells:
                U = [
                    x
                    for x in range(128)
                    if (ordinary[b][x] in m) == y and (dry[i][b][x] in m) == z
                ]
                if not U:
                    continue
                tag = paid[i, b, y, z]
                plan = policy(menus, b, U, s, False)
                if plan is not None:
                    found.append([i, b, y, z, 0, plan])
                    continue
                pl = policy(menus, b, U, s, True)
                if pl is not None and tag in m:
                    found.append([i, b, y, z, 1, pl])
                    continue
                # A failed subcell rules out the entire assignment.
                full = pl is None
                for x in U.copy():
                    L = [u for u in U if u != x]
                    if L and policy(menus, b, L, s, full) is None:
                        U = L
                reason = [(1 - 2 * y) * ordinary[b][x] for x in U] + [
                    (1 - 2 * z) * dry[i][b][x] for x in U
                ]
                if not full:
                    reason.append(tag)
                S.add_clause(reason)
                reasons.append([i, b, U, full])
                n += 1
            if not n:
                return {
                    "price": sum(z[4] for z in found),
                    "ordinary": [
                        [x for x, v in enumerate(row) if v in m] for row in ordinary
                    ],
                    "dry": [
                        [
                            i,
                            sorted(
                                {
                                    d
                                    for row in blocks[i][0]
                                    for d in row
                                    if var("dry", -1 if dryshared else i, d) in m
                                }
                            ),
                        ]
                        for i in indices
                    ],
                    "plans": found,
                    "cuts": len(reasons),
                }
    return {"cuts": len(reasons), "sample": reasons[:2]}


def run():
    data = board()
    out = []
    for s in range(3):
        case = []
        for I, d in [
            *(((i,), False) for i in range(4)),
            (tuple(range(4)), False),
            (tuple(range(4)), True),
        ]:
            hi = solve(data, s, I, 8 * len(I), d)
            if "price" not in hi:
                case.append([I, d, None, hi])
                continue
            lo = len(I) - 1
            while hi["price"] > lo + 1:
                k = (hi["price"] + lo) // 2
                t = solve(data, s, I, k, d)
                if "price" in t:
                    hi = t
                else:
                    lo = k
            proof = solve(data, s, I, hi["price"] - 1, d)
            assert "price" not in proof
            case.append([I, d, hi, proof])
        print(s, [h and h["price"] for i, d, h, p in case], flush=True)
        out.append(case)
    return out


if __name__ == "__main__":
    emit(run)
