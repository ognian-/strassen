from ..thirtythree.rival import word, lift
from itertools import product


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
    out = []
    for c, u, v in product((5, 7, 9, 11, 15, 99), (2, 4, 6), (2, 4, 6)):

        def solve(p):
            first = 3**u
            ids = list(range(first + 3**v))

            def root(i):
                while i != ids[i]:
                    ids[i] = ids[ids[i]]
                    i = ids[i]
                return i

            edges = sorted(
                {(x % first, first + y % (3**v)) for t, x, y, *_ in p if t <= c}
            )
            for a, b in edges:
                ids[root(a)] = root(b)
            return edges, [root(i) for i in range(len(ids))]

        A, B = map(solve, pairs)
        sig = []
        for (E, X), (F, Y) in ((A, B), (B, A)):
            bad = [(a, b) for a, b in E if Y[a] != Y[b]]
            sig.append([len(E), len(set(X)), len(bad), bad[:1]])
        out.append([c, u, v, sig])
    from ..thirtysix.common import get
    import json

    assert json.loads(json.dumps(out)) == get("rival")
    timed = []
    for c, u, v, _ in out:
        for cut1 in sorted({a for P in pairs for t, x, y, a, b, h in P if t <= c}):
            for cut2 in sorted({b for P in pairs for t, x, y, a, b, h in P if t <= c}):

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
                        left = (0, x % 3**u, int(a > cut1))
                        r = (1, y % 3**v, int(b > cut2))
                        E.setdefault((left, r), [6 * x + 3, 6 * y + 3, h])
                        ids[root(left)] = root(r)
                    return E, {i: root(i) for i in ids}

                A, B = map(partition, pairs)
                info = []
                from collections import Counter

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
                    timed.append([c, u, v, cut1, cut2, info])
    return timed


def run(times, inputs):
    return group()
