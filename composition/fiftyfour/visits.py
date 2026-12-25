"""Price endpoint reassignments of an existing four-date reservation chart."""

from bisect import bisect_left
from collections import Counter, defaultdict
from time import perf_counter

from ..fiftythree.releases import delayed_colors
from .common import old

FREE = 8


def events(row):
    t, sign, dates = row["t"], row["sign"], row["dates"]
    missing = dates[-1] + 1
    if not sign:
        for i, v in enumerate(delayed_colors(t, 3, 4)):
            yield (i + 1, missing) if v == 1 else (missing, i + 1)
        return
    for i in range(3**t):
        a, b = missing, missing
        x = 6 * i + 3
        for w in range(missing):
            if x == 1:
                a = w
                break
            if x == 5:
                b = w
                if sign < 0:
                    break
            x = 3 * x + sign if x % 2 else x // 2
        if sign > 0 and b < missing:
            assert a == min(missing, b + 5)
        yield a, b


def can(age, j):
    return j == FREE or age[j % 2] <= j // 2


def lost(h, j):
    return int(h != FREE and h != j)


def improve(owners, types, need, rank):
    """Minimum disruption by shortest augmentations, batching equal releases."""
    piles = defaultdict(list)
    for x, g in owners.items():
        piles[g, g, types[x]].append(x)
    for a in piles.values():
        a.sort(reverse=True)
    total = 0
    history = Counter()
    for root in rank:
        left = need[root]
        while left:
            edges = {}
            for key, ids in piles.items():
                if not ids:
                    continue
                h, old, r = key
                # A request for g can take from h, sending a new request to h.
                for g in range(max(rank) + 1):
                    if h != g and can(r, g):
                        fee = lost(old, g) - lost(old, h)
                        if (g, h) not in edges or (fee, key) < edges[g, h]:
                            edges[g, h] = (fee, key)
            dist = {root: (0, ())}
            for _ in range(max(rank) + 1):
                prev = dist.copy()
                for (g, h), (fee, key) in edges.items():
                    if g in prev:
                        p, path = prev[g]
                        row = (p + fee, path + ((g, key),))
                        if h not in dist or (row[0], len(row[1]), row[1]) < (
                            dist[h][0],
                            len(dist[h][1]),
                            dist[h][1],
                        ):
                            dist[h] = row
            fee, path = dist[FREE]
            assert len({g for g, _ in path}) == len(path)
            use = min(left, min(len(piles[key]) for _, key in path))
            history[len(path), fee] += use
            left -= use
            total += use * fee
            for g, key in path:
                _, old, r = key
                q = piles[key]
                piles[g, old, r].extend(q[-use:])
                del q[-use:]
    out = {}
    dual = [0] * 9
    arcs = []
    for (g, h, r), ids in piles.items():
        if ids:
            for j in range(9):
                if can(r, j):
                    arcs.append((g, j, lost(h, j) - lost(h, g)))
            for x in ids:
                assert owners[x] == h and x not in out
                out[x] = g
    for _ in range(8):
        for g, j, c in arcs:
            dual[j] = min(dual[j], dual[g] + c)
    assert all(dual[j] <= dual[g] + c for g, j, c in arcs)
    assert total == sum(lost(owners[x], g) for x, g in out.items())
    return out, history, dual


def allocate(cell, clock, types, need, priority, reverse):
    orders = [
        sorted(cell, key=lambda x, k=k: (clock[x][k], x), reverse=reverse)
        for k in range(2)
    ]
    owners = dict.fromkeys(cell, FREE)
    result = []
    saved = [{} for _ in range(8)]
    for date in range(4):
        rank = [2 * date + priority, 2 * date + 1 - priority]
        proposals = owners.copy()
        shortages = []
        for j in rank:
            m = need[j]
            for x in orders[j % 2]:
                if not m:
                    break
                if proposals[x] == FREE and can(types[x], j):
                    proposals[x] = j
                    m -= 1
            shortages.append(m)
        hist = Counter()
        dual = []
        free = [
            sum(g == FREE and can(types[x], j) for x, g in owners.items()) for j in rank
        ]
        lower = sum(max(0, need[j] - f) for j, f in zip(rank, free, strict=True))
        if any(shortages):
            proposals, hist, dual = improve(owners, types, need, rank)
        moves = sum(lost(g, proposals[x]) for x, g in owners.items())
        assert moves >= lower and proposals.keys() == owners.keys()
        seen = Counter(proposals.values())
        assert all(seen[j] == need[j] for j in range(2 * date + 2))
        assert all(can(types[x], g) for x, g in proposals.items())
        # Keep each surviving earlier endpoint in the identical named slot.
        for j in range(2 * date + 2):
            new = [x for x in orders[j % 2] if proposals[x] == j]
            slots = saved[j]
            incoming = iter(x for x in new if x not in slots)
            kept = {x: i for x, i in slots.items() if proposals[x] == j}
            have = set(kept.values())
            for i in range(need[j]):
                if i not in have:
                    kept[next(incoming)] = i
            assert len(kept) == need[j]
            saved[j] = kept
        result.append((sum(shortages), lower, moves, sorted(hist.items()), dual))
        owners = proposals
    assert sum(map(len, saved)) == sum(need)
    return result, saved


def work(record):
    dates = record["dates"]
    times = list(events(record))
    types = [tuple(bisect_left(dates, h) for h in row) for row in times]
    for j in range(4):
        assert Counter(int(l <= j) + 2 * int(r <= j) for l, r in types) == dict(
            record["populations"][j]
        )
    need = [[0] * 8 for _ in range(81)]
    links = []
    for a, b, r, d, n in record["plan"]:
        assert (a - b) % 3**r == 0 and (a - b) % 3 ** (r + 1)
        g = 2 * (d - 1)
        links.append((a, b, g, n, need[a][g], need[b][g + 1]))
        need[a][g] += n
        need[b][g + 1] += n
    for i, y in enumerate(record["goals"]):
        assert all(
            sum(sum(z[role : 2 * i + 2 : 2]) for z in need) == 4 * y for role in (0, 1)
        )
    out = []
    for first in (0, 1):
        for reverse in (False, True):
            rows = [[] for _ in range(4)]
            assignments = []
            for i in range(81):
                data, saved = allocate(
                    [x for x in range(i, len(times), 81) if types[x] != (4, 4)],
                    times,
                    types,
                    need[i],
                    first,
                    reverse,
                )
                for k, r in enumerate(data):
                    if r[0]:
                        rows[k].append([i, *r])
                assignments.append([{i: x for x, i in z.items()} for z in saved])
            used = bytearray(len(types))
            for a, b, g, n, l, r in links:
                for j in range(n):
                    x = assignments[a][g][l + j]
                    y = assignments[b][g + 1][r + j]
                    assert (
                        x % 81 == a
                        and y % 81 == b
                        and not used[x]
                        and not used[y]
                        and x != y
                    )
                    used[x] = used[y] = 1
            assert sum(used) == 8 * record["goals"][-1]
            out.append(
                {
                    "first": first,
                    "latest": reverse,
                    "blocked": rows,
                    "costs": [
                        [sum(z[j] for z in row) for j in (1, 2, 3)] for row in rows
                    ],
                }
            )
    return {
        "t": record["t"],
        "sign": record["sign"],
        "dates": dates,
        "role_order": sorted(
            Counter(
                (int(a < b) - int(b < a)) for a, b in times if max(a, b) <= dates[-1]
            ).items()
        ),
        "results": out,
    }


def run(times, inputs):
    result = []
    for record in old("releases"):
        stamp = perf_counter()
        result.append(work(record))
        times[str((record["t"], record["sign"]))] = perf_counter() - stamp
    return result
