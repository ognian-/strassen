"""Capped partial reads and a held sign decision relative to one marked bit."""

from collections import Counter, defaultdict

from ..fortyfive.learning import packing
from .common import past


def fourth(pos):
    from ..thirtytwo.angles import reroot

    for i, p, q, L, R in reroot(0):
        # ((v,w),(x,y)) becomes ((v,(w,x)),y) on both sides.
        def clade(*bits):
            swap = {0: 14, 14: 0, 3: 10, 10: 3}
            return sum(1 << swap.get(j, j) for j in bits)

        for G in (L, R):
            G.remove(clade(0, 10, 1, 6, 7, 8, 9))
            G.remove(clade(2, 3, 4, 5, 11, 12, 13, 14, 15))
            G.add(clade(2, 3, 4, 5, 6, 7, 8, 9))
            G.add(clade(*range(11)))
        assert len(L ^ R) == 4
        yield i, p, q, L, R


def angles():
    data = []
    from ..forty.angles import measure

    for tag, rows in past(40, "angles") + [[3, measure(True, 0, 0, generator=fourth)]]:
        by = defaultdict(int)
        for (pos, i, L, R, p, q, u, v, x, y, a, b), n in rows:
            by[pos, i, tuple(L), tuple(R), p, q] += (a - b) * n
        for (pos, i, left, r, p, q), s in by.items():
            t = left[-1]
            cross = (p ^ q).bit_count() + t.bit_count() - ((p ^ q) ^ t).bit_count()
            sector = cross // 2
            key = tuple(tuple((v & t).bit_count() for v in g[1:3]) for g in (left, r))
            data.append([pos, key, sector, (s > 0) - (s < 0)])
    out = []
    for root in sorted({t[0] for t in data}):
        for price in (1, 2):
            rows = [r for r in data if r[0] == root]

            def score(extra, *, price=price, root=root, rows=rows):
                hist = defaultdict(Counter)
                for pos, k, t, y in data:
                    if pos != root and pos < 3:
                        hist[k, None][y] += 1
                        hist[k, t][y] += 1

                def action(g):
                    if not g or 2 * (g.total() - max(g.values())) >= price * g.total():
                        return None
                    return min(g, key=lambda x: (-g[x], x))

                reads = changes = bill = 0
                for _, k, t, y in rows:
                    a = action(hist[k, None])
                    b = a

                    def loss(g):
                        decision = action(g)
                        return (
                            price * g.total()
                            if decision is None
                            else 2 * (g.total() - g[decision])
                        )

                    savings = loss(hist[k, None]) - sum(
                        loss(hist[k, z]) for z in {r[2] for r in data if r[0] < 3}
                    )
                    if extra and savings > hist[k, None].total():
                        reads += 1
                        b = action(hist[k, t])
                        changes += int(a != b)
                    bill += price if b is None else 2 * (b != y)
                return [bill, reads, changes]

            out.append([root, price, len(rows), score(False), score(True)])
    return out


def run(times, inputs):
    from ..fortyfive.quotes import run as source

    groups = [row for row in past(35, "quotes") if row[0] == 9]
    log = []
    for i, A, B, r, *_ in groups[:6]:
        for offset in range(3):
            # One cost cell changes while all other incidences stay fixed.
            Z = A[:]
            Z[offset % len(Z)] += 1
            cases = source(times, inputs, True, False, examples=[[i, Z, B, r]])
            for side, (a, b) in enumerate([(Z, B), (B, Z)]):
                base = min(max(x + y for x, y in zip(a, b)), max(a) + r)
                forced = max(min(x + y, x + r) for x, y in zip(a, b))
                optimum = min(z[5 + side][0][0] for z in cases)
                assert forced <= optimum <= base
                log.append([offset, side, forced, base, optimum])

    def order(train, test, play, cap, tick):
        if tick not in (2, 3, 4, 5):
            return
        held = [t for t in test if t[0] >= 1000]
        results = []
        for n in (2, 3, 5, 7, 9):

            def cost(G):
                budget = tick * len(G)
                rem = budget
                bill = 0
                for k, i, g, _, _, _, terminal, _ in G:
                    q = tick * (1 + terminal)
                    setup = len(g) * (len(g) - 1).bit_length()
                    if setup < rem:
                        rem -= setup
                        for z in sorted(
                            g, key=lambda x: (x[0].bit_count(), x[1].bit_length())
                        ):
                            if rem < z[3]:
                                rem = 0
                                break
                            rem -= z[3]
                            if z[2] is not None:
                                q = min(q, tick * z[2])
                                break
                    bill += q
                return bill + budget - rem

            A = B = C = 0
            first = None
            for j in range(0, len(held), n):
                G = held[j : j + n]
                a = cost(G)
                b = cost(G[::-1])
                c = cost(sorted(G, key=lambda z: len(z[2])))
                A += a
                B += b
                C += c
                if len({a, b, c}) > 1 and not first:
                    first = [j, a, b, c]
            results.append([n, A, B, C, first])
        return [tick, results]

    return {
        "angles": angles(),
        "incidence": log,
        "orders": [r for r in packing(order, 700) if r],
    }
