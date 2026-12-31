"""Integral cost of a population contrast after disclosed erasures."""

import argparse
import json
from collections import Counter
from itertools import combinations, product
from pathlib import Path

import numpy as np

from .moving import decisions, lines, tilt

PAIRS = list(combinations(range(6), 2))
STATES = [(*x, (-sum(x)) % 3) for x in product(range(3), repeat=5)]


def restrictions(f):
    words = np.array(STATES, dtype=int)[:, :5]
    scores = words @ words.T % 3
    table = np.array([f @ (scores == j) for j in range(3)])
    blocks = {
        sum(1 << j for j, (a, b) in enumerate(PAIRS) if w[a] == w[b])
        for w, x in zip(
            [(*q[:5], 0) for q in STATES], np.ptp(table, axis=0), strict=True
        )
        if x
    }
    return sorted(x for x in blocks if not any((y & x) == y and y != x for y in blocks))


def reduce_forest(m):
    parent = list(range(6))

    def root(i):
        while parent[i] != i:
            i = parent[i]
        return i

    forest = []
    rest = []
    for want in [True, False]:
        for j, (a, b) in enumerate(PAIRS):
            if bool(m >> j & 1) != want:
                continue
            u, v = root(a), root(b)
            if u != v:
                forest.append((a, b))
                parent[u] = v
            elif want:
                rest.append((a, b))
        if want:
            d = len(forest)
    # Forest transfers extend to unique coordinates on the sum-zero subgroup.
    E = np.eye(6, dtype=int)
    C = np.array([E[i] - E[j] for i, j in forest])
    basis = np.array(STATES)[:, :5]
    permutation = basis @ C[:, :5] % 3 @ np.array([81, 27, 9, 3, 1])
    assert len(set(permutation)) == len(STATES)
    # Line-sum quotient at each existing forest edge.
    P = np.eye(3 ** (5 - d), dtype=np.int64)
    for _ in range(d):
        P = np.kron(np.array([[1, 0], [0, 1], [-1, -1]]), P)
    return P[np.argsort(permutation)], rest


def price(A, t):
    """Least power of three moving rationally visible row t into A's row span."""
    # Unit pivots suffice through the order of the finite translation group.
    q = 243
    B = A % q
    v = t % q
    power = 1
    while q > 1:
        while B.size:
            mask = B % 3
            pivot = int(mask.argmax())
            if mask.flat[pivot] == 0:
                break
            i, j = divmod(pivot, B.shape[1])
            row = B[i] * pow(int(B[i, j]), -1, q) % q
            B = (B - B[:, j, None] * row) % q
            v = (v - v[j] * row) % q
            B = np.delete(np.delete(B, i, axis=0), j, axis=1)
            v = np.delete(v, j)
        if (v % 3).any():
            power *= 3
        else:
            v = v // 3
        B = B // 3
        q //= 3
        v %= q
    return power


def panel_price(m, f):
    P, remain = reduce_forest(m)
    # Multiples of each remaining line sum by a basis of the forest
    # quotient generate all its translates. Each unit vector occurs.
    units = np.flatnonzero((P == 1).sum(axis=1) == 1)
    units = units[(P[units] != 0).sum(axis=1) == 1]
    units = units[np.argsort(P[units].argmax(axis=1))]
    assert np.array_equal(P[units], np.eye(P.shape[1], dtype=int))
    R = np.concatenate([BY_LINE[p][units] for p in remain])
    return price(P[R].sum(axis=1), f @ P)


def lines_at():
    by = {}
    for pair in PAIRS:
        entries = np.array(lines(STATES, [pair]))
        by[pair] = entries[np.argsort(entries.ravel()) // 3]
    return by


BY_LINE = lines_at()


def minimal(f):
    cover = restrictions(f)
    answers = {}
    for m in range(1 << 15):
        if not all(m & t for t in cover) or any((a & m) == a for a in answers):
            continue
        answers[m] = panel_price(m, f)
    return answers


def run():
    f = np.array(decisions(STATES)) - np.array(tilt(STATES))
    tasks = minimal(f)
    census = Counter((k.bit_count(), p) for k, p in tasks.items())
    # Upward closure of all minimal receivers. Check each single deletion
    # relation to decide whether a robust receiver may be installed.
    result = {
        "minimal": [[k, v] for k, v in tasks.items()],
        "sizes": [[s, p, n] for (s, p), n in sorted(census.items())],
    }

    cost = [0] * (1 << 15)
    evaluated = 0
    for m in range(1 << 15):
        if m in tasks:
            cost[m] = tasks[m]
            continue
        if not any((o & m) == o for o in tasks):
            continue
        if any(cost[m ^ (1 << j)] == 3 for j in range(15) if (m >> j) & 1):
            cost[m] = 3
            continue
        cost[m] = panel_price(m, f)
        evaluated += 1
    assert set(cost) == {0, 3, 9}
    result["reevaluated"] = evaluated
    result["all_prices"] = dict(sorted(Counter(cost).items()))
    result["exceptional"] = [i for i, p in enumerate(cost) if p == 9]
    by = []
    for _ in range(3):
        data = []
        for cap in (3, 9):
            counts = Counter(i.bit_count() for i, c in enumerate(cost) if 0 < c <= cap)
            if not counts:
                data.append(None)
                continue
            k = min(counts)
            opt = [i for i, c in enumerate(cost) if 0 < c <= cap and i.bit_count() == k]
            data.append([k, len(opt), opt[:10]])
        by.append(data)
        cost = [
            max(
                [c or 81]
                + [cost[m ^ (1 << j)] or 81 for j in range(15) if (m >> j) & 1]
            )
            for m, c in enumerate(cost)
        ]
    result["thresholds"] = by
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    main()
