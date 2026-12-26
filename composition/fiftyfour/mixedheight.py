"""Count mixed product lists by intersecting the feasible common choices."""

from collections import Counter
from math import prod

from ..fortyseven.common import get
from .heights import inclusion
from .mixedbases import small


def audit(R, T):
    A = T["binary"]
    c = R["corners"]
    frames = {
        k: (cost, {s: (n, a, b) for s, n, m, a, b in labels})
        for k, cost, labels in R["data"]
    }
    sizes = {s: n for s, (n, a, b) in next(iter(frames.values()))[1].items()}
    triples = {s: (15 ^ s).bit_length() - 1 for s in sizes if s.bit_count() == 3}
    ids = {n: [tuple(t[:n]) for t in A if small(n, t)] for n in range(1, 4)}
    total = len(ids[len(c)]) * prod(len(ids[n]) for n in sizes.values())
    counts = Counter()
    examples = {}
    dominance = Counter()
    for i, j, *K in R["classes"]:
        # For each type check both projections of every eligible common frame.
        for s, v in triples.items():
            pos = [q for q, x in enumerate(c) if int(x) == v]
            key = tuple(
                sum(((r >> q) & 1) << z for z, q in enumerate(pos))
                for r in A[j]
                if any(r >> q & 1 for q in pos)
            )
            bit = 1 << ids[len(pos)].index(key)
            assert all(all(m & bit for m in frames[k][1][s][1:]) for k in K)
        labels = sorted(set(sizes) - set(triples))
        a, b = [[[frames[k][1][s][r] for s in labels] for k in K] for r in (1, 2)]
        for row in b:
            dominance[
                sum(all(x & y == x for x, y in zip(row, U, strict=True)) for U in a)
            ] += 1
        cheap = sum(1 << l for l, k in enumerate(K) if frames[k][0] == 1)
        full = (1 << len(K)) - 1
        Q = {(full, full): 1}
        W = {(full, full): []}
        for z, s in enumerate(labels):
            H = Counter()
            J = {}
            for r in range(len(ids[sizes[s]])):
                ac, bc = [
                    sum(1 << l for l, t in enumerate(rows) if t[z] >> r & 1)
                    for rows in (a, b)
                ]
                for (u, v), m in Q.items():
                    state = (u & ac, v & bc)
                    H[state] += m
                    J.setdefault(state, [*W[u, v], r])
            Q, W = H, J
        assert inclusion(a) == sum(m for (u, v), m in Q.items() if u)
        assert inclusion(b) == sum(m for (u, v), m in Q.items() if v)
        for (u, v), m in Q.items():
            reason = 0 if u & cheap else (1 if u else (2 if v else 3))
            counts[reason] += m
            examples.setdefault(reason, [i, j, *W[u, v]])
    assert sum(counts.values()) == total
    return {
        "corners": c,
        "total": total,
        "parts": [counts[r] for r in range(4)],
        "labels": labels,
        "witness": [[r, examples[r]] for r in sorted(examples)],
        "replacement": sorted(dominance.items()),
    }


def run(times, inputs):
    S = get("mixedbases", inputs)
    T = get("ternary", inputs)
    return {"rows": [audit(R, T) for R in S["cases"]]}
