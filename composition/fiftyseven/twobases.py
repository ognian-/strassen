"""Travel with free arrivals and two retained inverse tables."""

from collections import deque

from ..fortyseven.common import get
from . import ticket

REQUIRES = ("ticket",)


def travel(board, G, closed):
    # At a visited vertex admit every incoming letter. Free copies imply
    # the same projection lower bound for protected and ordinary service.
    incoming = [0] * len(G)
    for outgoing in G:
        for q, j in outgoing.values():
            if j >= 0:
                incoming[q] |= 1 << j
    goals = [s for s, _, k, _ in board["targets"] if k & 1]
    first = (0, incoming[0])
    queue = deque([(first, ())])
    seen = {first}
    while queue:
        (p, mask), w = queue.popleft()
        if (not closed or not p) and any(x & mask == x for x in goals):
            return [w, mask, len(seen)]
        for i, (q, _) in G[p].items():
            key = (q, mask | incoming[q])
            if key not in seen:
                seen.add(key)
                queue.append((key, w + (i,)))
    raise AssertionError


def advance(G, p, a, b):
    for i, (q, v) in G[p].items():
        bit = 1 << v if v >= 0 else 0
        yield i, (q, a | bit, b | a & bit)


def suffix(board, G, start):
    obligations = [(s, t) for s, t, k, _ in board["targets"] if k & 4]
    queue = deque([(start, ())])
    seen = {start}
    while queue:
        state, w = queue.popleft()
        _, a, b = state
        if any(s & a == s and t & b == t for s, t in obligations):
            return w
        for i, z in advance(G, *state):
            if z not in seen:
                seen.add(z)
                queue.append((z, w + (i,)))
    raise AssertionError


def compare(board, G, bases):
    # The first block collision was found in the initial nine-step probe.
    # Also hold fixed every type acquired and the number of types repeated.
    count = len(board["letters"])
    caps = [None, None]
    optimal = [tuple(z for z in bases if z & a == z)[:2] for a in range(1 << count)]
    hit = [False] * (4**count)
    for a in range(1 << count):
        b = a
        while True:
            hit[a + (b << count)] = ticket.generate(board["targets"], 2, a, b)
            if not b:
                break
            b = (b - 1) & a
    layer = {(0, 0, 0): ()}
    sizes = []
    for k in range(1, 13):
        nxt = {}
        for u, w in layer.items():
            for i, z in advance(G, *u):
                if z not in nxt:
                    nxt[z] = w + (i,)
        layer = nxt
        tested = [0, 0]
        for j in (0, 1):
            if caps[j]:
                continue
            groups = {}
            for state, w in layer.items():
                p, a, b = state
                if len(optimal[a]) < 2:
                    continue
                x, y = optimal[a]
                key = (p, x, y, b & (x | y))
                if j:
                    key += a, b.bit_count()
                success = hit[a + (b << count)]
                if key in groups:
                    tested[j] += 1
                    prev, ok = groups[key]
                    if ok != success and caps[j] is None:
                        paths = []
                        for u in (prev, state):
                            v = layer[u]
                            more = suffix(board, G, u)
                            assert ticket.replay(G, v, 0)[:3] == u
                            paths.append([v, *u, more])
                        caps[j] = [k, key, paths]
                        break
                else:
                    groups[key] = (state, success)
        sizes.append([k, len(layer), tested])
        if all(caps):
            break
    return {"first": caps, "states": sizes}


def solve(board):
    m, r = board["m"], board["cap"]
    G = ticket.graph(m, r)[4]
    bases = [z for _, z in sorted((f, s) for s, f in board["inverse"])]
    report = {"travel": [], "restricted": [], "collisions": []}
    for closed in (False, True):
        low = travel(board, G, closed)
        t = board["modes"][int(closed)]
        assert len(low[0]) <= t["initial"][0]
        report["travel"].append(low)
        entries = []
        allowed = 0
        for a in bases[:2]:
            allowed |= a
            fees = []
            for j in (1, 2):
                fee, idx = min(
                    (t["strategies"][i][0], i)
                    for i, (s, _, k, _) in enumerate(board["targets"])
                    if s & allowed == s and k >> j & 1
                )
                assert fee >= t["initial"][j]
                fees.append([fee, idx])
            entries.append([allowed, fees])
        report["restricted"].append(entries)
        if not closed and t["collision"]:
            p, _, a, b, *words = t["collision"]
            for w, c in zip(words, (a, b), strict=True):
                z = ticket.replay(G, w, 0)[:3]
                u = suffix(board, G, z)
                assert p == z[0] and len(u) == c
                report["collisions"].append([w, z, u])
    if len(bases) > 1:
        report.update(compare(board, G, bases))
    return report


def run(times, inputs):
    return [solve(board) for board in get("ticket", inputs)["boards"]]
