"""Cold and phase-reversed pressure on complete requests and partial screens."""

from ._chartstream import execute


def jobs():
    for l in range(3, 13):
        for s in (0, 1):
            yield l, 0, 96, s, 0, 1, 0
            for q in range(7):
                yield l, 1, 96, s, q, 0, 0
            if l < 7:
                for m in (3, 4):
                    for q in (0, 2, 5):
                        yield l, m, 96, s, q, 0, 0


def run(times, inputs):
    return execute(inputs, list(jobs()))
