from ..thirtythree.rival import word, lift
from itertools import product


def run(times, inputs):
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
                p.append((max(a[-1], b[-1]), x // 6, y // 6))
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

            edges = sorted({(x % first, first + y % (3**v)) for t, x, y in p if t <= c})
            for a, b in edges:
                ids[root(a)] = root(b)
            return edges, [root(i) for i in range(len(ids))]

        A, B = map(solve, pairs)
        sig = []
        for (E, X), (F, Y) in ((A, B), (B, A)):
            bad = [(a, b) for a, b in E if Y[a] != Y[b]]
            sig.append([len(E), len(set(X)), len(bad), bad[:1]])
        out.append([c, u, v, sig])
    return out
