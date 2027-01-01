"""A common surcharge on labels hidden by one projection."""

from itertools import combinations, product

from pysat.card import CardEnc
from pysat.solvers import Cadical195

from ..sixtyfour.observations_path import controls, reps, span
from ..sixtythree.observations_boards import H, triples
from ..sixtytwo.observations_boards import M
from ._write import emit


def check(D, c, cap=64):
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
    anchor = next(x for x, S in D.items() if len(S) == 1)
    H.append([inv[anchor, 0, D[anchor][0], 0]])
    C = CardEnc.atmost(cost, cap, nxt, encoding=6)
    with Cadical195(bootstrap_with=H + C.clauses) as g:
        g.conf_budget(5000)
        a = g.solve_limited()
        K = set(g.get_model()) if a else set()
        return [a, len(H), sum(i in K for i in cost)]


def project(u):
    return ((u ^ (u >> 8)) & 127, u >> 8)


def physical(D, U):
    directions = {}
    for i in range(1, 16):
        if i == 8:
            continue
        r = i & 7
        a = 1 << (r - 1)
        T = {project(z) for z in triples(i)}
        assert T == {(0, a)} | {
            (y, v)
            for y in M[0][r]
            for v in (
                [0, y ^ a]
                if i < 8
                else [a ^ (1 << j) for j in range(7) if (y ^ a) >> j & 1]
            )
        }
        directions[i] = T
    # Conditional on an option, all destinations in both physical parities.
    total = [0, 0]
    for u in U:
        x, w = project(u)
        if x not in D:
            continue
        for r, t in product(D[x], (0, 8)):
            maps = {(x ^ y, w ^ v) for y, v in directions[r + t]}
            assert maps == {project(u ^ h) for h in triples(r + t)}
            assert all(
                y in D and ((w ^ v).bit_count() % 2) == (y == x) for y, v in maps
            )
            total[w.bit_count() % 2] += 1
    return total


def doubles(U):
    L = [span(triples(i)) for i in range(1, 16)]
    records = []
    E = [0] + [1 << i for i in range(15)]
    for i, j in combinations(range(15), 2):
        X, Y = L[i], L[j]
        b = min(U - {x ^ y for x, y in product(X, Y)})
        A = X | {b ^ y for y in Y}
        F = {x ^ (1 << i) for x in X} | {b ^ y ^ (1 << j) for y in Y}
        assert len(A) == len(F) == 256 and not F & U
        S = {x ^ e for x in A for e in E}
        assert len(S) == 4096 and S == {x ^ e for x in F for e in E}
        records.append([i + 1, j + 1, b])
    return records


def run():
    U = set(H())
    weak = []
    for D, n in reps():
        R = check(D, 7)
        assert R[0] is False
        weak.append([D, n, R, physical(D, U)])
    return {"weak": weak, "doubles": doubles(U), "controls": controls()}


if __name__ == "__main__":
    emit(run)
