from ..thirtythree.rival import word, lift


def group(width=0):
    bound = 6 * 3**9
    pairs = []
    for sign in (-1, 1):
        p = []
        for x in range(3, bound, 6):
            a = word(x, sign, 2)
            y = lift(a[1], sign)
            b = word(y, sign, 1)
            assert a[1] == b[1]
            if y < bound:
                p.append((max(a[-1], b[-1]), x // 6, y // 6, a[-1], b[-1], a[1]))
        pairs.append(p)
    from .common import get
    from collections import Counter

    timed = []
    for c, u, v, left0, right0, _ in get("rival"):

        def variants(clock):
            values = sorted({t[3 + clock] for P in pairs for t in P if t[0] <= c})
            return [x for x in values[:-1] if x != (left0, right0)[clock]]

        for clock in range(2):
            for cut in variants(clock):

                def partition(p):
                    ids = {}

                    def root(i):
                        while i != ids.setdefault(i, i):
                            ids[i] = ids[ids[i]]
                            i = ids[i]
                        return i

                    E = {}
                    for t, x, y, a, b, h in p:
                        if t > c:
                            continue
                        left = (
                            0,
                            x % 3**u,
                            int(a > left0) + int(clock == 0 and a > cut),
                        )
                        r = (1, y % 3**v, int(b > right0) + int(clock == 1 and b > cut))
                        E.setdefault((left, r), [6 * x + 3, 6 * y + 3, h])
                        ids[root(left)] = root(r)
                    return E, {i: root(i) for i in ids}

                A, B = map(partition, pairs)
                info = []

                for (E, X), (F, Y) in ((A, B), (B, A)):
                    sizes = Counter(X.values())
                    bad = [
                        [sizes[X[i]], i, j, z]
                        for (i, j), z in E.items()
                        if Y.get(i, i) != Y.get(j, j)
                    ]
                    shared = [q for q in bad if q[1] in Y and q[2] in Y]

                    # Test the same literal pair under the other map.
                    def example(L):
                        if not L:
                            return None
                        n, i, j, (x, y, h) = min(L)
                        s = 1 if E is A[0] else -1
                        return [n, i, j, [x, y, h], word(x, s, 2)[1], word(y, s, 1)[1]]

                    info.append(
                        [
                            len(E),
                            len(sizes),
                            len(bad),
                            example(bad),
                            len(shared),
                            example(shared),
                        ]
                    )
                if all(r[-2] for r in info):
                    timed.append([c, u, v, left0, right0, clock, cut, info])
    return timed


def run(times, inputs):
    return group()
