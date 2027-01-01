"""Bind all shared ownership decisions to one physical path per tight parent."""

from functools import cache
from itertools import count

from pysat.card import CardEnc
from pysat.solvers import Cadical195

from ..fiftynine.nine import box, children, nonzero, unique
from ..fiftyseven.choicesbase import past
from ._write import emit


def own(p, M, m):
    # Dominance is valid only when calculating the residual price. Restore all
    # 64 labelled possibilities on every edge of the decision graph.
    C = children(p)
    U = box(p) & M
    Q = {}
    for j in nonzero(U):
        F = sorted({q & U for q in C if q >> j & 1}, key=lambda x: -x.bit_count())
        Q[j] = [q for k, q in enumerate(F) if all((t & q) != q for t in F[:k])]

    @cache
    def price(R):
        if not R:
            return 0
        z = min(nonzero(R), key=lambda j: (len(Q[j]), j))
        best = 64
        for q in Q[z]:
            if (R & q) == R:
                return 1
            best = min(best, 1 + price(R & ~q))
        return best

    assert price(U) == m
    edges = []

    @cache
    def tree(R):
        if not R:
            return None
        z = min(nonzero(R), key=lambda j: len(Q[j]))
        A = [
            (i, tree(R & ~q))
            for i, q in enumerate(C)
            if q >> z & 1 and price(R & ~q) == price(R) - 1
        ]
        assert A
        edges.append(A)
        return len(edges) - 1

    tree(U)
    price.cache_clear()
    tree.cache_clear()
    return edges


def trial(W, B, extra, cap=12000):
    T = tuple(map(tuple, W))
    M = unique(T)
    n = count(64 * 9 + 1)
    Q = [[] for i in range(729)]
    for j, (p, m) in enumerate(zip(T, B)):
        ids = [j * 64 + i + 1 for i in range(64)]
        for b, z in zip(ids, children(p)):
            for k in nonzero(z):
                Q[k].append(b)
        if j == extra:
            C = CardEnc.atmost(ids, bound=m + 1, top_id=next(n))
            n = count(C.nv + 1)
            Q.extend(C.clauses)
            continue
        edges = own(p, M, m)
        X = [next(n) for _ in edges]
        Q.append([X[-1]])
        incoming = [[] for _ in X]
        uses = [[] for _ in ids]
        for k, options in enumerate(edges):
            choices = []
            for i, t in options:
                b = next(n)
                choices.append(b)
                Q.append([-b, X[k]])
                if t is not None:
                    incoming[t].append(b)
                uses[i].append(b)
            Q.append([-X[k], *choices])
            if len(choices) > 1:
                C = CardEnc.atmost(choices, bound=1, top_id=next(n))
                n = count(C.nv + 1)
                Q.extend(C.clauses)
        for t in range(len(edges) - 1):
            Q.append([-X[t], *incoming[t]])
        for i, b in enumerate(ids):
            Q.append([-b, *uses[i]])
    with Cadical195(bootstrap_with=Q) as g:
        g.conf_budget(cap)
        ans = g.solve_limited()
        witness = []
        if ans:
            model = set(g.get_model())
            cover = 0
            for i, p in enumerate(T):
                chosen = [k for k in range(64) if 64 * i + k + 1 in model]
                assert 0 < len(chosen) <= B[i] + (i == extra)
                witness.append(chosen)
                for k in chosen:
                    cover |= children(p)[k]
            assert cover == (1 << 729) - 1 and sum(map(len, witness)) <= 49
        return [len(Q), ans, witness]


def run():
    data = past(59, "nine")["other"]
    rows = []
    for j, a, b, c, d in past(62, "observations_joint")["assignments"]["receipts"]:
        if a != 1:
            continue
        label, W, base, _ = data[j]
        assert b == 1 and sum(base) == 48 and sum(d) == 49
        (extra,) = [i for i in range(9) if d[i] != base[i]]
        rows.append([j, label, extra, c, *trial(W, base, extra)])
    assert len(rows) == 15
    return rows


if __name__ == "__main__":
    emit(run)
