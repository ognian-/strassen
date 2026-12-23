"""One store per table, one optional common relay, and binary selector codes."""

from collections import Counter
from itertools import product

from ..fortyfive.menus import union
from .common import old


def motion(j, split, jobs, core, domain):
    keys = sorted({z for _, z in jobs})

    def routes(v):
        for x in core:
            if x == v:
                yield x, (), None
            if (v ^ x).bit_count() == 1:
                yield x, (tuple(sorted((v, x))),), None
            if (v ^ x).bit_count() == 2:
                for i in range((v ^ x).bit_length()):
                    if (v ^ x) >> i & 1:
                        h = v ^ 1 << i
                        yield x, (tuple(sorted((v, h))), tuple(sorted((x, h)))), h

    best = {}

    def walk(k, used, loads, relay, path):
        if (
            best
            and [max(loads.values(), default=0), loads.total()] >= best["value"][:2]
        ):
            return
        if len(used) + len({z for _, z in jobs[k:]} - {z for z, x in used}) > 8:
            return
        if k == len(jobs):
            row = [max(loads.values(), default=0), loads.total(), path]
            if not best or row[:2] < best["value"][:2]:
                best["value"] = row
            return
        v, z = jobs[k]
        for x, p, h in sorted(routes(v), key=lambda q: len(q[1])):
            if h is not None and relay not in (None, h):
                continue
            walk(
                k + 1,
                used | {(z, x)},
                loads + Counter(p),
                h if h is not None else relay,
                path + [[v, x, h]],
            )

    walk(0, set(), Counter(), None, [])
    return [j, split, len(keys), best]


def run(times, inputs):
    rows = []
    for q, c, n, i, j, m, t in old("menus")["context"]:
        if t:
            continue
        bank = sorted({y for x, y in m})
        bits = [int(y != m[0][1]) for x, y in m]
        rows.append([q, c, n, i, j, len(bank), bits, 2 * (len(bits) - 1)])
    # Primary sites 0 and 1 are in one domain. Each backup can serve one
    # commitment, with a fee per reassignment from its preferred site.
    sites = []
    for cap, fee in product((1, 2), range(4)):
        v = min(
            [sum(set(q)) + fee * sum(i != x - 2 for i, x in enumerate(q)), q]
            for q in product((2, 3), repeat=2)
            if max(Counter(q).values()) <= cap
        )
        sites.append([cap, fee, v])
    return {"motion": union(times, inputs, motion), "context": rows, "sites": sites}
