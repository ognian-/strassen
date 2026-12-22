"""Public clock labels for contiguous buckets of held trajectories."""

from ..thirtythree.delay import cohorts, held


def bits(n):
    return (n - 1).bit_length()


def run(times, inputs):
    panel = cohorts(11, 17, budget=7)
    frames = held(list(panel[38, 82]), 82)
    n = len(frames)
    table = {}
    for i in range(n):
        bank = {}
        largest = 0
        for j in range(i, n):
            for r, x in enumerate(frames[j]):
                s = bank.get(x, 0) | (1 << r)
                bank[x] = s
                largest = max(largest, s.bit_count())
            table[i, j + 1] = [len(bank), largest]
    costs = []
    for offset in range(2):
        paths = {0: (0, [])}
        rows = []
        for k in range(1, n + 1):
            paths = {
                j: min(
                    (
                        max(val, sum(map(bits, table[i, j])) + offset * bits(j - i)),
                        p + [j],
                    )
                    for i, (val, p) in paths.items()
                    if i < j
                )
                for j in range(k, n + 1)
            }
            cost, path = paths[n]
            rows.append([cost + bits(k), k, path])
        costs.append([min(rows), rows])
    return dict(
        roots=len(frames[0]),
        dates=n,
        intervals=[[i, j, *v] for (i, j), v in table.items()],
        costs=costs,
    )
