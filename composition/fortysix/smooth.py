"""Earliest irrecoverable prefix. A frozen refusal with restart on dead ends."""

from functools import cache

from .common import get
from .compiler import c, graph, plan, route


def run(times, inputs):
    z = get("third")
    out = []
    for j in (19, 7, 231, 443):
        prog = plan(z["cases"][j][1:])
        G = graph(prog)
        full, L, E, V = G
        exact = V(full)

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
                        if block:
                            work += 1
                            if i == block:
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
                if block:
                    block = None
                m = y
            if not m:
                c.replay(prog, prefix)
            return [prefix, work, bill if not m else None, first]

        a = walk(None)
        if j == 19:
            assert a[3] and not a[3][0]
            block = a[3][1]
        b = walk(block)
        out.append([j, exact, a, b, sum(len(E(m)) for m in states(full, E)), route(G)])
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
