from ..thirtythree.delay import cohorts, scan, held
from .common import get


def run(times, inputs):
    panel = cohorts(11, 17, budget=6)
    for d, length, n, h, _ in get("cohorts")["cuts"]:
        roots = [i for i, (_, e) in panel[d, length].items() if len(e) <= 5]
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
    return report
