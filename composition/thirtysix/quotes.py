"""One bill is known. The quote is paid only when exercised."""

from .common import get


def run(times, inputs):
    result = []
    for i, first, second, rate, late, public, threshold, choices in get("quotes"):

        def cost(groups, p):
            return max(
                min(
                    max(first[k] + second[k] for k in g),
                    max(first[k] for k in g) + rate + p,
                )
                for g in groups
                if g
            )

        exact = [c[0] for c in choices]
        all_ = [list(range(len(first)))]

        def noisy(a, n):
            return [
                [j for j, t in enumerate(first) if abs(n * int(t == a) - s) <= 1]
                for s in range(n + 1)
            ]

        def schedule(groups):
            walls = sorted(
                {
                    0,
                    *[
                        max(first[j] + second[j] for j in g)
                        - max(first[j] for j in g)
                        - rate
                        for g in groups
                        if g
                    ],
                }
            )
            # Max of truncated affine functions. Include crossings of plateaus and ramps.
            caps = [max(first[j] + second[j] for j in g) for g in groups if g]
            starts = [max(first[j] for j in g) + rate for g in groups if g]
            walls = sorted(
                set(w for w in walls if w >= 0)
                | {c - t for c in caps for t in starts if t <= c}
            )
            return [
                [p, cost(groups, p), 2 * (cost(groups, p + 0.5) - cost(groups, p))]
                for p in walls
            ]

        assert late == cost(all_, 0) and threshold == late - cost(exact, 0)
        controls = []
        for a in sorted(set(first)):
            assert all(cost(noisy(a, n), 0) == late for n in (1, 2))
            controls.append([a, schedule(noisy(a, 3))])
        bound = min(
            (
                late - rate - max(first[j] for j in g)
                for g in exact
                if max(first[j] + second[j] for j in g) >= late
            ),
            default=0,
        )
        result.append([i, threshold, max(0, bound), schedule(exact), controls])
    return result
