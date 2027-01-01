"""Addressed control ties and reversals of the hidden transposition test."""

import itertools as it
from collections import Counter

from ._write import emit
from .fibres import mod, populations, single


def basis(T, p):
    X = {}
    for j, c in enumerate(T):
        v = list(mod(c, p))
        w = [int(i == j) for i in range(len(T))]
        for i, (r, h) in X.items():
            f = v[i]
            v = [(a - f * b) % p for a, b in zip(v, r, strict=True)]
            w = [(a - f * b) % p for a, b in zip(w, h, strict=True)]
        if not any(v):
            return None
        i = next(i for i, f in enumerate(v) if f)
        t = pow(v[i], -1, p)
        X[i] = ([a * t % p for a in v], [a * t % p for a in w])
    return X


def coordinates(X, v, p):
    w = [0] * len(X)
    for i, (c, h) in X.items():
        f = v[i]
        v = [(a - f * b) % p for a, b in zip(v, c, strict=True)]
        w = [(a + f * b) % p for a, b in zip(w, h, strict=True)]
    return w if not any(v) else None


def middle(V):
    out = {}
    for p in (2, 3):
        targets = {}
        for i, j in it.combinations(range(20), 2):
            d = mod([a - b for a, b in zip(V[i], V[j], strict=True)], p)
            if any(d):
                targets[i, j] = d
        counts = Counter()
        examples = {}
        for k in range(1, 6):
            for T in it.combinations(range(20), k):
                if not targets:
                    break
                W = [V[t] for t in T]
                X = basis(W, p)
                if X is None or basis(W, 6 // p) is None:
                    continue
                for (i, j), d in list(targets.items()):
                    if i in T or j in T:
                        continue
                    w = coordinates(X, d, p)
                    if w is None:
                        continue
                    assert all(
                        (u - sum(c * a for c, a in zip(w, row, strict=True))) % p == 0
                        for u, row in zip(d, zip(*W, strict=True), strict=True)
                    )
                    counts[k] += 1
                    examples.setdefault(k, [i, j, T, w])
                    del targets[i, j]
            if not targets:
                break
        out[p] = {"counts": dict(counts), "examples": examples, "never": len(targets)}
    return out


def run():
    T = populations()
    U, V = T["tour"], T["fixed"]
    d = Counter((x[-1], y[-1]) for x, y in zip(U, V, strict=True))
    key = [
        i
        for i, (x, y) in enumerate(zip(U, V, strict=True))
        if all(any(mod(r, p)) for r in (x, y) for p in (2, 3))
        and not any(mod(x[:2], 3))
    ]
    return {
        "middle": middle(T["middle"]),
        "seam": {
            "counts": sorted(d.items()),
            "eligible": key,
            "first": [U[key[0]], V[key[0]]],
        },
        "ties": {
            m: {p: single([(i, i**m) for i in range(1, 13)], p) for p in (2, 3)}
            for m in (2, 3)
        },
    }


if __name__ == "__main__":
    emit(run)
