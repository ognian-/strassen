from ..thirtythree.delay import cohorts, scan, held
from .common import get


def run(times, inputs):
    panel = cohorts(11, 17, budget=7)
    for d, length, n, h, _ in get("cohorts")["cuts"]:
        roots = [i for i, (_, e) in panel[d, length].items() if len(e) <= 6]
        assert len(roots) == n and len(set(held(roots, length // 2)[-1])) == h
    report = scan(panel, 11, 17)
    fees = []
    for d, L, n, h, _ in report["front"]:
        frames = held(list(panel[d, L]), L)
        rows = []
        for e, V in enumerate(frames):
            states = len(set(V))
            from collections import Counter

            largest = max(Counter(V).values())
            rows.append(
                [
                    e,
                    states,
                    largest,
                    (states - 1).bit_length(),
                    (largest - 1).bit_length(),
                ]
            )
        assert rows[L // 2][1] == h
        fees.append([d, L, n, L.bit_length(), rows])
    report["fees"] = fees
    from collections import Counter

    intervals = []
    for d, L, n, h, _ in report["front"]:
        V = held(list(panel[d, L]), L)
        for width in [1, 2, 4, 8, 16, L + 1]:
            for a in range(0, L + 1, width):
                G = V[a : a + width]
                # Public interval, hidden exact time. One observed value
                # may represent several possible named roots.
                pool = {}
                for row in G:
                    for i, x in enumerate(row):
                        pool.setdefault(x, set()).add(i)
                sizes = Counter(map(len, pool.values()))
                intervals.append(
                    [
                        d,
                        L,
                        width,
                        a,
                        len(pool),
                        max(sizes),
                        (len(pool) - 1).bit_length(),
                        (max(sizes) - 1).bit_length(),
                        (len(G) - 1).bit_length(),
                    ]
                )
    report["intervals"] = intervals
    return report
