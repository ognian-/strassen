"""Fixed direct strata with chronological, reversed and shuffled covariates."""

from ..thirtyone.attachments import held, step, contact
from ..thirtythree.contact import tree
from ..thirtytwo.larch import load, B
from collections import defaultdict, Counter
from random import Random


def conditional(groups):
    rows = []
    index = defaultdict(list)
    for i, (_, k, _, _) in enumerate(groups):
        index[tuple(k)].append(i)
    for g in index.values():
        Random(347).shuffle(g)
    probes = 0
    for i, (family, key, features, truth) in enumerate(groups):
        pool = [j for j in index[tuple(key)] if family != groups[j][0]]
        if not pool:
            continue
        row = [i, truth, len(pool)]
        probes += len(pool)
        for label in range(len(features)):

            def dist(j):
                return sum(
                    abs(a - b) for a, b in zip(features[label], groups[j][2][label])
                )

            fit = sorted(pool, key=dist)[:5]
            row.append([sum(groups[j][-1] for j in fit), len(fit)])
        rows.append(row)
    return dict(
        total=len(groups),
        matched=len(rows),
        comparisons=probes,
        errors=[
            sum(
                abs(y * n - s) * (60 // n)
                for _, y, k, *v in rows
                for s, n in [v[label]]
            )
            for label in range(len(groups[0][2]))
        ],
        examples=rows[:10],
    )


def run(times, inputs):
    # All roots exceed the previous maximum 3^11. Group by actual
    # suffix time, and share no root or time between training and test.
    by = defaultdict(list)
    for v in range(3**11 + 50002, 3**11 + 100002, 2):
        x = v
        t = 0
        while x != 1 and t < 150:
            x, a = step(x)
            t += a + 1
        if x == 1 and 34 < t <= 150:
            by[t].append(v)
    samples = []
    groups = []
    for t, values in sorted(by.items()):
        Random(t).shuffle(values)
        for k in range(0, len(values) - 15, 16):
            vals = values[k : k + 16]
            frames = held(vals, 34)
            d = tree(vals, 17)
            counts = Counter(a for i, row in enumerate(d) for a in row[:i] if a <= 17)
            seq = [counts[i] for i in range(1, 18)]
            edges = [len(contact(frames, i, i, 32)) for i in range(18)]
            key = [len(set(frames[j])) for j in [8, 17]]
            truth = len(set(frames[34]))
            order = [sum(edges[i : i + 6]) for i in [0, 6, 12]]
            order.extend(sum(seq[i : i + 6]) for i in [0, 6, 12])
            direct = [len(set(frames[j])) for j in [4, 12, 16]]

            def recency(v):
                return direct + [x * (1 + i % 3) for i, x in enumerate(v)]

            rev = order[:3][::-1] + order[3:][::-1]
            alt = list(range(3))
            Random(vals[0]).shuffle(alt)
            shuffled = [order[j + i] for j in (0, 3) for i in alt]
            groups.append(
                (
                    t,
                    key,
                    [
                        [],
                        direct,
                        recency(order),
                        recency(rev),
                        recency(shuffled),
                        direct + order[:3],
                    ],
                    truth,
                )
            )
            samples.append([t, vals, key, order, truth])
    load()
    import a15_temporal_actions as a

    data = a.dataset(B / "founder", "pair")
    from ..thirtythree.contact import metric, measure

    graphreads = 0
    founders = []
    for name, (family, radius, menu, labels, floor, probes) in data.items():
        cutoff = sorted({v["quote"] for v in menu.values()})[:3][-1]
        edges = {tuple(sorted(k)) for k, v in menu.items() if v["quote"] <= cutoff}
        dist = metric(24, edges)
        extra = {
            e: list(measure(24, edges, e, dist))
            for e in sorted({tuple(sorted(k)) for k in menu})
        }
        graphreads += 276 * (1 + len(extra))
        perm = list(menu)
        Random(name).shuffle(perm)
        for (u, v), q in zip(menu, perm):
            x = menu[u, v]["direct"][:2]
            before = menu.get((v, u))
            if before is None:
                continue
            y = before["direct"][:2]
            pair = extra[tuple(sorted([u, v]))]
            # Hold next physical action fixed in all enriched controls.
            alt = list(menu[q]["direct"][:2])
            founders.append(
                (
                    family,
                    (u, *x),
                    [[], [v], [v, *pair], [v, *y], [v, *alt], [v, *y, *pair]],
                    floor - labels[u, v],
                )
            )
    return dict(
        arithmetic=conditional(groups),
        sample=samples,
        founders=conditional(founders),
        starts=len(data),
        graph_distances=graphreads,
    )
