"""Evaluate the frozen angle rule against two support baselines on new dots."""

from collections import defaultdict
from fractions import Fraction
from time import perf_counter

from ..twentytwo.steering import alignment, library, live, menus, output, p, summary


def run(times, inputs):
    t = perf_counter()
    hosts, _ = library()
    lib, options = menus()
    cut = len(hosts) * 2 // 3
    times["menu"] = perf_counter() - t
    times["scores"] = times["replay"] = 0
    out = []
    for src, dst in [(0, 3), (1, 2)]:
        tags = defaultdict(list)
        for j, keys, need in options[dst]:
            tag = tuple(sum(sum(map(abs, k[i])) for k in keys) for i in [0, 1])
            tags[tag].append((j, keys, need))
        menu = [(tag, *a) for tag, b in tags.items() if len(b) >= 3 for a in b[:3]]
        if len(menu) > 30:
            menu = menu[:30]
        observed = defaultdict(list)
        for h, host in enumerate(hosts):
            slots, _ = p.targets(host, 1 << src, [], [])
            t = perf_counter()
            rows = []
            for tag, j, keys, need in menu:
                hit = len(keys & slots.keys())
                angle = sum(
                    (max(alignment(v, k[i]) for k in slots) for i, v in sorted(need)),
                    Fraction(0),
                )
                rows.append([tag, j, hit, str(angle)])
            times["scores"] += perf_counter() - t
            t = perf_counter()
            for row in rows:
                tag, j, hit, _ = row
                r = p.program(
                    host, (1 << src) | (1 << dst), 1 << src, [(dst, j)], lib, output
                )
                assert r["products"] == len(slots) + 4 - hit
                cost = r["adds"] + r["products"]
                row.extend([cost, live(r)])
                if h < cut:
                    observed[tag].append(cost)
            times["replay"] += perf_counter() - t
            if h < cut:
                continue

            def score(k):
                def metric(tag, hit, angle):
                    if k == 0:
                        return hit * 10 + Fraction(angle)
                    if k == 1:
                        return -sum(tag)
                    if k == 2:
                        return -Fraction(sum(observed[tag]), len(observed[tag]))
                    return 0

                return summary(
                    [
                        (tag, metric(tag, hit, angle), c)
                        for tag, j, hit, angle, c, peak in rows
                    ]
                )

            out.append(
                dict(
                    h=h,
                    src=src,
                    dst=dst,
                    rows=rows,
                    angle=score(0),
                    support=score(1),
                    trained=score(2),
                    first=score(3),
                )
            )
    return dict(train=cut, hosts=len(hosts), holdout=out)
