"""Long marked panels with a half-linear overhead in the saving."""

from itertools import accumulate, chain, combinations
from math import comb, gcd
from random import Random

EXPLICIT = {
    32: [
        [3, 31, 21, 19, 30, 18, 32, 12],
        [9, 29, 16, 27, 26, 20, 17, 24, 15],
        [10, 25, 22, 11],
        [13, 23, 28, 14],
    ],
    33: [
        [8, 31, 26, 20, 28, 13],
        [17, 27, 25, 12],
        [23, 11],
        [10, 30, 15, 21, 22, 32, 19, 16, 33, 14],
        [18, 24, 29, 9],
    ],
    34: [
        [7, 33, 20],
        [9, 34, 14],
        [10, 31, 18, 17],
        [11, 28, 19, 26, 24, 22, 32, 23, 13, 25, 27, 29, 15],
        [12, 30, 21, 16],
    ],
}


def tri(r):
    return r * (r + 1) // 2


def placements(paths, start=0):
    out = []
    for path in paths:
        x = tuple(accumulate(path, initial=start))
        start = x[-1] + 1
        out.append(x)
    return out, start


def long(r):
    q = (r + 3) // 4
    while gcd(q, 6) != 1:
        q += 1
    assert q >= 21 and 0 <= 4 * q - r <= 15
    parts = []
    extra = []
    m = q // 2
    for low, high in ((1, m + 1), (m + 2, r - 3 * q)):
        W = []
        for i in range(low, min(r - 3 * q, high) + 1):
            j = 1 + (i - 1 + m) % q
            W.append([q + j, 3 * q + i, 2 * q + j])
        if len(W) % 2:
            extra.extend(W.pop())
        parts.extend(zip(W[::2], W[1::2]))
    for i in range(r - 3 * q + 1, q + 1):
        j = 1 + (i - 1 + m) % q
        extra.extend([q + j, 2 * q + j])
    assert len(extra) <= 36
    total = sum(x + 1 for x in extra)
    k = 21
    while tri(k) + k < total:
        k += 2
    assert k <= q
    tiny = list(range(1, k + 1))
    if k > 21:
        diff = tri(k) + k - total
        if diff > 2:
            x = min(k, max(1, diff // 2 - 1))
            tiny.remove(x)
            extra.append(x)
    assert len(extra) <= 37 and k > 21
    parts.extend(([i], [i + 1]) for i in range(k + 1, q, 2))
    A = []
    B = []
    change = 0
    for a, b in parts:
        if change < 0:
            a, b = b, a
        A.append(a)
        B.append(b)
        change += sum(a) - sum(b)
        assert abs(change) <= 3
    x, t = placements(A)
    y, u = placements(B, 12)
    assert 9 <= u - t <= 15
    assert abs(sum(j + 1 for j in tiny) - sum(j + 1 for j in extra)) <= 2
    x1, end = placements([[j] for j in extra], t + 20)
    forbidden = set(chain.from_iterable(x1))
    skipped = 0
    while len(tiny) > 6:
        assert u not in forbidden
        j = next(
            j
            for j in reversed(tiny)
            if u + j not in forbidden and u + j + 1 not in forbidden
        )
        tiny.remove(j)
        y.append((u, u + j))
        u += j + 1
    for j in tiny:
        while u in forbidden or u + j in forbidden:
            skipped += 1
            u += 1
        y.append((u, u + j))
        u += j + 1
    assert skipped <= 36
    return x + x1, y, max(end, u), [q, k, len(extra), skipped]


def validate(r, X, Y):
    s = set(chain.from_iterable(X))
    t = set(chain.from_iterable(Y))
    assert not s & t
    assert len(s) + len(t) == len(X) + len(Y) + r
    diffs = [j - i for b in X + Y for i, j in combinations(b, 2)]
    assert len(set(diffs)) == len(diffs) and set(range(1, r + 1)) <= set(diffs)
    return len(diffs)


def large(r):
    X, Y, w, Z = long(r)
    count = validate(r, X, Y)
    overhead = 2 * w - tri(r)
    assert 2 * overhead <= r + 256
    return [r, overhead, count, *Z]


def compact(r):
    # Finite bridge up to the point where paired paths apply uniformly.
    q = (r + 3) // 4
    while gcd(q, 6) != 1:
        q += 1
    hist = []
    for i in range(1, q + 1):
        j = 1 + (i - 1 + q // 2) % q
        if 3 * q + i <= r:
            hist.append([q + j, 3 * q + i, 2 * q + j])
    used = set(chain.from_iterable(hist))
    hist.extend([i] for i in range(1, r + 1) if i not in used)
    lengths = [0, 0]
    paths = [[], []]
    for x in sorted(hist, key=lambda p: -sum(p)):
        t = int(lengths[0] > lengths[1])
        lengths[t] += 1 + sum(x)
        paths[t].append(x)
    X, left = placements(paths[0])
    S = set(chain.from_iterable(X))
    Y = []
    right = 0
    for p in paths[1]:
        C = list(accumulate(p, initial=0))
        while any(right + x in S for x in C):
            right += 1
        Y.append([right + x for x in C])
        right = Y[-1][-1] + 1
    validate(r, X, Y)
    return 2 * max(left, right) - tri(r) - (r + 1) // 2


def panel(r, n):
    L = EXPLICIT[r]
    used = set(chain.from_iterable(L))
    bins = L + [[i] for i in range(1, r + 1) if i not in used]
    rng = Random(n)
    for trial in range(1000):
        rng.shuffle(bins)
        layout = [p if rng.randrange(2) else p[::-1] for p in bins]
        X, t = placements(layout)
        assert t <= n
        labels = sorted(chain.from_iterable(X))
        opposite = 0 if n % 2 else sum(j + n // 2 in labels for j in labels)
        if opposite > 1:
            continue
        count = validate(r, X, [])
        # Reconstruct the actual g profile at the chosen cuts, including
        # antipodes. Every other pair has a hit on a purchased stem.
        C = [b[0] for b in X]
        signatures = {
            tuple(n - (j - i) if i < a <= j else j - i for a in C)
            for i, j in combinations(labels, 2)
        }
        assert len(signatures) == comb(len(labels), 2)
        return [
            r,
            n,
            trial,
            layout,
            count,
            opposite,
            len(signatures),
            comb(n, 2) - len(signatures),
        ]
    raise ValueError(n)


def adaptive(n):
    worst = 0
    count = 0
    for d in range(1, n):
        chains = [list(range(i, n, d)) for i in range(d)]
        leave = not n % 2 and all(len(v) % 2 == 0 for v in chains)
        marks = set()
        for i, v in enumerate(chains):
            marks.update(v[(2 if leave and i == 0 else 1) :: 2])
        worst = max(worst, 1 + len(marks))
        missed = 0
        for p in range(n - d):
            q = p + d
            if p not in marks and q not in marks:
                missed += 1
                continue
            j = p if p in marks else q
            G = 2 * ((p + q - 2 * j) % n)
            assert G > 0 and (j + G // 2) % n == p + q - j
        assert missed <= 1
        count += n - d
    assert worst == (n + 1) // 2 and count == comb(n, 2)
    return [n, worst, count]


def run(times, inputs):
    # A finite audit plus a direct construction for all larger lengths.
    check = [compact(r) for r in range(1, 1200)]
    assert max(check) <= 128
    small = [panel(32, 572)]
    for k in (33, 34):
        small.extend(
            panel(k, n)
            for n in range(
                tri(k) + len(EXPLICIT[k]) + k - sum(map(len, EXPLICIT[k])),
                tri(k + 1) + (k + 3) // 3,
            )
        )
    return {
        "bridge": [max(check), check.index(max(check)) + 1],
        "layouts": small,
        "adaptive": [adaptive(n) for n in range(572, 642)],
        "long": [large(r) for r in [*range(1200, 1280), 4096, 10000, 50001]],
    }
