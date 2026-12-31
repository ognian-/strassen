"""Second-round delays and damage on the actual annular mixed measurements."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, combinations_with_replacement

import numpy as np

from .horizons_sensors import populations


def setup(even, W):
    def rotate(w, i):
        return (w >> i | w << (14 - i)) % 16384

    def orbit(w):
        return min(
            rotate(v, i) for i in range(14) for v in ([w, w ^ 16383] if even else [w])
        )

    m = [0, 2, 4, 6] if even else list(range(8))
    src = {}
    origins = [orbit(w) for w in W]
    for i, r in enumerate(origins):
        src.setdefault(r, i)
    T = sorted(src)
    V = np.array([[(-1) ** (w >> i & 1) for i in range(14)] for w in T], int)
    X = [np.ones_like(V)]
    for j in range(7):
        X.append(X[-1] * np.roll(V, -j, axis=1))

    def packet(i, j):
        return np.array(
            [(X[i] * np.roll(X[j], -k, axis=1)).sum(1) for k in range(14)]
        ).T

    B = np.hstack([V.prod(1)[:, None], *[packet(i, i) for i in m]])
    groups = defaultdict(list)
    for i, b in enumerate(B.tolist()):
        groups[tuple(b)].append(i)
    pairs = [xy for G in groups.values() for xy in combinations(G, 2)]
    a, b = np.array(pairs).T
    labels = list(combinations(m, 2))
    P = np.array([packet(i, j) for i, j in labels])
    D = np.count_nonzero(P[:, a] != P[:, b], axis=2)
    return src, T, groups, pairs, labels, P, D, Counter(origins)


@lru_cache(None)
def damage(different):
    x = [a for a, b in different]
    y = [b for a, b in different]

    def versions(w):
        for i, j in [(-1, -1), *combinations(range(len(w)), 2)]:
            v = w.copy()
            if i >= 0:
                v[i], v[j] = v[j], v[i]
            yield i, j, v

    for i, j, a in versions(x):
        for k, l, b in versions(y):
            z = [i for i, (u, v) in enumerate(zip(a, b, strict=True)) if u != v]
            if len(z) <= 1:
                return i, j, k, l, z[0] if z else -1
    return None


def cost(even, W):
    src, T, groups, pairs, labels, P, D, weights = setup(even, W)
    position = {v: k for k, G in enumerate(groups.values()) for v in G}
    freq = [sum(weights[T[v]] for v in G) for G in groups.values()]

    # A surviving pair must initially differ on at most five labels.
    def defeats(choice, late, *, needed=None):
        invalid = 0
        first = None
        losses = np.sum(D[list(choice)], axis=0)
        for t in (losses <= (5 if late else 1)).nonzero()[0]:
            a, b = pairs[t]
            if first is not None and not (needed & ~invalid) >> position[a] & 1:
                continue
            xy = [
                (int(u), int(v), 14 * j + k)
                for j, i in enumerate(choice)
                for k, (u, v) in enumerate(zip(P[i, a], P[i, b], strict=True))
                if u != v
            ]
            if late:
                perm = damage(tuple((u, v) for u, v, k in xy))
                if perm is None:
                    continue
                actions = [xy[z][2] if z >= 0 else -1 for z in perm]
            else:
                actions = [-1] * 4 + [xy[0][2] if xy else -1]
            invalid |= 1 << position[a]
            if first is None:
                first = [(T[i], src[T[i]]) for i in (a, b)], actions
            if needed is None:
                return first
            if not needed & ~invalid:
                break
        return (first, invalid) if needed is not None else first

    examples = []
    for i in range(len(P)):
        x = defeats([i], True)
        examples.append([labels[i], int(D[i].min()), int((D[i] == 0).sum()), x])
    census = []
    ordered = []
    for late in (False, True):
        trials = []
        answers = []
        remaining = sum(1 << j for j, v in enumerate(groups.values()) if len(v) > 1)
        if remaining.bit_count() < len(freq):
            answers.append(
                [
                    0,
                    len(freq) - remaining.bit_count(),
                    sum(f for j, f in enumerate(freq) if not remaining >> j & 1),
                    [()],
                ]
            )
        for n in range(1, 7):
            valid = []
            offers = {}
            failures = []
            for C in combinations_with_replacement(range(len(labels)), n):
                wrong, failed = defeats(C, late, needed=remaining)
                offers.setdefault(remaining & ~failed, C)
                if wrong:
                    failures.append([C, wrong])
                else:
                    valid.append(C)
            trials.append([n, len(valid), len(failures), valid[:2], failures[:2]])
            if remaining:
                covered, winners = cover(offers)
                if covered:
                    answers.append(
                        [
                            n,
                            covered.bit_count(),
                            sum(f for j, f in enumerate(freq) if covered >> j & 1),
                            winners,
                        ]
                    )
                    remaining ^= covered
            if valid:
                break
        assert valid
        assert not remaining
        census.append(trials)
        ordered.append(answers)
    # First differing lag in the length-major then lag-major chronology.
    first = []
    for i, j in pairs:
        u, v = np.argwhere(P[:, i] != P[:, j])[0]
        first.append((int(u), int(v)))
    record = max(first)
    x, y = pairs[first.index(record)]
    return {
        "terms": len(src),
        "anchors": sorted(Counter(map(len, groups.values())).items()),
        "examples": examples,
        "latest": [record, labels[record[0]], [(T[i], src[T[i]]) for i in (x, y)]],
        "census": census,
        "ordered": ordered,
    }


def run():
    W = populations()
    return [cost(even, W) for even in (False, True)]


def cover(offers):
    choices = []
    needed = 0
    for m in sorted(offers, key=lambda m: (-m.bit_count(), m)):
        if m and not any(m & ~p == 0 for p in choices):
            choices.append(m)
            needed |= m

    @lru_cache(None)
    def go(t):
        if not t:
            return ()
        i = min(
            (1 << j for j in range(t.bit_length()) if t >> j & 1),
            key=lambda q: sum(bool(p & q) for p in choices),
        )
        return min(
            ((offers[p], *go(t & ~p)) for p in choices if p & i),
            key=lambda x: (len(x), x),
        )

    return needed, go(needed)
