"""Exact minimum when each additional Jones coordinate is one input monomial."""

from collections import Counter
from functools import cache
from itertools import product

import sympy as sp

from .. import jones_degree as jd


@cache
def splits(word):
    keys = Counter(word)
    chars = tuple(keys.items())
    result = []
    for sub in product(*(range(v + 1) for _, v in chars)):
        x = "".join(a * b for (a, _), b in zip(chars, sub, strict=True))
        y = "".join(a * (n - b) for (a, n), b in zip(chars, sub, strict=True))
        if x and y:
            result.append((x, y))
    return result


@cache
def partitions(w, n):
    if n == 1:
        return [(w,)]
    return [(x, *q) for x, y in splits(w) for q in partitions(y, n - 1) if x <= q[0]]


def divisors(ts):
    return sorted(
        {x for t in ts for x, _ in splits(t) if len(x) > 1}, key=lambda x: (len(x), x)
    )


def recipes(w, d):
    if len(w) <= d:
        return [()]
    support = set()
    # Refining to exactly d parts could require uninstalled divisors.
    for n in range(2, d + 1):
        for g in partitions(w, n):
            support.add(frozenset(v for v in g if len(v) > 1))
    out = []
    for b in sorted(support, key=lambda z: (len(z), sorted(z))):
        if not any(a <= b for a in out):
            out.append(b)
    return [tuple(sorted(v)) for v in out]


def monomials():
    names = tuple(v for v in jd.INPUTS if v != jd.k)
    return sorted(
        {
            "".join(str(x) * n for x, n in zip(names, u, strict=True))
            for q in jd.ORIGINAL
            for u in sp.Poly(q, *names).monoms()
            if sum(u) > 2
        }
    )


def solve(M, d):
    from pysat.card import CardEnc, EncType
    from pysat.solvers import Solver

    targets = {w for w in M if len(w) > d}
    words = divisors(targets)
    index = {v: i + 1 for i, v in enumerate(words)}
    aux = {}
    clauses = []
    pairs = []
    for w in sorted(targets | set(words)):
        if len(w) <= d:
            continue
        options = []
        for x in recipes(w, d):
            if len(x) == 1:
                options.append(index[x[0]])
            else:
                if x not in aux:
                    t = len(aux) + len(index) + 1
                    aux[x] = t
                    clauses.extend([[-t, index[v]] for v in x])
                options.append(aux[x])
        pairs.append((w, len(options)))
        clauses.append(([] if w in targets else [-index[w]]) + options)

    def test(budget, kind, encoding):
        lits = list(index.values())
        cnf = CardEnc.atmost(
            lits, budget, top_id=len(index) + len(aux), encoding=encoding
        )
        with Solver(name=kind, bootstrap_with=clauses + cnf.clauses) as solver:
            if not solver.solve():
                return None
            good = {v for v in solver.get_model() if v > 0}
            return [x for x in words if index[x] in good]

    l = 0
    hi = len(words)
    trace = []
    while hi > l + 1:
        t = (l + hi) // 2
        ans = test(t, "cadical195", EncType.totalizer)
        trace.append((t, ans is not None))
        if ans is None:
            l = t
        else:
            hi = len(ans)
    assert test(hi - 1, "glucose4", EncType.seqcounter) is None
    result = test(hi, "cadical195", EncType.totalizer)
    assert len(result) == hi
    logs = []
    for w in sorted(set(result) | targets, key=lambda x: (len(x), x)):
        options = [
            q
            for i in range(2, d + 1)
            for q in partitions(w, i)
            if all(len(x) == 1 or x in result for x in q)
        ]
        win = min(options, key=lambda x: (len(x), x))
        assert "".join(sorted("".join(win))) == w
        logs.append([w, win])
    return {
        "bound": d,
        "choices": len(index),
        "extra": len(aux),
        "clauses": len(clauses),
        "trace": trace,
        "optimal": hi,
        "selected": result,
        "witness": logs,
    }


def run(times, inputs):
    M = monomials()
    return {"terms": M, "frontier": [solve(M, d) for d in (2, 3, 4, 5, 6, 7, 8)]}
