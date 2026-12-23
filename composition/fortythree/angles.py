"""Price selective additional clade observations on held position families."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from ..fortyone.common import get


def run(times, inputs):
    summaries = []
    for tag, rows in get("angles"):

        def pattern(g, t, p, q, k):
            vals = [(x & t).bit_count() for x in g[:3]]
            if k >= 1:
                vals.extend((x & t).bit_count() for x in [p, q, p ^ q])
            if k >= 2:
                vals.extend((x & y).bit_count() for x in g[:2] for y in [p, q, p ^ q])
            return tuple(vals)

        by = defaultdict(Counter)
        for (pos, i, L, R, p, q, u, v, x, y, a, b), n in rows:
            by[pos, i, p, q, tuple(L), tuple(R)][a, b] += n
        rate = defaultdict(set)
        obs = []
        for (pos, i, p, q, L, R), hist in by.items():
            assert L[-1] == R[-1]
            score = sum((a - b) * n for (a, b), n in hist.items())
            total = hist.total()
            rate[pos, i, p, q].add(F(score, total))
            obs.append([pos, i, L, R, p, q, score, total])
        for root in sorted({x for x, y, *_ in obs}):
            tests = []
            for held in sorted({(x, y if x != root else -1) for x, y, *_ in obs}):
                training = defaultdict(Counter)
                extra = defaultdict(Counter)
                fresh = []
                for pos, i, L, R, p, q, s, w in obs:
                    t = L[-1]
                    # Drop the first exclusive clade from the key and add
                    # its intersections back only on impure training cells.
                    base = tuple(
                        tuple((x & t).bit_count() for x in g[1:3]) for g in [L, R]
                    )
                    augmented = base, tuple(pattern(g, t, p, q, 2) for g in [L, R])
                    y = (s > 0) - (s < 0)
                    if (
                        (pos, i) == held
                        and held[0] != root
                        or held[0] == root
                        and pos == root
                    ):
                        fresh.append([base, augmented, y, abs(s)])
                    elif pos != root:
                        training[base][y] += 1
                        extra[augmented][y] += 1
                rows = []
                for extend in (0, 1, 2):
                    for price in (0, 1, 2):
                        answered = errors = loss = reads = 0
                        for h, k, y, w in fresh:
                            q = training[h]
                            if extend == 2 and len(q) > 1:
                                # Training errors avoided, including a one-unit read.
                                cells = [
                                    t
                                    for (base, aug), t in extra.items()
                                    if base == h and t
                                ]

                                def risk(r):
                                    return min(
                                        price * r.total(),
                                        2 * (r.total() - max(r.values())),
                                    )

                                buy = sum(risk(r) for r in cells) + q.total() < risk(q)
                            else:
                                buy = bool(extend)
                            if buy and len(q) > 1:
                                reads += 1
                                q = extra[k]
                            if not q:
                                continue
                            n, v = min((-n, v) for v, n in q.items())
                            if q.total() + n > price * q.total() / 2:
                                continue
                            answered += 1
                            errors += y != v
                            loss += w * (y != v)
                        rows.append(
                            [
                                extend,
                                price,
                                answered,
                                errors,
                                reads,
                                reads + 2 * errors + price * (len(fresh) - answered),
                                loss,
                            ]
                        )
                tests.append([held, len(fresh), rows])
            summaries.append([tag, root, tests])
    results = []
    for tag, pos, tests in summaries:
        for price in (1, 2):

            def loss(held):
                group = [(n, t) for h, n, t in tests if (h[0] == pos) == held]
                return [sum(n * price for n, t in group)] + [
                    sum(t[3 * k + price][5] for n, t in group) for k in range(3)
                ]

            train = loss(False)
            choice = train.index(min(train))
            results.append([tag, pos, price, train, choice, loss(True)])

    return results
