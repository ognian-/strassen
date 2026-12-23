"""One store per table, up to two relays, and binary selector codes."""

from collections import Counter
from itertools import product

from ..fortyfive.menus import union
from .common import past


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
            if h is not None and len(relay | {h}) > 2:
                continue
            walk(
                k + 1,
                used | {(z, x)},
                loads + Counter(p),
                relay | {h} if h is not None else relay,
                path + [[v, x, h]],
            )

    walk(0, set(), Counter(), set(), [])
    from collections import defaultdict

    locations = defaultdict(list)
    for v, z in jobs:
        locations[keys.index(z)].append(v)
    # With exactly eight keys, each has one home. A table required at
    # multiple sites needs one remote path per nonlocal demand.
    return [j, split, len(keys), best, sorted(locations.values()), sorted(core)]


def run(times, inputs):
    rows = []
    for q, c, n, i, j, m, t in past(47, "menus")["context"]:
        if t:
            continue
        sorted({y for x, y in m})
        bits = [int(y != m[0][1]) for x, y in m]
        rows.append([m, bits])
    labels = sorted(set(x for m, b in rows for x, y in m))
    codes = [
        v
        for v in product((0, 1), repeat=len(labels))
        if not v[0]
        and all(
            all(
                (u == w) == (v[labels.index(x)] == v[labels.index(y)])
                for x, u in m
                for y, w in m
            )
            for m, b in rows
        )
    ]
    sites = []
    for cap, fee in product((1, 2), range(4)):
        for request in (2, 3):
            menus = []
            for q in product((2, 3), repeat=3):
                if max(Counter(q).values()) <= cap:
                    menus.append(
                        [
                            sum(set(q))
                            + fee * sum(x != y for x, y in zip(q, (2, 3, request))),
                            q,
                        ]
                    )
            sites.append([cap, fee, request, min(menus, default=None)])
    return dict(
        motion=union(times, inputs, motion), labels=labels, codes=codes, sites=sites
    )
