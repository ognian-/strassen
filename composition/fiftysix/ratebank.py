"""Smallest physical stock that can realize the four-read graded policy."""

from itertools import combinations

from ..fortyseven.common import get

REQUIRES = ("beforerate",)


def split(catalogue, keys):
    tests = [catalogue[i][1] for i in keys]

    def visit(s):
        if s.bit_count() == 1:
            return s.bit_length() - 1
        for i, col in zip(keys, tests, strict=True):
            left = col & s
            if left.bit_count() * 2 != s.bit_count():
                continue
            u, v = visit(left), visit(s ^ left)
            if u is not None and v is not None:
                return [i, u, v]

    return visit(65535)


def run(times, inputs):
    z = get("beforerate", inputs)["questions"]["joint"]
    V = z["catalogue"]
    assert z["levels"] == [16, 4, 144, 4, 5]
    P = list(combinations(range(16), 2))
    A = [
        sum(1 << k for k, (i, j) in enumerate(P) if x >> i & 1 != x >> j & 1)
        for t, x in V
    ]

    def mid(b):
        return [i for i, (t, x) in enumerate(V) if (b & x).bit_count() == 4]

    stages = []
    panels = []
    supplements = set()
    for k, (t, a) in enumerate(V):
        if a.bit_count() != 8:
            continue
        b = 65535 ^ a
        stages.append([k, len(mid(a)), len(mid(b))])
        for i in mid(a):
            for j in mid(b):
                assert i != j
                parts = [a & V[i][1], a & ~V[i][1], b & V[j][1], b & ~V[j][1]]
                rem = ((1 << len(P)) - 1) & ~(A[k] | A[i] | A[j])
                M = [u for u in range(len(V)) if A[u] & rem]
                for u, v in combinations(M, 2):
                    if (A[u] | A[v]) & rem != rem:
                        continue
                    panel = (k, i, j, u, v)
                    weak = [
                        g
                        for g in parts
                        if all((V[l][1] & g).bit_count() != 2 for l in panel)
                    ]
                    assert weak and split(V, panel) is None
                    panels.append([list(panel), weak])
                    for w in range(len(V)):
                        if all((V[w][1] & p).bit_count() == 2 for p in weak):
                            supplements.add(tuple(sorted((*panel, w))))
    keys = min(supplements)
    tree = split(V, keys)
    assert tree is not None
    return {
        "roots": stages,
        "five": panels,
        "extensions": len(supplements),
        "menu": keys,
        "tree": tree,
    }
