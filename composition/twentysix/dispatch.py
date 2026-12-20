"""Questions before an adversarially timed edit."""

from functools import cache
from collections import Counter
from ..twentyfour.dispatch import groups
from .common import get, XXIV


def run(times, inputs):
    old = get("dispatch")
    cells = get("dispatch", XXIV)["cells"]
    n = len(cells)

    @cache
    def intervals(t, a, b):
        return len(groups([[r[t]] for r in cells[a:b]]))

    rows = []
    hist = Counter()
    for x, r in enumerate(old["records"]):
        edits = r["edits"]
        fixed = r["fixed"]
        assert fixed == groups([[z[t] for t in edits] for z in cells])

        def cost(a, b):
            return max(intervals(t, a, b) for t in edits)

        @cache
        def value(a, b, k):
            if not k:
                return (cost(a, b) - 1).bit_length(), ()
            if cost(a, b) == 1:
                return 0, ()
            scores = [
                max(value(a, i, k - 1)[0], value(i, b, k - 1)[0]) + 1
                for i in range(a + 1, b)
            ]
            d = min(scores)
            return d, tuple(i for i, s in enumerate(scores, a + 1) if s == d)

        static = (len(fixed) - 1).bit_length()
        before = value(0, n, 0)
        first = value(0, n, 1)
        if static:
            assert first[0] == r["best"][0] and list(first[1]) == r["depth_ties"]
        two, splits = value(0, n, 2)
        assert before[0] <= first[0] <= two <= static
        tails = [[i, value(0, i, 1), value(i, n, 1)] for i in splits]
        hist[before[0], first[0], two, static] += 1
        rows.append([x, edits, before[0], first, two, tails, static])
    assert len(groups(cells)) == 11
    return dict(
        rows=rows,
        counts=sorted(hist.items()),
        universal=old["shared"],
        cuts=old["cuts"],
    )
