"""A lift after a second free exchange after the residual-targeted first one."""

from itertools import combinations

from ..fortyeight import split as src


def run(times, inputs):
    observed = set()
    seen = set()
    wins = []

    def extend(s, log, escape, merge, repair):
        if s in observed:
            return
        observed.add(s)
        for (i, u), (j, v) in combinations(enumerate(s), 2):
            for d in range(3):
                if u[d] != v[d]:
                    continue
                for a, b in ((1, 2), (2, 1)):
                    x, y = list(u), list(v)
                    x[d - a] ^= y[d - a]
                    y[d - b] ^= x[d - b]
                    if not all(x) or not all(y):
                        continue
                    p = src.freeze(
                        [t for k, t in enumerate(s) if k not in (i, j)]
                        + [tuple(x), tuple(y)]
                    )
                    log["second"] += 1
                    for t in merge(p):
                        log["contracted"] += 1
                        if t not in seen:
                            seen.add(t)
                            assert src.tensor(s) == src.tensor(t)
                            log["retained"] += 1
                            if (w := repair(t)) and escape(w):
                                wins.append([s, p, t, w])

    result = src.run(times, inputs, extend)
    return [result["counts"], len(observed), len(wins), wins[:1]]
