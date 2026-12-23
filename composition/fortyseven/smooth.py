"""Earliest irrecoverable prefix. A frozen refusal with restart on dead ends."""

from functools import cache

from ..fortysix.common import get
from ..fortysix.compiler import c, graph, plan, route


def run(times, inputs):
    z = get("third")
    out = []
    for j in (19, 7, 231, 443):
        prog = plan(z["cases"][j][1:])
        G = graph(prog)
        full, L, E, V = G
        exact = V(full)

        def key(y):
            z = L(y)
            return [sum(t for t, n in z.items() if n == 1) % 4, len(E(y)), len(z)]

        sample = [[i, key(y), V(y)[0] == 999] for i, y in E(full)]
        if j == 19:
            # Refuse a signature only when every observed suffix is dead.
            refuse = [
                k for i, k, t in sample if t and all(v for a, b, v in sample if k == b)
            ]

        def walk(block):
            work = 0

            @cache
            def viable(m, d):
                nonlocal work
                if not m or not d:
                    return True
                for _, y in E(m):
                    work += 1
                    if viable(y, d - 1):
                        return True
                return False

            m = full
            prefix = []
            first = None
            bill = 0
            while m:
                opts = []
                bill += max(0, len(L(m)) - 14)
                for i, y in E(m):
                    work += 1
                    if viable(y, 6):
                        if block and not prefix:
                            work += 1
                            if key(y) in refuse:
                                continue
                        opts.append(
                            (len(L(y)), -sum(t == 1 for t in L(y).values()), i, y)
                        )
                if not opts:
                    break
                _, _, i, y = min(opts)
                if V(y)[0] == 999 and not first:
                    first = [prefix[:], i, V(m), len(E(m))]
                prefix.append(i)
                if block and not prefix:
                    block = None
                m = y
            if not m:
                c.replay(prog, prefix)
            return [prefix, work, bill if not m else None, first]

        a = walk(None)
        if j == 19:
            assert a[3] and not a[3][0]
        b = walk(True)
        out.append(
            [
                j,
                exact,
                a,
                b,
                sum(len(E(m)) for m in states(full, E)),
                route(G),
                sample,
                refuse,
            ]
        )
    return out


def states(start, edges):
    seen = {start}
    queue = [start]
    for m in queue:
        for i, y in edges(m):
            if y not in seen:
                seen.add(y)
                queue.append(y)
    return seen
