"""Separate a minimum clause purchase from a layout with an 84-column bank."""

from ..thirtyfive.digits import system, cut, extend, search, check
from .common import past
from itertools import combinations
from concurrent.futures import ProcessPoolExecutor


def layout(job):
    j, clauses, m = job
    price, n, rows = system(clauses, past(34, "digits")[0]["rows"][j][0])
    p = price, n, rows[:429] + [rows[429 + i] for i in m] + rows[len(clauses) :]
    c = cut(p)
    e = extend(p, c)
    v = []
    try:
        proof = search(e, 84, 3001, witness=v)
    except ValueError as ex:
        assert ex.args[0][0] == "feasible"
        assert sum(i < price for i in v) <= 84 and all(
            sum(i in v for i in x) - sum(i in v for i in y) >= b for b, x, y in p[2]
        )
        bad = [
            i
            for i, (_, x, _) in enumerate(rows[429 : len(clauses)])
            if set(v).isdisjoint(x)
        ]
        assert bad and set(bad).isdisjoint(m)
        return [j, bad, v]
    assert proof["tree"] is not None
    check(e, proof, 84)
    return [j, [], c, proof]


def master(k, cuts):
    for size in range(k + 1):
        for m in combinations(range(k), size):
            if all(not set(m).isdisjoint(x) for x in cuts):
                return m
    raise AssertionError


def run(times, inputs):
    A, B = [set(q["separate"][0]) for q in past(30, "digits")]
    shared = sorted(A & B)
    assert len(shared) == 429
    result = []
    with ProcessPoolExecutor(4) as pool:
        for extras in (sorted(A - B), sorted(B - A), sorted(A ^ B)):
            C = shared + extras
            constraints = []
            while True:
                m = master(len(extras), [r[1] for r in constraints])

                def tasks():
                    return ((j, C, m) for j in range(360, 400, 2))

                hits = []
                for row in pool.map(layout, tasks()):
                    if row[1]:
                        if not any(set(x[1]) <= set(row[1]) for x in constraints):
                            constraints.append(row)
                    else:
                        hits.append(row)
                if len(hits) == 20:
                    result.append([extras, m, constraints, hits])
                    break
    return result
