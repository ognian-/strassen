"""One residual cover per labelled minimum plus all double-cover repairs."""

from functools import cache
from itertools import combinations, permutations
from math import comb, factorial

from pysat.solvers import Solver

from ._write import emit


def trial(paths):
    n = 7
    r = sum(paths)
    bits = range(r)
    edges = [3 << i for i in range(r - 1) if i + 1 not in (paths[0], sum(paths[:2]))]
    covers = {s for s in range(1 << r) if all(s & b for b in edges)}

    @cache
    def ix(s):
        return tuple(i for i in bits if s >> i & 1)

    @cache
    def valid(s, x):
        return all(((s | x) ^ (1 << i)) not in covers for i in ix(s))

    minimal = sorted(s for s in covers if valid(s, 0))
    edges = [
        (s, t)
        for s, t in combinations(minimal, 2)
        if s.bit_count() == t.bit_count() == 4
        and (s ^ t).bit_count() == 2
        and not any(u != (s) and u != t and not u & ~(s | t) for u in minimal)
    ]
    print(paths, edges, flush=True)

    mapping = {}
    items = {}
    one = []
    cost = 0
    for s in minimal:
        m = 12 - r + sum(valid(s, 1 << i) for i in bits if not s >> i & 1)
        for word in permutations(range(n), len(ix(s))):
            residual = set(range(n)) - set(word)
            required = [i for i in residual if i + 1 in residual]
            for k in range(3):
                choices = [
                    x
                    for x in combinations(sorted(residual), k)
                    if all(i in x or i + 1 in x for i in required)
                ]
                if choices:
                    break
            cost += (1, m, m * (m - 1) - 6)[k]
            d = {q: len(items) + j + 1 for j, q in enumerate(choices)}
            items.update({v: (s, word, q) for q, v in d.items()})
            if len(d) > 1:
                one.append(list(d.values()))
            mapping[s, word] = d
    total = 0
    repairset = []
    constraints = {}
    for s in sorted(covers, key=int.bit_count):
        h = len(ix(s))
        if not 0 <= n - h <= 12 - r:
            continue
        total += comb(12 - r, n - h) * factorial(n)
        F = [(m, ix(m)) for m in minimal if m & s == m]
        if any(valid(m, s) for m, J in F):
            continue
        cuts = [(ix(u & v), ix(u ^ v)) for u, v in edges if (u | v) & s == u | v]

        def repair(a, cuts=cuts):
            for common, both in cuts:
                left = sorted(set(range(7)) - {a[i] for i in common})
                if left[3] == left[0] + 3 and sorted(a[i] for i in both) == left[1:3]:
                    return True
            return False

        for v in permutations(range(n), h):
            a = dict(zip(ix(s), v))
            b = dict(zip(v, ix(s)))
            if repair(a):
                if h == 5:
                    repairset.append(sorted(a.items()))
                continue
            live = []
            for m, J in F:
                d = mapping[m, tuple(a[i] for i in J)]
                opts = [
                    j
                    for q, j in d.items()
                    if valid(m, sum(1 << b[t] for t in q if t in b))
                ]
                if len(opts) == len(d):
                    break
                live.extend(opts)
            else:
                constraints[tuple(live)] = s, v
    print(paths, cost, total, len(repairset), len(constraints), flush=True)
    opt = []
    proof = []
    with Solver(name="g4") as f:
        for q in one:
            f.add_clause(q)
            for x, y in combinations(q, 2):
                f.add_clause([-x, -y])
        start = len(items) + 1
        for i, k in enumerate(constraints):
            f.add_clause([*k, -start - i])
        if f.solve(list(range(start, start + len(constraints)))):
            y = set(f.get_model())
            assert all(y.intersection(k) for k in constraints)
            opt = [items[i] for q in one for i in q if i in y]
        else:
            used = set(f.get_core())
            core = {
                k: v
                for i, (k, v) in enumerate(constraints.items())
                if start + i in used
            }
            proof = [[v, [items[i] for i in k]] for k, v in core.items()]
            print(proof[:4], flush=True)
    return {
        "paths": paths,
        "edges": edges,
        "private": cost,
        "total": total,
        "repair": repairset,
        "clauses": len(constraints),
        "opt": opt,
        "obstruction": proof,
    }


def run():
    return [trial(s) for s in [[7], [5, 3], [3, 3, 3]]]


if __name__ == "__main__":
    emit(run)
