"""Reorder paid exchange keys. Verify disclosure and solve every one-error continuation."""

from collections import Counter
from functools import cache
from itertools import product

import numpy as np

from ..fiftyfive.jetpaths import labels, prefixes
from ..fortyseven.common import past


def physical():
    predict = labels(past(55, "jetgates"))
    result = []
    for case, h, lanes in past(55, "predecessors"):
        result.append(
            [
                [16464 * node + x for x in predict(word)[2]]
                for node, word in prefixes(case)
            ]
        )
    A = np.asarray(result, dtype=np.uint32)
    assert A.shape == (28, 18750, 8) and int(A.max()) < 1 << 24
    return A


def group(column):
    d = {}
    for i, v in enumerate(column):
        d[v] = d.get(v, 0) | (1 << i)
    return tuple(sorted(d.values()))


def maximal(groups):
    T = []
    for g in sorted(groups, key=len, reverse=True):
        if not any(all(any(a & b == a for b in g) for a in h) for h in T):
            T.append(g)
    return T


def fixed(G, target):
    obligations = [
        (1 << i) | (1 << j)
        for i, b in enumerate(target)
        for j, d in enumerate(target)
        if b < d
    ]
    rights = {
        g: sum(
            1 << k for k, w in enumerate(obligations) if not any(w & q == w for q in g)
        )
        for g in G
    }
    masks = {}
    for g in sorted(rights, key=lambda g: -rights[g].bit_count()):
        b = rights[g]
        if not any(m & b == b for m in masks):
            masks[b] = g
    best, choice = min(
        (sum(cover), cover)
        for cover in product(range(4), repeat=len(masks))
        if all(
            sum(n for k, n in zip(masks, cover, strict=True) if k >> j & 1) >= 3
            for j in range(len(obligations))
        )
    )
    samples = [G[g][:n] for g, n in zip(masks.values(), choice, strict=True) if n]
    assert sum(map(len, samples)) == best
    return samples, [[m.bit_count(), c] for m, c in zip(masks, choice, strict=True)]


def hom(U, positives):
    return not positives & U or not (~positives) & U


def decision_tree(groups, positive, rows, limit, distinct):
    count = 0

    @cache
    def choose(clean, spent, left, used):
        nonlocal count
        count += 1
        if hom(clean | spent, positive):
            return -1
        if (left < 3 and not hom(clean, positive)) or (left < 2 and clean) or not left:
            return None
        for j, g in enumerate(groups):
            if distinct and used >> j & 1:
                continue
            children = {(clean & a, (spent & a) | (clean & ~a)) for a in (0, *g)}
            after = used | (1 << j) if distinct else 0
            if all(
                choose(x, y, left - 1, after) is not None
                for x, y in sorted(
                    children, key=lambda t: (-t[0].bit_count(), -t[1].bit_count(), t)
                )
            ):
                return j
        return None

    start = choose(rows, 0, limit, 0)
    return start, count, choose


def deploy(A, t, depth):
    positive = sum(1 << i for i, b in enumerate(t) if b)
    allrows = (1 << len(t)) - 1
    groups = [group(v) for v in A.T]
    start, _, choose = decision_tree(groups, positive, allrows, depth, True)
    assert start is not None
    instructions = {}
    totals = Counter()

    def visit(i, clean, spent, used):
        n = used.bit_count()
        assert (clean | spent) >> i & 1
        j = choose(clean, spent, depth - n, used)
        assert j is not None
        if j < 0:
            assert bool((clean | spent) & positive) == bool(t[i])
            totals[n, int(not (clean >> i & 1))] += 1
            return
        assert instructions.setdefault((clean, spent, used), j) == j
        replies = (
            (*groups[j], 0)
            if clean >> i & 1
            else [next(x for x in groups[j] if x >> i & 1)]
        )
        for a in replies:
            visit(i, clean & a, (spent & a) | (clean & ~a), used | 1 << j)

    for i in range(len(t)):
        visit(i, allrows, 0, 0)
    return [[*k, j] for k, j in sorted(instructions.items())], [
        [*k, v] for k, v in sorted(totals.items())
    ]


def blind(A, t):
    # Explicit leave-one-out with every installed test. Reject an empty
    # candidate set and a mixed decision, including one unmatched value.
    stats = Counter()
    for i, row in enumerate(A):
        for j in [-1, *range(len(row))]:
            for alt in (
                [-1] if j < 0 else sorted({-1, *map(int, A[:, j])} - {int(row[j])})
            ):
                v = row.astype(np.int64)
                if j >= 0:
                    v[j] = alt
                legal = np.flatnonzero((A != v).sum(1) <= 1)
                assert {t[k] for k in legal} == {t[i]}
                held = {t[k] for k in legal if k != i}
                stats[int(j >= 0), int(bool(held))] += 1
    return [[*k, n] for k, n in sorted(stats.items())]


def disclosed(G, side, t):
    def uniform(v, which):
        return not any(which & x and ~which & x for x in v)

    bits = sum(1 << i for i, x in enumerate(side) if x)
    positive = sum(1 << i for i, x in enumerate(t) if x)
    valid = []
    for g, v in G.items():
        state = [
            uniform(g, bits),
            *[uniform([a & s for a in g], positive) for s in (~bits, bits)],
        ]
        valid.append((state, v))
    return [
        sum(len(V) for state, V in valid if state[0] and state[k]) for k in range(3)
    ]


def bank(B, addresses, side, t):
    G = {}
    for j in addresses:
        G.setdefault(group(B[:, j]), []).append(int(j))
    maximal_rows = maximal(G)
    position, covers = fixed(G, t)
    ids = [k for row in position for k in row]
    A = B[:, ids]
    V = sum(1 << k for k, x in enumerate(t) if x)
    search = []
    for depth in range(1, len(ids) + 1):
        success, n, _ = decision_tree(maximal_rows, V, (1 << 28) - 1, depth, False)
        search.append(n)
        if success is not None:
            break
    instructions, hist = deploy(A, t, depth)
    assert all(disclosed({group(A[:, k]): [k]}, side, t)[0] for k in range(len(ids)))
    # Literal positions and response table. The decision program stores the
    # two candidate masks, previous questions, and a four-bit next position.
    width = len(ids)
    bits = 17 * width + 28 * (24 * width + 2) + len(instructions) * (56 + width + 4)
    return {
        "inspection": [
            len(addresses),
            len(G),
            len(maximal_rows),
            *disclosed(G, side, t),
        ],
        "fixed": [position, covers],
        "minimum": [len(ids), depth],
        "search": search,
        "keys": A.tolist(),
        "program": instructions,
        "branches": hist,
        "held": blind(A, t),
        "bits": bits,
        "charges": [
            len(addresses) * 28,
            width * 28,
            depth,
            28 * depth,
            len(instructions).bit_length() * depth,
        ],
    }


def run(times, inputs):
    columns = physical()
    out = []
    for lane, prior in enumerate(past(55, "jetpaths")["contexts"]):
        take = (np.arange(columns.shape[1]) % 5 != 0) == lane
        signs = [z[1] for z in prior["addresses"]["codes"]]
        side = [z[0][0] for z in prior["addresses"]["codes"]]
        k = prior["addresses"]["keys"][-1]
        old = columns[:, take].reshape(28, -1)
        assert old[:, k].tolist() == [r[-1] for r in prior["addresses"]["codes"]]
        for reverse in (False, True):
            B = columns[:, take]
            if reverse:
                B = B[:, ::-1]
            n = B.shape[1]
            B = B.reshape(28, -1)
            need = 0
            for i, a in enumerate(signs):
                if a:
                    continue
                for j, v in enumerate(signs):
                    if v:
                        diff = B[i] != B[j]
                        need = max(need, int(diff.argmax()) + 1)
                        assert diff.any()
            if not reverse:
                assert need == (2713, 10041)[lane]
            address = [8 * (n - 1 - q // 8) + q % 8 for q in k] if reverse else k
            assert np.array_equal(old[:, k], B[:, address])
            mismatch = (B[:, k] != old[:, k]).sum(1)
            fixed = []
            for row, t in zip(B[:, k], signs, strict=True):
                match = {
                    s
                    for r, s in zip(old[:, k], signs, strict=True)
                    if np.count_nonzero(row != r) <= 1
                }
                fixed.append("ok" if match == {t} else "wrong" if match else "reject")
            slots = np.arange(n * 4, n * 8)
            original = n - 1 - slots // 8 if reverse else slots // 8
            trials = [
                bank(B, Q, side, signs) for Q in (slots[original % 5 == 3], slots)
            ]
            out.append(
                [
                    lane,
                    reverse,
                    need,
                    k,
                    address,
                    mismatch.tolist(),
                    fixed,
                    signs,
                    side,
                    trials,
                ]
            )
    return {"orders": out}
