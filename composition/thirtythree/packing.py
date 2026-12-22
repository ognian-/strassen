"""One reliable paid announcement after the first private tree."""

from functools import cache
from itertools import combinations
from ..thirty.packing import p
from .common import get


def assess(probes, a, b, cap=3000):
    @cache
    def goal(i, g):
        return p.meet(g, (a, b)[i]) if g else 1

    def answer(c, s, y):
        return c & y, (s & y) | (c & ~y)

    @cache
    def best(i, c, s):
        g = c | s
        if goal(i, g):
            return (0, 0)
        return min(
            (1 + max(best(i, *answer(c, s, q))[0] for q in (v, ~v)), j)
            for j, v in enumerate(probes[6:], 1)
            if g & v and g & ~v
        )

    audited = 0

    def branch(c, s):
        nonlocal audited

        def walk(c, s, d):
            cost, j = best(0, c, s)
            if not j:
                yield c, s, d
                return
            v = probes[5 + j]
            for q in (v, ~v):
                yield from walk(*answer(c, s, q), d + 1)

        leaves = sorted(set(walk(c, s, 0)), key=lambda t: -t[2])

        # Each transcript keeps its own address, fault status and elapsed bill.
        # Evaluate the second tree against every still possible first transcript.
        @cache
        def second(rows):
            c = s = 0
            for u, v, d in rows:
                c |= u
                s |= v
            if goal(1, c | s):
                return max((d for _, _, d in rows), default=0)
            x = probes[5 + best(1, c, s & ~c)[1]]

            def move(y):
                return tuple(
                    sorted(
                        set((*answer(u, v, y), d + 1) for u, v, d in rows if u or v & y)
                    )
                )

            return max(second(move(x)), second(move(~x)))

        def value(g):
            return 1 + max(
                second(tuple(z for j, z in enumerate(leaves) if (g >> j & 1) == v))
                for v in (0, 1)
            )

        fault = sum((not c) << j for j, (c, s, d) in enumerate(leaves))
        goals = [
            sum(
                bool((goal(0, c | s) & -goal(0, c | s)) >> i & 1) << j
                for j, (c, s, d) in enumerate(leaves)
            )
            for i in range(3)
        ]

        # Second check on explicit (physical row, errors remaining, elapsed)
        # triples. A row is never replaced by another row mid-transcript.
        def explicit(paths):
            if not paths:
                return 0
            c = sum({x for x, t, d in paths if t})
            s = sum({x for x, t, d in paths if not t})
            if goal(1, c | s):
                return max(d for x, t, d in paths)
            j = best(1, c, s & ~c)[1]
            assert j > 0
            test = probes[5 + j]

            def reply(flag):
                nxt = set()
                for x, t, d in paths:
                    wrong = bool(x & test) != flag
                    if t >= wrong:
                        nxt.add((x, t - wrong, d + 1))
                return explicit(nxt)

            return max(reply(True), reply(False))

        paths = [set(), set()]
        chosen = min(goals, key=value)
        for j, (u, v, d) in enumerate(leaves):
            assert not u & v and goal(0, u | v)
            for x in range((u | v).bit_length()):
                if (u | v) >> x & 1:
                    paths[(chosen >> j) & 1].add((1 << x, int(bool(u >> x & 1)), d))
        assert 1 + max(map(explicit, paths)) == value(chosen)
        audited += 1
        n = 1 << (len(leaves) - 1)
        choices = {fault, *goals, *range(min(n, cap))}
        v, g = min((value(g), g) for g in choices)
        return [
            second(tuple(leaves)),
            value(fault),
            min(map(value, goals)),
            v,
            len(leaves),
            n <= cap,
            g,
        ]

    rows = []
    for t in probes[:6]:
        offers = []
        for k in range(3):
            for bank in combinations(range(5), k):
                states = [(t, 0)]
                for j in bank:
                    x = probes[j + 6]
                    states = [
                        answer(u, v, y)
                        for u, v in states
                        for y in (x, ~x)
                        if u or v & y
                    ]
                results = [branch(*state) for state in states]
                offers.append(
                    [[k + max(z[i] for z in results) for i in range(4)], bank, results]
                )
        rows.append(offers)
    return dict(
        front=[
            [
                max(min(v[i] for v, h, _ in offers if len(h) <= k) for offers in rows)
                for k in range(3)
            ]
            for i in range(4)
        ],
        rows=rows,
        audited=audited,
    )


def run(times, inputs):
    work, _, extra, _ = p.old.prepare()
    out = []
    for row, *_, free in get("packing")["rows"]:
        if free[0] != 17:
            continue
        probes, v = work[extra[row][1]]
        a = tuple(p.old.old.first(v))
        b = tuple(sum(1 << z for z in range(3) if x & (73 << z)) for x in v)
        out.append([row, assess(probes, a, b, 64)])
        if len(out) == 4:
            break
    return out
