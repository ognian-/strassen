"""Count actual nonzero clients facing the last denial."""

from itertools import product

from pysat.solvers import Solver

from ..sixtyfive.horizons_clock import board, policy
from ._write import emit


def solve(data, I):
    menus, blocks = data
    variables = {}

    def v(*u):
        return variables.setdefault(u, len(variables) + 1)

    O = [[v("o", b, x) for x in range(128)] for b in range(2)]
    D = {i: [[v("d", i, t) for t in V] for V in blocks[i][0]] for i in I}
    cells = list(product(I, range(2), range(2), range(2)))
    tags = {c: v("extra", *c) for c in cells}
    pay = {
        (i, b, x): v("pay", i, b, x)
        for i in I
        for b in range(2)
        for x in range(128)
        if menus[b][x][1] % 3
    }
    with Solver(name="cadical195") as S:
        for i in I:
            S.add_clause([D[i][0][0]])
            for b, x, q, early in blocks[i][1]:
                for t in (-1, 1):
                    line = [t * O[b][x], t * O[b][q]]
                    if early:
                        S.add_clause(line)
                    else:
                        for a in (-1, 1):
                            S.add_clause(line + [a * D[i][b][x], a * D[i][b][q]])
        for b in range(2):
            S.add_clause([O[b][0]])
        for (i, b, x), fee in pay.items():
            for y, z in product(range(2), repeat=2):
                S.add_clause(
                    [
                        (1 - 2 * y) * O[b][x],
                        (1 - 2 * z) * D[i][b][x],
                        -tags[i, b, y, z],
                        fee,
                    ]
                )
        # Price mass first. A sorting network gives incremental budget bounds.
        from pysat.card import ITotalizer

        with ITotalizer(
            lits=list(pay.values()), ubound=len(pay), top_id=len(variables)
        ) as T:
            S.append_formula(T.cnf.clauses)
            lo = -1
            hi = len(pay)
            sol = None
            cuts = 0
            while hi > lo + 1:
                k = (hi + lo) // 2
                if not S.solve(assumptions=[-T.rhs[k]]):
                    lo = k
                    continue
                m = set(S.get_model())
                found = []
                ok = True
                for i, b, y, z in cells:
                    U = [
                        x
                        for x in range(128)
                        if (O[b][x] in m) == y and (D[i][b][x] in m) == z
                    ]
                    if not U:
                        continue
                    tag = tags[i, b, y, z]
                    first = policy(menus, b, U, 0, False)
                    if first is not None:
                        found.append([i, b, y, z, 0, first, U])
                        continue
                    pl = policy(menus, b, U, 0, True)
                    if pl is not None and tag in m:
                        found.append(
                            [i, b, y, z, sum((i, b, x) in pay for x in U), pl, U]
                        )
                        continue
                    full = pl is None
                    for x in U.copy():
                        L = [u for u in U if u != x]
                        if L and policy(menus, b, L, 0, full) is None:
                            U = L
                    reason = [(1 - 2 * y) * O[b][x] for x in U] + [
                        (1 - 2 * z) * D[i][b][x] for x in U
                    ]
                    if not full:
                        reason.append(tag)
                    S.add_clause(reason)
                    cuts += 1
                    ok = False
                if ok:
                    hi = sum(item[4] for item in found)
                    assert hi <= k
                    sol = found
            assert sol
    return [I, hi, sum(bool(q[4]) for q in sol), cuts, sol]


def run():
    data = board()
    out = []
    for mask in [1, 2, 4, 8, 3, 6, 9, 11, 12, 14]:
        ans = solve(data, [i for i in range(4) if mask >> i & 1])
        print(ans[:4], flush=True)
        out.append(ans)
    return out


if __name__ == "__main__":
    emit(run)
