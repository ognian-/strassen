"""All changes of the exact finite lower envelope of recorded rate bounds."""

from .common import past


def run(times, inputs):
    panel = [
        (sum(t["peaks"]), t["rate"] * (10 if n == 35 else 1), t["m"], t["n"])
        for n in range(35, 39)
        for t in past(n, "delay")["rows"]
    ]

    def first(a, b):
        x, r, *_ = a
        y, s, *_ = b
        assert s < r

        def win(i):
            return y * s**i <= x * r**i

        if win(0):
            return 0
        lo, hi = 0, 1
        while not win(hi):
            lo, hi = hi, hi * 2
        while hi - lo > 1:
            mid = (hi + lo) // 2
            if win(mid):
                hi = mid
            else:
                lo = mid
        assert win(hi) and not win(lo)
        return hi

    a = min(panel)
    log = [[0, *a]]
    while a[1] > min(t[1] for t in panel):
        # A dominated larger intercept cannot be first at a fixed rate.
        candidates = [
            b
            for b in sorted(panel)
            if b[1] < a[1] and b[0] == min(t[0] for t in panel if t[1] == b[1])
        ]
        i = min(first(a, b) for b in candidates)
        a = min(candidates, key=lambda b: (b[0] * b[1] ** i, b[1], b[3], b[2]))
        assert i > log[-1][0]
        log.append([i, *a])
    return log
