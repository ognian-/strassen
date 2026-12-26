"""A matched lower reading, exact price of a change and a residual modulo eight."""

from itertools import permutations
from math import lcm

from sympy import Matrix, eye
from sympy.matrices.normalforms import hermite_normal_form

from ..fiftythree._rings import (
    derivative,
    diff,
    forget,
    material,
    parts,
    template,
    total,
    trace,
)
from .basingaudit import act, full
from .basingmoves import generators
from .steminvariants import SIX, K, L, coordinates


def sample(p, marks, n):
    X, Y = material(p, marks, True)
    D = parts(X)[0]
    assert D == parts(Y)[0]
    U = trace(D, D)
    target = forget(diff(X, Y, 7))
    A = template(True)[0]
    assert target == total((-target[K], A))
    moves = {(i, j): forget(derivative(U, i, j)) for i, j in permutations(range(n), 2)}
    return X, Y, forget(U), target, A, moves


def same_lower():
    lower = target = None
    rows = []
    for marks in ([(-5, -5), (), ()], [(-5, -6), (-6, -6), ()]):
        x, y, u, d, a, m = sample((1, 2, 0), marks, 6)
        assert coordinates(u, SIX) == (-32, 0)
        if rows:
            assert u == lower and d == target
            cert = generators(m, d, a, True)
            steps = cert["steps"]
            schedule = sum((full(*t) for t in steps), ())
            h, colors = act(y, schedule)
            assert parts(h)[0] == parts(y)[0] and colors == list(range(1, 7))
            assert not forget(diff(x, h, 7))
            assert len(steps) == 6
        else:
            assert all(not v.get(K, 0) for v in m.values())
            lower = u
            target = d
        rows.append([marks, len(u), d[K], len({coordinates(v) for v in m.values()})])
    return {
        "data": rows,
        "cost": cert,
        "matched": [coordinates(lower, SIX), coordinates(target)],
    }


def residual():
    _x, _y, _u, target, A, M = sample((1, 0), [(4, 4, 5), ()], 5)
    assert target == total((12, A))
    J = [total((1, v), (1, M[j, i])) for (i, j), v in M.items() if i < j]
    keys = sorted({w for v in [*J, *M.values(), A] for w in v})

    def member(cols, mod=None):
        H = Matrix([[v.get(k, 0) for v in cols] for k in keys])
        if mod:
            H = H.row_join(eye(len(keys)) * mod)
        R = hermite_normal_form(H)
        b = Matrix([A.get(k, 0) for k in keys])
        w = R.gauss_jordan_solve(b)[0]
        return lcm(*(x.q for x in w))

    tests = [[m, member(J, m)] for m in range(2, 17)]
    period = member(J)
    assert period == 48 and member(M.values()) == 12
    assert min(m for m, d in tests if 12 % d) == 8
    receipt = {
        tuple(map(int, t)): a
        for t, a in [("0010231", 1), ("0012302", -1), ("0102312", -1)]
    }

    def read(v):
        return sum(c * v.get(w, 0) for w, c in receipt.items())

    assert all(read(v) % 8 == 0 for v in J)
    assert read(target) % 8 == 4
    return {
        "periods": [period, member(M.values())],
        "orderOfA": tests,
        "receipt": sorted(receipt.items()),
        "steps": [read(v) for v in J],
        "target": read(target),
    }


def menu():
    # r equal active stems in the two-position return. Inactive ones
    # remain as named punctures during the checks.
    out = []
    for r in range(1, 9):
        _x, _y, U, target, _A, M = sample((1, 0), [tuple(range(4, 4 + r)), ()], 11)
        h, v = coordinates(U, SIX)
        assert h == -8 * r and 2 * v == h * (r - 1)
        assert all(g.get(K, 0) == (r - 1) * g.get(L, 0) for g in M.values())
        assert target[K] == -4 * r
        out.append([r, h, v, target[K]])
    return out


def run(times, inputs):
    return {"promise": menu(), "collision": same_lower(), "torsion": residual()}
