"""Earliest irrecoverable prefix. A frozen refusal with restart on dead ends."""

from functools import cache

from ..fortysix.common import get
from ..fortysix.compiler import c, graph, plan


def run(times, inputs):
    z = get("third")
    out = []
    for j in (19, 20, 33, 72, 131, 412, 511, 632, 723, 817, 972, 1113, 1281):
        prog = plan(z["cases"][j][1:])
        G = graph(prog)
        full, L, E, V = G
        exact = V(full)

        def key(y, *, E=E, L=L):
            z = L(y)
            return [sum(t for t, n in z.items() if n == 1) % 4, len(E(y)), len(z)]

        sample = [[i, key(y), V(y)[0] == 999] for i, y in E(full)]
        if j == 19:
            # Refuse a signature only when every observed suffix is dead.
            refuse = [
                k for i, k, t in sample if t and all(v for a, b, v in sample if k == b)
            ]

        def walk(block, *, E=E, L=L, V=V, full=full, j=j, prog=prog, refuse=refuse):
            from random import Random

            rng = Random(48000 + j)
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
                        if block == 1 and not prefix:
                            work += 1
                            if key(y) in refuse:
                                continue
                        opts.append(
                            (len(L(y)), -sum(t == 1 for t in L(y).values()), i, y)
                        )
                if not opts:
                    break
                light = min(a[0] for a in opts)
                if (block == 2 or (block == 1 and not prefix)) and sum(
                    a[0] == light for a in opts
                ) > 1:

                    def squares(row):
                        nonlocal work
                        child = row[-1]
                        from collections import Counter

                        grand = Counter()
                        for _, v in E(child):
                            work += 1 + len(E(v))
                            grand.update(w for _, w in E(v))
                        return sum(n * (n - 1) // 2 for n in grand.values())

                    _, _, i, y = min(
                        (row for row in opts if row[0] == light),
                        key=lambda t: (-squares(t), t),
                    )
                elif block == 3:
                    _, _, i, y = rng.choice(opts)
                elif block == 4:
                    work += sum(len(E(t[-1])) for t in opts)
                    _, _, i, y = min(opts, key=lambda t: (-len(E(t[-1])), t))
                else:
                    _, _, i, y = min(opts)
                if V(y)[0] == 999 and not first:
                    first = [prefix[:], i, V(m), len(E(m))]
                prefix.append(i)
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
                walk(2),
                sample,
                refuse,
                walk(3),
                walk(4),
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
