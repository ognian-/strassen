"""Smallest directional conflicts and the cost of deferring a merge."""

import json
from itertools import combinations

from .shapes import HOSTS, best, restrict, size


def children(t):
    for i, j in combinations(range(len(t)), 2):
        x, y = t[i], t[j]
        change = [k for k in range(3) if x[k] != y[k]]
        if len(change) > 1:
            continue
        z = list(x)
        if change:
            z[change[0]] ^= y[change[0]]
        yield (
            (i, j),
            tuple(
                sorted(
                    t[:i] + t[i + 1 : j] + t[j + 1 :] + ((tuple(z),) if change else ())
                )
            ),
        )


def data(sh, ex):
    host = HOSTS[sh]
    cuts = [None, tuple(ex["inner"]), tuple(ex["column"])]
    bad = 1 if ex["inner_first"][-1] > ex["column_first"][-1] else 2
    good = 3 - bad
    sub = [None] + [restrict(sh, host, k, cuts[k])[0] for k in (1, 2)]

    def arguments(selected, k):
        return restrict(sh, tuple(host[i] for i in selected), k, cuts[k])[1]

    def finish(u, k):
        return best(restrict(sub[k], u, 3 - k, cuts[3 - k])[1])

    def score(selected, k):
        x = arguments(selected, k)
        return min(size(finish(t, k)) for t in best(x))

    full = range(len(host))
    start = arguments(full, bad)
    floor = size(best(start))
    reached = {start}
    q = [start]
    for v in q:
        for _, w in children(v):
            if w not in reached:
                reached.add(w)
                q.append(w)
    price = sorted(set((len(u) - floor, size(finish(u, bad))) for u in q))
    delay = min(h for h, k in price if k == ex["late"])
    assert score(full, bad) > score(full, good) == ex["late"]
    # Any losing subset contains a pair mergeable before the second cut.
    seeds = [
        pair
        for pair in combinations(full, 2)
        if len(a := arguments(pair, bad)) == 2 and size(best(a)) < 2
    ]
    tried = 0
    for n in range(4, len(host) + 1):
        for pair in seeds:
            for tail in combinations([i for i in full if i not in pair], n - 2):
                selected = tuple(sorted(pair + tail))
                tried += 1
                u = score(selected, bad)
                if u <= 1:
                    continue
                v = score(selected, good)
                if u > v:
                    return [
                        cuts[1:],
                        bad,
                        price,
                        delay,
                        selected,
                        [u, v],
                        tried,
                        arguments(selected, bad),
                        restrict(sub[bad], arguments(selected, bad), good, cuts[good])[
                            1
                        ],
                    ]
    raise AssertionError


def run(times, inputs):
    result = []
    for sh, r in json.loads((inputs / "shapes.json").read_text()):
        for ex in r.get("examples", []):
            result.append([sh, data(tuple(sh), ex)])
            best.cache_clear()
            restrict.cache_clear()
    return result
