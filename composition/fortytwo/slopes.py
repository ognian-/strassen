from ..forty.spacing import solution, F
from ..fortyone.common import get
from collections import Counter


def run(times, inputs):
    out = []
    for n in (29, 41, 53, 65):
        old = {h: r for k, h, b, r in get("spacing") if k == n}
        for mode in range(3):
            keys = set()
            repeats = Counter()
            history = []
            cached = {}
            skipped = 0
            for q in range(1, 16 * n + 17):
                h = F(q, 16)
                budget = (n - 1) * (n + 1 - h)
                budget = 2 * budget // 1
                result = solution(n, h, mode)
                if not result:
                    continue
                r, g, _ = result
                if q % 4 == 0 and q // 4 in old:
                    assert old[q // 4][mode][1] == g
                new = [tuple(g[:i]) for i in range(1, len(g) + 1)]
                reused = sum(t in keys for t in new)
                keys.update(new)
                repeats[reused] += 1
                # Force a larger slope in position i and continue greedily.
                from math import ceil

                changes = []
                for i in range(len(g)):
                    key = tuple(g[: i + 1])
                    key = (i, tuple(g[i:]))
                    if q % 2 and key in cached:
                        # Test whether every snapped increment is still
                        # optimal for the current ratio and spacing.
                        steps, extra = cached[key]
                        if all((t - 1) * r - u < h <= t * r - u for u, t in steps):
                            changes.append(extra)
                            skipped += 1
                            continue

                    a = g[i] + 1
                    extra = 1
                    steps = []
                    for b in g[i + 1 :]:
                        steps.append((a, ceil((a + h) / r)))
                        a += ceil((a + h) / r)
                        extra += a - b
                    assert extra >= len(g) - i
                    changes.append(extra)
                    cached[key] = steps, extra
                history.append([q, str(r), reused, budget - sum(g), changes])
            out.append([n, mode, len(keys), sorted(repeats.items()), skipped, history])
    return out
