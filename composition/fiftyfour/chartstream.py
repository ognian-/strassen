"""Physical unlabelled chart misses, including both paid checks and all index work."""

from ._chartstream import execute


def jobs():
    # Lanes from _chartstream. Tuple gives lane, mode, capacity, split,
    # prefix length, direct completion, and whether to destroy the chart.
    for l in range(3):
        for m in range(7):
            yield l, m, 0, 0, 0, int(m == 0), 0
            if m not in (1, 2):
                yield l, m, 0, 0, 0, int(m == 0), 1
        for s in (0, 1):
            for c in (96, 283, 2331):
                yield l, 0, c, s, 0, 1, 0
                for q in range(7) if c == 283 else (0, 1, 4):
                    yield l, 1, c, s, q, 0, 0
                    if q in (1, 2, 4):
                        yield l, 1, c, s, q, 1, 0
            for m in (3, 4):
                for q in (0, 2, 5):
                    yield l, m, 283, s, q, 0, 0


def run(times, inputs):
    return execute(inputs, list(jobs()))
