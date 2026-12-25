"""Minimum shared output messages and one purchasable name for an asymmetric shelf."""

from collections import Counter
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory

from ..fiftythree.queries import outcome, relations
from ..fortyseven.common import get
from ._askdates import build, prepare, price


def run(times, inputs):
    S = get("reassign", inputs)
    V = next(V for shape, R, V in S if shape == [4, 4])
    W = get("shelves", inputs)[3][0]
    D = get("shortshelf", inputs)
    R = next(q for q in D if q[:3] == [3, 0, 14335])
    A = []
    for w, r in zip(sorted(set(permutations(W))), R[-1], strict=True):
        x = relations(w) | (int(w[0] == 0) << 28)
        A.append((w, x, r))
    assert len({x for w, x, r in A}) == len(A) == 70
    records = []
    with TemporaryDirectory() as d:
        path = Path(d) / "ask"
        build(path)
        # Repeated public measurements, one possible false reply in the entire game.
        for X, forced in [(V, True), (A, False), (A, True)]:
            L, B, G = prepare(X, (0, 1), "pick", forced)
            data = []
            for e in (0, 1):
                Q = price(path, G, len(L), e, False, width=(28 if X is V else 29))
                cut = Counter()
                for x, y in G:
                    i = t = read = 0
                    while Q[1][i][0] >= 0:
                        j, b, c = Q[1][i]
                        t += 1
                        read += int(j == 28)
                        i = c if x >> j & 1 else b
                    cut[t, read] += 1
                data.append([Q, sorted(cut.items())])
            records.append([len(X), forced, L, B, data])
        _, _, G = prepare(V, (0, 1), "bill")
        extra = price(path, G, 3, 1, True, 7, 8)
        early = []
        for cap in ((0,), (1,)):
            for kind in ("pick", "set", "bill"):
                T, U, G = prepare(V, cap, kind)
                early.append(
                    [
                        cap,
                        kind,
                        T,
                        U,
                        [price(path, G, len(T), e, False) for e in (0, 1)],
                    ]
                )
    physical = [(w, x, sorted(outcome(q, (0, 1), "pick"))) for w, x, q in A]
    return {
        "programs": records,
        "physical": physical,
        "bill_once": extra,
        "early": early,
    }
