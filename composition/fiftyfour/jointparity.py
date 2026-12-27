"""Joint linear installation prices from small subspace certificates."""

import json
from collections import Counter
from pathlib import Path

from ._angular import log_digest
from ._paritytuples import complete, evaluate, installs, span
from ._tuplereads import census


def charts(n, S, D):
    # Representatives of the quotient by S are a complementary *linear*
    # subspace. At a node V[u] lists all representatives still available
    # after requiring every translate by the selected partial section.
    B = span(S)
    indices = sorted(span(complete_basis(n, B)))
    V = {u: frozenset(v ^ u for v in B if v ^ u not in D) for u in indices if u}
    counts = Counter()

    def descend(V):
        if not V:
            return ()
        s = min(V, key=lambda i: (len(V[i]), i))
        keep = tuple(i for i in sorted(V) if i < (i ^ s))
        for x in sorted(V[s]):
            counts[len(V)] += 1
            L = {}
            for i in keep:
                W = frozenset(a for a in V[i] if a ^ x in V[i ^ s])
                if not W:
                    break
                L[i] = W
            else:
                y = descend(L)
                if y is not None:
                    return (x, *y)
        return None

    ans = descend(V)
    return ans, sorted(counts.items(), reverse=True)


def complete_basis(n, K):
    space = set(K)
    H = []
    for j in range(n):
        v = 1 << j
        if v not in space:
            H.append(v)
            space |= {t ^ v for t in space}
    assert len(space) == 1 << n
    return H


def certificate(m, D, S, K):
    n = 5 * m
    D = set(D)
    assert 0 not in D and span(S) - {0} <= D
    assert not span(K) & D
    p = n - len(K)
    assert p - len(S) in (0, 1)
    proof = []
    if p > len(S):
        zero, proof = charts(n, S, D)
        assert zero is None
    rows = complete(n, K)
    assert len(rows) == p and all(evaluate(rows, x) for x in D)
    return {
        "bits": p,
        "masks": rows,
        "forbidden_basis": S,
        "kernel_basis": K,
        "distinct_differences": len(D),
        "complement_refusal": proof,
    }


def run(times, inputs):
    S = json.loads(Path(__file__).with_name("_jointmenus.json").read_text())
    _, frames, _ = census()
    data = {g: (D, v) for g, D, v in installs(frames)}
    proof = {}
    for b, a, m, F, K in S:
        D, _ = data[b, a, m]
        assert (m, D) not in proof
        proof[m, D] = (len(proof), certificate(m, D, F, K))
    out = []
    digest = []
    for (b, o, m), (D, n) in sorted(data.items()):
        j, res = proof[m, D]
        t = 0
        for key, F in frames[b, o, 0, m]:
            names = {evaluate(res["masks"], x): x for x in F}
            assert len(names) == len(F)
            digest.append((b, o, m, key, sorted(names.items())))
            t += len(names)
        out.append([b, o, m, n, j, t, res["bits"]])
    assert len(out) == 63 and len(proof) == 39
    return {
        "columns": "board measurement remaining longest proof_index lookups bits",
        "prices": out,
        "digest": log_digest(digest),
        "certificates": [p for _, p in proof.values()],
    }
