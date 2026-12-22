"""Independent fast control. Extend the quadratic terms of every six-input winner."""

from .common import get
from ..thirtythree.disclosure import signals
from ..thirtytwo.disclosure import coloring
from collections import Counter, defaultdict
from functools import cache
from itertools import product


def extend(g, *_):
    ctrl = get("harmonics")
    W = Counter(x for x, a, b in g)
    A = sorted(W)
    from ._price import pricing

    quote = pricing(A, W)
    idx = {v: i for i, v in enumerate(A)}
    edges = defaultdict(int)
    for x, a, b in g:
        edges[a, b] |= 1 << idx[x]
    full = (1 << len(A)) - 1
    cols = {}
    for j in range(64):
        v = sum(((x >> j) & 1) << i for i, x in enumerate(A))
        if v not in (0, full) and full ^ v not in cols:
            cols.setdefault(v, j)
    vectors = {v: k for k, v in cols.items()}
    supports = set()
    cuts = [[edges[tuple(e)] for e in z] for z in ctrl["cuts"]]
    for active, _, laws in ctrl["supports"]:
        for u, w, s, c in laws:
            pairs = tuple(tuple(t) for t in s if len(t) == 2)
            for x in vectors.keys() - set(active):
                supports.add((tuple(sorted(active + [x])), pairs))
    trials = 0
    answers = []
    hist = Counter()

    @cache
    def score(E):
        return coloring(E)

    for S, P in sorted(supports):
        both = {x for t in P for x in t}
        for flags in product([0, 1], repeat=len(both)):
            mask = 0
            singles = sorted(
                (set(S) - both) | {x for x, b in zip(sorted(both), flags) if b}
            )
            for a, b in P:
                mask ^= vectors[a] & vectors[b]
            for j in singles:
                mask ^= vectors[j]
            trials += 1
            if any(
                all(m & v for m in cut) for v in [mask, mask ^ full] for cut in cuts
            ):
                hist["cut"] += 1
                continue
            cert = []
            for v in [mask, mask ^ full]:
                z = score(tuple(sorted(e for e, m in edges.items() if m & v)))
                if z[0] > 13:
                    break
                cert.append(z)
            if len(cert) < 2:
                hist["colour"] += 1
                continue

            answers.append(
                [quote(mask, S), quote(mask, sorted(set(S) | {10})), singles, P, cert]
            )
    return dict(
        supports=len(supports), trials=trials, failures=hist, answers=sorted(answers)
    )


def run(times, inputs):
    return signals(extend)
