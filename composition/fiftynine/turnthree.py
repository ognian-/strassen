"""Learn an outsider exactly on the long paths of a robust service."""

from collections import Counter
from itertools import product


def serve(x, slot, public, post, lie):
    """slot means the public j is in the selected half, relabelled first.

    Query 0,1 are placement endpoints. The four cell bits of that half
    occupy 2,3,4,5. Exposure at j precedes every raw reply and costs a
    separate slot fee. If j lies outside the half its reply is immaterial.
    """
    t = 0

    def raw(i):
        nonlocal t
        t += 1
        return (x >> i & 1) ^ (t == lie)

    def done(b, reported=-1):
        return [int(b), t, reported]

    def read(g):
        return raw(2 + 2 * g) | raw(3 + 2 * g)

    # A nonnegative index certifies k by a wrong posting.
    def placement(reported=-1):
        for i in range(2):
            if raw(i) != a:
                return done(raw(i) == a, reported)
        return done(1, reported)

    a, b = raw(0), raw(1)
    if a != b:
        for i, v in enumerate([a, b]):
            if raw(i) != v:
                if raw(i) == v:
                    return done(0)
                return done(not (read(0) & read(1)))
        return done(0)

    def find(g):
        for i in (2 + 2 * g, 3 + 2 * g):
            if raw(i):
                return i
        return -1

    def confirm(g, j):
        if j >= 0:
            return raw(j)
        for i in (2 + 2 * g, 3 + 2 * g):
            if raw(i):
                return False
        return True

    if slot:
        observed = bool(x & 12) ^ (lie == 0)
        if not observed:
            if read(0):
                return done(not (read(0) & read(1)))
            return placement()
        j = find(1)
        if not confirm(1, j):
            # Spent error and observed j is true. Recover the mate.
            return done(not read(1))
        if j < 0:
            return placement()
        if read(0):
            return done(0)
        return done(not read(0))

    if public is not None:
        if public < 0:
            return placement() if post != 3 else done(0)
        if not post >> (1 - public) & 1:
            return placement()
        j = find(public)
        if not confirm(public, j):
            return done(not read(public))
        return placement() if j < 0 else done(0)

    if post != 3:
        g = int(post & 1)
        j = find(g)
        if not confirm(g, j):
            return done(not (read(0) & read(1)))
        if j < 0:
            return placement()
        # A confirmed one refutes this address's posted zero.
        return placement(g) if not post >> (1 - g) & 1 else done(0, g)

    J = []
    for g in range(2):
        j = find(g)
        if j < 0:
            if confirm(g, j):
                return placement(g)
            return done(not (read(0) & read(1)))
        J.append(j)
    for g in range(2):
        if not confirm(g, J[g]):
            return done(not read(g))
    return done(0)


def run(times=None, inputs=None):
    rows = []
    for known, slot in product((False, True), repeat=2):
        receipts = Counter()
        hardest = {}
        for x in range(64):
            e = ((x & 1) == ((x >> 1) & 1)) and not (x & 12 and x & 48)
            z = int(bool(x & 12)) + 2 * bool(x & 48)
            for k in (-1, 1) if slot else (-1, 0, 1):
                for post in [z] if k < 0 else [z, z ^ (1 << k)]:
                    for lie in range(-1, 14):
                        y, d, r = serve(x, slot, k if known else None, post, lie)
                        assert y == e
                        assert r < 0 or (r == k and (post ^ z) == 1 << k)
                        assert d <= (9 if known else 12)
                        assert lie >= 0 or d <= (10 if r >= 0 else 8)
                        if lie > d:
                            continue
                        label = (
                            "noisy"
                            if lie >= 0
                            else "certified"
                            if r >= 0
                            else "ordinary"
                        )
                        receipts[label] += 1
                        if label not in hardest or d > hardest[label][0]:
                            hardest[label] = [d, x, k, post, lie, y, r]
        rows.append([known, slot, dict(receipts), hardest])
    return rows
