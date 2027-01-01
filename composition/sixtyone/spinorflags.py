"""Fano flags recovered by transported installed products and their exact prices."""

from collections import Counter
from itertools import combinations, product

import numpy as np

from ..fortyseven.common import past
from ..sixty.choicesbase import emit
from .spinorgames import bank, evaluate, histories


def signatures(labels, tape):
    # For every real scalar observation, a nonzero sign is read up to
    # reversal of the missing orientation. Record all action types.
    shifts = [[i for i, (a, b) in enumerate(labels) if a ^ b == u] for u in range(1, 8)]

    def predicted(a, b):
        u = a ^ b
        x = u % 4
        if not x:
            return u, a
        if x == 3:
            return u, 0
        return u, int((3 ^ x) in [a, b])

    keys = [predicted(a, b) for a, b in labels]
    # The singled-out pair for a partial reading spans the Fano line
    # containing the missing low basis vector.
    for i, j in product(range(21), repeat=2):
        assert np.array_equal(tape[i], tape[j]) == (keys[i] == keys[j])
    assert len(set(keys)) == 13
    selected = [12, 36, 40, 110, 134, 138]
    reduced = tape[:, selected]
    for i, j in product(range(21), repeat=2):
        assert np.array_equal(reduced[i], reduced[j]) == (keys[i] == keys[j])
        assert not np.array_equal(reduced[i], -reduced[j])

    def shape(v):
        # A detects by sign, B by a missing value. Constant and zero
        # readings distinguish no pair within a given shift.
        if len(set(v)) == 1:
            return "=" if v[0] else "."
        if 0 not in v:
            assert len(set(map(abs, v))) == 1
            return "A"
        assert len(set(v)) == 2
        return "B" if list(v).count(0) == 1 else "b"

    types = Counter()
    for col in tape.T:
        category = "".join(shape(col[s]) for s in shifts)
        names = [z for z in category if z in "AbB"]
        assert len(names) <= 2
        if names:
            assert "=" not in category
            assert len({z.upper() for z in names}) == 1
        types[category] += 1
    return {"types": sorted(types.items()), "selected": selected, "classes": keys}


def charts(labels, frames, tape, probes):
    A, B, C = bank("recursive")
    L = [
        (i, j)
        for i, j in combinations(range(21), 2)
        if labels[i][0] ^ labels[i][1] == labels[j][0] ^ labels[j][1]
    ]
    assert len(L) == 21
    all_needed = (1 << 21) - 1
    # For every placement translate the actual word; test the three
    # transformed coefficient legs in each purchased product.
    charts = []
    transforms = []
    types = {}
    permuted = []
    for b, (T, *_) in enumerate(frames):
        ix = [labels.index(tuple(sorted((T[x], T[y])))) for x, y in labels]
        transforms.append(ix)
        q = tape[ix]
        masks = np.zeros(tape.shape[1], dtype=np.int64)
        for k, (i, j) in enumerate(L):
            masks += (q[i] != q[j]).astype(np.int64) << k
        key = int(np.bitwise_or.reduce(masks))
        assert key.bit_count() == 11
        groups = sorted(set(map(int, masks)) - {0})
        assert len(groups) == 5
        assert sorted(k.bit_count() for k in groups) == [2, 2, 2, 4, 4]
        assert types.setdefault(key, groups) == groups
        if all(T[1 << i] in (1, 2, 4) for i in range(3)):
            permuted.append(key)
        charts.append(key)
    assert len(types) == 84 and set(Counter(charts).values()) == {2}
    partial = 0
    for v in permuted:
        partial |= v
    # Verify placements and responses using all three permuted legs.
    bases = np.array([np.argsort(r[0]) for r in frames])
    positive = np.array(
        [
            np.diag([-1 if i not in p else 1 for i in range(8)])
            @ np.eye(8, dtype=int)[[j ^ p[0] ^ p[1] for j in range(8)]]
            for p in labels
        ]
    )

    def read(b, j):
        transform = frames[b][0]
        a, c, d = [U[j][np.ix_(transform, transform)] for U in (A, B, C)]
        vals = (positive * a).sum((1, 2)) * (positive * c.T).sum((1, 2))
        assert np.array_equal(vals, tape[transforms[b], j])
        assert np.array_equal(d[np.ix_(bases[b], bases[b])], C[j])
        return vals

    checks = {}
    for task, order in probes.items():
        answers = np.array([read(b, j) for b, j in order]).T
        assert len({tuple(s * v) for v in answers for s in (1, -1)}) == 42
        assert len({(i, pattern) for _, i, _, pattern, _, _ in frames}) == 168
        checks[task] = [order, answers.tolist()]
    assert len(set(permuted)) == 3
    occupied = charts[0]
    # Cost of adding probes after the first six. A probe distinguishes
    # at most four of the remaining obligations, and denominators here
    # are ordinary integral multiplication values.
    choices = set().union(*types.values())
    reached = {occupied}
    budgets = []
    for _ in range(5):
        budgets.append([len(reached), max(v.bit_count() for v in reached)])
        reached |= {a | b for a in reached for b in choices}
    assert [b == 21 for r, b in budgets] == [False] * 4 + [True]
    keys = list(types)
    assert max((occupied | b).bit_count() for b in keys) == 18

    def least(rows):
        D = {occupied: 0}
        for v in rows:
            for a, n in list(D.items()):
                if a | v != a:
                    D[a | v] = min(D.get(a | v, 999), 1 + n)
        return D[all_needed]

    pairs = []
    for j, k in combinations(range(1, len(keys)), 2):
        u, v = keys[j], keys[k]
        if occupied | u | v != all_needed:
            continue
        pairs.append([charts.index(u), charts.index(v), least(types[u] + types[v])])
    assert Counter(n for i, j, n in pairs) == {5: 66, 6: 94, 7: 30}
    return {
        "obligations": L,
        "keys": charts,
        "limits": budgets,
        "triples": pairs,
        "coordinate_only": [j for j in range(21) if not partial >> j & 1],
        "orders": checks,
    }


def run():
    labels, matrices, frames = histories()
    tape = evaluate(labels, matrices, frames, "recursive")
    assert len(frames) == 168
    prior = past(61, "spinorgames")
    assert labels == [tuple(p) for p in prior["labels"]]
    for t, actual in zip(prior["banks"]["recursive"]["tapes"], tape, strict=True):
        assert t == [[int(i), int(v)] for i, v in enumerate(actual) if v]
    inventory = signatures(labels, tape)
    old = [[0, j] for j in inventory["selected"]]
    probes = {
        "three": [
            [0, 5],
            [0, 133],
            [0, 250],
            [9, 5],
            [9, 250],
            [9, 280],
            [7, 36],
            [7, 110],
            [7, 134],
        ],
        "four": [
            [0, 110],
            [0, 280],
            [56, 110],
            [56, 280],
            [73, 134],
            [73, 250],
            [23, 280],
            [0, 138],
        ],
        "after_three": old + [[12, 348], [12, 257], [12, 106], [3, 257], [3, 287]],
        "after_four": old + [[3, 257], [3, 287], [12, 257], [97, 257]],
    }
    return {"bank": inventory, "placements": charts(labels, frames, tape, probes)}


if __name__ == "__main__":
    emit(run)
