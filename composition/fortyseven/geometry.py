"""Outer boxes in the side parameter. Each coordinate is monotone separately."""

from ..fortysix.geometry import exclude, square


def run(times, inputs):
    log = []
    fail = []

    def visit(a, b):
        try:
            t = exclude(square(16, a), 65536 if a == b else 1024, square(16, b))
        except AssertionError:
            if a == b:
                raise
            t = None
        if t and t[-1][1] < 0:
            log.append([a, b, t[-1]])
        elif a == b:
            fail.append([a, t])
        else:
            c = (a + b) // 2
            visit(a, c)
            visit(c + 1, b)

    visit(62, 99999)
    return dict(intervals=log, gaps=fail)
