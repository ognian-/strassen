from ..thirtythree import eml
from itertools import combinations


def fixed(g, data):
    epochs = []
    for (_, start, _, old), (_, end, _, new) in zip(g.events, g.events[1:]):
        if sum(x != y for x, y in zip(old, new)) != 15:
            continue
        last = {x: start for x in old if x is not None}
        assert len(last) == len(set(old) - {None})
        for i, (x, y) in enumerate(g.code[start:end], start + 1):
            if x >= 0:
                for q in (x, y):
                    if q in last:
                        last[q] = i
        demands = {}
        for i in range(start + 1, end + 1):
            mask = sum(1 << j for j, x in enumerate(old) if x in last and last[x] < i)
            demands[mask] = max(demands.get(mask, 0), data["trace"][i])
        epochs.append((old, demands, last, start, end))
    dp = {(0, 0): (0, 0, 0, 0, 0, [])}
    for index, (old, D, last, start, end) in enumerate(epochs):
        nxt = {}
        for t in combinations([j for j, x in enumerate(old) if x is not None], 15):
            h = sum(1 << j for j in t)
            peak = max(data["peak"], max(v + (h & m).bit_count() for m, v in D.items()))
            for (prev, paid), (
                writes,
                changes,
                installs,
                burst,
                height,
                path,
            ) in dp.items():
                changed = [
                    j
                    for j in t
                    if not prev >> j & 1 or old[j] != epochs[index - 1][0][j]
                ]
                options = []
                if prev and paid < 2:
                    past, _, expiry, a, b = epochs[index - 1]
                    for j in changed:
                        ready = 1 + old[j] - g.initial
                        for k, x in enumerate(past):
                            if k == j or not prev >> k & 1 or x not in expiry:
                                continue
                            if a < ready < expiry[x] and old[k] != x:
                                options.append([j, ready, expiry[x], x, old[j], k])
                # At each of two neighbouring cuts install a single
                # bridge. Hold displaced x through its last read.
                menu = {0: None} if paid != 1 else {}
                for edge in options:
                    j, r, s, x, y, k = edge
                    peak1 = max(data["trace"][r : s + 1]) + 1
                    menu.setdefault(peak1, edge)
                for extra, edge in menu.items():
                    count = paid + int(edge is not None)
                    key = h, count
                    if edge and paid:
                        assert path[-1][2][2] < edge[1]
                    v = (
                        writes + len(changed) + bool(edge),
                        changes + int(bool(prev) and h != prev),
                        installs + (h & ~prev).bit_count() + bool(edge),
                        max(burst, len(changed) - bool(edge) if prev else 0),
                        max(peak, height, extra),
                        path + [[h, changed, edge or []]],
                    )
                    if key not in nxt or v < nxt[key]:
                        nxt[key] = v
        dp = nxt
    plans = [
        min((v for (k, a), v in dp.items() if a == flag), default=None)
        for flag in (0, 2)
    ]
    reads = []
    for _, _, edge in plans[1][-1]:
        if not edge:
            continue
        j, r, s, x, y, k = edge
        actual = [
            i
            for i in range(r + 1, s + 1)
            if g.code[i - 1][0] >= 0 and x in g.code[i - 1]
        ]
        assert actual and actual[-1] == s
        reads.append([r, actual])
    assert len(reads) == 2 and reads[0][1][-1] < reads[1][0]
    return [*plans, reads]


def run(times, inputs):
    return eml.run(times, inputs, fixed)
