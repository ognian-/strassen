"""One compulsory anchor before measuring a second claim per projected client."""

from itertools import combinations, product

from pysat.card import CardEnc
from pysat.solvers import Cadical195

from ..sixtyfive.observations_path import H, controls, physical
from ..sixtytwo.observations_boards import C, M
from ._write import emit


def boards():
    for A in combinations(C[1:], 11):
        X = {0, *A}
        D = {x: {i for i in M[x] if set(M[x][i]) <= X} for x in X}
        if all(D.values()):
            yield tuple(sorted(X))


def reps():
    S = set(boards())
    while S:
        A = min(S)
        T = set()
        for a, b, c in product(range(1, 8), repeat=3):
            Y = (a, b, a ^ b, c, a ^ c, b ^ c, a ^ b ^ c)
            if 0 in Y:
                continue
            for z in A:
                T.add(
                    tuple(
                        sorted(
                            sum(
                                (((x ^ z) >> j) & 1) << (y - 1) for j, y in enumerate(Y)
                            )
                            for x in A
                        )
                    )
                )
        assert T <= S
        D = {x: [i for i, V in M[x].items() if set(V) <= set(A)] for x in A}
        yield D, len(T)
        S -= T


def check(D, c, anchor, r0, cap=64):
    W = sorted({w & c for w in range(128)})
    cells = list(product(D, W))
    H = []
    nxt = 0

    def var():
        nonlocal nxt
        nxt += 1
        return nxt

    p = {s: var() for s in cells}
    demands = {s: {} for s in cells}
    inv = {}
    for x in D:
        H.append([p[x, w] for w in W])
        for w in W:
            opts = []
            for r, t in product(D[x], (0, 1)):
                q = 1 << (r - 1)
                o = var()
                inv[x, w, r, t] = o
                opts.append(o)
                H.append([-o, p[x, w]])
                for y in M[x][r]:
                    z = x ^ y ^ q
                    a = z & -z
                    b = z ^ a
                    v = w ^ ((q ^ a) & c if t else 0)
                    H.extend([[-o, p[y, v]], [-o, p[y, v ^ (z & c)]]])
                    if not z & c:
                        if z not in demands[y, v]:
                            demands[y, v][z] = var()
                        H.append([-o, demands[y, v][z]])
            H.append([-p[x, w], *opts])
    cost = list(p.values())
    for db in demands.values():
        if db:
            b = var()
            cost.append(b)
            for x in db.values():
                H.append([-x, b])
        if len(db) > 1:
            b = var()
            cost.append(b)
            for i, j in combinations(db.values(), 2):
                H.append([-i, -j, b])
    H.append([inv[anchor, 0, r0, 0]])
    C = CardEnc.atmost(cost, cap, nxt, encoding=6)
    with Cadical195(bootstrap_with=H + C.clauses) as g:
        g.conf_budget(2800)
        a = g.solve_limited()
        K = set(g.get_model()) if a else set()
        return [a, len(H), sum(i in K for i in cost)]


def run():
    L = []
    for D, n in reps():
        x = min(D, key=lambda x, D=D: len(D[x]))
        # A two-element collapsing axis in each projection gives a joint destination charge.
        tests = []
        for r in D[x]:
            J = []
            for c in (7, 11, 13, 14, 19):
                a = check(D, c, x, r)
                J.append([c, a])
                if a[0] is False:
                    break
            tests.append([r, J])
        L.append([list(D), n, x, tests, physical(D, set(H()))])
    return {"trials": L, "control": controls()}


if __name__ == "__main__":
    emit(run)
