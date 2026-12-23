"""Pack disjoint renewal events over a single path."""

from itertools import combinations

from ..fortyeight.marks import run as source


def run(times, inputs):
    def examine(events, audit):
        rows = []
        for n in range(4):
            for path in combinations(events, n):
                if not all(b[: len(a)] == a for a, b in zip(path, path[1:])):
                    continue
                h, log, _ = audit(exchange=path)
                paid = {(tuple(p), i) for p, x in log for i in range(2) if x >> i & 1}
                rows.append([path, h, paid])
        U = sorted(set.union(*(q for p, h, q in rows)))
        sets = [
            sum(1 << j for j, (_, h, S) in enumerate(rows) if q in S and h <= 18)
            for q in U
        ]
        # Disjoint groups of resources, each compulsory on all eligible schedules.
        total = sum(1 << j for j, (_, h, S) in enumerate(rows) if h <= 18)
        covers = []
        for k in range(1, 4):
            for C in combinations(range(len(U)), k):
                v = 0
                for i in C:
                    v |= sets[i]
                S = sum(1 << i for i in C)
                if v == total and not any(x & S == x for x in covers):
                    covers.append(S)
        from functools import cache

        @cache
        def pack(i, used):
            if i >= len(covers):
                return []
            a = pack(i + 1, used)
            if covers[i] & used:
                return a
            b = [covers[i]] + pack(i + 1, used | covers[i])
            return max(a, b, key=len)

        return dict(
            events=U, packing=pack(0, 0), trials=[[p, h, len(v)] for p, h, v in rows]
        )

    return source(times, inputs, examine)
