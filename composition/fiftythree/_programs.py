"""Independent held schedules by simple physical walks, screened at distance four."""

from collections import Counter
from functools import cache
from random import Random

from ..fortyfour.compiler import alternatives, c, order
from ..fortysix.common import get


def key(t):
    return tuple(map(tuple, t["ops"]))


def unsigned(t):
    return tuple(tuple(sorted((abs(a), abs(b)))) for _, a, b in t["ops"])


@cache
def base():
    return next(iter(c.schedules()))[2]


def programs():
    z = get("third")

    @cache
    def path(E):
        if not E:
            return base()
        return next(t for a, t in alternatives(path(E[:-1])) if tuple(a) == E[-1])

    triples = []
    for _, *edits in z["cases"]:
        triples.append(path(tuple(map(tuple, edits))))
    path.cache_clear()
    # Enumerate distances 0 through 4 without ordering by test results.
    close = {key(base())}
    graphs = {unsigned(base())}
    front = [base()]
    sizes = [1]
    for depth in range(1, 5):
        row = []
        for t in front:
            for e, h in alternatives(t):
                k = key(h)
                if k not in close:
                    close.add(k)
                    graphs.add(unsigned(h))
                    if depth < 4:
                        row.append(h)
        if depth == 3:
            assert {key(t) for t in row} == {key(t) for t in triples}
        sizes.append(len(close) - sum(sizes))
        front = row
    rng = Random(5306)
    count = Counter()
    edits5 = []
    new = []
    chosen = set()
    while len(new) < 1024:
        p = base()
        steps = []
        used = {key(p)}
        for _ in range(5):
            e, p = rng.choice(
                [(e, h) for e, h in alternatives(p) if key(h) not in used]
            )
            steps.append(e)
            used.add(key(p))
        k = key(p)
        if len(new) >= 512 and unsigned(p) in graphs:
            count["graph"] += 1
        elif k in close:
            count["shorter"] += 1
        elif k in chosen:
            count["duplicate"] += 1
        else:
            c.replay(p, order(p))
            chosen.add(k)
            edits5.append(steps)
            new.append(p)
            graphs.add(unsigned(p))
            if len(new) == 512:
                rng.seed(5307)
    return z, triples, new, edits5, sizes, dict(count)
