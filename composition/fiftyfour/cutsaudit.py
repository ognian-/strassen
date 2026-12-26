"""Independent brute force on transcripts and selected incoming classes."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, product

from ..fiftythree.rootmarks import frame
from ..fiftytwo.histories import offset
from ..fortyseven.common import get
from ._rootprices import LEVELS


def setup(w):
    n = len(w)
    z = [w[i:] + w[:i] for i in range(n)]
    G = tuple(frame(t + (1,) if sum(w) == 1 else t)[1] for t in z)
    R = tuple(frame(t)[0] for t in z)
    g = tuple(
        n + t.index(1) - max(i for i, b in enumerate(t) if b) if sum(w) else 0
        for t in z
    )
    joint = tuple(zip(g, R, strict=True))
    return dict(
        zip(
            LEVELS,
            (g, R, joint, G, tuple(zip(joint, G, strict=True)), joint + G),
            strict=True,
        )
    )


def prices(Y, keep=False):
    X = list(dict.fromkeys(Y))

    def split(S, q):
        parts = defaultdict(list)
        for i in S:
            parts[X[i][q]].append(i)
        return tuple(tuple(t) for t in parts.values())

    cols = range(len(X[0]))

    @cache
    def adaptive(S):
        if len(S) <= 1:
            return 0, None
        return min(
            (1 + max(adaptive(C)[0] for C in P), q)
            for q in cols
            if len(P := split(S, q)) > 1
        )

    S = tuple(range(len(X)))
    d = adaptive(S)[0]
    checked = 0
    for f in range(len(cols) + 1):
        for Q in combinations(cols, f):
            checked += 1
            if len({tuple(v[q] for q in Q) for v in X}) == len(X):

                def proof(T):
                    if len(T) == 1:
                        return T[0]
                    _, i = adaptive(T)
                    return [i, [[X[C[0]][i], proof(C)] for C in split(T, i)]]

                t = proof(S) if keep else None
                adaptive.cache_clear()
                return f, d, checked, Q, t
    raise AssertionError


def actual(n):
    for w in product((0, 1), repeat=n):
        s = sum(w)
        yield w, s, offset(w) % 3**s


def small(n, ordinary, disclosed):
    a = ordinary["byLength"][n - 1][1]
    b = disclosed["byLength"][n - 1][1]
    results = []
    W = [(s, z, setup(w)) for w, s, z in actual(n)]
    for l in LEVELS:
        groups = defaultdict(list)
        for s, z, Y in W:
            for t in (-1, z):
                groups[s, t].append(Y[l])
        hist = Counter()
        work = 0
        for (s, z), Y in groups.items():
            f, d, c, _, _ = prices(Y)
            work += c
            if z == -1:
                REC = a[l]["worst"][s][1]
                assert (f, d) == (REC[1], REC[3])
            else:
                hist[s, f, d] += 1
        assert [[*k, c] for k, c in sorted(hist.items())] == b[l]["prices"]
        results.append([l, len(groups), work])
    return [n, results]


def example(n, s, z, labels):
    words = [w for w, t, u in actual(n) if (s, z) == (t, u)]
    vals = [setup(w) for w in words]
    out = {}
    for l in labels:
        A = [y[l] for y in vals]
        assert len(set(A)) == len(A)
        record = prices(A, True)
        sizes = [len(set(t)) for t in zip(*A, strict=True)]
        out[l] = [record, sizes]
    return [n, s, z, ["".join(map(str, w)) for w in words], out]


def run(times, inputs):
    w = get("rootprices", inputs)
    v = get("incomingcuts", inputs)
    smalltest = [small(i, w, v) for i in range(1, 8)]
    first = example(12, 4, 62, LEVELS[:3])
    gain = example(16, 5, 140, ("displacement", "both"))
    stem = example(16, 5, 20, ("stem", "separate"))
    return {"small": smalltest, "first": first, "gain": gain, "stem": stem}
