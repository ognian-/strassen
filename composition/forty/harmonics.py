"""Independent fast control. Extend the quadratic terms of every six-input winner."""

from .common import get
from ..thirtythree.disclosure import signals
from ..thirtytwo.disclosure import coloring
from collections import Counter, defaultdict
from functools import cache


def extend(g, *_):
    W = Counter(x for x, a, b in g)
    A = sorted(W)
    from itertools import combinations
    from .common import past

    old = get("harmonics")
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

    seven = {law(s) for _, _, z in old["supports"] for u, w, s, c in z}
    catalog = {}

    def cert(v):
        E = tuple(induced(t) for t in [v, v ^ full])
        if all(score(e)[0] <= 13 for e in E):
            return catalog.setdefault(E, len(catalog))

    parents = []
    classes = defaultdict(list)
    tried = set()
    accepted = []
    passed = 0
    for active, _, z in past(38, "harmonics")["supports"]:
        for u, w, s, c in z:
            p = len(parents)
            parents.append(s)
            v = value(s)
            base = cert(v)
            extra = sorted(vectors.keys() - set(active))
            for x in extra:
                if law(s + [[x]]) in seven:
                    classes[x].append([p, base, cert(v ^ vectors[x])])
            for x, y in combinations(extra, 2):
                k = law(s + [[x], [y]])
                if k in tried:
                    continue
                tried.add(k)
                mask = v ^ vectors[x] ^ vectors[y]
                if any(
                    all(m & r for m in cut) for r in (mask, mask ^ full) for cut in cuts
                ):
                    continue
                passed += 1
                e = cert(mask)
                if e is not None:
                    d = [
                        t[0]
                        for t in k
                        if len(t) == 1 and tuple(z for z in k if z != t) in seven
                    ]
                    accepted.append([p, x, y, e, d])
    assert sum(map(len, classes.values())) == len(seven)
    return dict(
        parents=parents,
        columns=classes,
        edges=order,
        graphs=[[k, [score(e) for e in k]] for k in catalog],
        trials=len(tried),
        passed=passed,
        accepted=accepted,
    )


def run(times, inputs):
    return signals(extend)
