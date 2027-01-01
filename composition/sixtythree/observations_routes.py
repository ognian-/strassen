"""One physical minimum path for all tight triangle owners. Reuse path graphs across budgets."""

from collections import Counter
from itertools import count

from pysat.card import CardEnc
from pysat.solvers import Cadical195

from ..sixtytwo.observations_routes import children, nonzero, own, unique
from ._write import emit
from .observations_claims import batches, past


def test(W, B, L):
    T = tuple(map(tuple, W))
    M = unique(T)
    n = count(64 * 9 + 1)
    Q = [[] for _ in range(729)]
    G = {j: next(n) for j in L if j >= 0}
    sizes = []
    for j, (p, m) in enumerate(zip(T, B, strict=True)):
        ids = [j * 64 + i + 1 for i in range(64)]
        for b, z in zip(ids, children(p), strict=True):
            for k in nonzero(z):
                Q[k].append(b)
        slack = []
        if j in G:
            slack = [G[j]]
            C = CardEnc.atmost(ids, bound=m + 1, top_id=next(n))
            n = count(C.nv + 1)
            Q.extend(C.clauses)
        edges = own(p, M, m)
        sizes.append(len(edges))
        X = [next(n) for _ in edges]
        Q.append([X[-1], *slack])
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
            Q.append([-b, *slack, *uses[i]])
    status = []
    with Cadical195(bootstrap_with=Q) as g:
        for i in L:
            g.conf_budget(1800)
            a = g.solve_limited(assumptions=[k if j == i else -k for j, k in G.items()])
            witnesses = []
            if a:
                model = set(g.get_model())
                cover = 0
                for j, p in enumerate(T):
                    row = [h for h in range(64) if j * 64 + h + 1 in model]
                    assert 0 < len(row) <= B[j] + (i == j)
                    for h in row:
                        cover |= children(p)[h]
                    witnesses.append(row)
                assert cover == (1 << 729) - 1 and sum(map(len, witnesses)) <= 49
            status.append([i, a, witnesses])
    return [len(Q), sizes, status]


def run():
    data = list(batches())
    finished = past(63, "observations_claims")["records"]
    receipts = []
    counts = Counter()
    for (k, j, label, W, B, v), (u, w, _, _, h, _, mask) in zip(
        data, finished, strict=True
    ):
        assert (k, j) == (u, w)
        if not h:
            continue
        L = [i for i in range(9) if mask >> i & 1] if k == 48 else [-1]
        q, s, a = test(W, B, L)
        receipts.append([k, j, label, q, s, a])
        counts[k, str([z[1] for z in a if z[1] is not False])] += 1
    return {
        "records": receipts,
        "summary": [[*k, v] for k, v in sorted(counts.items())],
    }


if __name__ == "__main__":
    emit(run)
