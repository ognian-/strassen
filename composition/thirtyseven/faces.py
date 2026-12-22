"""One fixed fee per class bought after choosing the retention bank."""

from .common import get


def run(times, inputs):
    cases = []
    for i, j, ref, options in get("faces"):
        fixed = options[-1][1]
        opts = [t for t in options if t[0] not in (0, 15)]
        best = min(r[1] for r in opts)
        t = next(t for t in opts if t[1] == best)
        fee = fixed - best
        # The bank precedes every disclosure. Each entry is attainable
        # with its own optimizing bank, also when the partition is free.
        cases.append(
            [i, j, fixed, best, fee, [r[0] for r in opts if r[1] == best], t[2]]
        )
    return cases
