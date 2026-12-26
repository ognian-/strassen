"""Minimum additive memory, finite horizons and witnessed separation lengths."""

from collections import Counter
from functools import reduce

from ._prioritysets import (
    VARIANTS,
    Memory,
    build,
    catalog,
    refine,
    shortest,
    signatures,
)


def examine(M, P, values):
    col = signatures(values)
    layers = [col]
    sizes = []

    def record():
        hist = Counter(map(int, layers[-1]))
        sizes.append(
            [
                len(hist),
                sum(n * (n - 1) // 2 for n in hist.values()),
                max(hist.values()),
            ]
        )

    record()
    while sizes[-1][0] != len(values):
        layers.append(refine(layers[-1], M.T))
        record()
        assert sizes[-1][0] > sizes[-2][0]
    if len(layers) == 1:
        return {"classes": sizes}
    # A pair merged at the penultimate layer has a longest shortest separator.
    seen = {}
    for i, h in enumerate(layers[-2]):
        if h in seen:
            j = seen[h]
            break
        seen[h] = i
    pair = [P[j], P[i]]
    path = []
    steps = []
    for col in reversed(layers[:-1]):
        k = int((col[M.T[i]] != col[M.T[j]]).nonzero()[0][0])
        path.append(k)
        j, i = int(M.T[j, k]), int(M.T[i, k])
        steps.append([M.counts[j], M.counts[i], M.graphs[j] == M.graphs[i]])
    assert values[j] != values[i]
    return {
        "classes": sizes,
        "pair": [M.example(w) for w in pair],
        "suffix": M.example(path),
        "output": steps,
    }


def analyze(M):
    P = shortest(M)
    masks = Counter()
    for i, q in enumerate(M.q):
        # Extend by all letters outside this clause, or a shortest
        # representative of their combined signature.
        v = reduce(int.__or__, (e for e in M.E if not (e >> i) & 1), 0)
        assert v >> i & 1 == 0
        j = M.indices[v]
        masks[len(P[j])] += 1
        assert all(
            ((q >> a) & 1) == ((M.E[c] >> i) & 1)
            for a, c in zip(M.letters, M.codes, strict=True)
        )
    return {
        "letters": [len(M.letters), len(M.E)],
        "clauses": len(M.q),
        "functions": len(set(M.reading)),
        "joins": len(M.A),
        "reach": sorted(Counter(map(len, P)).items()),
        "complements": sorted(masks.items()),
        "graphs": examine(M, P, M.graphs),
        "counts": examine(M, P, M.counts),
    }


def run(times, inputs):
    data = catalog(inputs)
    with build("joinflags") as exe:
        return {mode: analyze(Memory(data, mode, exe)) for mode in VARIANTS}
