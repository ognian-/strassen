"""Optimize openings over all joint-floor paths, with a shared order."""

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver

from ..fortysix.compiler import graph, model, physical, plan, route
from .common import get, past


def openings(program):
    G = graph(program)
    full, L, E, V = G
    assert V(full)[2] == 81
    ops = model(program, 0)[0]
    seq = route(G)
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
                if V(y)[2] + sum(max(0, n - k) for k in cap) != V(m)[2]:
                    continue
                h = var(("edge", m, i))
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
            assert sum(b[1] for b in bills) <= target and sum(b[0] for b in bills) == 81
    return dict(order=seq, bills=bills, states=size, arcs=len(moves), excluded=target)


def parents():
    z = past(45, "third")
    for i, e, v, n in get("compiler")["rows"]:
        if v[2] == 81:
            yield e, plan(z["cases"][i][1:] + ([e] if e else []))


def run(times, inputs):
    return [[e, openings(t)] for e, t in parents()]
