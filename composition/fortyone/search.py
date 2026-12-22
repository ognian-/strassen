"""Enumerate every primary bank that could strictly improve the old price with both depots free."""

from ..thirtythree.search import earlier, p
from ..thirtytwo.common import prev
from ..twentyeight.probes import distances
from .. import planar_pilot as trees
from functools import cache
from collections import Counter


def placements():
    req = earlier("probes")["joint"]["keyed"]["minimal"]
    graph = [set() for _ in range(132)]
    for edges in trees.edges(6).values():
        for i, j in edges:
            graph[i].add(j)
            graph[j].add(i)
    D = [distances(graph, i) for i in range(132)]
    out = []
    for tag, P, best, (depot, sites, _), _ in prev("travel"):
        fees = [1] * 132 if tag == "unit" else p.get("probes", p.XXVI)["costs"]
        spare = sorted(set(range(132)) - set(sites))
        hist = Counter()

        @cache
        def quotes(m):
            return tuple(
                min(d[y] + fees[y] for y in range(132) if m >> y & 1) for d in D
            )

        def price(m):
            all_ = (1 << 132) - 1
            by = {1 << i: all_ for i in range(132) if m >> i & 1}
            for t in req:
                x = m & t
                assert x
                if x in by:
                    by[x] &= t
            cost = sum(fees[j] for j in range(132) if m >> j & 1)
            key = tuple(sorted(Counter(by.values()).items()))
            return cost, key

        groups = {}
        visits = 0

        def expand(stay, exclude):
            nonlocal visits
            visits += 1
            rest = []
            for t in req:
                if t & stay:
                    continue
                t &= ~exclude
                if not t:
                    return
                if not t & (t - 1):
                    stay |= t
                else:
                    rest.append(t)
            if stay.bit_count() + min(fees) >= best and tag == "unit":
                return
            rest = [t for t in rest if not t & stay]
            used = 0
            k = stay.bit_count()
            for t in rest:
                if not t & used:
                    used |= t
                    k += 1
            if k > 132:
                return
            charge = sum(fees[j] for j in range(132) if stay >> j & 1)
            free = sorted(fees[j] for j in range(132) if not (stay | exclude) >> j & 1)
            if charge + sum(free[: k - stay.bit_count()]) + min(fees) >= best:
                return
            if not rest:
                # Free positions can only increase the first bill. Keep
                # all completions that could strictly improve the old fee.
                def complete(bank, left, fee):
                    yield bank
                    for j, i in enumerate(left):
                        if fee + fees[i] + min(fees) >= best:
                            break
                        yield from complete(bank | 1 << i, left[j + 1 :], fee + fees[i])

                yield from complete(
                    stay,
                    sorted(
                        (j for j in range(132) if not (stay | exclude) >> j & 1),
                        key=fees.__getitem__,
                    ),
                    charge,
                )
                return
            degree = Counter(i for t in rest for i in range(132) if t >> i & 1)
            b = 1 << max(degree, key=degree.get)
            yield from expand(stay | b, exclude)
            yield from expand(stay, exclude | b)

        banks = list(expand(0, 0))
        assert len(set(banks)) == len(banks)
        for X in banks:
            assert X.bit_count() >= 85 and all(X & t for t in req)
            gone = tuple(i for i in sites if not X >> i & 1)
            added = tuple(i for i in spare if X >> i & 1)
            hist[X.bit_count()] += 1
            groups.setdefault((X.bit_count(), price(X)), (gone, added))
        shared = {}
        for (size, (c, key)), edit in sorted(groups.items()):
            q = [(quotes(m), mult) for m, mult in key]
            import numpy as np

            rows = np.array([u for u, n in q for _ in range(n)], dtype=int).T
            left, right = np.triu_indices(132, 1)
            # Either orientation. At least two duties of the movable site.
            X = rows[left]
            Y = rows[right]
            base = np.minimum(X, Y)
            for U, V, left_ids, J in [(X, Y, left, right), (Y, X, right, left)]:
                limits = np.maximum(base.max(axis=1), np.partition(V, 1, axis=1)[:, 1])
                minr = int(limits.min())
                if size in shared and c + minr > shared[size][0]:
                    continue
                win = np.where(limits == minr)[0]
                for h in win:
                    extra = np.where(V[h] <= minr, V[h] - base[h], 100000)
                    z = [
                        c + minr,
                        int(base[h].sum() + np.partition(extra, 1)[:2].sum()),
                        int(left_ids[h]),
                        int(J[h]),
                        edit,
                    ]
                    shared[size] = min(shared.get(size, z), z)
        out.append(
            [
                tag,
                best,
                min(fees),
                visits,
                hist,
                len(groups),
                [shared[k] for k in sorted(hist)],
            ]
        )
    return out


def run(times, inputs):
    return placements()
