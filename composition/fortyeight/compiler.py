"""Optimize openings over all fifth-edit paths up to one unit above floor, with a shared order."""

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver

from ..fortyseven.compiler import parents
from ..fortysix.compiler import alternatives, graph, model, physical
from .common import old


def openings(program, slack, seq):
    G = graph(program)
    full, L, E, V = G
    assert V(full)[2] == 81
    ops = model(program, 0)[0]
    extra = []
    cap = [14, 15]

    def cost(order):
        return [physical(program, order, k) for k in cap]

    bills = cost(seq)
    pool = IDPool()
    var = pool.id
    clauses = []
    fees = []
    states = {full}
    size = []
    moves = {}

    def one(opts, guard):
        clauses.append([-guard, *opts])
        if len(opts) > 1:
            clauses.extend(CardEnc.atmost(opts, 1, vpool=pool).clauses)

    for t in range(49):
        size.append(len(states))
        N = set()
        one([var(m) for m in states], var(full))
        for m in sorted(states):
            legal = []
            n = len(L(m))
            for i, y in E(m):
                gap = V(y)[2] + sum(max(0, n - k) for k in cap) - V(m)[2]
                if gap > slack:
                    continue
                h = var(("edge", m, i))
                if gap:
                    extra.append(h)
                moves[h] = (t, i)
                legal.append(h)
                clauses.extend([[-h, var(y)], [-h, var(m)]])
                N.add(y)
                for k in cap:
                    for j in L(m):
                        if (ops[i] >> j) & 1:
                            clauses.append([-h, -var((k, t, j))])
            if m:
                one(legal, var(m))
            for k in cap:
                a = [var((k, t, j)) for j in L(m)]
                for j in range(1, 67):
                    if j not in L(m):
                        clauses.append([-var(m), -var((k, t, j))])
                for c in CardEnc.equals(a, max(0, n - k), vpool=pool).clauses:
                    clauses.append([-var(m), *c])
        for k in cap:
            for j in set().union(*(L(m).keys() for m in states)):
                f = var(("open", k, t, j))
                fees.append(f)
                clauses.append(
                    [-var((k, t, j)), f] + ([var((k, t - 1, j))] if t else [])
                )
        states = N
    clauses.append([var(full)])
    if extra:
        clauses.extend(CardEnc.atmost(extra, 1, vpool=pool).clauses)
    while True:
        target = sum(b[1] for b in bills) - 1
        clauses.extend(
            CardEnc.atmost(
                fees, target, vpool=pool, encoding=EncType.cardnetwrk
            ).clauses
        )
        with Solver(name="cadical195", bootstrap_with=clauses) as solver:
            if not solver.solve():
                break
            seq = [
                i for t, i in sorted(moves[v] for v in solver.get_model() if v in moves)
            ]
            bills = cost(seq)
            assert (
                sum(b[1] for b in bills) <= target
                and sum(b[0] for b in bills) <= 81 + slack
            )
    return {
        "order": seq,
        "bills": bills,
        "states": size,
        "arcs": len(moves),
        "excluded": target,
    }


def programs():
    pp = {tuple(e): p for e, p in parents()}
    data = old("eml")
    for j, r, order, _ in old("trace")["trials"]:
        a, b = data["edits"][j]
        yield j, next(p for t, p in alternatives(pp[tuple(a)]) if list(t) == b), order


def solve(row):
    j, p, order = row
    baseline = openings(p, 0, order)
    extra = openings(p, 1, baseline["order"])
    return [j, baseline, extra]


def run(times, inputs):
    from multiprocessing import Pool

    with Pool(3) as pool:
        return pool.map(solve, list(programs()))
