"""Capped partial reads and a held sign decision relative to one marked bit."""

from collections import Counter, defaultdict

from ..fortyfive.learning import packing
from .common import past


def admit(train, test, play, cap, tick):
    # A row may spend at most tick on ranking and partial reads before falling back.
    held = [z for z in test if z[0] >= 1000]
    bill = direct = reads = skips = cuts = 0
    for k, i, g, _, _, _, terminal, _ in held:
        price = tick * (1 + terminal)
        direct += price
        setup = len(g) * (len(g) - 1).bit_length()
        if setup >= tick or not cap:
            skips += 1
            bill += price
            continue
        row = setup
        for t in sorted(g, key=lambda x: (x[0].bit_count(), x[1].bit_length())):
            available = tick - row
            reads += min(t[3], available)
            if t[3] > available:
                cuts += 1
                row = tick
                break
            row += t[3]
            if t[2] is not None:
                price = min(price, tick * t[2])
                break
        bill += price + row
    assert bill <= direct + tick * len(held)
    return [tick, len(held), direct, bill, play(held, cap)[0], reads, skips, cuts]


def angles():
    data = []
    for tag, rows in past(40, "angles"):
        by = defaultdict(int)
        for (pos, i, L, R, p, q, u, v, x, y, a, b), n in rows:
            by[pos, i, tuple(L), tuple(R), p, q] += (a - b) * n
        for (pos, i, left, r, p, q), s in by.items():
            t = left[-1]
            marker = t & -t
            cross = int(bool(p & marker)) - int(bool(q & marker))
            sector = (cross > 0) - (cross < 0)
            key = tuple(tuple((v & t).bit_count() for v in g[1:3]) for g in (left, r))
            data.append([pos, key, sector, (s > 0) - (s < 0)])
    out = []
    for root in sorted({t[0] for t in data}):
        for price in (1, 2):
            rows = [r for r in data if r[0] == root]

            def score(extra, *, price=price, root=root, rows=rows):
                hist = defaultdict(Counter)
                for pos, k, t, y in data:
                    if pos != root:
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
                        loss(hist[k, z]) for z in (-1, 0, 1)
                    )
                    if extra and savings > hist[k, None].total():
                        reads += 1
                        b = action(hist[k, t])
                        changes += int(a != b)
                    bill += price if b is None else 2 * (b != y)
                return [bill + reads, reads, changes]

            out.append([root, price, len(rows), score(False), score(True)])
    return out


def run(times, inputs):
    return {"packing": packing(admit, 700), "angles": angles()}
