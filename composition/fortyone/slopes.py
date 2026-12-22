from ..forty.spacing import solution, F
from .common import get
from collections import Counter


def run(times, inputs):
    out = []
    for n in (29, 41, 53):
        old = {h: r for k, h, b, r in get("spacing") if k == n}
        for mode in range(3):
            keys = set()
            repeats = Counter()
            history = []
            cached = {}
            skipped = 0
            for q in range(1, 8 * n + 9):
                h = F(q, 8)
                budget = (n - 1) * (n + 1 - h)
                budget = 2 * budget // 1
                result = solution(n, h, mode)
                if not result:
                    continue
                r, g, _ = result
                if q % 2 == 0 and q // 2 in old:
                    assert old[q // 2][mode][1] == g
                new = [tuple(g[:i]) for i in range(1, len(g) + 1)]
                reused = sum(t in keys for t in new)
                keys.update(new)
                repeats[reused] += 1
                # Force a larger slope in position i and continue greedily.
                from math import ceil

                changes = []
                for i in range(len(g)):
                    key = tuple(g[: i + 1])
                    if cached.get(key, -1) > budget - sum(g):
                        skipped += 1
                        changes.append(None)
                        continue
                    a = g[i] + 1
                    extra = 1
                    for b in g[i + 1 :]:
                        a += ceil((a + h) / r)
                        extra += a - b
                    assert extra >= len(g) - i
                    changes.append(extra)
                    # Store only a universal deficit for this prefix.
                    cached[key] = len(g) - i
                history.append([q, str(r), reused, budget - sum(g), changes])
            out.append([n, mode, len(keys), sorted(repeats.items()), skipped, history])
    return out
