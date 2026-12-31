"""LX. Test the Fano component classifier at the next supplied shell."""

from collections import Counter

import numpy as np

from .lieorders import Order, emit, hist, normalize


def partition(addresses, neighbors):
    left = set(addresses)
    blocks = []
    while left:
        base = min(left)
        seen = {base}
        stack = [base]
        while stack:
            extra = set(neighbors(stack.pop())) - seen
            stack.extend(extra)
            seen.update(extra)
        left -= seen
        blocks.append(sorted(seen))
    return blocks


def compare(p):
    O = Order("graves")
    x = O.shell(p)
    R = O.R(O.units)
    orbits = partition(map(tuple, x), lambda a: map(tuple, R @ np.array(a)))
    parts = [
        np.unique(
            normalize(
                np.array([v for v in U if v[0] == 0], dtype=int).reshape(-1, 8), p
            ),
            axis=0,
        )
        for U in orbits
    ]
    X = np.vstack(parts)
    assert len(X) == len(np.unique(X, axis=0))
    labels = np.repeat(np.arange(len(parts)), list(map(len, parts)))
    zero = np.all((O.L(X) @ X.T) % p == 0, axis=1)
    assert np.array_equal(zero, zero.T) and np.diag(zero).all()
    np.fill_diagonal(zero, False)
    graph = partition(range(len(X)), lambda i: np.flatnonzero(zero[i]))
    signatures = [Counter(labels[C]) for C in graph]
    assert all(len(s) == 1 for s in signatures)
    perm = {}
    addr = {tuple(v): i for i, v in enumerate(X)}
    component = {i: k for k, C in enumerate(graph) for i in C}
    for a in range(8):
        signs = np.array([(-1) ** ((j & a).bit_count()) for j in range(8)])
        h = np.array([addr[tuple(x)] for x in normalize(X * signs, p)])
        assert np.array_equal(zero[np.ix_(h, h)], zero)
        assert np.array_equal(labels[h], labels)
        perm[a] = [component[h[C[0]]] for C in graph]
    blocks = []
    for j, part in enumerate(parts):
        ids = [t for t, v in enumerate(signatures) if j in v]
        assert ids
        moves = {perm[a][ids[0]] for a in range(8)}
        assert moves == set(ids)
        stabilizer = [a for a in range(1, 8) if perm[a][ids[0]] == ids[0]]
        supports = sorted({tuple(np.flatnonzero(x)) for x in part})
        blocks.append(
            {
                "signed_generators": len(orbits[j]),
                "fixed_labels": len(part),
                "components": len(ids),
                "stabilizer": stabilizer,
                "supports": supports,
            }
        )
        if len(ids) == 4:
            assert len(stabilizer) == 1
            direction = set().union(*(set(range(1, 8)) - set(s) for s in supports))
            assert len(direction) == 3 and all(
                (v & stabilizer[0]).bit_count() % 2 == 0 for v in direction
            )
    spaces = [
        (0,),
        *((0, i) for i in range(1, 8)),
        *(
            tuple(a for a in range(8) if not (a & i).bit_count() % 2)
            for i in range(1, 8)
        ),
        tuple(range(8)),
    ]
    repairs = {}
    for H in spaces:
        repaired = partition(range(len(graph)), lambda t, H=H: [perm[a][t] for a in H])
        repairs.setdefault(str(len(H)), set()).add(len(repaired))
    return {
        "prime": p,
        "blocks": blocks,
        "counts": hist(map(len, graph)),
        "degrees": hist(zero.sum(axis=1)),
        "components_after_sign_group": {k: sorted(v) for k, v in repairs.items()},
    }


def run():
    return {str(p): compare(p) for p in (3, 5)}


if __name__ == "__main__":
    emit(run)
