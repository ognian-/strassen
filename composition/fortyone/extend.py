"""Independent fast control. Extend the quadratic terms of every six-input winner."""

from .common import get
from ..thirtythree.disclosure import signals
from ..thirtytwo.disclosure import coloring
from collections import Counter, defaultdict
from functools import cache


def extend(g, *_):
    W = Counter(x for x, a, b in g)
    A = sorted(W)
    from .common import past

    old = past(38, "harmonics")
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

    cuts = [[edges[tuple(e)] for e in z] for z in old["cuts"]]
    order = sorted(edges)

    @cache
    def score(E):
        return coloring(tuple(e for i, e in enumerate(order) if E >> i & 1))

    def induced(v):
        return sum(1 << j for j, e in enumerate(order) if edges[e] & v)

    def law(s):
        return tuple(sorted(tuple(t) for t in s))

    def value(s):
        v = 0
        for t in s:
            v ^= vectors[t[0]] & vectors[t[-1]]
        return v

    by = Counter()
    classes = Counter()
    tried = set()
    wins = []
    graphs = {}
    eight = get("eighth")["answers"]
    for s, parents, _ in eight:
        active = {x for t in s for x in t}
        v = value(s)
        a, b = sorted((1 << x) | (1 << y) for x, y in (q for q in s if len(q) == 2))
        linear = sum(1 << t[0] for t in s if len(t) == 1)
        for i in sorted(vectors.keys() - active):
            key = (linear | 1 << i, a, b)
            by[key] += 1
            if key in tried:
                continue
            tried.add(key)
            mask = v ^ vectors[i]
            if any(
                all(m & r for m in cut) for r in (mask, mask ^ full) for cut in cuts
            ):
                continue
            E = tuple(induced(t) for t in [mask, mask ^ full])
            if all(score(e)[0] <= 13 for e in E):
                wins.append(key)
                graphs.setdefault(E, len(graphs))
    for k in wins:
        classes[by[k]] += 1
    from hashlib import sha256

    return dict(
        parents=len(eight),
        tested=len(tried),
        wins=len(wins),
        graphs=len(graphs),
        degrees=sorted(classes.items()),
        digest=sha256(str(sorted(wins)).encode()).hexdigest(),
    )


def run(times, inputs):
    return signals(extend)
