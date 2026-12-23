"""Intersect the admissible third depots after two free choices."""

from ..thirtythree.search import earlier, p
from ..thirtytwo.common import prev
from ..twentyeight.probes import distances
from .. import planar_pilot as trees
from functools import cache
from collections import Counter


def placements(hall=None):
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
        if hall:
            out.append(hall(tag, groups, quotes))
            continue
        shared = {}
        for (size, (c, key)), edit in sorted(groups.items()):
            q = [(quotes(m), mult) for m, mult in key]
            import numpy as np

            rows = np.array([u for u, n in q for _ in range(n)], dtype=int).T

            # Each centre covers the duties within radius r. A missing
            # duty after two centres forces the third into its cover.
            best_here = None
            log = []
            for radius in range(min(fees), best - c + 1):
                covers = [
                    sum(1 << int(i) for i in np.flatnonzero(row <= radius))
                    for row in rows
                ]
                full = (1 << size) - 1
                sitesets = [
                    sum(1 << j for j, v in enumerate(covers) if v >> i & 1)
                    for i in range(size)
                ]
                if not all(sitesets):
                    continue
                trials = 0
                for i, mask in enumerate(covers):
                    for j in range(i + 1, 132):
                        missing = full & ~(mask | covers[j])
                        allowed = ((1 << 132) - 1) ^ ((1 << (j + 1)) - 1)
                        while missing and allowed:
                            allowed &= sitesets[(missing & -missing).bit_length() - 1]
                            missing &= missing - 1
                        while allowed:
                            k = (allowed & -allowed).bit_length() - 1
                            allowed &= allowed - 1
                            trials += 1
                            triple = (i, j, k)
                            vals = rows[list(triple)]
                            base = vals.min(axis=0)
                            bill = int(base.sum())
                            if best_here and best_here[1] <= bill:
                                continue
                            # Reserve two distinct duties for each centre.
                            # Only its six smallest surcharges are needed,
                            # since five other reserved duties can block a site.
                            picks = [
                                sorted(
                                    (int(x), t)
                                    for t, x in enumerate(v - base)
                                    if v[t] <= radius
                                )[:6]
                                for v in vals
                            ]
                            from itertools import combinations

                            dp = {0: (0, [])}
                            for candidates in picks:
                                next_ = {}
                                for m, (cost, assign) in dp.items():
                                    for (a, x), (b, y) in combinations(candidates, 2):
                                        q = (1 << x) | (1 << y)
                                        if q & m:
                                            continue
                                        value = (cost + a + b, assign + [[x, y]])
                                        if (m | q) not in next_ or value < next_[m | q]:
                                            next_[m | q] = value
                                dp = next_
                            if dp:
                                fee, assignment = min(dp.values())
                                z = [c + radius, bill + fee, triple, assignment, edit]
                                if not best_here or z < best_here:
                                    best_here = z
                log.append([radius, trials])
                if best_here:
                    break
            if best_here:
                shared[size] = min(shared.get(size, best_here), best_here)
        out.append(
            [
                tag,
                best,
                min(fees),
                visits,
                hist,
                len(groups),
                [shared[k] for k in sorted(shared)],
            ]
        )
    return out


def run(times, inputs):
    return placements()
